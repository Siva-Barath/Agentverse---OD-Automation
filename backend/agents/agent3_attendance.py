"""Agent 3 — Attendance Override Agent
Writes OD status to the attendance DB and notifies faculty.
"""
from datetime import datetime
from sqlalchemy.orm import Session
from db import models


def run_attendance_override_agent(od_request_id: int, db: Session) -> dict:
    """On final approval, sync attendance and notify faculty."""
    od = db.query(models.ODRequest).filter(models.ODRequest.id == od_request_id).first()
    if not od:
        return {"success": False, "error": "OD request not found"}

    # Check if override already exists
    existing = db.query(models.AttendanceOverride).filter(
        models.AttendanceOverride.od_request_id == od_request_id
    ).first()

    if not existing:
        override = models.AttendanceOverride(
            od_request_id=od_request_id,
            student_user_id=od.student_user_id,
            override_date=od.event_date_start,
            status="OD_VERIFIED",
            notified_faculty=False,
        )
        db.add(override)

        # Update student OD count
        student = db.query(models.Student).filter(
            models.Student.user_id == od.student_user_id
        ).first()
        if student:
            student.od_count_this_semester += 1

        db.commit()
        db.refresh(override)

        # Simulate faculty notification (replace with real push/email)
        _notify_faculty(od)
        override.notified_faculty = True
        db.commit()

        return {
            "success": True,
            "override_id": override.id,
            "status": "OD_VERIFIED",
            "synced_at": override.synced_at.isoformat(),
            "message": f"Attendance marked OD_VERIFIED for {od.event_date_start.date() if od.event_date_start else 'N/A'}",
        }

    return {"success": True, "override_id": existing.id, "status": "already_synced"}


def _notify_faculty(od: models.ODRequest):
    """Stub — replace with real email/push notification."""
    student_name = od.student_user.name if od.student_user else "Student"
    print(f"[NOTIFY] Faculty: {student_name} has approved OD for {od.event_name}. "
          f"Mark as OD_VERIFIED in register.")
