from datetime import datetime

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.booking import Booking, BookingStatus
from app.models.seat import Seat, SeatStatus


def create_booking(
    db: Session,
    event_id,
    seat_id,
    customer_name,
    customer_email
):
    # Lock the seat row while this transaction is running.
    # If two customers try to book the same seat at the same time,
    # one request gets the lock first and the other waits.
    seat = (
        db.query(Seat)
        .filter(
            Seat.id == seat_id,
            Seat.event_id == event_id
        )
        .with_for_update()
        .first()
    )

    # Seat does not exist for this event
    if not seat:
        raise HTTPException(
            status_code=404,
            detail="Seat not found for this event"
        )

    # Seat has already been booked
    if seat.status != SeatStatus.AVAILABLE:
        raise HTTPException(
            status_code=409,
            detail="Seat is already booked"
        )

    # Create the booking
    booking = Booking(
        event_id=event_id,
        seat_id=seat_id,
        customer_name=customer_name,
        customer_email=customer_email,
        booking_status=BookingStatus.CONFIRMED
    )

    # Mark the seat as booked
    seat.status = SeatStatus.BOOKED

    # Add booking to the current transaction
    db.add(booking)

    try:
        # Both booking and seat update happen
        # inside the same transaction.
        db.commit()

        # Get generated values from the database
        db.refresh(booking)

    except IntegrityError:
        # Undo the transaction if the database constraint fails
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Seat is already booked"
        )

    except Exception:
        # Undo the whole transaction for other errors
        db.rollback()
        raise

    return booking


def cancel_booking(
    db: Session,
    booking: Booking
):
    # Don't cancel an already-cancelled booking
    if booking.booking_status == BookingStatus.CANCELLED:
        raise HTTPException(
            status_code=409,
            detail="Booking is already cancelled"
        )

    # Lock the seat while cancelling the booking
    seat = (
        db.query(Seat)
        .filter(
            Seat.id == booking.seat_id
        )
        .with_for_update()
        .first()
    )

    # Cancel the booking
    booking.booking_status = BookingStatus.CANCELLED
    booking.cancelled_at = datetime.utcnow()

    # Make the seat available again
    if seat:
        seat.status = SeatStatus.AVAILABLE

    try:
        db.commit()
        db.refresh(booking)

    except Exception:
        db.rollback()
        raise

    return booking