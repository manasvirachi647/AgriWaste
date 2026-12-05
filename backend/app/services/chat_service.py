from datetime import datetime, timezone
from typing import Optional, List, Set
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User, UserRole
from app.models.order import Order, OrderStatus
from app.models.transport import TransportJob, TransportStatus
from app.models.chat import (
    ChatRoom,
    ChatParticipant,
    ChatMessage,
    ChatMessageType,
    ChatDeliveryStatus,
)


READ_ONLY_ORDER_STATUSES = {
    OrderStatus.COMPLETED,
    OrderStatus.CANCELLED,
    OrderStatus.OFFER_REJECTED,
    OrderStatus.OFFER_EXPIRED,
}


def get_order_authorized_user_ids(db: Session, order: Order) -> dict:
    """
    Returns dict mapping user_id -> role_in_order for all currently authorized participants
    of the given order (buyer, farmer(s), and currently assigned active transporter).
    """
    participants = {}
    if order.buyer_id:
        participants[order.buyer_id] = "buyer"
    if order.farmer_id:
        participants[order.farmer_id] = "farmer"
    for item in order.items:
        if item.farmer_id:
            participants[item.farmer_id] = "farmer"

    # Find currently assigned active transporter
    for job in order.transport_jobs:
        if job.aggregator_id and job.status not in (TransportStatus.REJECTED, TransportStatus.CANCELLED):
            participants[job.aggregator_id] = "transporter"

    return participants


def ensure_order_chat_room(db: Session, order: Order) -> ChatRoom:
    """
    Gets or creates the single dedicated ChatRoom for an order and syncs participants.
    If a transporter was reassigned, revokes the previous transporter's active access
    while preserving historical messages and posting a system timeline event.
    """
    room = db.query(ChatRoom).filter(ChatRoom.order_id == order.id).first()
    is_new = False
    if not room:
        room = ChatRoom(
            order_id=order.id,
            is_read_only=(order.status in READ_ONLY_ORDER_STATUSES),
        )
        db.add(room)
        db.flush()
        is_new = True
    else:
        should_ro = order.status in READ_ONLY_ORDER_STATUSES
        if room.is_read_only != should_ro:
            room.is_read_only = should_ro

    expected = get_order_authorized_user_ids(db, order)
    existing_parts = db.query(ChatParticipant).filter(ChatParticipant.room_id == room.id).all()
    existing_by_uid = {p.user_id: p for p in existing_parts}

    now = datetime.now(timezone.utc)

    # Revoke any transporter who is no longer the assigned active transporter
    for part in existing_parts:
        if part.role_in_order == "transporter" and part.user_id not in expected and part.is_active:
            part.is_active = False
            part.revoked_at = now
            user_obj = db.query(User).filter(User.id == part.user_id).first()
            uname = user_obj.full_name if user_obj else f"User #{part.user_id}"
            sys_msg = ChatMessage(
                room_id=room.id,
                sender_id=None,
                sender_name="System",
                sender_role="system",
                message_type=ChatMessageType.SYSTEM,
                original_text=f"Transporter {uname} was unassigned from Order #{order.id}.",
                original_language="en",
                delivery_status=ChatDeliveryStatus.DELIVERED,
            )
            db.add(sys_msg)

    # Add or re-activate expected participants
    for uid, role_in_order in expected.items():
        part = existing_by_uid.get(uid)
        if not part:
            part = ChatParticipant(
                room_id=room.id,
                user_id=uid,
                role_in_order=role_in_order,
                is_active=True,
                joined_at=now,
            )
            db.add(part)
            if not is_new and role_in_order == "transporter":
                user_obj = db.query(User).filter(User.id == uid).first()
                uname = user_obj.full_name if user_obj else f"Transporter #{uid}"
                sys_msg = ChatMessage(
                    room_id=room.id,
                    sender_id=None,
                    sender_name="System",
                    sender_role="system",
                    message_type=ChatMessageType.SYSTEM,
                    original_text=f"Transporter {uname} joined the order chat.",
                    original_language="en",
                    delivery_status=ChatDeliveryStatus.DELIVERED,
                )
                db.add(sys_msg)
        elif not part.is_active:
            part.is_active = True
            part.revoked_at = None

    if is_new:
        welcome = ChatMessage(
            room_id=room.id,
            sender_id=None,
            sender_name="System",
            sender_role="system",
            message_type=ChatMessageType.SYSTEM,
            original_text=f"Order #{order.id} communication room created.",
            original_language="en",
            delivery_status=ChatDeliveryStatus.DELIVERED,
        )
        db.add(welcome)

    db.commit()
    db.refresh(room)
    return room


def verify_room_access(db: Session, order_id: int, user: User, require_active: bool = True) -> tuple[Order, ChatRoom, Optional[ChatParticipant]]:
    """
    Strictly validates that the authenticated user is an authorized participant
    of the order's chat room (or Admin). Raises 403/404 otherwise.
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    room = ensure_order_chat_room(db, order)

    if user.role == UserRole.ADMIN:
        return order, room, None

    part = (
        db.query(ChatParticipant)
        .filter(ChatParticipant.room_id == room.id, ChatParticipant.user_id == user.id)
        .first()
    )
    if not part:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: You are not a participant of this order.",
        )
    if require_active and not part.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access revoked: You are no longer assigned to this order.",
        )
    return order, room, part


def post_system_event(db: Session, order: Order, event_text: str) -> ChatMessage:
    """Records a system timeline event in the order's chat room."""
    room = ensure_order_chat_room(db, order)
    msg = ChatMessage(
        room_id=room.id,
        sender_id=None,
        sender_name="System",
        sender_role="system",
        message_type=ChatMessageType.SYSTEM,
        original_text=event_text,
        original_language="en",
        delivery_status=ChatDeliveryStatus.DELIVERED,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def serialize_message(msg: ChatMessage) -> dict:
    attachment_url = f"/api/v1/chat/attachments/{msg.id}" if msg.attachment_path else None
    return {
        "id": msg.id,
        "room_id": msg.room_id,
        "sender_id": msg.sender_id,
        "sender_name": msg.sender_name,
        "sender_role": msg.sender_role,
        "message_type": msg.message_type.value if hasattr(msg.message_type, "value") else msg.message_type,
        "original_text": msg.original_text,
        "original_language": msg.original_language,
        "attachment_url": attachment_url,
        "attachment_name": msg.attachment_name,
        "attachment_mime": msg.attachment_mime,
        "attachment_size": msg.attachment_size,
        "latitude": msg.latitude,
        "longitude": msg.longitude,
        "location_label": msg.location_label,
        "delivery_status": msg.delivery_status.value if hasattr(msg.delivery_status, "value") else msg.delivery_status,
        "is_reported": msg.is_reported,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
        "translations": [
            {
                "id": tr.id,
                "target_language": tr.target_language,
                "translated_text": tr.translated_text,
                "provider": tr.provider,
                "created_at": tr.created_at.isoformat() if tr.created_at else None,
            }
            for tr in (msg.translations or [])
        ],
    }
