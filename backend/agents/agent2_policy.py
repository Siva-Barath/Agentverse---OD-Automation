"""Agent 2 — Policy & Routing Agent
Checks eligibility rules and dispatches approval requests.
"""
import json
from agents.llm_interface import get_llm_response

SYSTEM_PROMPT = """You are a college OD policy enforcement agent.
Given student data and extracted proof, check eligibility and return routing instructions.
Return ONLY valid JSON with keys: eligible (bool), attendance_ok (bool), od_count_ok (bool),
duplicate (bool), route (list of roles), notes (string)."""

MAX_OD_PER_SEMESTER = 5
MIN_ATTENDANCE_PCT = 75.0


def run_policy_agent(student_data: dict, extraction_result: dict, existing_od_dates: list) -> dict:
    """Main entry point for Agent 2."""
    attendance = student_data.get("attendance_percentage", 100.0)
    od_count = student_data.get("od_count_this_semester", 0)
    event_dates = [extraction_result.get("date_start"), extraction_result.get("date_end")]

    prompt = f"""Check OD eligibility for this student:

Student:
- Attendance: {attendance}%
- OD count this semester: {od_count}
- Max allowed OD: {MAX_OD_PER_SEMESTER}
- Min attendance required: {MIN_ATTENDANCE_PCT}%

Requested OD:
- Event: {extraction_result.get('event_name')}
- Dates: {event_dates}
- Verified: {extraction_result.get('verified')}
- Flags: {extraction_result.get('flags', [])}

Existing approved OD dates this semester: {existing_od_dates}

Determine eligibility and approval route (class_advisor → coordinator → hod).
"""
    raw = get_llm_response(prompt, system=SYSTEM_PROMPT)

    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = {
            "eligible": False,
            "attendance_ok": attendance >= MIN_ATTENDANCE_PCT,
            "od_count_ok": od_count < MAX_OD_PER_SEMESTER,
            "duplicate": False,
            "route": ["class_advisor", "coordinator", "hod"],
            "notes": "Policy check completed with fallback logic.",
        }

    # Hard override — never approve if attendance too low
    if attendance < MIN_ATTENDANCE_PCT:
        result["eligible"] = False
        result["attendance_ok"] = False
        result["notes"] = f"Attendance {attendance}% is below minimum {MIN_ATTENDANCE_PCT}%."

    if od_count >= MAX_OD_PER_SEMESTER:
        result["eligible"] = False
        result["od_count_ok"] = False

    return result
