"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-08-17

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "doctors",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
        ),
        sa.Column("full_name", sa.String(100), nullable=False),
        sa.Column("specialty", sa.String(100), nullable=True),
        sa.Column("work_start", sa.Time(), nullable=False),
        sa.Column("work_end", sa.Time(), nullable=False),
    )

    op.create_table(
        "patients",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
        ),
        sa.Column("full_name", sa.String(100), nullable=False),
        sa.Column("contact_email", sa.String(255), nullable=True),
    )

    appointment_status = postgresql.ENUM(
        "booked",
        "cancelled",
        name="appointment_status",
        create_type=False,
    )

    # Create the enum exactly once.
    appointment_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "appointments",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
        ),
        sa.Column(
            "doctor_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("doctors.id"),
            nullable=False,
        ),
        sa.Column(
            "patient_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("patients.id"),
            nullable=False,
        ),
        sa.Column(
            "slot_time",
            sa.DateTime(timezone=True),
            nullable=False,
        ),
        sa.Column(
            "status",
            appointment_status,
            nullable=False,
            server_default="booked",
        ),
        sa.Column(
            "cancellation_reason",
            sa.String(255),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
        ),
    )

    op.execute(
        """
        CREATE UNIQUE INDEX uq_doctor_slot_active
        ON appointments (doctor_id, slot_time)
        WHERE status = 'booked'
        """
    )

    op.create_index(
        "ix_appointments_patient_id",
        "appointments",
        ["patient_id"],
    )
    op.create_index(
        "ix_appointments_doctor_id",
        "appointments",
        ["doctor_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_appointments_doctor_id",
        table_name="appointments",
    )
    op.drop_index(
        "ix_appointments_patient_id",
        table_name="appointments",
    )
    op.execute("DROP INDEX IF EXISTS uq_doctor_slot_active")
    op.drop_table("appointments")
    op.execute("DROP TYPE IF EXISTS appointment_status")
    op.drop_table("patients")
    op.drop_table("doctors")
