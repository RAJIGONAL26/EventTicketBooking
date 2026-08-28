import os
import uuid

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.payment import (
    PaymentCreate,
    PaymentOrderResponse,
    PaymentVerify,
    PaymentFailure
)

from app.services.payment_service import (
    create_payment_order,
    verify_payment,
    mark_payment_failed,
    test_payment_success
)


load_dotenv()

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")


router = APIRouter(
    prefix="/api/payments",
    tags=["Payments"]
)


@router.post(
    "/create-order",
    response_model=PaymentOrderResponse
)
def create_order(
    data: PaymentCreate,
    db: Session = Depends(get_db)
):
    try:
        payment = create_payment_order(
            db=db,
            booking_id=data.booking_id,
            amount=data.amount
        )

        return {
            "payment_id": payment.id,
            "booking_id": payment.booking_id,
            "razorpay_order_id": payment.razorpay_order_id,
            "razorpay_key_id": RAZORPAY_KEY_ID,
            "amount": payment.amount,
            "amount_in_rupees": payment.amount / 100,
            "currency": payment.currency,
            "status": payment.status
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.post("/verify")
def verify(
    data: PaymentVerify,
    db: Session = Depends(get_db)
):
    try:
        payment = verify_payment(
            db=db,
            booking_id=data.booking_id,
            razorpay_payment_id=data.razorpay_payment_id,
            razorpay_order_id=data.razorpay_order_id,
            razorpay_signature=data.razorpay_signature
        )

        return {
            "message": "Payment verified successfully",
            "payment_id": str(payment.id),
            "booking_id": str(payment.booking_id),
            "razorpay_payment_id": payment.razorpay_payment_id,
            "status": payment.status
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.post("/failed")
def failed(
    data: PaymentFailure,
    db: Session = Depends(get_db)
):
    try:
        payment = mark_payment_failed(
            db=db,
            booking_id=data.booking_id,
            razorpay_order_id=data.razorpay_order_id,
            error_code=data.error_code,
            error_description=data.error_description
        )

        return {
            "message": "Payment marked as failed",
            "payment_id": str(payment.id),
            "booking_id": str(payment.booking_id),
            "status": payment.status
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


@router.post("/test-success")
def test_success(
    booking_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    try:
        payment = test_payment_success(
            db=db,
            booking_id=booking_id
        )

        return {
            "message": "Payment Successful",
            "payment_id": str(payment.id),
            "booking_id": str(payment.booking_id),
            "razorpay_payment_id": payment.razorpay_payment_id,
            "payment_status": payment.status,
            "amount_in_rupees": payment.amount / 100,
            "currency": payment.currency
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )