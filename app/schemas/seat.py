import uuid
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.seat import SeatType, SeatStatus


class SeatCreate(BaseModel):
    seat_number: str
    seat_type: SeatType
    price: Decimal = Field(ge=0)


class SeatResponse(BaseModel):
    id: uuid.UUID
    event_id: uuid.UUID
    seat_number: str
    seat_type: SeatType
    price: Decimal = Field(
        json_schema_extra={"example": 1500}
    )
    status: SeatStatus

    model_config = {
        "from_attributes": True
    }