import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from db.database import get_db
from db import models
from core.security import get_current_user
from agents.agent4_pass import generate_qr_pass, verify_qr_token

router = APIRouter(prefix="/api", tags=["pass"])


@router.get("/pass/{student_id}")
def get_pass(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(status_code=403, detail="Access denied")

    # Get latest approved OD
    od = (
        db.query(models.ODRequest)
        .filter(
            models.ODRequest.student_user_id == student_id,
            models.ODRequest.status == "approved",
        )
        .order_by(models.ODRequest.created_at.desc())
        .first()
    )
    if not od:
        raise HTTPException(status_code=404, detail="No approved OD found for this student")

    result = generate_qr_pass(od.id, student_id, db)
    return {
        "od_request_id": od.id,
        "event_name": od.event_name,
        "event_type": od.event_type,
        "expires_at": result["expires_at"],
        "qr_image_base64": result["qr_image_base64"],
        "token": result["token"],
    }


@router.get("/pass/verify/{token}")
def verify_pass(token: str):
    result = verify_qr_token(token)
    if not result["valid"]:
        raise HTTPException(status_code=400, detail=f"Invalid or expired pass: {result.get('error')}")
    return {"valid": True, "payload": result["payload"]}


@router.get("/audit/{od_request_id}")
def get_audit_log(
    od_request_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    logs = (
        db.query(models.AuditLog)
        .filter(models.AuditLog.od_request_id == od_request_id)
        .order_by(models.AuditLog.timestamp.asc())
        .all()
    )
    return [
        {
            "id": l.id,
            "event": l.event,
            "actor_role": l.actor_role,
            "actor_name": l.actor.name if l.actor else "system",
            "details": l.details,
            "proof_hash": l.proof_hash,
            "timestamp": l.timestamp.isoformat() if l.timestamp else None,
        }
        for l in logs
    ]
