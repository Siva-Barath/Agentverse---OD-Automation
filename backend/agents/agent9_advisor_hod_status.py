from sqlalchemy.orm import Session
from agents.excel_utils import update_status_in_excel

def run_advisor_hod_status_agent(od_request_id: int, new_status: str, db: Session):
    # Update advisor Excel
    update_status_in_excel("advisor_od_log.xlsx", od_request_id, new_status)
    # Update HOD Excel
    update_status_in_excel("hod_od_log.xlsx", od_request_id, new_status)
    # Update student Excel
    update_status_in_excel("student_od_log.xlsx", od_request_id, new_status)
