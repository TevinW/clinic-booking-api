from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.patient import Patient
from app.schemas.patient import PatientCreate


async def create_patient(
    db: AsyncSession,
    patient_in: PatientCreate,
) -> Patient:
    patient = Patient(**patient_in.model_dump())
    db.add(patient)
    await db.commit()
    await db.refresh(patient)
    return patient


async def list_patients(db: AsyncSession) -> list[Patient]:
    result = await db.execute(
        select(Patient).order_by(Patient.full_name)
    )
    return list(result.scalars().all())


async def get_patient(
    db: AsyncSession,
    patient_id: UUID,
) -> Patient | None:
    result = await db.execute(
        select(Patient).where(Patient.id == patient_id)
    )
    return result.scalar_one_or_none()
