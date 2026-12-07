import json
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.models.user import User, UserRole
from app.models.voice import VoiceActionLog
from app.routers.deps import require_role
from app.schemas.voice import (
    VoiceInterpretRequest,
    VoiceInterpretResponse,
    VoiceConfirmRequest,
    VoiceActionLogResponse,
)
from app.services.voice_service import interpret_farmer_voice, execute_confirmed_voice_action, _msg

router = APIRouter(prefix="/voice", tags=["Farmer Voice Assistant"])


@router.post("/interpret", response_model=VoiceInterpretResponse)
def interpret_voice_command(
    payload: VoiceInterpretRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.FARMER)),
):
    """
    Phase 3: Interprets farmer voice transcript in Gujarati/Hindi/English.
    NEVER mutates listings/orders/payments directly; returns pending_confirmation for write actions.
    """
    draft_payload = None
    draft_intent = None
    existing_log = None
    if payload.draft_action_id:
        existing_log = (
            db.query(VoiceActionLog)
            .filter(VoiceActionLog.id == payload.draft_action_id, VoiceActionLog.user_id == current_user.id)
            .first()
        )
        if existing_log and existing_log.status in ("needs_info", "pending_confirmation"):
            draft_payload = json.loads(existing_log.extracted_payload_json or "{}")
            draft_intent = existing_log.intent

    result = interpret_farmer_voice(
        db=db,
        farmer=current_user,
        transcript=payload.transcript,
        language=payload.language,
        draft_payload=draft_payload,
        draft_intent=draft_intent,
    )

    lang = (payload.language or current_user.preferred_language or "gu").lower()
    if lang not in ("en", "hi", "gu"):
        lang = "en"

    log = VoiceActionLog(
        user_id=current_user.id,
        language=lang,
        transcript=payload.transcript.strip(),
        intent=result["intent"],
        extracted_payload_json=json.dumps(result["extracted_payload"], ensure_ascii=False),
        missing_fields_json=json.dumps(result["missing_fields"], ensure_ascii=False),
        assistant_reply=result["assistant_reply"],
        requires_confirmation=result["requires_confirmation"],
        confirmed=False,
        status=result["status"],
    )
    db.add(log)
    db.commit()
    db.refresh(log)

    return VoiceInterpretResponse(
        action_id=log.id,
        language=lang,
        transcript=log.transcript,
        intent=log.intent,
        status=log.status,
        requires_confirmation=log.requires_confirmation,
        extracted_payload=result["extracted_payload"],
        missing_fields=result["missing_fields"],
        assistant_reply=result["assistant_reply"],
        confirmation_prompt=result["confirmation_prompt"],
        data=result["data"],
    )


@router.post("/confirm/{action_id}", response_model=VoiceInterpretResponse)
def confirm_voice_action(
    action_id: int,
    payload: VoiceConfirmRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.FARMER)),
):
    """
    Explicit farmer confirmation gate. Only executes write actions after confirm=True.
    """
    log = db.query(VoiceActionLog).filter(VoiceActionLog.id == action_id).first()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Voice action draft not found")
    if log.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to confirm this voice action")
    if log.status == "completed":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This voice action has already been completed")
    if not log.requires_confirmation or log.status != "pending_confirmation":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This voice action is not awaiting confirmation")

    extracted = json.loads(log.extracted_payload_json or "{}")
    if payload.overrides:
        extracted.update(payload.overrides)

    if not payload.confirm:
        log.status = "cancelled"
        log.confirmed = False
        reply = _msg(
            log.language,
            "Action cancelled. Nothing was published.",
            "कार्रवाई रद्द कर दी गई। कुछ भी प्रकाशित नहीं किया गया।",
            "ક્રિયા રદ કરવામાં આવી છે. કંઈ પણ પ્રકાશિત થયું નથી.",
        )
        log.assistant_reply = reply
        db.commit()
        return VoiceInterpretResponse(
            action_id=log.id,
            language=log.language,
            transcript=log.transcript,
            intent=log.intent,
            status="cancelled",
            requires_confirmation=False,
            extracted_payload=extracted,
            missing_fields=[],
            assistant_reply=reply,
            data=None,
        )

    try:
        exec_res, reply = execute_confirmed_voice_action(db, current_user, log.intent, extracted, log.language)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    log.confirmed = True
    log.status = "completed"
    log.confirmed_at = datetime.now(timezone.utc)
    log.extracted_payload_json = json.dumps(extracted, ensure_ascii=False)
    log.executed_result_json = json.dumps(exec_res, ensure_ascii=False)
    log.assistant_reply = reply
    db.commit()

    return VoiceInterpretResponse(
        action_id=log.id,
        language=log.language,
        transcript=log.transcript,
        intent=log.intent,
        status="completed",
        requires_confirmation=False,
        extracted_payload=extracted,
        missing_fields=[],
        assistant_reply=reply,
        data=exec_res,
    )


@router.get("/history", response_model=List[VoiceActionLogResponse])
def get_voice_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.FARMER)),
):
    return (
        db.query(VoiceActionLog)
        .filter(VoiceActionLog.user_id == current_user.id)
        .order_by(desc(VoiceActionLog.created_at))
        .limit(25)
        .all()
    )
