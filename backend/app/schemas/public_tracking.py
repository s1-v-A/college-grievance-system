import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TicketTrackingRequest(BaseModel):
    ticket_number: str = Field(min_length=20, max_length=50)

    @field_validator("ticket_number")
    @classmethod
    def validate_ticket_number(cls, value: str) -> str:
        value = value.strip().upper()
        if not re.fullmatch(r"GRV-[0-9]{8}-[A-F0-9]+", value):
            raise ValueError("Invalid ticket/reference number")
        return value


class PublicTicketResponseHistory(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    message: str
    created_at: datetime


class PublicTicketTrackingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ticket_number: str
    department: str
    status: str
    priority: str | None
    subject: str
    created_at: datetime
    updated_at: datetime
    responses: list[PublicTicketResponseHistory]
