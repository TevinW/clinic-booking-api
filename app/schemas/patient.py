from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator


class PatientCreate(BaseModel):
    full_name: str
    contact_email: EmailStr | None = None

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("full_name cannot be empty")
        return value


class PatientRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    contact_email: EmailStr | None
