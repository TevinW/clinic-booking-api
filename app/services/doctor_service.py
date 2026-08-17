from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.doctor import Doctor
from app.schemas.doctor import DoctorCreate


async def create_doctor(
    db: AsyncSession,
    doctor_in: DoctorCreate,
) -> Doctor:
    doctor = Doctor(**doctor_in.model_dump())
    db.add(doctor)
    await db.commit()
    await db.refresh(doctor)
    return doctor


async def list_doctors(db: AsyncSession) -> list[Doctor]:
    result = await db.execute(
        select(Doctor).order_by(Doctor.full_name)
    )
    return list(result.scalars().all())


async def get_doctor(
    db: AsyncSession,
    doctor_id: UUID,
) -> Doctor | None:
    result = await db.execute(
        select(Doctor).where(Doctor.id == doctor_id)
    )
    return result.scalar_one_or_none()
