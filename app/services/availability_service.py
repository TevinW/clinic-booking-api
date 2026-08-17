from datetime import date, datetime, time, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.appointment import Appointment, AppointmentStatus
from app.models.doctor import Doctor


SLOT_DURATION = timedelta(minutes=30)


async def get_available_slots(
    db: AsyncSession,
    doctor_id: UUID,
    target_date: date,
) -> list[datetime]:
    doctor_result = await db.execute(
        select(Doctor).where(Doctor.id == doctor_id)
    )
    doctor = doctor_result.scalar_one_or_none()

    if doctor is None:
        raise ValueError("Doctor not found")

    start = datetime.combine(
        target_date,
        doctor.work_start,
        tzinfo=timezone.utc,
    )
    end = datetime.combine(
        target_date,
        doctor.work_end,
        tzinfo=timezone.utc,
    )

    result = await db.execute(
        select(Appointment.slot_time).where(
            Appointment.doctor_id == doctor_id,
            Appointment.status == AppointmentStatus.BOOKED,
            Appointment.slot_time >= start,
            Appointment.slot_time < end,
        )
    )

    booked = {
        slot if slot.tzinfo is not None else slot.replace(tzinfo=timezone.utc)
        for slot in result.scalars().all()
    }

    slots: list[datetime] = []
    current = start

    while current + SLOT_DURATION <= end:
        if current not in booked:
            slots.append(current)
        current += SLOT_DURATION

    return slots
