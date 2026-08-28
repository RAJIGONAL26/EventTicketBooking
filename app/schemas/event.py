import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class EventCreate(BaseModel):
    name: str
    description: str | None = None
    event_type: str
    location: str
    event_date: datetime
    total_seats: int = Field(gt=0)


class EventResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    event_type: str
    location: str
    event_date: datetime
    total_seats: int
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True
    }