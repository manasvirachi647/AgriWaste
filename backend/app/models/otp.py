from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class OrderVerificationOTP(Base):
    __tablename__ = "order_verification_otps"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(Integer, ForeignKey("transport_jobs.id", ondelete="SET NULL"), nullable=True)
    stage = Column(String(20), nullable=False, index=True)  # "pickup" | "delivery"
    recipient_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    generated_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    otp_hash = Column(String(128), nullable=False)
    attempts = Column(Integer, default=0, nullable=False)
    max_attempts = Column(Integer, default=5, nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)
    delivery_channel = Column(String(30), default="in_app", nullable=False)  # in_app | twilio | msg91

    # Encrypted/ephemeral in-app notice only readable by the authorized recipient until used/expired
    recipient_notice = Column(String(255), nullable=True)

    expires_at = Column(DateTime, nullable=False)
    verified_at = Column(DateTime, nullable=True)
    verified_by_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    order = relationship("Order")
    recipient = relationship("User", foreign_keys=[recipient_user_id])
