import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import Event
from app.models.seat import Seat
from app.schemas.seat import SeatCreate, SeatResponse


router = APIRouter(
    prefix="/api",
    tags=["Seats"]
)


@router.post(
    "/events/{event_id}/seats",
    response_model=SeatResponse,
    status_code=201
)
def create_seat(
    event_id: uuid.UUID,
    seat_data: SeatCreate,
    db: Session = Depends(get_db)
):
    event = db.get(Event, event_id)

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    seat = Seat(
        event_id=event_id,
        **seat_data.model_dump()
    )

    db.add(seat)

    try:
        db.commit()
        db.refresh(seat)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Seat number already exists for this event"
        )

    return seat


@router.get(
    "/events/{event_id}/seats",
    response_model=list[SeatResponse]
)
def get_event_seats(
    event_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    event = db.get(Event, event_id)

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return (
        db.query(Seat)
        .filter(Seat.event_id == event_id)
        .all()
    )


@router.get(
    "/seats/{seat_id}",
    response_model=SeatResponse
)
def get_seat(
    seat_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    seat = db.get(Seat, seat_id)

    if not seat:
        raise HTTPException(
            status_code=404,
            detail="Seat not found"
        )

    return seat