from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db import Base

class Submission(Base):
    __tablename__ = "submissions"
    id = Column(Integer, primary_key=True)
    participant_id = Column(Integer, ForeignKey("participants.id"), nullable=False)
    file_path = Column(String, nullable=True)  # stored locally for MVP
    file_size = Column(Integer, nullable=True)
    mime = Column(String, nullable=True)
    sha256 = Column(String, nullable=True)
    final_confirmation_code = Column(String, nullable=True)
    submitted_at_utc = Column(DateTime(timezone=True), server_default=func.now())
    
    # Add relationship back to Participant
    participant = relationship("Participant", back_populates="submissions")

