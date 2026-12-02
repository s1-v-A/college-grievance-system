from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TicketStatus(str, Enum):
    submitted = "Submitted"
    under_review = "Under Review"
    responded = "Responded"
    resolved = "Resolved"
    closed = "Closed"


class TicketPriority(str, Enum):
    low = "Low"
    medium = "Medium"
    high = "High"
    urgent = "Urgent"


class SubmitterType(str, Enum):
    student = "Student"
    teacher = "Teacher"


class TicketPriorityUpdate(BaseModel):
    priority: TicketPriority


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketResponseCreate(BaseModel):
    message: str = Field(min_length=2, max_length=10000)

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Response message must contain at least 2 characters")
        return value


class TicketResponseHistory(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    admin_id: int
    message: str
    created_at: datetime


class AdminTicketListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_number: str
    department_id: int
    department_name: str
    submitter_type: str
    submitter_name: str
    category: str
    subject: str
    priority: str | None
    status: str
    created_at: datetime
    updated_at: datetime


class AdminTicketDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_number: str
    department_id: int
    department_name: str
    submitter_type: str
    submitter_name: str
    submitter_email: str | None
    submitter_phone: str | None
    category: str
    subject: str
    description: str
    priority: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    responses: list[TicketResponseHistory]
    attachment_original_name: str | None = None
    attachment_content_type: str | None = None
    attachment_size: int | None = None
