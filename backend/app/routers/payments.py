"""
Production Payment Gateway Router (Razorpay Order Creation & HMAC Signature Verification).
- Never marks an order as paid without a valid Razorpay HMAC-SHA256 payment signature.
- Requires RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET in environment for live checkout.
"""
import base64
import hashlib
import hmac
import json
import os
import urllib.request
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import Order, OrderStatus, OrderStatusHistory
from app.models.user import User, UserRole
from app.routers.deps import get_current_user

router = APIRouter(prefix="/payments", tags=["Payments & Settlement"])


class PaymentVerifyRequest(BaseModel):
    razorpay_order_id: str = Field(..., min_length=5)
    razorpay_payment_id: str = Field(..., min_length=5)
    razorpay_signature: str = Field(..., min_length=10)


@router.get("/config")
def get_payment_config(current_user: User = Depends(get_current_user)):
    key_id = os.getenv("RAZORPAY_KEY_ID", "")
    return {
        "gateway": "razorpay",
        "configured": bool(key_id and os.getenv("RAZORPAY_KEY_SECRET")),
        "key_id": key_id,
        "currency": "INR",
    }


@router.post("/orders/{order_id}/create-order")
def create_razorpay_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if current_user.role != UserRole.ADMIN and order.buyer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the order's buyer can initiate payment")
    if order.payment_status == "completed":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Order is already paid")

    key_id = os.getenv("RAZORPAY_KEY_ID")
    key_secret = os.getenv("RAZORPAY_KEY_SECRET")
    if not key_id or not key_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payment gateway credentials (RAZORPAY_KEY_ID / RAZORPAY_KEY_SECRET) are not configured on the server.",
        )

    amount_paise = int(round(order.total_amount * 100))
    payload = {
        "amount": amount_paise,
        "currency": "INR",
        "receipt": f"AGRIWASTE-ORD-{order.id}",
        "notes": {"order_id": str(order.id), "buyer_id": str(order.buyer_id)},
    }
    auth = base64.b64encode(f"{key_id}:{key_secret}".encode("utf-8")).decode("ascii")
    req = urllib.request.Request(
        "https://api.razorpay.com/v1/orders",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Basic {auth}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            rzp_order = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Razorpay order creation failed: {e}")

    return {
        "order_id": order.id,
        "razorpay_order_id": rzp_order["id"],
        "amount": amount_paise,
        "currency": "INR",
        "key_id": key_id,
    }


@router.post("/orders/{order_id}/verify")
def verify_razorpay_payment(
    order_id: int,
    payload: PaymentVerifyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if current_user.role != UserRole.ADMIN and order.buyer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to verify payment for this order")

    key_secret = os.getenv("RAZORPAY_KEY_SECRET")
    if not key_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payment gateway secret (RAZORPAY_KEY_SECRET) is not configured.",
        )

    expected_sig = hmac.new(
        key_secret.encode("utf-8"),
        f"{payload.razorpay_order_id}|{payload.razorpay_payment_id}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(expected_sig, payload.razorpay_signature.strip()):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Razorpay payment signature")

    now = datetime.now(timezone.utc)
    prev_status = order.status.value
    order.payment_status = "completed"
    order.payment_reference = payload.razorpay_payment_id
    order.paid_at = now
    if order.status in (OrderStatus.DELIVERED, OrderStatus.DELIVERY_VERIFIED):
        order.status = OrderStatus.COMPLETED
    db.add(OrderStatusHistory(
        order_id=order.id,
        from_status=prev_status,
        to_status=order.status.value,
        actor_id=current_user.id,
        actor_role=current_user.role.value,
        action="razorpay_payment_verified",
        notes=f"Payment verified via Razorpay ({payload.razorpay_payment_id}).",
    ))
    db.commit()
    db.refresh(order)
    return {
        "order_id": order.id,
        "payment_status": order.payment_status,
        "payment_reference": order.payment_reference,
        "paid_at": order.paid_at,
        "order_status": order.status.value,
    }
