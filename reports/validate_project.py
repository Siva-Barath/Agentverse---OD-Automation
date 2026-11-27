"""Collect reproducible report evidence without touching the application database."""
import os
import sys
import json
import uuid
import hashlib
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / 'reports' / 'validation' / uuid.uuid4().hex[:8]
RUN.mkdir(parents=True)
os.chdir(RUN)
os.environ['DATABASE_URL'] = 'sqlite:///' + (RUN / 'report_test.db').as_posix()
os.environ['LLM_PROVIDER'] = 'mock'
os.environ['SECRET_KEY'] = 'isolated-report-validation-key'
os.environ['QR_SECRET_KEY'] = 'isolated-report-validation-qr-key'
sys.path.insert(0, str(ROOT / 'backend'))

from fastapi.testclient import TestClient
from main import app
from db.database import SessionLocal
from db import models
from core.security import hash_password, create_access_token
from agents import excel_utils
from agents.agent1_verification import compute_file_hash
from agents.agent2_policy import run_policy_agent
from agents.agent3_attendance import run_attendance_override_agent
from agents.agent4_pass import verify_qr_token
from reportlab.pdfgen.canvas import Canvas
import openpyxl

excel_utils.EXCEL_DIR = str(RUN / 'excel_logs')
proof = RUN / 'report_proof.pdf'
c = Canvas(str(proof))
c.drawString(60, 750, 'OD Sync synthetic validation proof - AI Innovation Workshop')
c.save()
db = SessionLocal()
users = {}
for role, name in [('student', 'Demo Student'), ('class_advisor', 'Demo Advisor'), ('coordinator', 'Demo Coordinator'), ('hod', 'Demo HOD')]:
    u = models.User(name=name, email=role+'@report.example', role=role,
                    hashed_password=hash_password('report-validation-password'), department='AI & DS')
    db.add(u)
    db.flush()
    users[role] = u.id
    if role == 'student':
        db.add(models.Student(user_id=u.id, roll_number='DEMO001', semester=3,
                              attendance_percentage=85.0, od_count_this_semester=0))
db.commit()
client = TestClient(app)
results = []
def check(code, name, condition, detail):
    results.append(dict(id=code, name=name, result='PASS' if condition else 'FAIL', detail=detail))
def headers(role):
    return {'Authorization': 'Bearer '+create_access_token({'sub':str(users[role]),'role':role})}
extraction = {'verified': True, 'event_name':'Workshop', 'date_start':'2026-11-20', 'date_end':'2026-11-20'}
p = run_policy_agent({'attendance_percentage':75.0,'od_count_this_semester':4}, extraction, [])
check('U01','Policy boundary accepted',p['eligible'], '75% attendance and four used ODs are eligible in mock mode.')
p = run_policy_agent({'attendance_percentage':74.9,'od_count_this_semester':0}, extraction, [])
check('U02','Low attendance blocked',not p['eligible'] and not p['attendance_ok'], '74.9% is below the configured 75% minimum.')
p = run_policy_agent({'attendance_percentage':90,'od_count_this_semester':5}, extraction, [])
check('U03','OD quota enforced',not p['eligible'] and not p['od_count_ok'], 'Five used ODs block another request.')
check('U04','SHA-256 proof hash',compute_file_hash(str(proof)) == hashlib.sha256(proof.read_bytes()).hexdigest(), 'File hash matches the independent SHA-256 calculation.')
r = client.post('/api/auth/login', data={'username':'student@report.example','password':'report-validation-password'})
check('I01','Login', r.status_code == 200 and bool(r.json().get('access_token')), 'Synthetic account receives a bearer token.')
r = client.post('/api/auth/login', data={'username':'student@report.example','password':'incorrect'})
check('I02','Incorrect password',r.status_code == 401,'Invalid credentials return HTTP 401.')
r = client.post('/api/submit-proof',headers=headers('student'), data={'event_name':'AI Innovation Workshop','event_type':'hackathon','event_date_start':'2026-11-20','event_date_end':'2026-11-20','od_category':'external'},files={'file':('report_proof.pdf',proof.read_bytes(),'application/pdf')})
request_id = r.json()['od_request_id']
state = client.get('/api/status/'+str(users['student']),headers=headers('student')).json()[0]
check('I03','Submission and graph',r.status_code==200 and state['status']=='pending_approval' and state['current_approver_role']=='class_advisor','Synthetic PDF reaches the advisor queue with the mock LLM.')
r = client.get('/api/status/9999',headers=headers('student'))
check('I04','Student request ownership',r.status_code==403,'A student cannot read another student request list.')
r1 = client.post('/api/approve/'+str(request_id),headers=headers('class_advisor'))
r2 = client.post('/api/approve/'+str(request_id),headers=headers('coordinator'))
r3 = client.post('/api/approve/'+str(request_id),headers=headers('hod'))
check('I05','Normal approval sequence',r1.json().get('next_approver')=='coordinator' and r2.json().get('next_approver')=='hod' and r3.json().get('status')=='approved','Advisor, coordinator and HOD calls complete in the intended order.')
db.expire_all()
override = db.query(models.AttendanceOverride).filter_by(od_request_id=request_id).first()
check('I06','Attendance and QR outputs',bool(override) and override.status=='OD_VERIFIED' and r3.json().get('qr_pass_generated'), 'Final approval creates one local override and a signed pass.')
before = db.query(models.Student).filter_by(user_id=users['student']).first().od_count_this_semester
repeat = run_attendance_override_agent(request_id,db)
db.expire_all()
after = db.query(models.Student).filter_by(user_id=users['student']).first().od_count_this_semester
check('U05','Attendance idempotence',repeat['status']=='already_synced' and before==after==1,'Repeating the attendance agent does not increment the counter again.')
qr = db.query(models.QRPass).filter_by(od_request_id=request_id).first()
check('U06','Valid QR signature',verify_qr_token(qr.token)['valid'],'Freshly issued signed token verifies.')
check('U07','Modified QR signature',not verify_qr_token(qr.token+'tamper')['valid'],'Changing the token invalidates its signature.')
workbooks_ok = True
for file in Path(excel_utils.EXCEL_DIR).glob('*.xlsx'):
    wb = openpyxl.load_workbook(file,read_only=True)
    rows = [row for ws in wb for row in ws.iter_rows(min_row=2,values_only=True)]
    workbooks_ok = workbooks_ok and any(row[0]==request_id and row[-1]=='Completed' for row in rows)
    wb.close()
check('I07','Excel completion updates',workbooks_ok and len(list(Path(excel_utils.EXCEL_DIR).glob('*.xlsx')))==4,'All four isolated workbooks contain the request marked Completed.')
notes = client.get('/api/notifications',headers=headers('student')).json()
check('I08','Approval notifications',len(notes)==3,'Three in-app notifications record approval progress.')
r = client.post('/api/submit-proof',headers=headers('student'),data={'event_name':'Invalid upload','event_type':'other'},files={'file':('proof.exe',b'invalid','application/octet-stream')})
check('I09','Unsupported extension',r.status_code==400,'An .exe upload returns HTTP 400.')
audit = client.get('/api/audit/'+str(request_id),headers=headers('class_advisor')).json()
check('I10','Audit events recorded',len(audit)>=7,'Verification, policy, decisions, attendance and pass events are recorded.')
output = {'mode':'mock LLM; isolated SQLite; synthetic records; local Excel files', 'run_directory':str(RUN), 'results':results, 'passed':sum(x['result']=='PASS' for x in results), 'total':len(results)}
(ROOT/'reports'/'validation_results.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
print(json.dumps(output,indent=2))
db.close()
