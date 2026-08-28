import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr

from app.models.booking import BookingStatus


class BookingCreate(BaseModel):
    event_id: uuid.UUID
    seat_id: uuid.UUID
    customer_name: str
    customer_email: EmailStr


class BookingResponse(BaseModel):
    id: uuid.UUID
    event_id: uuid.UUID
    seat_id: uuid.UUID
    customer_name: str
    customer_email: str
    booking_status: BookingStatus
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }