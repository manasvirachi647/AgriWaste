from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from app.models.chat import ChatMessageType, ChatDeliveryStatus


class ChatMessageCreate(BaseModel):
    message_type: ChatMessageType = ChatMessageType.TEXT
    text: Optional[str] = None
    original_language: Optional[str] = "en"
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_label: Optional[str] = None


class ChatTranslateRequest(BaseModel):
    target_language: Optional[str] = None


class ChatReportRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=500)


class MessageTranslationResponse(BaseModel):
    id: int
    target_language: str
    translated_text: str
    provider: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatMessageResponse(BaseModel):
    id: int
    room_id: int
    sender_id: Optional[int] = None
    sender_name: str
    sender_role: str
    message_type: ChatMessageType
    original_text: Optional[str] = None
    original_language: Optional[str] = None
    attachment_url: Optional[str] = None
    attachment_name: Optional[str] = None
    attachment_mime: Optional[str] = None
    attachment_size: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_label: Optional[str] = None
    delivery_status: ChatDeliveryStatus
    is_reported: bool
    created_at: datetime
    translations: List[MessageTranslationResponse] = []


class ChatParticipantResponse(BaseModel):
    user_id: int
    full_name: str
    role_in_order: str
    is_active: bool
    preferred_language: str = "en"


class OrderSummaryForChat(BaseModel):
    order_id: int
    status: str
    material_name: str
    total_quantity: float
    unit: str
    total_amount: float
    delivery_address: str


class ChatRoomResponse(BaseModel):
    id: int
    order_id: int
    is_read_only: bool
    unread_count: int = 0
    order_summary: OrderSummaryForChat
    participants: List[ChatParticipantResponse] = []
    messages: List[ChatMessageResponse] = []
