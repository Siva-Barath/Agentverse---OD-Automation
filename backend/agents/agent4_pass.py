"""Agent 4 — Student Pass & Audit Agent
Generates signed QR passes and writes immutable audit logs.
"""
import json
import hashlib
import qrcode
import io
import base64
from datetime import datetime, timedelta, timezone
from itsdangerous import URLSafeTimedSerializer
from sqlalchemy.orm import Session
from db import models
from core.config import get_settings

settings = get_settings()
_serializer = URLSafeTimedSerializer(settings.QR_SECRET_KEY)


def write_audit_log(db: Session, od_request_id: int, actor_id: int | None,
                    actor_role: str, event: str, details: dict, proof_hash: str = ""):
    log = models.AuditLog(
        od_request_id=od_request_id,
        actor_id=actor_id,
        actor_role=actor_role,
        event=event,
        details=details,
        proof_hash=proof_hash,
    )
    db.add(log)
    db.commit()
    return log


def generate_qr_pass(od_request_id: int, student_user_id: int, db: Session) -> dict:
    """Generate a signed, time-limited QR pass and persist it."""
    expires_at = datetime.now(timezone.utc) + timedelta(hours=settings.QR_PASS_TTL_HOURS)

    payload = {
        "od_id": od_request_id,
        "uid": student_user_id,
        "exp": expires_at.isoformat(),
    }
    token = _serializer.dumps(payload, salt="qr-pass")

    # Persist or update QR pass record
    existing = db.query(models.QRPass).filter(models.QRPass.od_request_id == od_request_id).first()
    if existing:
        existing.token = token
        existing.expires_at = expires_at
        existing.is_revoked = False
        db.commit()
        qr_record = existing
    else:
        qr_record = models.QRPass(
            od_request_id=od_request_id,
            student_user_id=student_user_id,
            token=token,
            expires_at=expires_at,
        )
        db.add(qr_record)
        db.commit()
        db.refresh(qr_record)

    # Generate QR image as base64
    qr_data = json.dumps({"token": token, "od_id": od_request_id})
    qr_img = qrcode.make(qr_data)
    buf = io.BytesIO()
    qr_img.save(buf, format="PNG")
    qr_b64 = base64.b64encode(buf.getvalue()).decode()

    return {
        "token": token,
        "expires_at": expires_at.isoformat(),
        "qr_image_base64": qr_b64,
        "qr_record_id": qr_record.id,
    }


def verify_qr_token(token: str) -> dict:
    """Verify a QR pass token. Returns payload or raises."""
    try:
        max_age = settings.QR_PASS_TTL_HOURS * 3600
        payload = _serializer.loads(token, salt="qr-pass", max_age=max_age)
        return {"valid": True, "payload": payload}
    except Exception as e:
        return {"valid": False, "error": str(e)}
