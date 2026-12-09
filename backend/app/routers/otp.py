from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import Order, OrderStatus, OrderStatusHistory
from app.models.otp import OrderVerificationOTP
from app.models.transport import TransportJob, TransportStatus
from app.models.user import User, UserRole
from app.routers.deps import get_current_user
from app.services.otp_service import generate_stage_otp, verify_stage_otp

router = APIRouter(prefix="/orders", tags=["OTP Handover Verification"])


class OTPGenerateRequest(BaseModel):
    stage: str = Field(..., pattern="^(pickup|delivery)$")


class OTPVerifyRequest(BaseModel):
    stage: str = Field(..., pattern="^(pickup|delivery)$")
    otp_code: str = Field(..., min_length=6, max_length=6, pattern=r"^\d{6}$")


def _get_order_and_job(db: Session, order_id: int):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    job = (
        db.query(TransportJob)
        .filter(TransportJob.order_id == order_id)
        .order_by(desc(TransportJob.assigned_at))
        .first()
    )
    return order, job


def _ensure_assigned_transporter(order: Order, job: Optional[TransportJob], user: User) -> None:
    if user.role == UserRole.ADMIN:
        return
    if user.role not in (UserRole.AGGREGATOR, UserRole.TRANSPORTER) or not job or job.aggregator_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the assigned transporter can perform OTP handover verification")


def _can_view_order_otp(order: Order, job: Optional[TransportJob], user: User) -> bool:
    if user.role == UserRole.ADMIN:
        return True
    if user.id == order.buyer_id or user.id == order.farmer_id:
        return True
    if any(i.farmer_id == user.id for i in (order.items or [])):
        return True
    if job and job.aggregator_id == user.id:
        return True
    return False


@router.post("/{order_id}/otp/generate")
def generate_order_otp(
    order_id: int,
    payload: OTPGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order, job = _get_order_and_job(db, order_id)
    _ensure_assigned_transporter(order, job, current_user)

    if order.status in (OrderStatus.CANCELLED, OrderStatus.OFFER_REJECTED):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot generate OTP for cancelled/rejected order")

    if payload.stage == "pickup":
        if order.pickup_verified_at is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Pickup is already verified for this order")
        recipient_id = order.farmer_id or (order.items[0].farmer_id if order.items else None)
    else:
        if order.delivery_verified_at is not None:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Delivery is already verified for this order")
        recipient_id = order.buyer_id

    recipient = db.query(User).filter(User.id == recipient_id).first() if recipient_id else None
    if not recipient:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"No recipient found for {payload.stage} OTP")

    try:
        record, channel = generate_stage_otp(
            db=db,
            order_id=order.id,
            job_id=job.id if job else None,
            stage=payload.stage,
            recipient=recipient,
            actor=current_user,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS if "wait" in str(e).lower() or "limit" in str(e).lower() else status.HTTP_400_BAD_REQUEST, detail=str(e))

    return {
        "order_id": order.id,
        "stage": payload.stage,
        "delivery_channel": channel,
        "expires_at": record.expires_at,
        "message": f"{payload.stage.capitalize()} OTP generated and sent to {recipient.full_name} via {channel}.",
    }


@router.post("/{order_id}/otp/verify")
def verify_order_otp(
    order_id: int,
    payload: OTPVerifyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order, job = _get_order_and_job(db, order_id)
    _ensure_assigned_transporter(order, job, current_user)

    try:
        record = verify_stage_otp(db, order.id, payload.stage, payload.otp_code, current_user)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    now = datetime.now(timezone.utc)
    prev_status = order.status.value
    if payload.stage == "pickup":
        order.pickup_verified_at = now
        if order.status in (OrderStatus.ACCEPTED, OrderStatus.OFFER_ACCEPTED, OrderStatus.TRANSPORT_ASSIGNED, OrderStatus.PICKUP_IN_PROGRESS, OrderStatus.COLLECTION_SCHEDULED):
            order.status = OrderStatus.PICKUP_VERIFIED
        if job and job.status in (TransportStatus.ASSIGNED, TransportStatus.ACCEPTED):
            job.status = TransportStatus.PICKED_UP
            job.picked_up_at = job.picked_up_at or now
        db.add(OrderStatusHistory(
            order_id=order.id,
            from_status=prev_status,
            to_status=order.status.value,
            actor_id=current_user.id,
            actor_role=current_user.role.value,
            action="pickup_otp_verified",
            notes="Pickup handover verified via OTP.",
        ))
    else:
        # IMPORTANT: Delivery OTP verifies physical handover ONLY; it does NOT mark payment as completed!
        order.delivery_verified_at = now
        order.status = OrderStatus.DELIVERY_VERIFIED
        if job:
            job.status = TransportStatus.DELIVERED
            job.delivered_at = job.delivered_at or now
            job.tracking_active = False
            job.tracking_paused = False
        db.add(OrderStatusHistory(
            order_id=order.id,
            from_status=prev_status,
            to_status=order.status.value,
            actor_id=current_user.id,
            actor_role=current_user.role.value,
            action="delivery_otp_verified",
            notes="Delivery handover verified via OTP (payment remains separate).",
        ))

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "stage": payload.stage,
        "verified": True,
        "verified_at": record.verified_at,
        "order_status": order.status.value,
        "payment_status": order.payment_status,
        "message": f"{payload.stage.capitalize()} verified successfully!",
    }


@router.get("/{order_id}/otp/status")
def get_order_otp_status(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order, job = _get_order_and_job(db, order_id)
    if not _can_view_order_otp(order, job, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view OTP status for this order")

    now = datetime.now(timezone.utc)
    resp = {
        "order_id": order.id,
        "pickup_verified": order.pickup_verified_at is not None,
        "pickup_verified_at": order.pickup_verified_at,
        "delivery_verified": order.delivery_verified_at is not None,
        "delivery_verified_at": order.delivery_verified_at,
        "payment_status": order.payment_status,
        "active_pickup_notice": None,
        "active_delivery_notice": None,
    }

    for st in ("pickup", "delivery"):
        rec = (
            db.query(OrderVerificationOTP)
            .filter(
                OrderVerificationOTP.order_id == order.id,
                OrderVerificationOTP.stage == st,
                OrderVerificationOTP.is_used == False,  # noqa: E712
            )
            .order_by(desc(OrderVerificationOTP.created_at))
            .first()
        )
        if rec:
            exp = rec.expires_at if rec.expires_at.tzinfo else rec.expires_at.replace(tzinfo=timezone.utc)
            if now <= exp and rec.recipient_user_id == current_user.id:
                resp[f"active_{st}_notice"] = rec.recipient_notice

    return resp
