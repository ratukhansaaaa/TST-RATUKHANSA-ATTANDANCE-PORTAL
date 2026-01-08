from pydantic import BaseModel, Field


class CheckInRequest(BaseModel):
    event_id: str = Field(..., min_length=1)
    ticket_id: str = Field(..., min_length=1)


class CheckInRecord(BaseModel):
    event_id: str
    ticket_id: str
    checked_in_at_utc: str
    checked_in_by: str


class AttendanceResponse(BaseModel):
    event_id: str
    total: int
    records: list[CheckInRecord]