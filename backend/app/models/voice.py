from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class VoiceActionLog(Base):
    __tablename__ = "voice_action_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    language = Column(String(10), nullable=False, default="gu")
    transcript = Column(Text, nullable=False)
    intent = Column(String(50), nullable=False, default="app_help")
    extracted_payload_json = Column(Text, nullable=False, default="{}")
    missing_fields_json = Column(Text, nullable=False, default="[]")
    assistant_reply = Column(Text, nullable=False)
    requires_confirmation = Column(Boolean, nullable=False, default=False)
    confirmed = Column(Boolean, nullable=False, default=False)
    status = Column(String(30), nullable=False, default="answered")  # answered | needs_info | pending_confirmation | completed | cancelled
    executed_result_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    confirmed_at = Column(DateTime, nullable=True)

    user = relationship("User")
