import os
import uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Request,
    UploadFile,
    File,
    Form,
    WebSocket,
    WebSocketDisconnect,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db, SessionLocal
from app.core.security import decode_access_token
from app.models.user import User, UserRole
from app.models.order import Order
from app.models.chat import (
    ChatRoom,
    ChatParticipant,
    ChatMessage,
    ChatMessageType,
    ChatDeliveryStatus,
    MessageTranslation,
    ChatReport,
)
from app.schemas.chat import (
    ChatMessageCreate,
    ChatTranslateRequest,
    ChatReportRequest,
    ChatRoomResponse,
    ChatParticipantResponse,
    OrderSummaryForChat,
)
from app.services.chat_service import (
    ensure_order_chat_room,
    verify_room_access,
    serialize_message,
)
from app.services.translation import translate_text
from app.routers.deps import get_current_user

router = APIRouter(prefix="/chat", tags=["Order-Based Three-Party Chat"])

# Private upload storage (NOT exposed as public static files)
UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads" / "chat"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB

ALLOWED_MIME_BY_TYPE = {
    ChatMessageType.IMAGE: {"image/jpeg", "image/jpg", "image/png", "image/webp", "image/gif"},
    ChatMessageType.AUDIO: {"audio/webm", "audio/ogg", "audio/mpeg", "audio/mp3", "audio/mp4", "audio/wav", "audio/aac", "video/webm"},
    ChatMessageType.DOCUMENT: {
        "application/pdf",
        "image/jpeg",
        "image/jpg",
        "image/png",
        "text/plain",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    },
}


class ChatConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, List[tuple[WebSocket, int]]] = {}

    async def connect(self, order_id: int, websocket: WebSocket, user_id: int):
        await websocket.accept()
        if order_id not in self.active_connections:
            self.active_connections[order_id] = []
        self.active_connections[order_id].append((websocket, user_id))

    def disconnect(self, order_id: int, websocket: WebSocket):
        if order_id in self.active_connections:
            self.active_connections[order_id] = [
                (ws, uid) for ws, uid in self.active_connections[order_id] if ws != websocket
            ]
            if not self.active_connections[order_id]:
                del self.active_connections[order_id]

    async def broadcast(self, order_id: int, payload: dict):
        if order_id not in self.active_connections:
            return
        dead = []
        for ws, _uid in self.active_connections[order_id]:
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(order_id, ws)


manager = ChatConnectionManager()


def _build_order_summary(order: Order) -> OrderSummaryForChat:
    material_name = "Crop Residue"
    if order.listing and order.listing.material_name:
        material_name = order.listing.material_name
    elif order.requirement and order.requirement.material_name:
        material_name = order.requirement.material_name
    elif order.items and order.items[0].listing:
        material_name = order.items[0].listing.material_name

    return OrderSummaryForChat(
        order_id=order.id,
        status=order.status.value if hasattr(order.status, "value") else str(order.status),
        material_name=material_name,
        total_quantity=order.total_quantity,
        unit=order.unit,
        total_amount=order.total_amount,
        delivery_address=order.delivery_address,
    )


def _unread_count_for_participant(db: Session, room_id: int, user_id: int, last_read_at: Optional[datetime]) -> int:
    q = db.query(ChatMessage).filter(ChatMessage.room_id == room_id, ChatMessage.sender_id != user_id)
    if last_read_at:
        q = q.filter(ChatMessage.created_at > last_read_at)
    return q.count()


@router.get("/unread-summary")
def get_unread_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Returns total unread messages and per-order unread counts for the authenticated user."""
    parts = (
        db.query(ChatParticipant)
        .filter(ChatParticipant.user_id == current_user.id, ChatParticipant.is_active == True)
        .all()
    )
    by_order: Dict[int, int] = {}
    total = 0
    for p in parts:
        room = db.query(ChatRoom).filter(ChatRoom.id == p.room_id).first()
        if not room:
            continue
        cnt = _unread_count_for_participant(db, room.id, current_user.id, p.last_read_at)
        if cnt > 0:
            by_order[room.order_id] = cnt
            total += cnt
    return {"total_unread": total, "by_order": by_order}


@router.get("/orders/{order_id}", response_model=ChatRoomResponse)
def get_order_chat_room(
    order_id: int,
    limit: int = Query(50, ge=1, le=200),
    before_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get or create the dedicated 3-party chat room for an order.
    Validates that current_user is an active participant (Farmer, Buyer, Assigned Transporter, or Admin).
    Supports pagination via before_id + limit.
    """
    order, room, part = verify_room_access(db, order_id, current_user, require_active=True)

    msg_q = db.query(ChatMessage).filter(ChatMessage.room_id == room.id)
    if before_id:
        msg_q = msg_q.filter(ChatMessage.id < before_id)
    messages = list(reversed(msg_q.order_by(desc(ChatMessage.id)).limit(limit).all()))

    # Mark incoming messages as delivered if they were only 'sent'
    updated_delivery = False
    for m in messages:
        if m.sender_id != current_user.id and m.delivery_status == ChatDeliveryStatus.SENT:
            m.delivery_status = ChatDeliveryStatus.DELIVERED
            updated_delivery = True
    if updated_delivery:
        db.commit()

    unread_count = _unread_count_for_participant(db, room.id, current_user.id, part.last_read_at if part else None)

    participants_out = []
    for p in room.participants:
        u = db.query(User).filter(User.id == p.user_id).first()
        if u:
            participants_out.append(
                ChatParticipantResponse(
                    user_id=u.id,
                    full_name=u.full_name,
                    role_in_order=p.role_in_order,
                    is_active=p.is_active,
                    preferred_language=u.preferred_language or "en",
                )
            )

    return ChatRoomResponse(
        id=room.id,
        order_id=order.id,
        is_read_only=room.is_read_only,
        unread_count=unread_count,
        order_summary=_build_order_summary(order),
        participants=participants_out,
        messages=[serialize_message(m) for m in messages],
    )


@router.post("/orders/{order_id}/messages")
async def send_chat_message(
    order_id: int,
    payload: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Send a text or explicit-permission location message to the order's chat room."""
    order, room, part = verify_room_access(db, order_id, current_user, require_active=True)
    if room.is_read_only:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This order is completed/cancelled. Chat is read-only.",
        )

    if payload.message_type == ChatMessageType.TEXT:
        if not payload.text or not payload.text.strip():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Message text cannot be empty.")
    elif payload.message_type == ChatMessageType.LOCATION:
        if payload.latitude is None or payload.longitude is None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Latitude and longitude are required for location sharing.")
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Use /upload endpoint for image, audio, or document messages.")

    role_label = part.role_in_order if part else current_user.role.value
    msg = ChatMessage(
        room_id=room.id,
        sender_id=current_user.id,
        sender_name=current_user.full_name,
        sender_role=role_label,
        message_type=payload.message_type,
        original_text=payload.text.strip() if payload.text else payload.location_label,
        original_language=payload.original_language or current_user.preferred_language or "en",
        latitude=payload.latitude,
        longitude=payload.longitude,
        location_label=payload.location_label,
        delivery_status=ChatDeliveryStatus.SENT,
    )
    db.add(msg)
    if part:
        part.last_read_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(msg)

    serialized = serialize_message(msg)
    await manager.broadcast(order_id, {"event": "new_message", "message": serialized})
    return serialized


@router.post("/orders/{order_id}/upload")
async def upload_chat_attachment(
    order_id: int,
    message_type: ChatMessageType = Form(...),
    caption: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upload an image, voice message, or document (e.g. weighbridge slip, receipt)
    into private storage, accessible only to authorized order participants.
    """
    order, room, part = verify_room_access(db, order_id, current_user, require_active=True)
    if room.is_read_only:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This order chat is read-only.")

    if message_type not in ALLOWED_MIME_BY_TYPE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid attachment message_type.")

    content_type = (file.content_type or "").lower().split(";")[0].strip()
    if content_type not in ALLOWED_MIME_BY_TYPE[message_type]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{content_type}' for {message_type.value}.",
        )

    raw_bytes = await file.read()
    if len(raw_bytes) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="File exceeds 10 MB size limit.")

    safe_ext = os.path.splitext(file.filename or "file")[1][:10] or ".bin"
    stored_name = f"ord_{order_id}_{uuid.uuid4().hex}{safe_ext}"
    dest_path = UPLOAD_DIR / stored_name
    with open(dest_path, "wb") as f:
        f.write(raw_bytes)

    role_label = part.role_in_order if part else current_user.role.value
    msg = ChatMessage(
        room_id=room.id,
        sender_id=current_user.id,
        sender_name=current_user.full_name,
        sender_role=role_label,
        message_type=message_type,
        original_text=caption.strip() if caption else (file.filename or message_type.value),
        original_language=current_user.preferred_language or "en",
        attachment_path=stored_name,
        attachment_name=file.filename or stored_name,
        attachment_mime=content_type,
        attachment_size=len(raw_bytes),
        delivery_status=ChatDeliveryStatus.SENT,
    )
    db.add(msg)
    if part:
        part.last_read_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(msg)

    serialized = serialize_message(msg)
    await manager.broadcast(order_id, {"event": "new_message", "message": serialized})
    return serialized


@router.get("/attachments/{message_id}")
def get_chat_attachment_authorized(
    message_id: int,
    request: Request,
    token: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """
    Authorized attachment download/streaming.
    Accepts Bearer Authorization header or ?token= JWT query param for <img>/<audio> tags.
    Verifies caller is an authorized participant of that message's order room.
    """
    raw_token = token
    if not raw_token:
        auth_hdr = request.headers.get("Authorization", "")
        if auth_hdr.lower().startswith("bearer "):
            raw_token = auth_hdr[7:].strip()

    if not raw_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication token required.")

    payload = decode_access_token(raw_token)
    if not payload or not payload.get("sub"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token.")

    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive.")

    msg = db.query(ChatMessage).filter(ChatMessage.id == message_id).first()
    if not msg or not msg.attachment_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found.")

    room = db.query(ChatRoom).filter(ChatRoom.id == msg.room_id).first()
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat room not found.")

    verify_room_access(db, room.order_id, user, require_active=True)

    file_path = UPLOAD_DIR / msg.attachment_path
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stored file not found.")

    return FileResponse(
        path=str(file_path),
        media_type=msg.attachment_mime or "application/octet-stream",
        filename=msg.attachment_name or msg.attachment_path,
    )


@router.post("/messages/{message_id}/translate")
def translate_chat_message(
    message_id: int,
    payload: ChatTranslateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Translates an incoming chat message into the receiver's preferred language
    while preserving and returning the original message.
    """
    msg = db.query(ChatMessage).filter(ChatMessage.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")

    room = db.query(ChatRoom).filter(ChatRoom.id == msg.room_id).first()
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat room not found.")

    verify_room_access(db, room.order_id, current_user, require_active=True)

    target_lang = (payload.target_language or current_user.preferred_language or "en").lower()

    # Check cached translation first
    cached = (
        db.query(MessageTranslation)
        .filter(MessageTranslation.message_id == msg.id, MessageTranslation.target_language == target_lang)
        .first()
    )
    if cached:
        return {
            "message_id": msg.id,
            "original_text": msg.original_text,
            "original_language": msg.original_language,
            "target_language": cached.target_language,
            "translated_text": cached.translated_text,
            "provider": cached.provider,
        }

    try:
        translated, provider = translate_text(
            msg.original_text or "",
            target_lang=target_lang,
            source_lang=msg.original_language,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except RuntimeError as re_err:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(re_err))

    tr = MessageTranslation(
        message_id=msg.id,
        target_language=target_lang,
        translated_text=translated,
        provider=provider,
    )
    db.add(tr)
    db.commit()
    db.refresh(tr)

    return {
        "message_id": msg.id,
        "original_text": msg.original_text,
        "original_language": msg.original_language,
        "target_language": tr.target_language,
        "translated_text": tr.translated_text,
        "provider": tr.provider,
    }


@router.post("/orders/{order_id}/read")
async def mark_order_chat_read(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Marks all messages in this order's chat room as read by current_user."""
    order, room, part = verify_room_access(db, order_id, current_user, require_active=True)
    now = datetime.now(timezone.utc)
    if part:
        part.last_read_at = now

    unread_msgs = (
        db.query(ChatMessage)
        .filter(
            ChatMessage.room_id == room.id,
            ChatMessage.sender_id != current_user.id,
            ChatMessage.delivery_status != ChatDeliveryStatus.READ,
        )
        .all()
    )
    for m in unread_msgs:
        m.delivery_status = ChatDeliveryStatus.READ

    db.commit()
    await manager.broadcast(order_id, {"event": "messages_read", "reader_id": current_user.id})
    return {"status": "ok", "read_at": now.isoformat()}


@router.post("/messages/{message_id}/report")
def report_chat_message(
    message_id: int,
    payload: ChatReportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Report an abusive or inappropriate chat message."""
    msg = db.query(ChatMessage).filter(ChatMessage.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")
    room = db.query(ChatRoom).filter(ChatRoom.id == msg.room_id).first()
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat room not found.")

    verify_room_access(db, room.order_id, current_user, require_active=True)

    msg.is_reported = True
    rep = ChatReport(message_id=msg.id, reporter_id=current_user.id, reason=payload.reason.strip())
    db.add(rep)
    db.commit()
    return {"status": "reported", "message_id": msg.id}


@router.websocket("/ws/{order_id}")
async def order_chat_websocket(websocket: WebSocket, order_id: int, token: Optional[str] = Query(None)):
    """
    Real-time WebSocket endpoint for an order's 3-party chat room.
    Validates JWT and active room membership before accepting the connection.
    """
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    payload = decode_access_token(token)
    if not payload or not payload.get("sub"):
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == int(payload["sub"])).first()
        if not user or not user.is_active:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return

        try:
            verify_room_access(db, order_id, user, require_active=True)
        except HTTPException:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return

        await manager.connect(order_id, websocket, user.id)
        try:
            while True:
                data = await websocket.receive_json()
                if data.get("type") == "ping":
                    await websocket.send_json({"event": "pong"})
        except WebSocketDisconnect:
            manager.disconnect(order_id, websocket)
    finally:
        db.close()
