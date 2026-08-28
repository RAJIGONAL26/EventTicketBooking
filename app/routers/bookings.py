import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.booking import Booking, BookingStatus
from app.schemas.booking import BookingCreate, BookingResponse
from app.services.booking_service import (
    create_booking,
    cancel_booking
)


router = APIRouter(
    prefix="/api/bookings",
    tags=["Bookings"]
)


@router.post(
    "",
    response_model=BookingResponse,
    status_code=201
)
def book_seat(
    booking_data: BookingCreate,
    db: Session = Depends(get_db)
):
    return create_booking(
        db=db,
        event_id=booking_data.event_id,
        seat_id=booking_data.seat_id,
        customer_name=booking_data.customer_name,
        customer_email=booking_data.customer_email
    )


@router.get(
    "",
    response_model=list[BookingResponse]
)
def get_bookings(
    db: Session = Depends(get_db)
):
    return db.query(Booking).all()


@router.get(
    "/{booking_id}",
    response_model=BookingResponse
)
def get_booking(
    booking_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    booking = db.get(Booking, booking_id)

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    return booking


@router.put(
    "/{booking_id}",
    response_model=BookingResponse
)
def update_booking(
    booking_id: uuid.UUID,
    customer_name: str,
    customer_email: str,
    db: Session = Depends(get_db)
):
    booking = db.get(Booking, booking_id)

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.booking_status == BookingStatus.CANCELLED:
        raise HTTPException(
            status_code=409,
            detail="Cancelled booking cannot be updated"
        )

    booking.customer_name = customer_name
    booking.customer_email = customer_email

    db.commit()
    db.refresh(booking)

    return booking


@router.patch(
    "/{booking_id}/cancel",
    response_model=BookingResponse
)
def cancel_booking_api(
    booking_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    booking = db.get(Booking, booking_id)

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    return cancel_booking(db, booking)