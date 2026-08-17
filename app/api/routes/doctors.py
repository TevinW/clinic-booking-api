from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.availability import DoctorAvailabilityResponse, AvailableSlot
from app.schemas.doctor import DoctorCreate, DoctorRead
from app.services import availability_service, doctor_service

router = APIRouter(prefix="/doctors", tags=["doctors"])


@router.post(
    "",
    response_model=DoctorRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_doctor(
    doctor_in: DoctorCreate,
    db: AsyncSession = Depends(get_db),
):
    return await doctor_service.create_doctor(db, doctor_in)


@router.get("", response_model=list[DoctorRead])
async def list_doctors(db: AsyncSession = Depends(get_db)):
    return await doctor_service.list_doctors(db)


@router.get("/{doctor_id}", response_model=DoctorRead)
async def get_doctor(
    doctor_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    doctor = await doctor_service.get_doctor(db, doctor_id)

    if doctor is None:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found",
        )

    return doctor


@router.get(
    "/{doctor_id}/availability",
    response_model=DoctorAvailabilityResponse,
)
async def get_doctor_availability(
    doctor_id: UUID,
    date: date = Query(..., description="YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db),
):
    doctor = await doctor_service.get_doctor(db, doctor_id)

    if doctor is None:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found",
        )

    slots = await availability_service.get_available_slots(
        db,
        doctor_id,
        date,
    )

    return DoctorAvailabilityResponse(
        doctor_id=doctor_id,
        date=date,
        available_slots=[
            AvailableSlot(slot_time=slot)
            for slot in slots
        ],
    )
