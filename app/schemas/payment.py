import uuid

from pydantic import BaseModel, Field


class PaymentCreate(BaseModel):
    booking_id: uuid.UUID
    amount: int = Field(gt=0)


class PaymentOrderResponse(BaseModel):
    payment_id: uuid.UUID
    booking_id: uuid.UUID

    razorpay_order_id: str

    razorpay_key_id: str

    amount: int

    amount_in_rupees: float

    currency: str

    status: str


class PaymentVerify(BaseModel):
    booking_id: uuid.UUID

    razorpay_payment_id: str

    razorpay_order_id: str

    razorpay_signature: str


class PaymentFailure(BaseModel):
    booking_id: uuid.UUID

    razorpay_order_id: str | None = None

    error_code: str | None = None

    error_description: str | None = None