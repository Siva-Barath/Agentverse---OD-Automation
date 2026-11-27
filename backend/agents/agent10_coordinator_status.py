from sqlalchemy.orm import Session
from agents.excel_utils import update_status_in_excel

def run_coordinator_status_agent(od_request_id: int, new_status: str, db: Session):
    update_status_in_excel("coordinator_od_log.xlsx", od_request_id, new_status)
