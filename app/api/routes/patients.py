from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.appointment import AppointmentRead
from app.schemas.patient import PatientCreate, PatientRead
from app.services import patient_service, appointment_service

router = APIRouter(prefix="/patients", tags=["patients"])


@router.post(
    "",
    response_model=PatientRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_patient(
    patient_in: PatientCreate,
    db: AsyncSession = Depends(get_db),
):
    return await patient_service.create_patient(db, patient_in)


@router.get("", response_model=list[PatientRead])
async def list_patients(db: AsyncSession = Depends(get_db)):
    return await patient_service.list_patients(db)


@router.get("/{patient_id}", response_model=PatientRead)
async def get_patient(
    patient_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    patient = await patient_service.get_patient(db, patient_id)

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Patient not found",
        )

    return patient


@router.get(
    "/{patient_id}/appointments",
    response_model=list[AppointmentRead],
)
async def get_patient_appointments(
    patient_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    return await appointment_service.get_patient_appointments(
        db,
        patient_id,
    )
