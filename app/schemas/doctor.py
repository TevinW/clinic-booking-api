from datetime import time
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator


class DoctorCreate(BaseModel):
    full_name: str
    specialty: str | None = None
    work_start: time
    work_end: time

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("full_name cannot be empty")
        return value

    @field_validator("work_end")
    @classmethod
    def validate_work_end(cls, value: time, info):
        start = info.data.get("work_start")
        if start is not None and value <= start:
            raise ValueError("work_end must be later than work_start")
        return value


class DoctorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    specialty: str | None
    work_start: time
    work_end: time
