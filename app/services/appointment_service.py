from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.appointment import Appointment, AppointmentStatus
from app.models.doctor import Doctor
from app.models.patient import Patient
from app.schemas.appointment import AppointmentCreate, AppointmentReschedule


async def _get_doctor(
    db: AsyncSession,
    doctor_id: UUID,
) -> Doctor:
    result = await db.execute(
        select(Doctor).where(Doctor.id == doctor_id)
    )
    doctor = result.scalar_one_or_none()

    if doctor is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found",
        )

    return doctor


async def _get_patient(
    db: AsyncSession,
    patient_id: UUID,
) -> Patient:
    result = await db.execute(
        select(Patient).where(Patient.id == patient_id)
    )
    patient = result.scalar_one_or_none()

    if patient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Patient not found",
        )

    return patient


def _normalize_utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Datetime must include a timezone",
        )
    return value.astimezone(timezone.utc)


async def create_appointment(
    db: AsyncSession,
    appointment_in: AppointmentCreate,
) -> Appointment:
    slot_time = _normalize_utc(appointment_in.slot_time)

    doctor = await _get_doctor(db, appointment_in.doctor_id)
    await _get_patient(db, appointment_in.patient_id)

    slot_clock = slot_time.time().replace(tzinfo=None)

    if not (doctor.work_start <= slot_clock < doctor.work_end):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Appointment is outside the doctor's working hours",
        )

    appointment = Appointment(
        doctor_id=appointment_in.doctor_id,
        patient_id=appointment_in.patient_id,
        slot_time=slot_time,
        status=AppointmentStatus.BOOKED,
    )

    db.add(appointment)

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        if "uq_doctor_slot_active" in str(exc.orig):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="The doctor is already booked for this slot",
            ) from exc
        raise

    await db.refresh(appointment)
    return appointment


async def get_patient_appointments(
    db: AsyncSession,
    patient_id: UUID,
) -> list[Appointment]:
    await _get_patient(db, patient_id)

    result = await db.execute(
        select(Appointment)
        .where(Appointment.patient_id == patient_id)
        .order_by(Appointment.slot_time)
    )
    return list(result.scalars().all())


async def cancel_appointment(
    db: AsyncSession,
    appointment_id: UUID,
    reason: str,
) -> Appointment:
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()

    if appointment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found",
        )

    if appointment.status == AppointmentStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Appointment is already cancelled",
        )

    appointment.status = AppointmentStatus.CANCELLED
    appointment.cancellation_reason = reason

    await db.commit()
    await db.refresh(appointment)

    return appointment


async def reschedule_appointment(
    db: AsyncSession,
    appointment_id: UUID,
    appointment_in: AppointmentReschedule,
) -> Appointment:
    result = await db.execute(
        select(Appointment).where(Appointment.id == appointment_id)
    )
    appointment = result.scalar_one_or_none()

    if appointment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found",
        )

    if appointment.status == AppointmentStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cancelled appointments cannot be rescheduled",
        )

    new_slot = _normalize_utc(appointment_in.new_slot_time)
    doctor = await _get_doctor(db, appointment.doctor_id)

    slot_clock = new_slot.time().replace(tzinfo=None)

    if not (doctor.work_start <= slot_clock < doctor.work_end):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New appointment time is outside the doctor's working hours",
        )

    appointment.slot_time = new_slot

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        if "uq_doctor_slot_active" in str(exc.orig):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="The doctor is already booked for the new slot",
            ) from exc
        raise

    await db.refresh(appointment)
    return appointment
