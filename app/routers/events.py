import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import Event
from app.models.booking import BookingStatus
from app.schemas.event import EventCreate, EventResponse


router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)


@router.post(
    "",
    response_model=EventResponse,
    status_code=201
)
def create_event(
    event_data: EventCreate,
    db: Session = Depends(get_db)
):
    event = Event(**event_data.model_dump())

    db.add(event)
    db.commit()
    db.refresh(event)

    return event


@router.get(
    "",
    response_model=list[EventResponse]
)
def get_events(
    db: Session = Depends(get_db)
):
    return db.query(Event).all()


@router.get(
    "/{event_id}",
    response_model=EventResponse
)
def get_event(
    event_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    event = db.get(Event, event_id)

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event


@router.put(
    "/{event_id}",
    response_model=EventResponse
)
def update_event(
    event_id: uuid.UUID,
    event_data: EventCreate,
    db: Session = Depends(get_db)
):
    event = db.get(Event, event_id)

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    for key, value in event_data.model_dump().items():
        setattr(event, key, value)

    db.commit()
    db.refresh(event)

    return event


@router.delete(
    "/{event_id}",
    status_code=204
)
def delete_event(
    event_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    event = db.get(Event, event_id)

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    active_bookings = [
        booking
        for booking in event.bookings
        if booking.booking_status == BookingStatus.CONFIRMED
    ]

    if active_bookings:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete event with active bookings"
        )

    db.delete(event)
    db.commit()