import uuid
import enum
from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Enum,
    UniqueConstraint
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)

from app.database import Base


class BookingStatus(str, enum.Enum):
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    event_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("events.id"),
        nullable=False
    )

    seat_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("seats.id"),
        nullable=False
    )

    customer_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    customer_email: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    booking_status: Mapped[BookingStatus] = mapped_column(
        Enum(BookingStatus),
        default=BookingStatus.CONFIRMED,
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

    # Relationship with Event
    event = relationship(
        "Event",
        back_populates="bookings"
    )

    # Relationship with Seat
    seat = relationship(
        "Seat",
        back_populates="bookings"
    )

    # Relationship with Payment
    payment = relationship(
        "Payment",
        back_populates="booking",
        uselist=False
    )

    __table_args__ = (
        UniqueConstraint(
            "event_id",
            "seat_id",
            name="uq_booking_event_seat"
        ),
    )