from datetime import datetime, timezone
from typing import Optional
import enum
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


class OrderStatus(str, enum.Enum):
    OFFER_SENT = "offer_sent"
    OFFER_ACCEPTED = "offer_accepted"
    OFFER_REJECTED = "offer_rejected"
    OFFER_EXPIRED = "offer_expired"
    REQUESTED = "requested"
    ACCEPTED = "accepted"
    TRANSPORT_PENDING = "transport_pending"
    TRANSPORT_ASSIGNED = "transport_assigned"
    PICKUP_IN_PROGRESS = "pickup_in_progress"
    PICKUP_VERIFIED = "pickup_verified"
    COLLECTION_SCHEDULED = "collection_scheduled"
    COLLECTED = "collected"
    IN_TRANSIT = "in_transit"
    ARRIVED_AT_DESTINATION = "arrived_at_destination"
    DELIVERY_VERIFIED = "delivery_verified"
    DELIVERED = "delivered"
    PAYMENT_PROCESSING = "payment_processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DISPUTED = "disputed"
    ON_HOLD = "on_hold"


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    requirement_id = Column(Integer, ForeignKey("buyer_requirements.id"), nullable=True)
    listing_id = Column(Integer, ForeignKey("waste_listings.id"), nullable=True, index=True)
    farmer_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)

    total_quantity = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False, default="tonnes")
    total_amount = Column(Float, nullable=False)
    offer_price_per_ton = Column(Float, nullable=True)
    
    delivery_address = Column(Text, nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.REQUESTED, nullable=False)
    
    cancellation_reason = Column(Text, nullable=True)
    cancellation_actor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    dispute_reason = Column(Text, nullable=True)

    # Phase 5 & Production Payment Tracking (OTP handover != payment)
    pickup_verified_at = Column(DateTime, nullable=True)
    delivery_verified_at = Column(DateTime, nullable=True)
    payment_status = Column(String(30), default="pending", nullable=False)
    payment_reference = Column(String(120), nullable=True)
    paid_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    buyer = relationship("User", foreign_keys=[buyer_id], back_populates="orders")
    farmer = relationship("User", foreign_keys=[farmer_id])
    requirement = relationship("BuyerRequirement", back_populates="orders")
    listing = relationship("WasteListing", foreign_keys=[listing_id])
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    transport_jobs = relationship("TransportJob", back_populates="order", cascade="all, delete-orphan")
    status_history = relationship("OrderStatusHistory", back_populates="order", cascade="all, delete-orphan")

    @property
    def buyer_name(self) -> str:
        if self.buyer:
            bp = getattr(self.buyer, "buyer_profile", None)
            if bp and bp.company_name:
                return bp.company_name
            return self.buyer.full_name or "Industrial Buyer"
        return "Industrial Buyer"

    @property
    def buyer_phone(self) -> Optional[str]:
        return self.buyer.phone_number if self.buyer else None

    @property
    def farmer_name(self) -> str:
        if self.farmer and self.farmer.full_name:
            return self.farmer.full_name
        if self.items and self.items[0].farmer and self.items[0].farmer.full_name:
            return self.items[0].farmer.full_name
        return "Farmer"

    @property
    def farmer_phone(self) -> Optional[str]:
        if self.farmer and self.farmer.phone_number:
            return self.farmer.phone_number
        if self.items and self.items[0].farmer:
            return self.items[0].farmer.phone_number
        return None

    @property
    def material_name(self) -> str:
        if self.listing and self.listing.material_name:
            return self.listing.material_name
        if self.items and self.items[0].listing and self.items[0].listing.material_name:
            return self.items[0].listing.material_name
        return "Crop Residue"

    @property
    def collection_location(self) -> Optional[str]:
        if self.listing and self.listing.location_name:
            return self.listing.location_name
        if self.items and self.items[0].listing:
            return self.items[0].listing.location_name
        return None


class OrderItem(Base):
    """Represents an individual farmer's contribution to a buyer order (multi-farmer fulfillment)."""
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    listing_id = Column(Integer, ForeignKey("waste_listings.id"), nullable=False, index=True)
    farmer_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    committed_quantity = Column(Float, nullable=False)
    collected_quantity = Column(Float, nullable=True)
    delivered_quantity = Column(Float, nullable=True)
    price_per_unit = Column(Float, nullable=False)
    subtotal = Column(Float, nullable=False)

    farmer_status = Column(String(50), default="pending")  # pending, accepted, collected, delivered, rejected
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    order = relationship("Order", back_populates="items")
    listing = relationship("WasteListing", back_populates="order_items")
    farmer = relationship("User")

    @property
    def farmer_name(self) -> str:
        return self.farmer.full_name if self.farmer and self.farmer.full_name else "Farmer"

    @property
    def location(self) -> Optional[str]:
        return self.listing.location_name if self.listing else None


class OrderStatusHistory(Base):
    """Audit log tracking every order state transition with actor, timestamp and notes."""
    __tablename__ = "order_status_history"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    from_status = Column(String(50), nullable=True)
    to_status = Column(String(50), nullable=False)
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    actor_role = Column(String(50), nullable=False)
    action = Column(String(100), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    order = relationship("Order", back_populates="status_history")
    actor = relationship("User", foreign_keys=[actor_id])
