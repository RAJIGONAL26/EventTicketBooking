import uuid
import enum
from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Enum,
    Integer,
    UniqueConstraint
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PaymentStatus(str, enum.Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    booking_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("bookings.id"),
        nullable=False,
        unique=True
    )

    amount: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(10),
        default="INR",
        nullable=False
    )

    razorpay_order_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True
    )

    razorpay_payment_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    razorpay_signature: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    status: Mapped[PaymentStatus] = mapped_column(
        Enum(PaymentStatus),
        default=PaymentStatus.PENDING,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

    booking = relationship(
        "Booking",
        back_populates="payment"
    )

    __table_args__ = (
        UniqueConstraint(
            "booking_id",
            name="uq_payment_booking"
        ),
    )