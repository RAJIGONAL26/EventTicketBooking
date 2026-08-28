"""add booking timestamps

Revision ID: 41b9c264d771
Revises: 70a90b7e599b
Create Date: 2026-08-27 08:22:01.769139

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "41b9c264d771"
down_revision: Union[str, Sequence[str], None] = "70a90b7e599b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # ---------------------------------------------------------
    # BOOKINGS TABLE
    # ---------------------------------------------------------

    # Add created_at with a default value for existing rows.
    op.add_column(
        "bookings",
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )

    # Add updated_at with a default value for existing rows.
    op.add_column(
        "bookings",
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )

    # Change customer_name length.
    op.alter_column(
        "bookings",
        "customer_name",
        existing_type=sa.VARCHAR(length=200),
        type_=sa.String(length=100),
        existing_nullable=False,
    )

    # Change customer_email length.
    op.alter_column(
        "bookings",
        "customer_email",
        existing_type=sa.VARCHAR(length=255),
        type_=sa.String(length=150),
        existing_nullable=False,
    )

    # Remove old unique constraint.
    op.drop_constraint(
        op.f("uq_event_seat_booking"),
        "bookings",
        type_="unique",
    )

    # Create new unique constraint.
    op.create_unique_constraint(
        "uq_booking_event_seat",
        "bookings",
        ["event_id", "seat_id"],
    )

    # Remove old timestamp columns.
    op.drop_column(
        "bookings",
        "cancelled_at",
    )

    op.drop_column(
        "bookings",
        "booked_at",
    )

    # ---------------------------------------------------------
    # PAYMENTS TABLE
    # ---------------------------------------------------------

    # IMPORTANT:
    # Create the PostgreSQL ENUM type BEFORE adding
    # the status column.
    payment_status_enum = postgresql.ENUM(
        "PENDING",
        "SUCCESS",
        "FAILED",
        name="paymentstatus",
    )

    payment_status_enum.create(
        op.get_bind(),
        checkfirst=True,
    )

    # Add currency.
    op.add_column(
        "payments",
        sa.Column(
            "currency",
            sa.String(length=10),
            server_default=sa.text("'INR'"),
            nullable=False,
        ),
    )

    # Add Razorpay signature.
    op.add_column(
        "payments",
        sa.Column(
            "razorpay_signature",
            sa.String(length=255),
            nullable=True,
        ),
    )

    # Add payment status.
    op.add_column(
        "payments",
        sa.Column(
            "status",
            payment_status_enum,
            server_default=sa.text("'PENDING'"),
            nullable=False,
        ),
    )

    # Add payment created_at.
    op.add_column(
        "payments",
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )

    # Add payment updated_at.
    op.add_column(
        "payments",
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )

    # Change amount from NUMERIC to INTEGER.
    op.alter_column(
        "payments",
        "amount",
        existing_type=sa.NUMERIC(
            precision=10,
            scale=2,
        ),
        type_=sa.Integer(),
        existing_nullable=False,
    )

    # Remove old Razorpay payment ID unique constraint.
    op.drop_constraint(
        op.f("payments_razorpay_payment_id_key"),
        "payments",
        type_="unique",
    )

    # Create unique constraint on booking_id.
    op.create_unique_constraint(
        "uq_payment_booking",
        "payments",
        ["booking_id"],
    )

    # Remove old payment columns.
    op.drop_column(
        "payments",
        "payment_status",
    )

    op.drop_column(
        "payments",
        "payment_method",
    )


def downgrade() -> None:
    """Downgrade schema."""

    # ---------------------------------------------------------
    # PAYMENTS TABLE - RESTORE OLD STRUCTURE
    # ---------------------------------------------------------

    # Restore payment_method.
    op.add_column(
        "payments",
        sa.Column(
            "payment_method",
            sa.VARCHAR(length=50),
            autoincrement=False,
            nullable=True,
        ),
    )

    # Restore payment_status.
    op.add_column(
        "payments",
        sa.Column(
            "payment_status",
            sa.VARCHAR(length=20),
            autoincrement=False,
            nullable=False,
        ),
    )

    # Remove booking payment unique constraint.
    op.drop_constraint(
        "uq_payment_booking",
        "payments",
        type_="unique",
    )

    # Restore Razorpay payment ID unique constraint.
    op.create_unique_constraint(
        op.f("payments_razorpay_payment_id_key"),
        "payments",
        ["razorpay_payment_id"],
        postgresql_nulls_not_distinct=False,
    )

    # Change amount back to NUMERIC.
    op.alter_column(
        "payments",
        "amount",
        existing_type=sa.Integer(),
        type_=sa.NUMERIC(
            precision=10,
            scale=2,
        ),
        existing_nullable=False,
    )

    # Remove new payment columns.
    op.drop_column(
        "payments",
        "updated_at",
    )

    op.drop_column(
        "payments",
        "created_at",
    )

    op.drop_column(
        "payments",
        "status",
    )

    op.drop_column(
        "payments",
        "razorpay_signature",
    )

    op.drop_column(
        "payments",
        "currency",
    )

    # Remove ENUM type.
    payment_status_enum = postgresql.ENUM(
        "PENDING",
        "SUCCESS",
        "FAILED",
        name="paymentstatus",
    )

    payment_status_enum.drop(
        op.get_bind(),
        checkfirst=True,
    )

    # ---------------------------------------------------------
    # BOOKINGS TABLE - RESTORE OLD STRUCTURE
    # ---------------------------------------------------------

    # Restore booked_at.
    op.add_column(
        "bookings",
        sa.Column(
            "booked_at",
            postgresql.TIMESTAMP(),
            autoincrement=False,
            nullable=False,
        ),
    )

    # Restore cancelled_at.
    op.add_column(
        "bookings",
        sa.Column(
            "cancelled_at",
            postgresql.TIMESTAMP(),
            autoincrement=False,
            nullable=True,
        ),
    )

    # Remove new unique constraint.
    op.drop_constraint(
        "uq_booking_event_seat",
        "bookings",
        type_="unique",
    )

    # Restore old unique constraint.
    op.create_unique_constraint(
        op.f("uq_event_seat_booking"),
        "bookings",
        ["event_id", "seat_id"],
        postgresql_nulls_not_distinct=False,
    )

    # Restore customer_email length.
    op.alter_column(
        "bookings",
        "customer_email",
        existing_type=sa.String(length=150),
        type_=sa.VARCHAR(length=255),
        existing_nullable=False,
    )

    # Restore customer_name length.
    op.alter_column(
        "bookings",
        "customer_name",
        existing_type=sa.String(length=100),
        type_=sa.VARCHAR(length=200),
        existing_nullable=False,
    )

    # Remove new booking timestamps.
    op.drop_column(
        "bookings",
        "updated_at",
    )

    op.drop_column(
        "bookings",
        "created_at",
    )