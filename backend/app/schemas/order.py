from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from app.models.order import OrderStatus


class OrderContributionItem(BaseModel):
    listing_id: int
    allocated_quantity: float = Field(..., gt=0, example=2.5)


class OrderCreateAllocationRequest(BaseModel):
    requirement_id: int
    contributions: List[OrderContributionItem]
    delivery_address: str = Field(..., example="Sanand GIDC Biofuel Plant, Ahmedabad")


class DirectOfferCreateRequest(BaseModel):
    listing_id: int
    quantity: float = Field(..., gt=0, example=10.0)
    offer_price_per_ton: float = Field(..., gt=0, example=1500.0)
    delivery_address: str = Field(..., example="Sanand GIDC Biofuel Plant, Ahmedabad")


class OrderCancelRequest(BaseModel):
    reason: str = Field(..., min_length=3, example="Price renegotiation required or crop condition changed")


class OrderItemResponse(BaseModel):
    id: int
    order_id: int
    listing_id: int
    farmer_id: int
    farmer_name: Optional[str] = None
    location: Optional[str] = None
    committed_quantity: float
    collected_quantity: Optional[float] = None
    delivered_quantity: Optional[float] = None
    price_per_unit: float
    subtotal: float
    farmer_status: str

    class Config:
        from_attributes = True


class OrderStatusHistoryResponse(BaseModel):
    id: int
    order_id: int
    from_status: Optional[str] = None
    to_status: str
    actor_id: int
    actor_role: str
    action: str
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    buyer_id: int
    buyer_name: Optional[str] = None
    buyer_phone: Optional[str] = None
    farmer_id: Optional[int] = None
    farmer_name: Optional[str] = None
    farmer_phone: Optional[str] = None
    listing_id: Optional[int] = None
    requirement_id: Optional[int] = None
    material_name: Optional[str] = None
    collection_location: Optional[str] = None
    payment_status: Optional[str] = "pending"
    total_quantity: float
    unit: str
    total_amount: float
    offer_price_per_ton: Optional[float] = None
    delivery_address: str
    status: OrderStatus
    cancellation_reason: Optional[str] = None
    cancelled_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []
    status_history: List[OrderStatusHistoryResponse] = []

    class Config:
        from_attributes = True


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    notes: Optional[str] = None
