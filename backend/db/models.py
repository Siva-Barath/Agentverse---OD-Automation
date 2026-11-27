from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(200), unique=True, index=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    role = Column(String(30), nullable=False)  # student | class_advisor | coordinator | hod | admin
    phone = Column(String(20))
    department = Column(String(80))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    student_profile = relationship("Student", back_populates="user", uselist=False)
    od_requests = relationship("ODRequest", back_populates="student_user", foreign_keys="ODRequest.student_user_id")


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    roll_number = Column(String(30), unique=True, index=True)
    section = Column(String(10))
    semester = Column(Integer)
    attendance_percentage = Column(Float, default=100.0)
    od_count_this_semester = Column(Integer, default=0)

    user = relationship("User", back_populates="student_profile")


class ODRequest(Base):
    __tablename__ = "od_requests"
    id = Column(Integer, primary_key=True, index=True)
    student_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_name = Column(String(200))
    event_type = Column(String(80))  # hackathon | sports | industrial_visit | paper_presentation | other
    event_date_start = Column(DateTime)
    event_date_end = Column(DateTime)
    event_location = Column(String(200))
    organizer = Column(String(200))
    proof_file_path = Column(String(500))
    proof_hash = Column(String(64))
    od_category = Column(String(50), nullable=True)  # internal | external
    time_option = Column(String(50), nullable=True)  # full_day | half_day | custom
    time_start = Column(String(50), nullable=True)
    time_end = Column(String(50), nullable=True)

    # Agent outputs
    extraction_result = Column(JSON)       # Agent 1 output
    verification_status = Column(String(30), default="pending")  # pending|verified|flagged|rejected
    verification_notes = Column(Text)
    policy_check_result = Column(JSON)     # Agent 2 output
    eligibility_status = Column(String(30), default="pending")

    is_team = Column(Boolean, default=False)
    team_members = Column(JSON, nullable=True)

    # Workflow state
    status = Column(String(30), default="submitted")
    # submitted | under_review | pending_approval | approved | rejected | manual_review
    current_approver_role = Column(String(30))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    student_user = relationship("User", back_populates="od_requests", foreign_keys=[student_user_id])
    approvals = relationship("Approval", back_populates="od_request")
    audit_logs = relationship("AuditLog", back_populates="od_request")
    qr_pass = relationship("QRPass", back_populates="od_request", uselist=False)


class Approval(Base):
    __tablename__ = "approvals"
    id = Column(Integer, primary_key=True, index=True)
    od_request_id = Column(Integer, ForeignKey("od_requests.id"), nullable=False)
    approver_id = Column(Integer, ForeignKey("users.id"))
    approver_role = Column(String(30), nullable=False)
    action = Column(String(20))  # approved | rejected | pending
    remarks = Column(Text)
    actioned_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    od_request = relationship("ODRequest", back_populates="approvals")
    approver = relationship("User")


class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(Integer, primary_key=True, index=True)
    od_request_id = Column(Integer, ForeignKey("od_requests.id"), nullable=False)
    actor_id = Column(Integer, ForeignKey("users.id"))
    actor_role = Column(String(30))
    event = Column(String(100), nullable=False)
    details = Column(JSON)
    proof_hash = Column(String(64))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    od_request = relationship("ODRequest", back_populates="audit_logs")
    actor = relationship("User")


class AttendanceOverride(Base):
    __tablename__ = "attendance_overrides"
    id = Column(Integer, primary_key=True, index=True)
    od_request_id = Column(Integer, ForeignKey("od_requests.id"), unique=True)
    student_user_id = Column(Integer, ForeignKey("users.id"))
    override_date = Column(DateTime)
    status = Column(String(30), default="OD_VERIFIED")
    synced_at = Column(DateTime(timezone=True), server_default=func.now())
    notified_faculty = Column(Boolean, default=False)


class QRPass(Base):
    __tablename__ = "qr_passes"
    id = Column(Integer, primary_key=True, index=True)
    od_request_id = Column(Integer, ForeignKey("od_requests.id"), unique=True)
    student_user_id = Column(Integer, ForeignKey("users.id"))
    token = Column(String(500), unique=True)
    expires_at = Column(DateTime(timezone=True))
    is_revoked = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    od_request = relationship("ODRequest", back_populates="qr_pass")


class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    message = Column(String(500), nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")

