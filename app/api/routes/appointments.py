from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.appointment import (
    AppointmentCancel,
    AppointmentCreate,
    AppointmentRead,
    AppointmentReschedule,
)
from app.services import appointment_service

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post(
    "",
    response_model=AppointmentRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_appointment(
    appointment_in: AppointmentCreate,
    db: AsyncSession = Depends(get_db),
):
    return await appointment_service.create_appointment(
        db,
        appointment_in,
    )


@router.patch(
    "/{appointment_id}/cancel",
    response_model=AppointmentRead,
)
async def cancel_appointment(
    appointment_id: UUID,
    payload: AppointmentCancel,
    db: AsyncSession = Depends(get_db),
):
    return await appointment_service.cancel_appointment(
        db,
        appointment_id,
        payload.reason,
    )


@router.patch(
    "/{appointment_id}/reschedule",
    response_model=AppointmentRead,
)
async def reschedule_appointment(
    appointment_id: UUID,
    payload: AppointmentReschedule,
    db: AsyncSession = Depends(get_db),
):
    return await appointment_service.reschedule_appointment(
        db,
        appointment_id,
        payload,
    )
