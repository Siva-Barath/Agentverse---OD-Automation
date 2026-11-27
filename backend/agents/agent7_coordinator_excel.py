from sqlalchemy.orm import Session
from db import models
from agents.excel_utils import append_to_excel, format_team_members, format_time_details, get_student_year_str

def run_coordinator_excel_agent(od_request_id: int, db: Session):
    od = db.query(models.ODRequest).filter(models.ODRequest.id == od_request_id).first()
    if not od:
        return
    
    student_user = od.student_user
    student_profile = student_user.student_profile if student_user else None
    roll_no = student_profile.roll_number if student_profile else "N/A"
    sem = student_profile.semester if student_profile else None
    year_str = get_student_year_str(sem)
    dept = student_user.department if student_user else "N/A"
    
    time_details = format_time_details(od.time_option, od.time_start, od.time_end)
    team_members_str = format_team_members(od.is_team, od.team_members)
    
    row_dict = {
        "Request ID": od.id,
        "Roll Number": roll_no,
        "Student Name": student_user.name if student_user else "N/A",
        "Year": year_str,
        "Department": dept,
        "Event Name": od.event_name,
        "Event Type": od.event_type,
        "Start Date": od.event_date_start.strftime("%Y-%m-%d") if od.event_date_start else "N/A",
        "End Date": od.event_date_end.strftime("%Y-%m-%d") if od.event_date_end else "N/A",
        "Category": od.od_category.replace("_", " ").title() if od.od_category else "External",
        "Time Details": time_details,
        "Is Team": "Yes" if od.is_team else "No",
        "Team Members": team_members_str,
        "Status": "Pending"
    }
    
    # Log in coordinator sheet under the specific student year's tab to differentiate
    append_to_excel("coordinator_od_log.xlsx", row_dict, sheet_name=year_str)
