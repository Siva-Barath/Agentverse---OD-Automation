import os
import openpyxl
from openpyxl import Workbook
import json
import math

EXCEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "excel_logs")

def ensure_excel_dir():
    os.makedirs(EXCEL_DIR, exist_ok=True)

def get_excel_path(filename: str) -> str:
    ensure_excel_dir()
    return os.path.join(EXCEL_DIR, filename)

HEADERS = [
    "Request ID", "Roll Number", "Student Name", "Year", "Department", 
    "Event Name", "Event Type", "Start Date", "End Date", "Category", 
    "Time Details", "Is Team", "Team Members", "Status"
]

def get_student_year_str(semester: int) -> str:
    if not semester:
        return "N/A"
    year = math.ceil(semester / 2)
    if year == 1:
        return "1st Year"
    elif year == 2:
        return "2nd Year"
    elif year == 3:
        return "3rd Year"
    elif year == 4:
        return "4th Year"
    else:
        return f"{year}th Year"

def format_team_members(is_team, team_members_data):
    if not is_team or not team_members_data:
        return "No"
    if isinstance(team_members_data, str):
        try:
            team_members_data = json.loads(team_members_data)
        except Exception:
            pass
    if isinstance(team_members_data, list):
        return ", ".join([f"{m.get('name', '')} ({m.get('roll_number', '')})" for m in team_members_data])
    return str(team_members_data)

def format_time_details(time_option, time_start, time_end):
    if not time_option:
        return "Full Day"
    if time_option == "full_day":
        return "Full Day"
    elif time_option == "half_day":
        return f"Half Day ({time_start})"
    elif time_option == "custom":
        return f"Custom ({time_start} - {time_end})"
    return time_option

def append_to_excel(filename: str, row_dict: dict, sheet_name: str = "Sheet1"):
    filepath = get_excel_path(filename)
    
    if os.path.exists(filepath):
        wb = openpyxl.load_workbook(filepath)
    else:
        wb = Workbook()
        # Remove default sheet if we are creating a specific sheet_name
        if sheet_name != "Sheet":
            if "Sheet" in wb.sheetnames:
                wb.remove(wb["Sheet"])
    
    if sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
    else:
        ws = wb.create_sheet(title=sheet_name)
        # Write headers
        ws.append(HEADERS)
    
    # Map row_dict keys to HEADERS order
    row_data = []
    for h in HEADERS:
        row_data.append(row_dict.get(h, ""))
    
    ws.append(row_data)
    wb.save(filepath)
    wb.close()

def update_status_in_excel(filename: str, request_id: int, new_status: str):
    filepath = get_excel_path(filename)
    if not os.path.exists(filepath):
        return False
        
    wb = openpyxl.load_workbook(filepath)
    updated = False
    
    # Check all sheets (e.g. for coordinator we might have multiple sheets per year)
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        req_id_col = None
        status_col = None
        
        # Read the header row to find column indexes
        if ws.max_row > 0:
            for col_idx in range(1, ws.max_column + 1):
                val = ws.cell(row=1, column=col_idx).value
                if val == "Request ID":
                    req_id_col = col_idx
                elif val == "Status":
                    status_col = col_idx
            
            if req_id_col and status_col:
                # Find the row with matching request ID
                for row_idx in range(2, ws.max_row + 1):
                    cell_val = ws.cell(row=row_idx, column=req_id_col).value
                    if str(cell_val) == str(request_id):
                        ws.cell(row=row_idx, column=status_col).value = new_status
                        updated = True
                        
    if updated:
        wb.save(filepath)
    wb.close()
    return updated
