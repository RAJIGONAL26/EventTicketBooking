import os
import uuid

import razorpay
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.payment import Payment, PaymentStatus


load_dotenv()

RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")

if not RAZORPAY_KEY_ID or not RAZORPAY_KEY_SECRET:
    raise RuntimeError(
        "RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET "
        "must be set in .env"
    )

razorpay_client = razorpay.Client(
    auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
)


def create_payment_order(
    db: Session,
    booking_id: uuid.UUID,
    amount: int
):
    booking = (
        db.query(Booking)
        .filter(Booking.id == booking_id)
        .first()
    )

    if not booking:
        raise ValueError("Booking not found")

    existing_payment = (
        db.query(Payment)
        .filter(Payment.booking_id == booking_id)
        .first()
    )

    if existing_payment:
        if existing_payment.status == PaymentStatus.SUCCESS:
            raise ValueError(
                "Payment already completed for this booking"
            )

        if existing_payment.status == PaymentStatus.PENDING:
            return existing_payment

    razorpay_order = razorpay_client.order.create(
        data={
            "amount": amount,
            "currency": "INR",
            "receipt": str(booking_id)[:40],
            "notes": {
                "booking_id": str(booking_id)
            }
        }
    )

    payment = Payment(
        booking_id=booking_id,
        amount=amount,
        currency="INR",
        razorpay_order_id=razorpay_order["id"],
        status=PaymentStatus.PENDING
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return payment


def verify_payment(
    db: Session,
    booking_id: uuid.UUID,
    razorpay_payment_id: str,
    razorpay_order_id: str,
    razorpay_signature: str
):
    payment = (
        db.query(Payment)
        .filter(Payment.booking_id == booking_id)
        .first()
    )

    if not payment:
        raise ValueError("Payment record not found")

    if payment.razorpay_order_id != razorpay_order_id:
        raise ValueError(
            "Razorpay order ID does not match"
        )

    if payment.status == PaymentStatus.SUCCESS:
        return payment

    try:
        razorpay_client.utility.verify_payment_signature(
            {
                "razorpay_order_id": payment.razorpay_order_id,
                "razorpay_payment_id": razorpay_payment_id,
                "razorpay_signature": razorpay_signature
            }
        )

    except Exception:
        payment.status = PaymentStatus.FAILED
        db.commit()

        raise ValueError(
            "Payment signature verification failed"
        )

    payment.razorpay_payment_id = razorpay_payment_id
    payment.razorpay_signature = razorpay_signature
    payment.status = PaymentStatus.SUCCESS

    db.commit()
    db.refresh(payment)

    return payment


def mark_payment_failed(
    db: Session,
    booking_id: uuid.UUID,
    razorpay_order_id: str | None = None,
    error_code: str | None = None,
    error_description: str | None = None
):
    payment = (
        db.query(Payment)
        .filter(Payment.booking_id == booking_id)
        .first()
    )

    if not payment:
        raise ValueError("Payment record not found")

    if (
        razorpay_order_id
        and payment.razorpay_order_id != razorpay_order_id
    ):
        raise ValueError(
            "Razorpay order ID does not match"
        )

    if payment.status != PaymentStatus.SUCCESS:
        payment.status = PaymentStatus.FAILED

        db.commit()
        db.refresh(payment)

    return payment


def test_payment_success(
    db: Session,
    booking_id: uuid.UUID
):
    payment = (
        db.query(Payment)
        .filter(Payment.booking_id == booking_id)
        .first()
    )

    if not payment:
        raise ValueError("Payment record not found")

    if payment.status == PaymentStatus.SUCCESS:
        return payment

    payment.razorpay_payment_id = (
        "pay_test_" + uuid.uuid4().hex[:16]
    )

    payment.status = PaymentStatus.SUCCESS

    db.commit()
    db.refresh(payment)

    return payment