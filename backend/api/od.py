import os
import aiofiles
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pydantic import BaseModel
from db.database import get_db
from db import models
from core.security import get_current_user, require_roles
from agents.pipeline import run_submission_pipeline

router = APIRouter(prefix="/api", tags=["od"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}


def parse_date(date_str: str):
    if not date_str:
        return None
    from datetime import datetime
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    except ValueError:
        try:
            return datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            return None

def create_notification(db: Session, user_id: int, message: str):
    notification = models.Notification(user_id=user_id, message=message, is_read=False)
    db.add(notification)

@router.post("/submit-proof")
async def submit_proof(
    background_tasks: BackgroundTasks,
    event_name: str = Form(...),
    event_type: str = Form(...),
    file: UploadFile = File(...),
    event_date_start: Optional[str] = Form(None),
    event_date_end: Optional[str] = Form(None),
    od_category: Optional[str] = Form(None),
    time_option: Optional[str] = Form(None),
    time_start: Optional[str] = Form(None),
    time_end: Optional[str] = Form(None),
    is_team: bool = Form(False),
    team_members: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("student")),
):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"File type {ext} not allowed.")

    # Save file
    save_path = os.path.join(UPLOAD_DIR, f"{current_user.id}_{file.filename}")
    async with aiofiles.open(save_path, "wb") as f:
        await f.write(await file.read())

    import json
    parsed_team_members = None
    if is_team and team_members:
        try:
            parsed_team_members = json.loads(team_members)
        except Exception:
            parsed_team_members = []

    # Create OD request record
    od = models.ODRequest(
        student_user_id=current_user.id,
        event_name=event_name,
        event_type=event_type,
        proof_file_path=save_path,
        status="submitted",
        event_date_start=parse_date(event_date_start),
        event_date_end=parse_date(event_date_end),
        od_category=od_category,
        time_option=time_option,
        time_start=time_start,
        time_end=time_end,
        is_team=is_team,
        team_members=parsed_team_members,
    )
    db.add(od)
    db.commit()
    db.refresh(od)

    # Get student data for pipeline
    student = db.query(models.Student).filter(models.Student.user_id == current_user.id).first()
    student_data = {
        "user_id": current_user.id,
        "name": current_user.name,
        "attendance_percentage": student.attendance_percentage if student else 100.0,
        "od_count_this_semester": student.od_count_this_semester if student else 0,
    }

    existing_od_dates = [
        r.event_date_start.isoformat()
        for r in db.query(models.ODRequest)
        .filter(models.ODRequest.student_user_id == current_user.id,
                models.ODRequest.status == "approved")
        .all()
        if r.event_date_start
    ]

    # Run pipeline in background
    background_tasks.add_task(
        run_submission_pipeline,
        od.id, save_path, student_data, existing_od_dates, db
    )

    return {"od_request_id": od.id, "status": "submitted", "message": "Proof submitted. Verification in progress."}


@router.get("/status/{student_id}")
def get_student_status(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Students can only see their own; others can see all
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(status_code=403, detail="Access denied")

    requests = (
        db.query(models.ODRequest)
        .filter(models.ODRequest.student_user_id == student_id)
        .order_by(models.ODRequest.created_at.desc())
        .all()
    )
    return [_serialize_od(r) for r in requests]


@router.get("/requests")
def list_requests(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("class_advisor", "coordinator", "hod", "admin")),
):
    if current_user.role == "admin":
        requests = db.query(models.ODRequest).order_by(models.ODRequest.created_at.desc()).all()
    else:
        approved_request_ids = db.query(models.Approval.od_request_id).filter(models.Approval.approver_id == current_user.id).subquery()
        requests = db.query(models.ODRequest).filter(
            or_(
                (models.ODRequest.current_approver_role == current_user.role) & (models.ODRequest.status == "pending_approval"),
                models.ODRequest.id.in_(approved_request_ids)
            )
        ).order_by(models.ODRequest.created_at.desc()).all()
    return [_serialize_od(r) for r in requests]


@router.post("/approve/{request_id}")
def approve_request(
    request_id: int,
    remarks: str = "",
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("class_advisor", "coordinator", "hod")),
):
    return _process_approval(request_id, "approved", remarks, current_user, db)


@router.post("/reject/{request_id}")
def reject_request(
    request_id: int,
    remarks: str = "",
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("class_advisor", "coordinator", "hod")),
):
    return _process_approval(request_id, "rejected", remarks, current_user, db)


def _process_approval(request_id: int, action: str, remarks: str, current_user, db: Session):
    from datetime import datetime, timezone
    from agents.pipeline import run_post_approval_pipeline
    from agents.agent4_pass import write_audit_log

    od = db.query(models.ODRequest).filter(models.ODRequest.id == request_id).first()
    if not od:
        raise HTTPException(status_code=404, detail="OD request not found")

    if od.status not in ("pending_approval", "under_review"):
        raise HTTPException(status_code=400, detail=f"Request is in '{od.status}' state, cannot act on it.")

    # Record approval
    approval = models.Approval(
        od_request_id=request_id,
        approver_id=current_user.id,
        approver_role=current_user.role,
        action=action,
        remarks=remarks,
        actioned_at=datetime.now(timezone.utc),
    )
    db.add(approval)

    write_audit_log(db, request_id, current_user.id, current_user.role,
                    f"request_{action}", {"remarks": remarks})

    if action == "rejected":
        od.status = "rejected"
        create_notification(
            db,
            od.student_user_id,
            f"Your OD request for '{od.event_name}' has been rejected by {current_user.role.replace('_', ' ').title()}. Reason/Remarks: {remarks}" if remarks else f"Your OD request for '{od.event_name}' has been rejected by {current_user.role.replace('_', ' ').title()}."
        )
        db.commit()
        return {"status": "rejected", "message": "OD request rejected."}

    # Determine next approver in chain
    route = (od.policy_check_result or {}).get("route", ["class_advisor", "coordinator", "hod"])
    try:
        current_idx = route.index(current_user.role)
        next_role = route[current_idx + 1] if current_idx + 1 < len(route) else None
    except ValueError:
        next_role = None

    if next_role:
        od.current_approver_role = next_role
        od.status = "pending_approval"
        create_notification(
            db,
            od.student_user_id,
            f"Your OD request for '{od.event_name}' has been approved by {current_user.role.replace('_', ' ').title()} and forwarded to {next_role.replace('_', ' ').title()}."
        )
        db.commit()
        return {"status": "forwarded", "next_approver": next_role}
    else:
        # All approvals done — run agents 3 & 4
        od.status = "approved"
        create_notification(
            db,
            od.student_user_id,
            f"Your OD request for '{od.event_name}' has been fully approved."
        )
        db.commit()

        student = db.query(models.Student).filter(models.Student.user_id == od.student_user_id).first()
        student_data = {
            "user_id": od.student_user_id,
            "attendance_percentage": student.attendance_percentage if student else 100.0,
            "od_count_this_semester": student.od_count_this_semester if student else 0,
        }
        result = run_post_approval_pipeline(request_id, student_data, db)
        return {
            "status": "approved",
            "attendance_synced": result.get("attendance_result", {}).get("success"),
            "qr_pass_generated": bool(result.get("pass_result")),
        }


def _serialize_od(r: models.ODRequest) -> dict:
    student_profile = r.student_user.student_profile if r.student_user else None
    semester = student_profile.semester if student_profile else None
    student_year = None
    if semester:
        import math
        year = math.ceil(semester / 2)
        if year == 1:
            student_year = "1st Year"
        elif year == 2:
            student_year = "2nd Year"
        elif year == 3:
            student_year = "3rd Year"
        elif year == 4:
            student_year = "4th Year"
        else:
            student_year = f"{year}th Year"

    return {
        "id": r.id,
        "student_name": r.student_user.name if r.student_user else "",
        "event_name": r.event_name,
        "event_type": r.event_type,
        "event_date_start": r.event_date_start.isoformat() if r.event_date_start else None,
        "event_date_end": r.event_date_end.isoformat() if r.event_date_end else None,
        "organizer": r.organizer,
        "status": r.status,
        "verification_status": r.verification_status,
        "eligibility_status": r.eligibility_status,
        "current_approver_role": r.current_approver_role,
        "created_at": r.created_at.isoformat() if r.created_at else None,
        "flags": (r.extraction_result or {}).get("flags", []),
        "student_year": student_year,
        "od_category": r.od_category,
        "time_option": r.time_option,
        "time_start": r.time_start,
        "time_end": r.time_end,
        "is_team": r.is_team,
        "team_members": r.team_members,
    }


@router.get("/notifications")
def get_notifications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    notifications = (
        db.query(models.Notification)
        .filter(models.Notification.user_id == current_user.id)
        .order_by(models.Notification.created_at.desc())
        .all()
    )
    return [
        {
            "id": n.id,
            "message": n.message,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat() if n.created_at else None,
        }
        for n in notifications
    ]


class ReadNotificationRequest(BaseModel):
    notification_id: Optional[int] = None


@router.post("/notifications/read")
def mark_notifications_read(
    req: Optional[ReadNotificationRequest] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    query = db.query(models.Notification).filter(models.Notification.user_id == current_user.id)
    if req and req.notification_id is not None:
        query = query.filter(models.Notification.id == req.notification_id)

    notifications = query.all()
    for n in notifications:
        n.is_read = True
    db.commit()
    return {"message": "Notifications marked as read"}
