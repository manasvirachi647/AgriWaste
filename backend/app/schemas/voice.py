from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class VoiceInterpretRequest(BaseModel):
    transcript: str = Field(..., min_length=1, max_length=2000)
    language: Optional[str] = Field(None, description="gu, hi, or en; defaults to user's preferred_language")
    draft_action_id: Optional[int] = Field(None, description="Existing pending/needs_info VoiceActionLog ID to continue multi-turn slot filling")


class VoiceInterpretResponse(BaseModel):
    action_id: int
    language: str
    transcript: str
    intent: str
    status: str  # answered | needs_info | pending_confirmation | completed | cancelled
    requires_confirmation: bool
    extracted_payload: Dict[str, Any] = {}
    missing_fields: List[str] = []
    assistant_reply: str
    confirmation_prompt: Optional[str] = None
    data: Optional[Dict[str, Any]] = None


class VoiceConfirmRequest(BaseModel):
    confirm: bool = True
    overrides: Optional[Dict[str, Any]] = None


class VoiceActionLogResponse(BaseModel):
    id: int
    language: str
    transcript: str
    intent: str
    status: str
    requires_confirmation: bool
    confirmed: bool
    assistant_reply: str
    created_at: datetime
    confirmed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
