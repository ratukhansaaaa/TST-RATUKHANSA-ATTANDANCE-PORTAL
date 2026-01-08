from datetime import datetime, timezone
from fastapi import FastAPI, Depends
from .auth import get_current_user
from .models import CheckInRequest, CheckInRecord, AttendanceResponse

app = FastAPI(title="TST Attendance Service (Ratu)", version="1.0.0")

CHECKINS: dict[str, list[CheckInRecord]] = {}


@app.get("/health")
def health():
    return {"status": "ok", "service": "attendance"}


@app.post("/checkins")
def create_checkin(req: CheckInRequest, user=Depends(get_current_user)):
    username = user["sub"]
    record = CheckInRecord(
        event_id=req.event_id,
        ticket_id=req.ticket_id,
        checked_in_at_utc=datetime.now(timezone.utc).isoformat(),
        checked_in_by=username,
    )
    CHECKINS.setdefault(req.event_id, []).append(record)
    return {"message": "check-in recorded", "record": record.model_dump()}


@app.get("/attendance/{event_id}", response_model=AttendanceResponse)
def get_attendance(event_id: str, _user=Depends(get_current_user)):
    records = CHECKINS.get(event_id, [])
    return AttendanceResponse(event_id=event_id, total=len(records), records=records)