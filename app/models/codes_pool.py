from sqlalchemy import Column, String, Boolean, Integer, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.core.db import Base

class CodePool(Base):
    __tablename__ = "codes_pool"
    code = Column(String(4), primary_key=True)
    is_used = Column(Boolean, default=False)
    assigned_to = Column(Integer, ForeignKey("participants.id"), nullable=True)
    used_at_utc = Column(DateTime(timezone=True), nullable=True)
    created_at_utc = Column(DateTime(timezone=True), server_default=func.now())
