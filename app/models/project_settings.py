from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.core.db import Base

class ProjectSettings(Base):
    __tablename__ = "project_settings"
    id = Column(Integer, primary_key=True)  # singleton row id=1
    project_link = Column(String, nullable=False, default="https://example.com")
    enrollment_open = Column(Boolean, default=True)
    min_age = Column(Integer, default=18)
    max_age = Column(Integer, default=35)
    max_file_size_mb = Column(Integer, default=5)
    allowed_payment_methods = Column(String, default="PAYPAL,REVOLUT,WISE")
    updated_at_utc = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
