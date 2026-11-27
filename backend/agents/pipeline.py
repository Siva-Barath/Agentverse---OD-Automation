"""LangGraph pipeline wiring all 10 agents into a sequential graph with human-in-the-loop."""
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from sqlalchemy.orm import Session
from db import models
from agents.agent1_verification import run_verification_agent
from agents.agent2_policy import run_policy_agent
from agents.agent3_attendance import run_attendance_override_agent
from agents.agent4_pass import generate_qr_pass, write_audit_log
from agents.agent5_student_excel import run_student_excel_agent
from agents.agent6_advisor_excel import run_advisor_excel_agent
from agents.agent7_coordinator_excel import run_coordinator_excel_agent
from agents.agent8_hod_excel import run_hod_excel_agent
from agents.agent9_advisor_hod_status import run_advisor_hod_status_agent
from agents.agent10_coordinator_status import run_coordinator_status_agent


class ODState(TypedDict):
    od_request_id: int
    file_path: str
    student_data: dict
    existing_od_dates: list
    extraction_result: Optional[dict]
    policy_result: Optional[dict]
    attendance_result: Optional[dict]
    pass_result: Optional[dict]
    error: Optional[str]
    db: object  # SQLAlchemy Session — not serialized


# ── Node 1: Document Verification ────────────────────────────────────────────
def node_verify_document(state: ODState) -> ODState:
    try:
        result = run_verification_agent(state["file_path"])
        state["extraction_result"] = result

        db: Session = state["db"]
        od = db.query(models.ODRequest).filter(models.ODRequest.id == state["od_request_id"]).first()
        if od:
            od.extraction_result = result
            od.proof_hash = result.get("proof_hash", "")
            od.verification_status = "verified" if result.get("verified") else "flagged"
            od.verification_notes = "; ".join(result.get("flags", []))
            od.event_type = result.get("event_type", od.event_type)
            od.organizer = result.get("organizer", od.organizer)
            od.event_location = result.get("location", od.event_location)
            db.commit()

        write_audit_log(db, state["od_request_id"], None, "system",
                        "document_verified", result, result.get("proof_hash", ""))
    except Exception as e:
        state["error"] = f"Agent1 error: {e}"
    return state


# ── Node 2: Policy Check ──────────────────────────────────────────────────────
def node_policy_check(state: ODState) -> ODState:
    try:
        result = run_policy_agent(
            state["student_data"],
            state["extraction_result"] or {},
            state["existing_od_dates"],
        )
        state["policy_result"] = result

        db: Session = state["db"]
        od = db.query(models.ODRequest).filter(models.ODRequest.id == state["od_request_id"]).first()
        if od:
            od.policy_check_result = result
            od.eligibility_status = "eligible" if result.get("eligible") else "ineligible"
            od.status = "pending_approval" if result.get("eligible") else "manual_review"
            od.current_approver_role = result.get("route", ["class_advisor"])[0] if result.get("eligible") else None
            db.commit()

        write_audit_log(db, state["od_request_id"], None, "system",
                        "policy_checked", result)
    except Exception as e:
        state["error"] = f"Agent2 error: {e}"
    return state


# ── Node Excel Logging (Agents 5-8) ──────────────────────────────────────────
def node_student_excel(state: ODState) -> ODState:
    try:
        db = state["db"]
        run_student_excel_agent(state["od_request_id"], db)
    except Exception as e:
        print(f"Agent5 error: {e}")
    return state


def node_advisor_excel(state: ODState) -> ODState:
    try:
        db = state["db"]
        run_advisor_excel_agent(state["od_request_id"], db)
    except Exception as e:
        print(f"Agent6 error: {e}")
    return state


def node_coordinator_excel(state: ODState) -> ODState:
    try:
        db = state["db"]
        run_coordinator_excel_agent(state["od_request_id"], db)
    except Exception as e:
        print(f"Agent7 error: {e}")
    return state


def node_hod_excel(state: ODState) -> ODState:
    try:
        db = state["db"]
        run_hod_excel_agent(state["od_request_id"], db)
    except Exception as e:
        print(f"Agent8 error: {e}")
    return state


# ── Node 3: Attendance Override (runs only after full approval) ───────────────
def node_attendance_override(state: ODState) -> ODState:
    try:
        db: Session = state["db"]
        result = run_attendance_override_agent(state["od_request_id"], db)
        state["attendance_result"] = result
        write_audit_log(db, state["od_request_id"], None, "system",
                        "attendance_overridden", result)
    except Exception as e:
        state["error"] = f"Agent3 error: {e}"
    return state


# ── Node 4: QR Pass Generation ────────────────────────────────────────────────
def node_generate_pass(state: ODState) -> ODState:
    try:
        db: Session = state["db"]
        result = generate_qr_pass(
            state["od_request_id"],
            state["student_data"]["user_id"],
            db,
        )
        state["pass_result"] = result
        write_audit_log(db, state["od_request_id"], None, "system",
                        "qr_pass_generated", {"expires_at": result["expires_at"]})
    except Exception as e:
        state["error"] = f"Agent4 error: {e}"
    return state


# ── Routing logic ─────────────────────────────────────────────────────────────
def route_after_verification(state: ODState) -> str:
    if state.get("error"):
        return END
    verified = (state.get("extraction_result") or {}).get("verified", False)
    return "policy_check" if verified else END


def route_after_policy(state: ODState) -> str:
    if state.get("error"):
        return END
    return "student_excel"


# ── Build Graph ───────────────────────────────────────────────────────────────
def build_od_graph():
    g = StateGraph(ODState)
    g.add_node("verify_document", node_verify_document)
    g.add_node("policy_check", node_policy_check)
    g.add_node("student_excel", node_student_excel)
    g.add_node("advisor_excel", node_advisor_excel)
    g.add_node("coordinator_excel", node_coordinator_excel)
    g.add_node("hod_excel", node_hod_excel)

    g.set_entry_point("verify_document")
    g.add_conditional_edges("verify_document", route_after_verification,
                             {"policy_check": "policy_check", END: END})
    g.add_conditional_edges("policy_check", route_after_policy,
                             {"student_excel": "student_excel", END: END})
    
    g.add_edge("student_excel", "advisor_excel")
    g.add_edge("advisor_excel", "coordinator_excel")
    g.add_edge("coordinator_excel", "hod_excel")
    g.add_edge("hod_excel", END)

    return g.compile()


def run_post_approval_pipeline(od_request_id: int, student_data: dict, db: Session) -> dict:
    """Run agents 3 & 4 + Excel status update agents 9 & 10 after approvals are complete."""
    state: ODState = {
        "od_request_id": od_request_id,
        "file_path": "",
        "student_data": student_data,
        "existing_od_dates": [],
        "extraction_result": None,
        "policy_result": None,
        "attendance_result": None,
        "pass_result": None,
        "error": None,
        "db": db,
    }
    state = node_attendance_override(state)
    if not state.get("error"):
        state = node_generate_pass(state)
        # Update excel logs to Completed / Over (Agents 9 & 10)
        try:
            run_advisor_hod_status_agent(od_request_id, "Completed", db)
            run_coordinator_status_agent(od_request_id, "Completed", db)
        except Exception as e:
            print(f"Excel sync status error: {e}")
    return state


od_graph = build_od_graph()


def run_submission_pipeline(od_request_id: int, file_path: str,
                             student_data: dict, existing_od_dates: list,
                             db: Session) -> ODState:
    """Run agents 1, 2, 5, 6, 7, 8 on new OD submission."""
    initial_state: ODState = {
        "od_request_id": od_request_id,
        "file_path": file_path,
        "student_data": student_data,
        "existing_od_dates": existing_od_dates,
        "extraction_result": None,
        "policy_result": None,
        "attendance_result": None,
        "pass_result": None,
        "error": None,
        "db": db,
    }
    return od_graph.invoke(initial_state)
