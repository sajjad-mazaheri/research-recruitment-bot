from sqlalchemy import Column, Integer, String, Boolean, Enum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db import Base
import enum

class StatusEnum(str, enum.Enum):
    NEW = "NEW"
    SCREENED_OUT_LANGUAGE = "SCREENED_OUT_LANGUAGE"
    SCREENED_OUT_AGE = "SCREENED_OUT_AGE"
    ELIGIBLE = "ELIGIBLE"
    LINK_ISSUED = "LINK_ISSUED"
    COMPLETED_AWAITING_REVIEW = "COMPLETED_AWAITING_REVIEW"
    APPROVED_FOR_PAYMENT = "APPROVED_FOR_PAYMENT"
    PAID = "PAID"
    REJECTED = "REJECTED"

class Participant(Base):
    __tablename__ = "participants"
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    telegram_username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)

    ui_lang = Column(String, default="fa")  # 'fa' or 'en'
    native_persian = Column(Boolean, default=None)
    birth_year = Column(Integer, nullable=True)
    age_at_screening = Column(Integer, nullable=True)
    country = Column(String, nullable=True)

    payment_method = Column(String, nullable=True)  # PAYPAL/REVOLUT/WISE
    payment_handle = Column(String, nullable=True)  # email or @username

    code4 = Column(String, unique=True, nullable=True)
    status = Column(Enum(StatusEnum), default=StatusEnum.NEW)

    link_issued_at_utc = Column(DateTime(timezone=True), nullable=True)
    completed_at_utc = Column(DateTime(timezone=True), nullable=True)
    link_url_snapshot = Column(String, nullable=True)

    created_at_utc = Column(DateTime(timezone=True), server_default=func.now())
    updated_at_utc = Column(DateTime(timezone=True), onupdate=func.now())

    # Add relationship to Submission
    submissions = relationship(
        "Submission",
        back_populates="participant",
        lazy="select"
    )

