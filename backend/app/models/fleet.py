from datetime import datetime, timezone
import enum
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class VerificationStatus(str, enum.Enum):
    PENDING_VERIFICATION = "pending_verification"
    VERIFIED = "verified"
    REJECTED = "rejected"
    SUSPENDED = "suspended"


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    vehicle_type = Column(String(100), nullable=False)  # Tractor Trolley, Tata Ace, 10-Ton Truck, etc.
    vehicle_number = Column(String(50), unique=True, index=True, nullable=False)  # Registration number e.g. GJ-01-XX-9999
    capacity_tonnes = Column(Float, nullable=False)
    
    rc_number = Column(String(100), nullable=True)
    rc_document_url = Column(String(255), nullable=True)
    insurance_expiry = Column(DateTime, nullable=True)
    fitness_expiry = Column(DateTime, nullable=True)
    
    verification_status = Column(Enum(VerificationStatus), default=VerificationStatus.PENDING_VERIFICATION, nullable=False)
    verification_notes = Column(Text, nullable=True)
    verified_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    verified_at = Column(DateTime, nullable=True)
    
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    owner = relationship("User", foreign_keys=[owner_id], back_populates="vehicles")
    verifier = relationship("User", foreign_keys=[verified_by])


class Driver(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    fleet_owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    
    license_number = Column(String(100), nullable=True)
    license_document_url = Column(String(255), nullable=True)
    
    verification_status = Column(Enum(VerificationStatus), default=VerificationStatus.PENDING_VERIFICATION, nullable=False)
    verification_notes = Column(Text, nullable=True)
    verified_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    verified_at = Column(DateTime, nullable=True)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", foreign_keys=[user_id], back_populates="driver_profile")
    fleet_owner = relationship("User", foreign_keys=[fleet_owner_id])
    verifier = relationship("User", foreign_keys=[verified_by])
