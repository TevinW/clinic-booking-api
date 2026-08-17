from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel


class AvailableSlot(BaseModel):
    slot_time: datetime


class DoctorAvailabilityResponse(BaseModel):
    doctor_id: UUID
    date: date
    available_slots: list[AvailableSlot]
