"""Build the OD Sync academic report from reviewed source and collected evidence."""
from pathlib import Path
import json
import math
import re
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Table, TableStyle, Preformatted
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports'
ASSETS = OUT / 'assets'
PDF = OUT / 'OD_Sync_Project_Report.pdf'
for font, file in [('TimesReport','times.ttf'),('TimesReport-Bold','timesbd.ttf'),('TimesReport-Italic','timesi.ttf'),('TimesReport-BoldItalic','timesbi.ttf')]:
    pdfmetrics.registerFont(TTFont(font, 'C:/Windows/Fonts/'+file))
pdfmetrics.registerFontFamily('TimesReport',normal='TimesReport',bold='TimesReport-Bold',italic='TimesReport-Italic',boldItalic='TimesReport-BoldItalic')
W,H = A4
LEFT,RIGHT = 62,54
WIDTH = W-LEFT-RIGHT
C = canvas.Canvas(str(PDF),pagesize=A4,pageCompression=1)
C.setTitle('OD Sync - Project Report')
C.setAuthor('Soorya K | 24AD211')
C.setSubject('Autonomous On-Duty Regulation and Attendance Synchronization System')
STYLES = {
    'body':ParagraphStyle('body',fontName='TimesReport',fontSize=12,leading=19,alignment=TA_JUSTIFY,spaceAfter=10),
    'small':ParagraphStyle('small',fontName='TimesReport',fontSize=10.2,leading=14,alignment=TA_LEFT,spaceAfter=7),
    'note':ParagraphStyle('note',fontName='TimesReport-Italic',fontSize=10,leading=14,alignment=TA_LEFT,spaceAfter=9),
    'head':ParagraphStyle('head',fontName='TimesReport-Bold',fontSize=12.5,leading=18,spaceAfter=8),
    'title':ParagraphStyle('title',fontName='TimesReport-Bold',fontSize=15,leading=22,alignment=TA_CENTER,spaceAfter=18),
    'center':ParagraphStyle('center',fontName='TimesReport',fontSize=12,leading=20,alignment=TA_CENTER,spaceAfter=10),
    'cell':ParagraphStyle('cell',fontName='TimesReport',fontSize=10.2,leading=13),
    'cellhead':ParagraphStyle('cellhead',fontName='TimesReport-Bold',fontSize=10.2,leading=13),
}
pages=[]
source=[]
Y=0
current=None

def roman(n):
    ans=''
    for v,s in [(10,'x'),(9,'ix'),(5,'v'),(4,'iv'),(1,'i')]:
        while n>=v: ans+=s; n-=v
    return ans

def page(key,title,label,chapter=None):
    global Y,current
    if current:
        end_page()
    current={'key':key,'title':title,'label':label,'physical':len(pages)+1}
    pages.append(current)
    Y=H-57
    C.bookmarkPage(key)
    C.addOutlineEntry(title,key,level=0,closed=False)
    source.append('\n\n# '+title+'\n')
    if key!='cover':
        if chapter:
            p('CHAPTER '+str(chapter),'title',gap=0)
        p(title,'title',gap=4)

def end_page():
    if current['key']!='cover':
        C.setFont('TimesReport',10)
        C.drawCentredString(W/2,32,str(current['label']))
    C.showPage()

def flow(item,gap=9):
    global Y
    _,height=item.wrap(WIDTH,1000)
    if Y-height<57:
        raise RuntimeError(f"Page overflow {current['key']} at y={Y:.1f}, height={height:.1f}")
    item.drawOn(C,LEFT,Y-height)
    Y-=height+gap

def p(text,style='body',gap=None):
    source.append(re.sub('<[^>]+>','',text)+'\n')
    flow(Paragraph(text,STYLES[style]),STYLES[style].spaceAfter if gap is None else gap)

def h(text): p(text,'head')
def note(text): p(text,'note')
def gap(n):
    global Y
    Y-=n

def table(headers,rows,widths=None):
    source.append('| '+' | '.join(headers)+' |\n')
    for row in rows: source.append('| '+' | '.join(str(x) for x in row)+' |\n')
    data=[[Paragraph(escape(str(x)),STYLES['cellhead']) for x in headers]]
    data += [[Paragraph(escape(str(x)),STYLES['cell']) for x in row] for row in rows]
    colwidths=[WIDTH*x/sum(widths) for x in widths] if widths else [WIDTH/len(headers)]*len(headers)
    t=Table(data,colWidths=colwidths,hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eceff2')),
        ('VALIGN',(0,0),(-1,-1),'TOP'),
        ('GRID',(0,0),(-1,-1),0.45,colors.HexColor('#777777')),
        ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
        ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
    ]))
    flow(t,12)

def caption(text): p(text,'center',gap=11)

def screenshot(filename,cap,height=235):
    global Y
    path=ASSETS/filename
    iw,ih=Image.open(path).size
    dw=min(WIDTH,height*iw/ih); dh=dw*ih/iw
    if Y-dh<65: raise RuntimeError('Screenshot overflow')
    C.drawImage(str(path),LEFT+(WIDTH-dw)/2,Y-dh,width=dw,height=dh)
    C.setStrokeColor(colors.HexColor('#a4a4a4'))
    C.rect(LEFT+(WIDTH-dw)/2,Y-dh,dw,dh,stroke=1,fill=0)
    Y-=dh+7
    caption(cap)

def code(text,size=9):
    style=ParagraphStyle('code',fontName='Courier',fontSize=size,leading=size+3)
    flow(Preformatted(text.strip(),style),12)
    source.append('```python\n'+text.strip()+'\n```\n')

def box(x,y,w,hh,text,shade=False):
    C.setStrokeColor(colors.HexColor('#334155'))
    C.setFillColor(colors.HexColor('#eef2f6') if shade else colors.white)
    C.roundRect(x,y,w,hh,6,stroke=1,fill=1)
    sty=ParagraphStyle('box',fontName='TimesReport',fontSize=10.5,leading=14,alignment=TA_CENTER)
    para=Paragraph(text,sty)
    _,ph=para.wrap(w-16,hh)
    para.drawOn(C,x+8,y+(hh-ph)/2)

def arrow(x1,y1,x2,y2):
    C.setStrokeColor(colors.HexColor('#475569'))
    C.setFillColor(colors.HexColor('#475569'))
    C.setLineWidth(1)
    C.line(x1,y1,x2,y2)
    a=math.atan2(y2-y1,x2-x1)
    path=C.beginPath(); path.moveTo(x2,y2)
    path.lineTo(x2-6*math.cos(a-.45),y2-6*math.sin(a-.45))
    path.lineTo(x2-6*math.cos(a+.45),y2-6*math.sin(a+.45))
    path.close(); C.drawPath(path,stroke=0,fill=1)

def diagram(kind):
    global Y
    top=Y
    x=LEFT; mid=x+WIDTH/2
    if kind=='architecture':
        for offset,text in [(0,'<b>React web interface</b><br/>Student, advisor, coordinator and HOD'),(76,'<b>FastAPI service</b><br/>JWT authentication, uploads and workflow endpoints'),(152,'<b>Submission graph: Agents 1, 2, 5, 6, 7 and 8</b><br/>Verify proof; check policy; create workbook records'),(228,'<b>Human approval through API calls</b><br/>Class advisor → coordinator → HOD'),(304,'<b>Post-approval functions: Agents 3, 4, 9 and 10</b><br/>Attendance override; signed pass; workbook status updates')]:
            box(x+24,top-offset-55,WIDTH-48,55,text,offset in (76,228))
            if offset<304: arrow(mid,top-offset-55,mid,top-offset-76)
        box(x,top-449,WIDTH*.48,57,'<b>SQL database</b><br/>Requests, decisions, audit,<br/>attendance and tokens',True)
        box(x+WIDTH*.52,top-449,WIDTH*.48,57,'<b>Files and Excel workbooks</b><br/>Uploaded proof; student,<br/>advisor, coordinator and HOD',True)
        arrow(mid-60,top-359,x+WIDTH*.24,top-392)
        arrow(mid+60,top-359,x+WIDTH*.76,top-392)
        Y=top-465
    elif kind=='dfd':
        boxes=[(x+130,top-48,220,48,'<b>Student</b><br/>Proof, event data and OD category'),(x+130,top-143,220,54,'<b>1.0 Verify and evaluate</b><br/>OCR / LLM + policy rules'),(x+130,top-244,220,54,'<b>2.0 Review OD</b><br/>Faculty decisions and remarks'),(x+130,top-345,220,54,'<b>3.0 Finalize OD</b><br/>Attendance, pass and record updates')]
        for xx,yy,ww,hh,txt in boxes: box(xx,yy,ww,hh,txt,True)
        for a,b in [(48,89),(143,190),(244,291)]: arrow(x+240,top-a,x+240,top-b)
        box(x,top-244,110,54,'<b>Faculty</b><br/>Advisor / coordinator / HOD')
        arrow(x+110,top-215,x+130,top-215)
        box(x+370,top-244,107,54,'<b>D1: Database</b><br/>Requests and decisions')
        arrow(x+350,top-215,x+370,top-215)
        box(x,top-345,110,54,'<b>D2: Files</b><br/>Proof and Excel')
        arrow(x+130,top-318,x+110,top-318)
        box(x+370,top-345,107,54,'<b>D3: Outputs</b><br/>Override, token and audit')
        arrow(x+350,top-318,x+370,top-318)
        box(x+130,top-432,220,48,'<b>Student and faculty views</b><br/>Status, notifications and audit history')
        arrow(x+240,top-345,x+240,top-384)
        Y=top-450
    elif kind=='workflow':
        bw=270; bx=mid-bw/2
        entries=[('SUBMITTED','File saved; request created'),('VERIFICATION','Verified → policy; flagged → graph ends'),('POLICY RESULT','Eligible → pending approval; otherwise manual review'),('PENDING APPROVAL','Advisor → coordinator → HOD'),('APPROVED','Local attendance and QR generation'),('COMPLETED RECORDS','Excel statuses updated; audit retained')]
        for i,(name,detail) in enumerate(entries):
            yy=top-i*72-52
            box(bx,yy,bw,52,'<b>'+name+'</b><br/>'+detail,i in (2,3))
            if i<5: arrow(mid,yy,mid,yy-20)
        Y=top-437

# Cover: academic typography and institutional emblems from the supplied reference.
page('cover','OD SYNC','')
Y=H-56
p('OD SYNC','title')
p('<b>AUTONOMOUS ON-DUTY REGULATION AND<br/>ATTENDANCE SYNCHRONIZATION SYSTEM</b>','center')
gap(10)
p('<b>PROJECT REPORT</b>','center')
p('Submitted in partial fulfillment of the requirements<br/>for the award of the degree of','center')
p('<b>BACHELOR OF TECHNOLOGY<br/>IN<br/>ARTIFICIAL INTELLIGENCE AND DATA SCIENCE</b>','center')
gap(1)
C.drawImage(str(ASSETS/'ref_image_46.png'),W/2-31,Y-60,62,60,mask='auto')
gap(76)
p('Submitted by','center',gap=3)
p('<b>SOORYA K<br/>24AD211</b>','center')
gap(14)
p('Under the guidance of','center',gap=3)
p('________________________________','center',gap=4)
p('<i>Guide name and designation</i>','center')
gap(12)
p('<b>DEPARTMENT OF ARTIFICIAL INTELLIGENCE<br/>AND DATA SCIENCE</b>','center')
gap(13)
C.drawImage(str(ASSETS/'ref_image_45.jpeg'),LEFT,Y-57,41,57)
p('<b>SRI ESHWAR COLLEGE OF ENGINEERING</b><br/>(An Autonomous Institution)<br/>Coimbatore, Tamil Nadu','center')
p('<b>NOVEMBER 2026</b>','center')

page('declaration','DECLARATION','i')
p('I, <b>Soorya K (Register Number: 24AD211)</b>, declare that the project report entitled <b>“OD Sync: Autonomous On-Duty Regulation and Attendance Synchronization System”</b> is submitted in partial fulfillment of the requirements for the degree of Bachelor of Technology in Artificial Intelligence and Data Science at Sri Eshwar College of Engineering, Coimbatore.')
p('This report presents the OD Sync project implemented in the Agentverse workspace. It describes the design, implementation and local validation of a web application for managing student On-Duty requests, faculty approvals, attendance records and supporting documentation. External technical sources and the supplied report template are acknowledged in the references.')
p('I declare that the information concerning the project and my contribution will be verified by me before submission. This declaration becomes effective upon my signature and the completion of the department’s required review.')
gap(34)
table(['Student name','Register number','Signature'],[['Soorya K','24AD211','________________']], [1.2,1,1.2])
gap(24)
p('Place: Coimbatore<br/>Date: __________________','body')
gap(27)
p('Guide name: __________________________________<br/><br/>Guide signature: ______________________________','body')

page('certificate','BONAFIDE CERTIFICATE','ii')
note('For completion and certification by the department.')
p('Certified that the project report entitled <b>“OD Sync: Autonomous On-Duty Regulation and Attendance Synchronization System”</b> is the bonafide record of the project work carried out by <b>Soorya K (24AD211)</b>, Department of Artificial Intelligence and Data Science, Sri Eshwar College of Engineering, under the supervision of the undersigned.')
gap(53)
table(['HEAD OF THE DEPARTMENT','PROJECT SUPERVISOR'],[['Signature: __________________','Signature: __________________'],['Name: _____________________','Name: _____________________'],['Department of Artificial Intelligence and Data Science','Department of Artificial Intelligence and Data Science'],['Sri Eshwar College of Engineering, Coimbatore','Sri Eshwar College of Engineering, Coimbatore']], [1,1])
gap(35)
p('Submitted for the project viva-voce examination held on<br/><br/>________________________________________________.','body')
gap(43)
table(['INTERNAL EXAMINER','EXTERNAL EXAMINER'],[['Signature: __________________','Signature: __________________']], [1,1])

page('ack','ACKNOWLEDGEMENT','iii')
p('I express my sincere gratitude to Sri Eshwar College of Engineering for providing an academic environment that encourages practical problem solving and the development of useful software systems.')
p('I thank the Department of Artificial Intelligence and Data Science for the learning opportunities and technical foundation that supported the development of OD Sync. The project applies concepts from programming, database management, web application development and artificial intelligence to an everyday academic administration problem.')
p('I am grateful to my project guide and the faculty members for their guidance, suggestions and encouragement during the project. Their feedback supports the continued improvement of the system’s workflow, documentation and presentation.')
p('I also acknowledge the maintainers of the open-source libraries used in the project, including FastAPI, React, SQLAlchemy, LangGraph, Tesseract, openpyxl and the supporting authentication and QR-generation packages. Their documentation and software provided the building blocks for this implementation.')
p('Finally, I thank my family and friends for their support and encouragement throughout the preparation of this project and report.')
gap(33)
p('<b>Soorya K<br/>24AD211</b>','center')

page('institution','INSTITUTION AND DEPARTMENT','iv')
h('QUALITY POLICY')
p('To establish a system of Quality Enhancement, which would on a continuous basis evaluate and enhance the quality of teaching–learning, research and extension activities of the institution, leading to improvements in all processes, enabling the institution to attain excellence.','small')
h('INSTITUTE VISION')
p('To be recognized as a premier institution, grooming students into globally acknowledged engineering professionals.','small')
h('INSTITUTE MISSION')
p('• Providing outcome and value-based engineering education.<br/>• Nurturing research and entrepreneurial culture.<br/>• Enabling students to be industry ready and fulfill their career aspirations.<br/>• Grooming students through behavioral and leadership training programs.<br/>• Making students socially responsible.','small')
h('DEPARTMENT VISION')
p('To build a conducive academic and research environment in the stream of Artificial Intelligence and Data Science for enabling global education, research and entrepreneurship.','small')
h('DEPARTMENT MISSION')
p('• Update and enrich the curriculum by integrating global trends and technological advancements to ensure academic excellence.<br/>• Promote a research-driven environment by providing access to state-of-the-art infrastructure with emerging technologies.<br/>• Empower faculty through continuous upskilling, international collaborations and active research engagement.<br/>• Encourage student-centric, industry-aligned learning that nurtures innovation and entrepreneurship for real-world and societal challenges.','small')
gap(13)
note('Institutional statements are reproduced or lightly condensed from the supplied sample report [9].')

page('outcomes','PROJECT LEARNING OUTCOMES','v')
p('OD Sync connects the department’s learning objectives with the design of an application that supports students and faculty. The following outcomes describe the work demonstrated by this project; they are a project-specific mapping rather than a replacement for the institution’s official program outcomes.')
table(['Learning area','Application in OD Sync'],[
('Problem analysis','Translate a paper-based OD process into explicit requests, policies, decisions and records.'),
('System design','Separate the React interface, FastAPI service, agent workflow, SQL data model and Excel exports.'),
('AI integration','Use OCR and structured LLM responses for document interpretation while retaining human approval.'),
('Engineering tools','Integrate LangGraph, SQLAlchemy, JWT authentication, signed QR tokens and workbook utilities.'),
('Investigation and testing','Check policy boundaries, workflow outputs and record consistency using isolated synthetic data.'),
('Professional responsibility','Identify authorization, privacy and reliability gaps before institutional deployment.'),
('Technical communication','Present architecture, data flow, implementation evidence, limitations and future work in a structured report.')],[1,2.8])
p('The project develops an understanding of how AI-assisted functions interact with deterministic rules and administrative responsibilities. It also demonstrates the importance of distinguishing implemented functionality from a future integration or an unverified claim.')

page('abstract','ABSTRACT','vi')
p('On-Duty (OD) permission allows students to participate in approved academic, technical and extracurricular events without losing the corresponding attendance entitlement. When proof documents, faculty decisions and attendance entries are handled separately, students and staff must repeatedly exchange information and reconcile records.')
p('<b>OD Sync</b> is a web-based On-Duty regulation and attendance synchronization system developed in the Agentverse project. The implementation organizes ten specialized agent modules around document verification, eligibility assessment, faculty approval, attendance overrides, signed QR passes and role-specific Excel records. A LangGraph submission workflow runs verification, policy checking and initial workbook logging. Approval decisions are handled through the application API, and final approval triggers attendance, pass and workbook-status functions.')
p('The application uses React, Vite and Tailwind CSS for the interface; FastAPI and SQLAlchemy for backend services and persistence; and OCR with a selectable mock or external LLM provider for document interpretation. Eligibility rules enforce a minimum attendance percentage of 75 and a maximum of five ODs per semester in the current configuration. The system supports internal and external OD categories, time options, team details, status tracking and in-app notifications.')
p('Local validation with a mock LLM, an isolated SQLite database and synthetic records passed 17 targeted checks. These checks establish selected workflow behavior, not document-authenticity accuracy or production readiness. External ERP synchronization, real faculty messaging, stronger authorization and complete QR lifecycle management remain future enhancements.')
note('Keywords: On-Duty management, multi-agent workflow, LangGraph, OCR, human approval, attendance synchronization, QR pass, Excel reporting.')

page('toc1','TABLE OF CONTENTS','vii')
table(['Chapter / section','Title','Page'],[
('','Declaration','i'),('','Bonafide certificate','ii'),('','Acknowledgement','iii'),('','Institution and department','iv'),('','Project learning outcomes','v'),('','Abstract','vi'),('','List of tables and figures','ix'),('','List of abbreviations','x'),
('1','INTRODUCTION','1'),('1.1–1.3','Background, objectives and scope','1'),
('2','LITERATURE REVIEW','2'),
('3','PROBLEM DEFINITION','3'),('3.1–3.2','Existing system and disadvantages','3'),('3.3–3.4','Proposed system and advantages','4'),
('4','SYSTEM STUDY','5'),('4.1','Feasibility study','5'),
('5','SYSTEM REQUIREMENTS SPECIFICATION','6'),('5.1–5.2','Software and hardware requirements','6'),('5.3–5.4','Software description and quality requirements','7'),
('6','SYSTEM DESIGN','8'),('6.1','System architecture','8'),('6.2','Data flow diagram','9'),('6.3','Database design','10'),('6.4','Workflow and state transitions','11')],[1,3.8,.55])

page('toc2','TABLE OF CONTENTS (CONTINUED)','viii')
table(['Chapter / section','Title','Page'],[
('7','SYSTEM IMPLEMENTATION','12'),('7.1–7.2','Modules, verification and policy','12'),('7.3–7.4','Attendance, QR passes and audit','13'),('7.5','Excel agents and reporting','14'),('7.6–7.7','Frontend and API interfaces','15'),('7.8','Algorithm and execution model','16'),
('8','SYSTEM TESTING AND MAINTENANCE','17'),('8.1','Unit and boundary testing','17'),('8.2–8.4','Integration, functional and interface testing','18'),('8.5–8.6','Maintenance and current limitations','19'),
('9','FUTURE ENHANCEMENT AND CONCLUSION','20'),
('A','APPENDIX','21'),('A.1.1','Source code: policy and graph','21'),('A.1.2','Source code: attendance and signed tokens','22'),('A.2.1–A.2.2','Login and student dashboard screenshots','23'),('A.2.3–A.2.4','OD submission screenshots','24'),('A.2.5–A.2.6','Approval queue and My OD screenshots','25'),('','REFERENCES','26')],[1,3.8,.55])
gap(16)
note('Preliminary pages use Roman numerals. Arabic page numbering begins with Chapter 1. The report title is OD Sync; Agentverse is the source workspace name.')

page('lists','LIST OF TABLES AND FIGURES','ix')
h('LIST OF TABLES')
table(['Number','Title','Page'],[
('3.1','Existing process and proposed response','4'),('5.1','Software requirements','6'),('6.1','Database entities','10'),('7.1','Excel agent responsibilities','14'),('7.2','Principal API endpoints','15'),('8.1','Executed unit and boundary checks','17'),('8.2','Executed integration checks','18')],[.65,3.6,.5])
h('LIST OF FIGURES')
table(['Number','Title','Page'],[
('6.1','OD Sync system architecture','8'),('6.2','Data flow through OD Sync','9'),('6.3','Request workflow and state transitions','11'),('A.2.1','Login page','23'),('A.2.2','Student dashboard','23'),('A.2.3','OD submission: event details','24'),('A.2.4','OD submission: proof upload','24'),('A.2.5','Advisor approval queue','25'),('A.2.6','My OD: approved request details','25')],[.65,3.6,.5])

page('abbr','LIST OF ABBREVIATIONS','x')
table(['Abbreviation','Expansion'],[
('AI','Artificial Intelligence'),('API','Application Programming Interface'),('DB','Database'),('ERP','Enterprise Resource Planning'),('HOD','Head of the Department'),('HTTP','Hypertext Transfer Protocol'),('JSON','JavaScript Object Notation'),('JWT','JSON Web Token'),('LLM','Large Language Model'),('ML','Machine Learning'),('OCR','Optical Character Recognition'),('OD','On-Duty'),('ORM','Object-Relational Mapping'),('PDF','Portable Document Format'),('QR','Quick Response'),('RBAC','Role-Based Access Control'),('SHA-256','Secure Hash Algorithm with a 256-bit digest'),('SQL','Structured Query Language'),('TTL','Time To Live'),('UI','User Interface')],[1,3.5])

page('intro','INTRODUCTION',1,1)
h('1.1 BACKGROUND')
p('Students attend hackathons, sports tournaments, industrial visits, paper presentations and other approved activities during working days. The associated On-Duty request must connect an event, supporting evidence, an eligible student and the decisions of the responsible faculty members. Attendance records must then reflect the approved request consistently.')
p('A fragmented process can leave a request approved in one place but absent from the attendance register or departmental workbook. OD Sync addresses this coordination problem by connecting the student interface, document processing, policy assessment, faculty decisions and administrative outputs in one application.')
h('1.2 PROJECT OBJECTIVES')
p('The objectives are to accept digital proof and event details; assist with information extraction; apply attendance and OD-count rules; provide a faculty approval workflow; record an approved OD in the local attendance database; issue a signed QR token; and maintain audit events and Excel records for the relevant roles.')
h('1.3 PROJECT SCOPE')
p('The implemented scope includes student and approver dashboards, internal and external OD categories, full-day and partial-day input options, team-member details, status history and in-app notifications. Ten modules are described as agents in the repository, although most perform deterministic processing and record maintenance. LLM calls are concentrated in document interpretation and policy assessment.')
p('This report documents the available code and a controlled local demonstration. It does not claim a trained institutional machine-learning model, measured document-authenticity accuracy, connection to a live college ERP, or a completed production deployment. The mock provider supports demonstration without a paid model service.')

page('literature','LITERATURE REVIEW',2,2)
h('2.1 DOCUMENT PROCESSING')
p('OCR converts text in images into machine-readable content. Tesseract provides an open-source recognition engine and interfaces that applications can use for this purpose [1]. In OD Sync, PDF pages are rendered as images before OCR, while supported image files are passed directly to recognition. Extracted text is then presented to an LLM interface for structured event fields.')
h('2.2 WORKFLOW ORCHESTRATION')
p('LangGraph represents processing as shared state, nodes and edges, allowing deterministic functions and model-driven steps to participate in a single workflow [2]. OD Sync applies this pattern to submission processing. Human review is represented by database state and subsequent API calls; the current implementation does not use a durable LangGraph interrupt or checkpoint for approvals.')
h('2.3 WEB SERVICES AND PERSISTENCE')
p('FastAPI provides a Python framework for API development [3]. SQLAlchemy maps Python objects to relational tables and manages database sessions [4]. React organizes the interface as reusable components with state and event handling [5]. Together, these technologies support a separation between user interaction, workflow logic and stored records.')
h('2.4 VERIFIABLE TOKENS AND ADMINISTRATIVE RECORDS')
p('Timestamped signatures allow an application to reject modified data and enforce a maximum token age [6]. OD Sync uses this mechanism for QR payloads. The openpyxl library supports worksheet creation, cell updates and workbook persistence [7], enabling administrative Excel logs alongside the application database.')
p('The project’s contribution is the integration of these mechanisms around the OD lifecycle. This review uses primary technical documentation as a design foundation; it does not assert experimental superiority over other attendance-management products.')

page('problem','PROBLEM DEFINITION',3,3)
h('3.1 EXISTING SYSTEM')
p('The baseline process considered in this project is a manual OD workflow: a student presents a letter or event document, obtains approval from multiple faculty members, and relies on a later attendance correction. Separate spreadsheets may be maintained by the student section, advisor, coordinator and department. This baseline is a design scenario rather than the result of a formal survey of the college.')
p('When event details are copied between forms, messages and spreadsheets, the same information may be entered more than once. A faculty member may have difficulty identifying the current stage of a request, and students may need to contact several people to learn whether a decision has been made.')
h('3.2 DISADVANTAGES OF THE EXISTING PROCESS')
p('<b>Repeated data entry:</b> Student identity, event dates and approval details are copied into multiple records, increasing administrative effort.')
p('<b>Limited visibility:</b> Students and faculty lack a common status view that links proof submission to the latest decision.')
p('<b>Delayed attendance correction:</b> An approved OD may remain disconnected from the attendance register until a separate update is performed.')
p('<b>Inconsistent documentation:</b> The advisor, coordinator and HOD can hold records with different statuses or missing supporting context.')
p('<b>Difficult traceability:</b> Without a structured event history, it is harder to reconstruct who acted, which document was processed and what happened after approval.')

page('proposed','PROBLEM DEFINITION (CONTINUED)',4)
h('3.3 PROPOSED SYSTEM')
p('OD Sync introduces a common request record that links student details, event information, uploaded evidence, verification results, policy output and approval decisions. Students submit proof through the web application. The backend invokes the submission graph and routes eligible requests toward the faculty approval chain.')
caption('Table 3.1 Existing process and proposed response')
table(['Existing difficulty','OD Sync response'],[
('Proof and event details handled separately','One digital request stores file information, dates, category and team details.'),
('Eligibility checked inconsistently','A policy agent applies fixed attendance and semester OD-count limits.'),
('Approval progress communicated manually','Role-oriented queues and student notifications show workflow progress.'),
('Attendance updated independently','Final approval invokes a local OD_VERIFIED attendance override.'),
('Different administrative spreadsheets','Four workbook logs are created and updated by dedicated modules.'),
('Limited action history','Audit rows retain events, roles, timestamps and relevant processing details.')],[1.25,2])
h('3.4 ADVANTAGES OF THE PROPOSED SYSTEM')
p('The integrated workflow reduces the need to re-enter the same request information and gives users a common view of its status. Separating document processing, policy checks and approval decisions makes the sequence easier to inspect and maintain. A file hash supports integrity comparison, and a signed QR token provides a machine-readable output after approval.')
note('These are design benefits supported by the implemented workflow. No quantitative time-saving, accuracy or productivity improvement is claimed without a comparative study.')

page('study','SYSTEM STUDY',5,4)
h('4.1 FEASIBILITY STUDY')
h('4.1.1 Economic Feasibility')
p('The local demonstration uses open-source application components and a deterministic mock LLM, so it can run without purchasing a model-service subscription. SQLite also enables a local demonstration without a dedicated database server. A production deployment would introduce hosting, storage, maintenance and possible model-API costs; these costs have not been measured for an institutional workload.')
h('4.1.2 Technical Feasibility')
p('The source separates frontend pages, API routes, database models and agent functions. The submission graph passes a shared state dictionary between verification, policy and workbook nodes. Python libraries support persistence, spreadsheet generation and QR images. Seventeen isolated checks confirmed selected behaviors of this arrangement using mock responses and synthetic data.')
p('Real document recognition requires Tesseract and a PDF renderer in addition to the Python packages. External LLM operation requires configured credentials and an available provider. Model identifiers in the repository are implementation settings, not a guarantee of current provider availability.')
h('4.1.3 Operational Feasibility')
p('Students use a submission form and a status dashboard. Faculty use an approval queue with request details, remarks and an audit timeline. The workflow follows familiar academic roles, while Excel outputs retain a format that staff can inspect outside the application.')
p('Operational deployment requires agreement on policy limits, role assignment, exception handling, attendance semantics and ownership of student records. The current code is a functional prototype; the authorization and reliability improvements identified in Chapter 8 are prerequisites for broader use.')

page('req','SYSTEM REQUIREMENTS SPECIFICATION',6,5)
h('5.1 SOFTWARE REQUIREMENTS')
caption('Table 5.1 Software requirements declared by the project')
table(['Layer','Technology / requirement'],[
('Runtime','Python 3.11+; Node.js 18+ as documented in README.'),
('Backend','FastAPI 0.111.0; Uvicorn 0.29.0; Pydantic 2.7.1.'),
('Orchestration','LangGraph 0.1.1; LangChain 0.2.1 and provider adapters.'),
('Persistence','SQLAlchemy 2.0.30; PostgreSQL driver; SQLite for local operation.'),
('Frontend','React ^18.3.1; Vite ^5.3.1; Tailwind CSS ^3.4.4; Axios and React Router.'),
('Document processing','pytesseract 0.3.10; pdf2image 1.17.0; Pillow 10.3.0; external Tesseract and Poppler.'),
('Authentication and passes','python-jose; bcrypt; itsdangerous 2.2.0; qrcode 7.4.2.'),
('Workbook generation','openpyxl 3.1.2.'),
('Optional integrations','OpenAI or Anthropic provider; Twilio dependency is present but faculty messaging is stubbed.')],[1,2.9])
h('5.2 HARDWARE AND EXECUTION ENVIRONMENT')
p('A development computer capable of running Python, Node.js, a modern browser and a local database is sufficient for the mock demonstration. The repository does not specify a measured minimum CPU, memory or storage requirement. Larger PDFs, concurrent OCR tasks and accumulated uploads should be profiled before setting production hardware requirements.')
note('Versions above are taken from requirements.txt and package.json. They describe this source snapshot and are not recommendations to install the newest releases.')

page('software','SOFTWARE DESCRIPTION AND QUALITY REQUIREMENTS',7)
h('5.3 SOFTWARE DESCRIPTION')
p('<b>Frontend:</b> React pages implement login, a student dashboard, proof submission, an approver dashboard and the My OD view. Tailwind CSS defines the visual presentation. Axios attaches a stored bearer token to API requests, while React Router controls navigation.')
p('<b>Backend and database:</b> FastAPI handles authentication, uploads, request listing, approvals, notifications, pass generation and audit access. SQLAlchemy models represent the business records and support the configured relational database. Pydantic settings read deployment configuration.')
p('<b>Agent layer:</b> A provider interface selects mock, OpenAI or Anthropic responses. Verification computes a proof hash and requests structured extraction. Policy applies deterministic attendance and quota overrides. Other modules perform database, QR, audit and workbook operations.')
h('5.4 NON-FUNCTIONAL REQUIREMENTS')
table(['Quality goal','Requirement and current position'],[
('Usability','Provide clear status labels and role-oriented screens; existing pages implement these views.'),
('Consistency','Preserve a common request identifier across SQL and Excel outputs; reconciliation and atomic completion require further work.'),
('Security','Authenticate users and restrict actions; JWT and role checks exist, but record-level and approval-turn checks need strengthening.'),
('Reliability','Avoid duplicate completion effects and recover from partial failures; attendance has a repeat check, while wider retry handling is incomplete.'),
('Maintainability','Keep responsibilities in separate modules and expose configuration; current code follows this separation.'),
('Performance','Measure response time and throughput on representative documents and user loads; no load benchmark is available.')],[1,3])

page('architecture','SYSTEM DESIGN',8,6)
h('6.1 SYSTEM ARCHITECTURE')
diagram('architecture')
caption('Figure 6.1 OD Sync system architecture')
p('The submission graph and the post-approval functions are separate execution stages. The SQL database retains the request between human decisions. The current attendance output is a local database record; an external institutional ERP is outside the implemented integration. [8]','small')

page('dfd','SYSTEM DESIGN (CONTINUED)',9)
h('6.2 DATA FLOW DIAGRAM')
diagram('dfd')
caption('Figure 6.2 Data flow through OD Sync')
p('The student supplies proof and event fields. Processing produces verification and policy results, which are stored with the request. Faculty decisions update its state. Completion produces a local attendance override, signed pass data and updated workbook rows. Status and audit endpoints return the resulting information to the interface.','small')

page('database','SYSTEM DESIGN (CONTINUED)',10)
h('6.3 DATABASE DESIGN')
caption('Table 6.1 Database entities in backend/db/models.py')
table(['Entity','Key data and relationships'],[
('users','Identity, email, password hash, role and department. Referenced by students, decisions, audit events and notifications.'),
('students','Unique user_id and roll_number; semester, section, attendance percentage and OD count.'),
('od_requests','Student reference, event fields, proof path/hash, category, time fields, team JSON, extraction/policy JSON and workflow state.'),
('approvals','Request reference, approver identity and role, action, remarks and action time.'),
('audit_log','Request reference, actor identity/role, event name, JSON details, proof hash and timestamp.'),
('attendance_overrides','Unique request reference, student, override date, OD_VERIFIED status and faculty-notification flag.'),
('qr_passes','Unique request reference and token; student, expiry, revocation flag and creation time.'),
('notifications','Recipient user, message, read flag and creation time.')],[1.15,3.2])
p('One user may have one student profile and many OD requests. A request may have multiple decisions and audit events. The attendance override and QR pass each have a unique request reference, supporting one stored record of each type per request.')
p('Team members are stored within a request as JSON. They do not create independent student requests or individual attendance overrides in the current implementation. Time options are captured as request metadata; the attendance agent stores one override date rather than period-by-period entries.','small')

page('workflow','SYSTEM DESIGN (CONTINUED)',11)
h('6.4 WORKFLOW AND STATE TRANSITIONS')
diagram('workflow')
caption('Figure 6.3 Request workflow and state transitions')
p('A faculty rejection sets the request state to rejected and creates a student notification. Policy-ineligible requests enter manual_review. A flagged verification ends the graph after persisting the verification result; it does not automatically assign a manual-review owner. The completed label is written to Excel, while the SQL request remains approved.','small')
note('The diagram shows the intended normal approval sequence. The API still needs an explicit check that the acting role matches the request’s current approver.')

page('implementation','SYSTEM IMPLEMENTATION',12,7)
h('7.1 MODULES')
p('OD Sync contains ten agent modules, a submission graph, API routes and five principal frontend pages. Agents 1 and 2 use the configurable LLM interface. Agents 3–10 perform attendance, pass, audit and spreadsheet tasks through ordinary Python functions. This division provides separate responsibilities without implying that every module is an independent reasoning model.')
h('7.2 DOCUMENT VERIFICATION AND POLICY')
p('<b>Agent 1 — Document verification:</b> The module accepts a saved PDF or supported image. PDF pages are rendered at 200 DPI and processed with Tesseract; image files are read with Pillow before OCR. The first 3,000 extracted characters are included in the LLM prompt. The expected response contains student and event information, dates, organizer, confidence, flags and a verified indicator.')
p('The agent calculates SHA-256 over the uploaded file, records the hash and retains a short OCR preview. Invalid JSON produces a flagged response with zero confidence. OCR exceptions produce a diagnostic string, which is still supplied to the provider. The mock provider returns fixed sample event data, so its confidence value is not an empirical quality score.')
p('<b>Agent 2 — Policy and routing:</b> Student attendance, semester OD count, extracted dates and existing approved dates are presented to the provider. The default route is class_advisor → coordinator → hod. Two hard overrides reject eligibility when attendance is below 75% or the OD count is at least five.')
p('The duplicate-date decision currently depends on the provider response; it is not independently enforced as a deterministic overlap rule. Policy success creates a pending_approval state. Ineligible requests are stored with a manual_review state for future exception handling.')

page('attendance','SYSTEM IMPLEMENTATION (CONTINUED)',13)
h('7.3 ATTENDANCE OVERRIDE')
p('<b>Agent 3</b> looks up the approved OD request and checks whether an attendance override already exists. If none exists, it inserts an OD_VERIFIED record using the request’s start date and increments the submitting student’s semester OD count. A repeated call returns already_synced rather than incrementing the count again.')
p('A faculty-notification helper currently prints a message to the console. The notified_faculty flag is then set by the prototype. This flag therefore records completion of the stub, not delivery of an actual email, SMS or push notification. No scheduler or external ERP API call is present in this agent.')
h('7.4 QR PASS AND AUDIT')
p('<b>Agent 4</b> generates a payload containing the OD identifier, user identifier and expiry. URLSafeTimedSerializer signs the payload with a QR-specific secret and salt. The default lifetime is 24 hours from generation. A QR image encodes JSON containing the token and OD identifier, and the image is returned as base64 data.')
p('The token verifier checks the signature and maximum age. It does not currently query the stored revocation flag or the current approval state. The pass endpoint regenerates a pass when it is read, so the lifetime is renewed by that operation. These lifecycle behaviors require refinement before campus access use.')
p('Audit records store processing events, actor roles, timestamps, JSON details and optional proof hashes. They support traceability but are ordinary database rows: the repository does not implement an immutable ledger, chained hashes or a signature for every audit event.')
note('The existing My OD screen displays approved request details and history. It does not currently render the backend-generated QR image.')

page('excel','SYSTEM IMPLEMENTATION (CONTINUED)',14)
h('7.5 EXCEL AGENTS AND REPORTING')
caption('Table 7.1 Excel agent responsibilities')
table(['Agent','Responsibility','Output'],[
('5','Append student OD record','student_od_log.xlsx / Student_ODs'),
('6','Append advisor OD record','advisor_od_log.xlsx / Advisor_ODs'),
('7','Append coordinator OD record','coordinator_od_log.xlsx / sheet for student year'),
('8','Append HOD OD record','hod_od_log.xlsx / HOD_ODs'),
('9','Update student, advisor and HOD statuses','Matching request rows become Completed after final approval.'),
('10','Update coordinator status','Matching request rows across year sheets become Completed.')],[.45,1.7,2.1])
p('The shared workbook utility defines fourteen columns: request ID, roll number, student name, year, department, event name, event type, start date, end date, category, time details, team indicator, team members and status. Student year is derived from semester using the ceiling of semester divided by two.')
p('Agents 5–8 run after the policy node and initially append Pending rows. Agents 9 and 10 are called by the post-approval pipeline to update the rows to Completed. The helper locates columns by their headers and matches request identifiers before changing the status.')
p('This design provides familiar administrative exports. It also introduces consistency concerns: policy-ineligible requests can still receive Pending workbook entries, rejection does not update workbook status, and repeated submission-pipeline execution can append duplicate rows. File locking and an idempotent export strategy are appropriate future improvements.')

page('api','SYSTEM IMPLEMENTATION (CONTINUED)',15)
h('7.6 FRONTEND MODULES')
p('The login screen authenticates users. The student dashboard lists requests and aggregate counts. The proof form collects event, date, category, time and team details. The approver view displays a queue, expandable details and audit events. The My OD page separates the latest approved request from past approved or rejected requests. Notification polling runs every 30 seconds for students.','small')
h('7.7 API INTERFACES')
caption('Table 7.2 Principal API endpoints')
table(['Method and route','Purpose'],[
('POST /api/auth/login','Authenticate credentials and issue a JWT.'),('GET /api/auth/me','Return current user identity and role.'),
('POST /api/submit-proof','Save proof and create a request; schedule submission processing.'),('GET /api/status/{student_id}','List a student’s OD requests.'),
('GET /api/requests','List requests for approver roles or administrator.'),('POST /api/approve/{request_id}','Record approval and advance or complete the request.'),('POST /api/reject/{request_id}','Record rejection and notify the student.'),
('GET /api/pass/{student_id}','Generate a pass for the latest approved OD.'),('GET /api/pass/verify/{token}','Validate token signature and age.'),('GET /api/audit/{od_request_id}','Return request audit events.'),
('GET /api/notifications','Read the current user’s notifications.'),('POST /api/notifications/read','Mark one or all notifications as read.')],[1.55,1.8])
note('The frontend limits selected files to 10 MB. The backend checks extensions but does not currently enforce the same upload-size limit or content-type inspection.')

page('algorithm','SYSTEM IMPLEMENTATION (CONTINUED)',16)
h('7.8 ALGORITHM AND EXECUTION MODEL')
code('''SUBMISSION
1. Authenticate the student and check the file extension.
2. Save proof; insert request with status = submitted.
3. Load student attendance, OD count and approved dates.
4. Schedule the submission graph as a background task.
5. Extract document text, calculate SHA-256 and call LLM.
6. Store verification output and append an audit event.
7. If verification is flagged or fails, stop the graph.
8. Run policy assessment and enforce hard rule limits.
9. Store pending_approval or manual_review as appropriate.
10. Append student, advisor, coordinator and HOD Excel rows.

APPROVAL AND COMPLETION
1. Authenticate an approver; load the actionable request.
2. Insert the decision and append the corresponding audit.
3. On rejection, set rejected and notify the student.
4. Otherwise, identify the next role in the policy route.
5. If a next role exists, forward and notify the student.
6. Otherwise, mark approved and run post-approval functions.
7. Create the local attendance override if it is absent.
8. Generate the signed QR token and persist its record.
9. Update the four workbook logs to Completed.
10. Return the attendance and pass outcomes to the caller.''',9.1)
p('The LangGraph state carries the request ID, proof path, student data, existing dates, extraction and policy results, outputs, error information and a database session. The graph has six processing nodes: verification, policy and four initial Excel writers.')
p('Human decisions occur later through API calls. Attendance, pass generation and final Excel updates run as sequential functions after final approval. The implementation therefore uses a graph for the submission stage rather than one persistent ten-node graph covering the whole lifecycle.')

page('unit','SYSTEM TESTING AND MAINTENANCE',17,8)
h('8.1 UNIT AND BOUNDARY TESTING')
p('A report-specific validation harness executed the application code with a mock LLM, a new SQLite database, synthetic users and proof, and an isolated workbook directory. It left the project’s existing records unchanged. The following seven checks validate selected functions and rule boundaries.')
caption('Table 8.1 Executed unit and boundary checks')
validation=json.loads((OUT/'validation_results.json').read_text())
table(['ID','Check and observed outcome','Result'],[(r['id'],r['name']+': '+r['detail'],r['result']) for r in validation['results'] if r['id'].startswith('U')],[.45,3.8,.55])
h('WHITE-BOX AND BLACK-BOX COVERAGE')
p('Function-level checks examine policy overrides, hashing, repeat attendance updates and signature validation. HTTP-level checks in the next section observe status codes and workflow outputs. Together they provide selected white-box and black-box evidence, without constituting exhaustive coverage.')
note('The synthetic proof is accepted by the mock provider’s fixed response. No OCR accuracy, forgery-detection accuracy, provider quality or model confidence calibration was measured.')

page('integration','SYSTEM TESTING AND MAINTENANCE (CONTINUED)',18)
h('8.2 INTEGRATION AND FUNCTIONAL TESTING')
caption('Table 8.2 Executed integration checks')
table(['ID','Check and observed outcome','Result'],[(r['id'],r['name']+': '+r['detail'],r['result']) for r in validation['results'] if r['id'].startswith('I')],[.45,3.8,.55])
h('8.3 SYSTEM AND INTERFACE OBSERVATION')
p('Six screenshots were captured from the unchanged React interface using synthetic API fixtures. Login, dashboard, submission, approval and My OD views rendered without JavaScript page errors during that capture. These screenshots illustrate the interface; they are not a full browser-to-database acceptance test.','small')
h('8.4 RESULT SUMMARY')
p('<b>17 of 17 targeted checks passed.</b> This result applies to the stated local mock configuration. Live provider calls, real OCR quality, concurrency, load, expiry boundary timing and external integrations were not validated.','small')

page('maintenance','SYSTEM TESTING AND MAINTENANCE (CONTINUED)',19)
h('8.5 MAINTENANCE')
p('Maintenance should include database and upload backups, controlled schema migrations, dependency review, secret rotation, monitoring of failed processing and reconciliation of workbook exports with SQL records. OCR and provider failures should be logged without exposing student documents or credentials. Recovery should resume a known request state rather than silently repeat all side effects.','small')
h('8.6 CURRENT IMPLEMENTATION LIMITATIONS')
table(['Area','Observation from the reviewed source'],[
('Approval enforcement','The API accepts permitted faculty roles but does not verify that the caller matches current_approver_role; strict ordering and departmental ownership need enforcement.'),
('Access and uploads','Audit lookup lacks request ownership checks. Uploaded files are mounted as static content. Filename handling, authenticated file access and backend size/content checks need hardening.'),
('Document and policy quality','Mock extraction is fixed; OCR errors still reach the provider. Duplicate-date and date-range validation are incomplete. LLM output requires stronger schema validation.'),
('Attendance and team semantics','Only the submitting student receives one override at the start date. Period-wise, multi-day and member-specific attendance updates are not implemented.'),
('QR and audit guarantees','Pass reads regenerate tokens; verification ignores revocation state. Audit rows are not cryptographically immutable. The frontend does not display the QR image.'),
('Workflow recovery','Background work uses the request session, with separate commits and no durable job queue. Flagged/manual-review routing and recovery from partial completion need development.'),
('Workbook consistency','Exports lack locking and duplicate prevention; rejected or ineligible requests can retain misleading Pending workbook status.')],[1,3.5])
note('These findings qualify the prototype’s current scope and guide future work; the report does not modify the application implementation.')

page('conclusion','FUTURE ENHANCEMENT AND CONCLUSION',20,9)
h('9.1 FUTURE ENHANCEMENT')
p('<b>Institutional integration:</b> Connect approved requests to the college’s attendance service with explicit period, date-range and team-member semantics. Add real faculty notifications and delivery receipts, and schedule updates only after confirming the institution’s timing rules.')
p('<b>Workflow reliability:</b> Introduce durable jobs, independent database sessions, transactional completion and safe retries. Add an exception queue for flagged and manual-review requests. Treat the database as the source of truth and generate consistent workbook exports from it.')
p('<b>Security and verification:</b> Enforce approver order, role ownership and request-level access. Validate uploaded content and document dates, inspect LLM output with a strict schema, and implement deterministic duplicate detection. Complete token revocation and expiry checks and protect audit records against unauthorized modification.')
p('<b>Evaluation and experience:</b> Test real, consented proof samples with a documented evaluation set. Measure extraction accuracy, false acceptance and workflow latency. Add an actual QR display and verification interface, clearer status recovery, accessible layouts and mobile-focused usability testing.')
h('9.2 CONCLUSION')
p('OD Sync demonstrates an integrated approach to digital On-Duty management. Its ten specialized modules connect proof submission, policy checks, faculty review, local attendance overrides, signed passes, audit events and Excel records. React and FastAPI provide the user and service layers, while SQLAlchemy and LangGraph organize persistence and submission processing.')
p('The 17 successful local checks support the selected workflow behaviors documented in this report. The project provides a practical foundation for further institutional development, with production authorization, reliable processing and real attendance integration remaining the next priorities.')

page('source1','APPENDIX A — SOURCE CODE',21)
h('A.1.1 POLICY AND SUBMISSION GRAPH')
note('Selected excerpts from the project source. Unrelated lines are omitted; these excerpts are not standalone programs.')
code('''# backend/agents/agent2_policy.py
MAX_OD_PER_SEMESTER = 5
MIN_ATTENDANCE_PCT = 75.0

# Hard overrides after provider response parsing
if attendance < MIN_ATTENDANCE_PCT:
    result["eligible"] = False
    result["attendance_ok"] = False
    result["notes"] = (
        f"Attendance {attendance}% is below minimum "
        f"{MIN_ATTENDANCE_PCT}%."
    )

if od_count >= MAX_OD_PER_SEMESTER:
    result["eligible"] = False
    result["od_count_ok"] = False
''')
code('''# backend/agents/pipeline.py (selected graph construction)
g = StateGraph(ODState)
g.add_node("verify_document", node_verify_document)
g.add_node("policy_check", node_policy_check)
g.add_node("student_excel", node_student_excel)
g.add_node("advisor_excel", node_advisor_excel)
g.add_node("coordinator_excel", node_coordinator_excel)
g.add_node("hod_excel", node_hod_excel)

g.set_entry_point("verify_document")
g.add_conditional_edges(
    "verify_document", route_after_verification,
    {"policy_check": "policy_check", END: END}
)
g.add_conditional_edges(
    "policy_check", route_after_policy,
    {"student_excel": "student_excel", END: END}
)
g.add_edge("student_excel", "advisor_excel")
g.add_edge("advisor_excel", "coordinator_excel")
g.add_edge("coordinator_excel", "hod_excel")
g.add_edge("hod_excel", END)
''',8.7)

page('source2','APPENDIX A — SOURCE CODE (CONTINUED)',22)
h('A.1.2 ATTENDANCE AND SIGNED TOKEN GENERATION')
note('Selected excerpts from agent3_attendance.py and agent4_pass.py; formatting is adjusted for the page.')
code('''# Check for an existing attendance override
existing = db.query(models.AttendanceOverride).filter(
    models.AttendanceOverride.od_request_id == od_request_id
).first()

if not existing:
    override = models.AttendanceOverride(
        od_request_id=od_request_id,
        student_user_id=od.student_user_id,
        override_date=od.event_date_start,
        status="OD_VERIFIED",
        notified_faculty=False,
    )
    db.add(override)

    student = db.query(models.Student).filter(
        models.Student.user_id == od.student_user_id
    ).first()
    if student:
        student.od_count_this_semester += 1

    db.commit()
''',9)
code('''# Signed QR payload
expires_at = datetime.now(timezone.utc) + timedelta(
    hours=settings.QR_PASS_TTL_HOURS
)
payload = {
    "od_id": od_request_id,
    "uid": student_user_id,
    "exp": expires_at.isoformat(),
}
token = _serializer.dumps(payload, salt="qr-pass")

# Signature and token-age verification
max_age = settings.QR_PASS_TTL_HOURS * 3600
payload = _serializer.loads(
    token, salt="qr-pass", max_age=max_age
)
''',9)
p('The unique request reference and the existing-record check prevent repeated attendance counting in the tested sequential case. Token verification covers signature and age; stored revocation and event-date validity require additional application checks.','small')

page('screens1','APPENDIX A — SCREENSHOTS',23)
note('Actual project interface rendered with synthetic demonstration data. Screen text reflects the current application and may include features whose limitations are explained in Chapters 7 and 8.')
screenshot('screen_login.png','Figure A.2.1 Login page',235)
screenshot('screen_dashboard.png','Figure A.2.2 Student dashboard',235)
note('The login’s “4 AI Agents” wording refers to the original core workflow; the source now contains ten modules. Audit immutability and QR download wording are not treated as verified capabilities in this report.')

page('screens2','APPENDIX A — SCREENSHOTS (CONTINUED)',24)
note('The two captures show different scroll positions of the existing submission form. Demonstration data is illustrative and does not represent a real student request.')
screenshot('screen_submit.png','Figure A.2.3 OD submission: event details',250)
screenshot('screen_submit_lower.png','Figure A.2.4 OD submission: proof upload',250)
note('The form accepts event dates, category, time options, team details and evidence. The pipeline animation is a frontend presentation; it is not a live stream of backend agent progress.')

page('screens3','APPENDIX A — SCREENSHOTS (CONTINUED)',25)
note('Actual approver and student views, using synthetic request fixtures for report illustration.')
screenshot('screen_approver.png','Figure A.2.5 Advisor approval queue',250)
screenshot('screen_myod.png','Figure A.2.6 My OD: approved request details',250)
note('The My OD screen displays the latest approved request. Its “live” label does not currently enforce event-date or QR-expiry validity.')

page('references','REFERENCES',26)
refs=[
('1','Tesseract OCR','Tesseract User Manual','https://tesseract-ocr.github.io/tessdoc/'),
('2','LangChain','LangGraph Overview','https://docs.langchain.com/oss/python/langgraph/overview'),
('3','FastAPI','FastAPI Documentation','https://fastapi.tiangolo.com/'),
('4','SQLAlchemy','ORM Quick Start — SQLAlchemy 2.0 Documentation','https://docs.sqlalchemy.org/en/20/orm/quickstart.html'),
('5','React','Quick Start','https://react.dev/learn'),
('6','Pallets','Signing With Timestamps — ItsDangerous Documentation','https://itsdangerous.palletsprojects.com/en/stable/timed/'),
('7','openpyxl','Tutorial — openpyxl Documentation','https://openpyxl.readthedocs.io/en/stable/tutorial.html'),
]
for num,author,title,url in refs:
    p(f'[{num}] {author}. <i>{title}.</i> Official project documentation. Accessed 15 November 2026.<br/><link href="{url}" color="#173c70">{url}</link>','small')
p('[8] <i>OD Sync / Agentverse project source.</i> Local source reviewed on 15 November 2026: README.md; backend/agents; backend/api; backend/db/models.py; backend/core; frontend/src; backend/requirements.txt; frontend/package.json. Implementation descriptions are based on code where it differs from the README.','small')
p('[9] <i>Siva Barath ML Report Final.pdf.</i> User-supplied academic report used as the reference for chapter order, academic presentation, institutional statements and cover emblems. Its project-specific content and results have not been reused as OD Sync findings.','small')
p('[10] <i>OD Sync report validation artifacts.</i> reports/validate_project.py; reports/validation_results.json; reports/capture_screens.mjs; reports/screenshot_results.json. Seventeen checks executed with mock responses, isolated storage and synthetic records; six interface captures.','small')
gap(8)
note('Online documentation supports conceptual background. Dependency versions and implementation behavior are taken from the local project, rather than inferred from the current documentation releases.')

end_page()
C.save()
(OUT/'OD_Sync_Report_Source.md').write_text(''.join(source),encoding='utf-8')
(OUT/'report_page_map.json').write_text(json.dumps(pages,indent=2),encoding='utf-8')
print(json.dumps({'pdf':str(PDF),'pages':len(pages),'bytes':PDF.stat().st_size},indent=2))
