import re
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class SubmitterType(str, Enum):
    student = "Student"
    teacher = "Teacher"


class GrievanceSubmission(BaseModel):
    department_id: int = Field(gt=0)
    submitter_type: SubmitterType
    submitter_name: str | None = Field(default=None, max_length=255)
    submitter_email: EmailStr | None = None
    submitter_phone: str | None = Field(default=None, max_length=50)
    category: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=10, max_length=10000)
    attachment: str | None = Field(default=None, max_length=500)

    @field_validator(
        "submitter_name",
        "category",
        "description",
        mode="before",
    )
    @classmethod
    def strip_text_fields(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            return None
        return value

    @field_validator("submitter_email", mode="before")
    @classmethod
    def normalize_empty_email(cls, value: str | None) -> str | None:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("submitter_phone")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if value and not re.fullmatch(r"\+?[0-9][0-9 ()-]{5,49}", value):
            raise ValueError("Invalid phone number")
        return value or None

    @field_validator("attachment")
    @classmethod
    def validate_attachment_placeholder(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class GrievanceSubmissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_number: str
    department_id: int
    submitter_type: SubmitterType
    status: str
    created_at: datetime
