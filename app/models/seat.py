import uuid
import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Numeric,
    Enum,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class SeatStatus(str, enum.Enum):
    AVAILABLE = "AVAILABLE"
    BOOKED = "BOOKED"


class SeatType(str, enum.Enum):
    VIP = "VIP"
    REGULAR = "REGULAR"


class Seat(Base):
    __tablename__ = "seats"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4
    )

    event_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("events.id"),
        nullable=False
    )

    seat_number: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    seat_type: Mapped[SeatType] = mapped_column(
        Enum(SeatType),
        nullable=False
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    status: Mapped[SeatStatus] = mapped_column(
        Enum(SeatStatus),
        default=SeatStatus.AVAILABLE,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    event = relationship(
        "Event",
        back_populates="seats"
    )

    bookings = relationship(
        "Booking",
        back_populates="seat"
    )

    __table_args__ = (
        UniqueConstraint(
            "event_id",
            "seat_number",
            name="uq_event_seat_number"
        ),
    )