

# OD SYNC
OD SYNC
AUTONOMOUS ON-DUTY REGULATION ANDATTENDANCE SYNCHRONIZATION SYSTEM
PROJECT REPORT
Submitted in partial fulfillment of the requirementsfor the award of the degree of
BACHELOR OF TECHNOLOGYINARTIFICIAL INTELLIGENCE AND DATA SCIENCE
Submitted by
SOORYA K24AD211
Under the guidance of
________________________________
Guide name and designation
DEPARTMENT OF ARTIFICIAL INTELLIGENCEAND DATA SCIENCE
SRI ESHWAR COLLEGE OF ENGINEERING(An Autonomous Institution)Coimbatore, Tamil Nadu
NOVEMBER 2026


# DECLARATION
DECLARATION
I, Soorya K (Register Number: 24AD211), declare that the project report entitled “OD Sync: Autonomous On-Duty Regulation and Attendance Synchronization System” is submitted in partial fulfillment of the requirements for the degree of Bachelor of Technology in Artificial Intelligence and Data Science at Sri Eshwar College of Engineering, Coimbatore.
This report presents the OD Sync project implemented in the Agentverse workspace. It describes the design, implementation and local validation of a web application for managing student On-Duty requests, faculty approvals, attendance records and supporting documentation. External technical sources and the supplied report template are acknowledged in the references.
I declare that the information concerning the project and my contribution will be verified by me before submission. This declaration becomes effective upon my signature and the completion of the department’s required review.
| Student name | Register number | Signature |
| Soorya K | 24AD211 | ________________ |
Place: CoimbatoreDate: __________________
Guide name: __________________________________Guide signature: ______________________________


# BONAFIDE CERTIFICATE
BONAFIDE CERTIFICATE
For completion and certification by the department.
Certified that the project report entitled “OD Sync: Autonomous On-Duty Regulation and Attendance Synchronization System” is the bonafide record of the project work carried out by Soorya K (24AD211), Department of Artificial Intelligence and Data Science, Sri Eshwar College of Engineering, under the supervision of the undersigned.
| HEAD OF THE DEPARTMENT | PROJECT SUPERVISOR |
| Signature: __________________ | Signature: __________________ |
| Name: _____________________ | Name: _____________________ |
| Department of Artificial Intelligence and Data Science | Department of Artificial Intelligence and Data Science |
| Sri Eshwar College of Engineering, Coimbatore | Sri Eshwar College of Engineering, Coimbatore |
Submitted for the project viva-voce examination held on________________________________________________.
| INTERNAL EXAMINER | EXTERNAL EXAMINER |
| Signature: __________________ | Signature: __________________ |


# ACKNOWLEDGEMENT
ACKNOWLEDGEMENT
I express my sincere gratitude to Sri Eshwar College of Engineering for providing an academic environment that encourages practical problem solving and the development of useful software systems.
I thank the Department of Artificial Intelligence and Data Science for the learning opportunities and technical foundation that supported the development of OD Sync. The project applies concepts from programming, database management, web application development and artificial intelligence to an everyday academic administration problem.
I am grateful to my project guide and the faculty members for their guidance, suggestions and encouragement during the project. Their feedback supports the continued improvement of the system’s workflow, documentation and presentation.
I also acknowledge the maintainers of the open-source libraries used in the project, including FastAPI, React, SQLAlchemy, LangGraph, Tesseract, openpyxl and the supporting authentication and QR-generation packages. Their documentation and software provided the building blocks for this implementation.
Finally, I thank my family and friends for their support and encouragement throughout the preparation of this project and report.
Soorya K24AD211


# INSTITUTION AND DEPARTMENT
INSTITUTION AND DEPARTMENT
QUALITY POLICY
To establish a system of Quality Enhancement, which would on a continuous basis evaluate and enhance the quality of teaching–learning, research and extension activities of the institution, leading to improvements in all processes, enabling the institution to attain excellence.
INSTITUTE VISION
To be recognized as a premier institution, grooming students into globally acknowledged engineering professionals.
INSTITUTE MISSION
• Providing outcome and value-based engineering education.• Nurturing research and entrepreneurial culture.• Enabling students to be industry ready and fulfill their career aspirations.• Grooming students through behavioral and leadership training programs.• Making students socially responsible.
DEPARTMENT VISION
To build a conducive academic and research environment in the stream of Artificial Intelligence and Data Science for enabling global education, research and entrepreneurship.
DEPARTMENT MISSION
• Update and enrich the curriculum by integrating global trends and technological advancements to ensure academic excellence.• Promote a research-driven environment by providing access to state-of-the-art infrastructure with emerging technologies.• Empower faculty through continuous upskilling, international collaborations and active research engagement.• Encourage student-centric, industry-aligned learning that nurtures innovation and entrepreneurship for real-world and societal challenges.
Institutional statements are reproduced or lightly condensed from the supplied sample report [9].


# PROJECT LEARNING OUTCOMES
PROJECT LEARNING OUTCOMES
OD Sync connects the department’s learning objectives with the design of an application that supports students and faculty. The following outcomes describe the work demonstrated by this project; they are a project-specific mapping rather than a replacement for the institution’s official program outcomes.
| Learning area | Application in OD Sync |
| Problem analysis | Translate a paper-based OD process into explicit requests, policies, decisions and records. |
| System design | Separate the React interface, FastAPI service, agent workflow, SQL data model and Excel exports. |
| AI integration | Use OCR and structured LLM responses for document interpretation while retaining human approval. |
| Engineering tools | Integrate LangGraph, SQLAlchemy, JWT authentication, signed QR tokens and workbook utilities. |
| Investigation and testing | Check policy boundaries, workflow outputs and record consistency using isolated synthetic data. |
| Professional responsibility | Identify authorization, privacy and reliability gaps before institutional deployment. |
| Technical communication | Present architecture, data flow, implementation evidence, limitations and future work in a structured report. |
The project develops an understanding of how AI-assisted functions interact with deterministic rules and administrative responsibilities. It also demonstrates the importance of distinguishing implemented functionality from a future integration or an unverified claim.


# ABSTRACT
ABSTRACT
On-Duty (OD) permission allows students to participate in approved academic, technical and extracurricular events without losing the corresponding attendance entitlement. When proof documents, faculty decisions and attendance entries are handled separately, students and staff must repeatedly exchange information and reconcile records.
OD Sync is a web-based On-Duty regulation and attendance synchronization system developed in the Agentverse project. The implementation organizes ten specialized agent modules around document verification, eligibility assessment, faculty approval, attendance overrides, signed QR passes and role-specific Excel records. A LangGraph submission workflow runs verification, policy checking and initial workbook logging. Approval decisions are handled through the application API, and final approval triggers attendance, pass and workbook-status functions.
The application uses React, Vite and Tailwind CSS for the interface; FastAPI and SQLAlchemy for backend services and persistence; and OCR with a selectable mock or external LLM provider for document interpretation. Eligibility rules enforce a minimum attendance percentage of 75 and a maximum of five ODs per semester in the current configuration. The system supports internal and external OD categories, time options, team details, status tracking and in-app notifications.
Local validation with a mock LLM, an isolated SQLite database and synthetic records passed 17 targeted checks. These checks establish selected workflow behavior, not document-authenticity accuracy or production readiness. External ERP synchronization, real faculty messaging, stronger authorization and complete QR lifecycle management remain future enhancements.
Keywords: On-Duty management, multi-agent workflow, LangGraph, OCR, human approval, attendance synchronization, QR pass, Excel reporting.


# TABLE OF CONTENTS
TABLE OF CONTENTS
| Chapter / section | Title | Page |
|  | Declaration | i |
|  | Bonafide certificate | ii |
|  | Acknowledgement | iii |
|  | Institution and department | iv |
|  | Project learning outcomes | v |
|  | Abstract | vi |
|  | List of tables and figures | ix |
|  | List of abbreviations | x |
| 1 | INTRODUCTION | 1 |
| 1.1–1.3 | Background, objectives and scope | 1 |
| 2 | LITERATURE REVIEW | 2 |
| 3 | PROBLEM DEFINITION | 3 |
| 3.1–3.2 | Existing system and disadvantages | 3 |
| 3.3–3.4 | Proposed system and advantages | 4 |
| 4 | SYSTEM STUDY | 5 |
| 4.1 | Feasibility study | 5 |
| 5 | SYSTEM REQUIREMENTS SPECIFICATION | 6 |
| 5.1–5.2 | Software and hardware requirements | 6 |
| 5.3–5.4 | Software description and quality requirements | 7 |
| 6 | SYSTEM DESIGN | 8 |
| 6.1 | System architecture | 8 |
| 6.2 | Data flow diagram | 9 |
| 6.3 | Database design | 10 |
| 6.4 | Workflow and state transitions | 11 |


# TABLE OF CONTENTS (CONTINUED)
TABLE OF CONTENTS (CONTINUED)
| Chapter / section | Title | Page |
| 7 | SYSTEM IMPLEMENTATION | 12 |
| 7.1–7.2 | Modules, verification and policy | 12 |
| 7.3–7.4 | Attendance, QR passes and audit | 13 |
| 7.5 | Excel agents and reporting | 14 |
| 7.6–7.7 | Frontend and API interfaces | 15 |
| 7.8 | Algorithm and execution model | 16 |
| 8 | SYSTEM TESTING AND MAINTENANCE | 17 |
| 8.1 | Unit and boundary testing | 17 |
| 8.2–8.4 | Integration, functional and interface testing | 18 |
| 8.5–8.6 | Maintenance and current limitations | 19 |
| 9 | FUTURE ENHANCEMENT AND CONCLUSION | 20 |
| A | APPENDIX | 21 |
| A.1.1 | Source code: policy and graph | 21 |
| A.1.2 | Source code: attendance and signed tokens | 22 |
| A.2.1–A.2.2 | Login and student dashboard screenshots | 23 |
| A.2.3–A.2.4 | OD submission screenshots | 24 |
| A.2.5–A.2.6 | Approval queue and My OD screenshots | 25 |
|  | REFERENCES | 26 |
Preliminary pages use Roman numerals. Arabic page numbering begins with Chapter 1. The report title is OD Sync; Agentverse is the source workspace name.


# LIST OF TABLES AND FIGURES
LIST OF TABLES AND FIGURES
LIST OF TABLES
| Number | Title | Page |
| 3.1 | Existing process and proposed response | 4 |
| 5.1 | Software requirements | 6 |
| 6.1 | Database entities | 10 |
| 7.1 | Excel agent responsibilities | 14 |
| 7.2 | Principal API endpoints | 15 |
| 8.1 | Executed unit and boundary checks | 17 |
| 8.2 | Executed integration checks | 18 |
LIST OF FIGURES
| Number | Title | Page |
| 6.1 | OD Sync system architecture | 8 |
| 6.2 | Data flow through OD Sync | 9 |
| 6.3 | Request workflow and state transitions | 11 |
| A.2.1 | Login page | 23 |
| A.2.2 | Student dashboard | 23 |
| A.2.3 | OD submission: event details | 24 |
| A.2.4 | OD submission: proof upload | 24 |
| A.2.5 | Advisor approval queue | 25 |
| A.2.6 | My OD: approved request details | 25 |


# LIST OF ABBREVIATIONS
LIST OF ABBREVIATIONS
| Abbreviation | Expansion |
| AI | Artificial Intelligence |
| API | Application Programming Interface |
| DB | Database |
| ERP | Enterprise Resource Planning |
| HOD | Head of the Department |
| HTTP | Hypertext Transfer Protocol |
| JSON | JavaScript Object Notation |
| JWT | JSON Web Token |
| LLM | Large Language Model |
| ML | Machine Learning |
| OCR | Optical Character Recognition |
| OD | On-Duty |
| ORM | Object-Relational Mapping |
| PDF | Portable Document Format |
| QR | Quick Response |
| RBAC | Role-Based Access Control |
| SHA-256 | Secure Hash Algorithm with a 256-bit digest |
| SQL | Structured Query Language |
| TTL | Time To Live |
| UI | User Interface |


# INTRODUCTION
CHAPTER 1
INTRODUCTION
1.1 BACKGROUND
Students attend hackathons, sports tournaments, industrial visits, paper presentations and other approved activities during working days. The associated On-Duty request must connect an event, supporting evidence, an eligible student and the decisions of the responsible faculty members. Attendance records must then reflect the approved request consistently.
A fragmented process can leave a request approved in one place but absent from the attendance register or departmental workbook. OD Sync addresses this coordination problem by connecting the student interface, document processing, policy assessment, faculty decisions and administrative outputs in one application.
1.2 PROJECT OBJECTIVES
The objectives are to accept digital proof and event details; assist with information extraction; apply attendance and OD-count rules; provide a faculty approval workflow; record an approved OD in the local attendance database; issue a signed QR token; and maintain audit events and Excel records for the relevant roles.
1.3 PROJECT SCOPE
The implemented scope includes student and approver dashboards, internal and external OD categories, full-day and partial-day input options, team-member details, status history and in-app notifications. Ten modules are described as agents in the repository, although most perform deterministic processing and record maintenance. LLM calls are concentrated in document interpretation and policy assessment.
This report documents the available code and a controlled local demonstration. It does not claim a trained institutional machine-learning model, measured document-authenticity accuracy, connection to a live college ERP, or a completed production deployment. The mock provider supports demonstration without a paid model service.


# LITERATURE REVIEW
CHAPTER 2
LITERATURE REVIEW
2.1 DOCUMENT PROCESSING
OCR converts text in images into machine-readable content. Tesseract provides an open-source recognition engine and interfaces that applications can use for this purpose [1]. In OD Sync, PDF pages are rendered as images before OCR, while supported image files are passed directly to recognition. Extracted text is then presented to an LLM interface for structured event fields.
2.2 WORKFLOW ORCHESTRATION
LangGraph represents processing as shared state, nodes and edges, allowing deterministic functions and model-driven steps to participate in a single workflow [2]. OD Sync applies this pattern to submission processing. Human review is represented by database state and subsequent API calls; the current implementation does not use a durable LangGraph interrupt or checkpoint for approvals.
2.3 WEB SERVICES AND PERSISTENCE
FastAPI provides a Python framework for API development [3]. SQLAlchemy maps Python objects to relational tables and manages database sessions [4]. React organizes the interface as reusable components with state and event handling [5]. Together, these technologies support a separation between user interaction, workflow logic and stored records.
2.4 VERIFIABLE TOKENS AND ADMINISTRATIVE RECORDS
Timestamped signatures allow an application to reject modified data and enforce a maximum token age [6]. OD Sync uses this mechanism for QR payloads. The openpyxl library supports worksheet creation, cell updates and workbook persistence [7], enabling administrative Excel logs alongside the application database.
The project’s contribution is the integration of these mechanisms around the OD lifecycle. This review uses primary technical documentation as a design foundation; it does not assert experimental superiority over other attendance-management products.


# PROBLEM DEFINITION
CHAPTER 3
PROBLEM DEFINITION
3.1 EXISTING SYSTEM
The baseline process considered in this project is a manual OD workflow: a student presents a letter or event document, obtains approval from multiple faculty members, and relies on a later attendance correction. Separate spreadsheets may be maintained by the student section, advisor, coordinator and department. This baseline is a design scenario rather than the result of a formal survey of the college.
When event details are copied between forms, messages and spreadsheets, the same information may be entered more than once. A faculty member may have difficulty identifying the current stage of a request, and students may need to contact several people to learn whether a decision has been made.
3.2 DISADVANTAGES OF THE EXISTING PROCESS
Repeated data entry: Student identity, event dates and approval details are copied into multiple records, increasing administrative effort.
Limited visibility: Students and faculty lack a common status view that links proof submission to the latest decision.
Delayed attendance correction: An approved OD may remain disconnected from the attendance register until a separate update is performed.
Inconsistent documentation: The advisor, coordinator and HOD can hold records with different statuses or missing supporting context.
Difficult traceability: Without a structured event history, it is harder to reconstruct who acted, which document was processed and what happened after approval.


# PROBLEM DEFINITION (CONTINUED)
PROBLEM DEFINITION (CONTINUED)
3.3 PROPOSED SYSTEM
OD Sync introduces a common request record that links student details, event information, uploaded evidence, verification results, policy output and approval decisions. Students submit proof through the web application. The backend invokes the submission graph and routes eligible requests toward the faculty approval chain.
Table 3.1 Existing process and proposed response
| Existing difficulty | OD Sync response |
| Proof and event details handled separately | One digital request stores file information, dates, category and team details. |
| Eligibility checked inconsistently | A policy agent applies fixed attendance and semester OD-count limits. |
| Approval progress communicated manually | Role-oriented queues and student notifications show workflow progress. |
| Attendance updated independently | Final approval invokes a local OD_VERIFIED attendance override. |
| Different administrative spreadsheets | Four workbook logs are created and updated by dedicated modules. |
| Limited action history | Audit rows retain events, roles, timestamps and relevant processing details. |
3.4 ADVANTAGES OF THE PROPOSED SYSTEM
The integrated workflow reduces the need to re-enter the same request information and gives users a common view of its status. Separating document processing, policy checks and approval decisions makes the sequence easier to inspect and maintain. A file hash supports integrity comparison, and a signed QR token provides a machine-readable output after approval.
These are design benefits supported by the implemented workflow. No quantitative time-saving, accuracy or productivity improvement is claimed without a comparative study.


# SYSTEM STUDY
CHAPTER 4
SYSTEM STUDY
4.1 FEASIBILITY STUDY
4.1.1 Economic Feasibility
The local demonstration uses open-source application components and a deterministic mock LLM, so it can run without purchasing a model-service subscription. SQLite also enables a local demonstration without a dedicated database server. A production deployment would introduce hosting, storage, maintenance and possible model-API costs; these costs have not been measured for an institutional workload.
4.1.2 Technical Feasibility
The source separates frontend pages, API routes, database models and agent functions. The submission graph passes a shared state dictionary between verification, policy and workbook nodes. Python libraries support persistence, spreadsheet generation and QR images. Seventeen isolated checks confirmed selected behaviors of this arrangement using mock responses and synthetic data.
Real document recognition requires Tesseract and a PDF renderer in addition to the Python packages. External LLM operation requires configured credentials and an available provider. Model identifiers in the repository are implementation settings, not a guarantee of current provider availability.
4.1.3 Operational Feasibility
Students use a submission form and a status dashboard. Faculty use an approval queue with request details, remarks and an audit timeline. The workflow follows familiar academic roles, while Excel outputs retain a format that staff can inspect outside the application.
Operational deployment requires agreement on policy limits, role assignment, exception handling, attendance semantics and ownership of student records. The current code is a functional prototype; the authorization and reliability improvements identified in Chapter 8 are prerequisites for broader use.


# SYSTEM REQUIREMENTS SPECIFICATION
CHAPTER 5
SYSTEM REQUIREMENTS SPECIFICATION
5.1 SOFTWARE REQUIREMENTS
Table 5.1 Software requirements declared by the project
| Layer | Technology / requirement |
| Runtime | Python 3.11+; Node.js 18+ as documented in README. |
| Backend | FastAPI 0.111.0; Uvicorn 0.29.0; Pydantic 2.7.1. |
| Orchestration | LangGraph 0.1.1; LangChain 0.2.1 and provider adapters. |
| Persistence | SQLAlchemy 2.0.30; PostgreSQL driver; SQLite for local operation. |
| Frontend | React ^18.3.1; Vite ^5.3.1; Tailwind CSS ^3.4.4; Axios and React Router. |
| Document processing | pytesseract 0.3.10; pdf2image 1.17.0; Pillow 10.3.0; external Tesseract and Poppler. |
| Authentication and passes | python-jose; bcrypt; itsdangerous 2.2.0; qrcode 7.4.2. |
| Workbook generation | openpyxl 3.1.2. |
| Optional integrations | OpenAI or Anthropic provider; Twilio dependency is present but faculty messaging is stubbed. |
5.2 HARDWARE AND EXECUTION ENVIRONMENT
A development computer capable of running Python, Node.js, a modern browser and a local database is sufficient for the mock demonstration. The repository does not specify a measured minimum CPU, memory or storage requirement. Larger PDFs, concurrent OCR tasks and accumulated uploads should be profiled before setting production hardware requirements.
Versions above are taken from requirements.txt and package.json. They describe this source snapshot and are not recommendations to install the newest releases.


# SOFTWARE DESCRIPTION AND QUALITY REQUIREMENTS
SOFTWARE DESCRIPTION AND QUALITY REQUIREMENTS
5.3 SOFTWARE DESCRIPTION
Frontend: React pages implement login, a student dashboard, proof submission, an approver dashboard and the My OD view. Tailwind CSS defines the visual presentation. Axios attaches a stored bearer token to API requests, while React Router controls navigation.
Backend and database: FastAPI handles authentication, uploads, request listing, approvals, notifications, pass generation and audit access. SQLAlchemy models represent the business records and support the configured relational database. Pydantic settings read deployment configuration.
Agent layer: A provider interface selects mock, OpenAI or Anthropic responses. Verification computes a proof hash and requests structured extraction. Policy applies deterministic attendance and quota overrides. Other modules perform database, QR, audit and workbook operations.
5.4 NON-FUNCTIONAL REQUIREMENTS
| Quality goal | Requirement and current position |
| Usability | Provide clear status labels and role-oriented screens; existing pages implement these views. |
| Consistency | Preserve a common request identifier across SQL and Excel outputs; reconciliation and atomic completion require further work. |
| Security | Authenticate users and restrict actions; JWT and role checks exist, but record-level and approval-turn checks need strengthening. |
| Reliability | Avoid duplicate completion effects and recover from partial failures; attendance has a repeat check, while wider retry handling is incomplete. |
| Maintainability | Keep responsibilities in separate modules and expose configuration; current code follows this separation. |
| Performance | Measure response time and throughput on representative documents and user loads; no load benchmark is available. |


# SYSTEM DESIGN
CHAPTER 6
SYSTEM DESIGN
6.1 SYSTEM ARCHITECTURE
Figure 6.1 OD Sync system architecture
The submission graph and the post-approval functions are separate execution stages. The SQL database retains the request between human decisions. The current attendance output is a local database record; an external institutional ERP is outside the implemented integration. [8]


# SYSTEM DESIGN (CONTINUED)
SYSTEM DESIGN (CONTINUED)
6.2 DATA FLOW DIAGRAM
Figure 6.2 Data flow through OD Sync
The student supplies proof and event fields. Processing produces verification and policy results, which are stored with the request. Faculty decisions update its state. Completion produces a local attendance override, signed pass data and updated workbook rows. Status and audit endpoints return the resulting information to the interface.


# SYSTEM DESIGN (CONTINUED)
SYSTEM DESIGN (CONTINUED)
6.3 DATABASE DESIGN
Table 6.1 Database entities in backend/db/models.py
| Entity | Key data and relationships |
| users | Identity, email, password hash, role and department. Referenced by students, decisions, audit events and notifications. |
| students | Unique user_id and roll_number; semester, section, attendance percentage and OD count. |
| od_requests | Student reference, event fields, proof path/hash, category, time fields, team JSON, extraction/policy JSON and workflow state. |
| approvals | Request reference, approver identity and role, action, remarks and action time. |
| audit_log | Request reference, actor identity/role, event name, JSON details, proof hash and timestamp. |
| attendance_overrides | Unique request reference, student, override date, OD_VERIFIED status and faculty-notification flag. |
| qr_passes | Unique request reference and token; student, expiry, revocation flag and creation time. |
| notifications | Recipient user, message, read flag and creation time. |
One user may have one student profile and many OD requests. A request may have multiple decisions and audit events. The attendance override and QR pass each have a unique request reference, supporting one stored record of each type per request.
Team members are stored within a request as JSON. They do not create independent student requests or individual attendance overrides in the current implementation. Time options are captured as request metadata; the attendance agent stores one override date rather than period-by-period entries.


# SYSTEM DESIGN (CONTINUED)
SYSTEM DESIGN (CONTINUED)
6.4 WORKFLOW AND STATE TRANSITIONS
Figure 6.3 Request workflow and state transitions
A faculty rejection sets the request state to rejected and creates a student notification. Policy-ineligible requests enter manual_review. A flagged verification ends the graph after persisting the verification result; it does not automatically assign a manual-review owner. The completed label is written to Excel, while the SQL request remains approved.
The diagram shows the intended normal approval sequence. The API still needs an explicit check that the acting role matches the request’s current approver.


# SYSTEM IMPLEMENTATION
CHAPTER 7
SYSTEM IMPLEMENTATION
7.1 MODULES
OD Sync contains ten agent modules, a submission graph, API routes and five principal frontend pages. Agents 1 and 2 use the configurable LLM interface. Agents 3–10 perform attendance, pass, audit and spreadsheet tasks through ordinary Python functions. This division provides separate responsibilities without implying that every module is an independent reasoning model.
7.2 DOCUMENT VERIFICATION AND POLICY
Agent 1 — Document verification: The module accepts a saved PDF or supported image. PDF pages are rendered at 200 DPI and processed with Tesseract; image files are read with Pillow before OCR. The first 3,000 extracted characters are included in the LLM prompt. The expected response contains student and event information, dates, organizer, confidence, flags and a verified indicator.
The agent calculates SHA-256 over the uploaded file, records the hash and retains a short OCR preview. Invalid JSON produces a flagged response with zero confidence. OCR exceptions produce a diagnostic string, which is still supplied to the provider. The mock provider returns fixed sample event data, so its confidence value is not an empirical quality score.
Agent 2 — Policy and routing: Student attendance, semester OD count, extracted dates and existing approved dates are presented to the provider. The default route is class_advisor → coordinator → hod. Two hard overrides reject eligibility when attendance is below 75% or the OD count is at least five.
The duplicate-date decision currently depends on the provider response; it is not independently enforced as a deterministic overlap rule. Policy success creates a pending_approval state. Ineligible requests are stored with a manual_review state for future exception handling.


# SYSTEM IMPLEMENTATION (CONTINUED)
SYSTEM IMPLEMENTATION (CONTINUED)
7.3 ATTENDANCE OVERRIDE
Agent 3 looks up the approved OD request and checks whether an attendance override already exists. If none exists, it inserts an OD_VERIFIED record using the request’s start date and increments the submitting student’s semester OD count. A repeated call returns already_synced rather than incrementing the count again.
A faculty-notification helper currently prints a message to the console. The notified_faculty flag is then set by the prototype. This flag therefore records completion of the stub, not delivery of an actual email, SMS or push notification. No scheduler or external ERP API call is present in this agent.
7.4 QR PASS AND AUDIT
Agent 4 generates a payload containing the OD identifier, user identifier and expiry. URLSafeTimedSerializer signs the payload with a QR-specific secret and salt. The default lifetime is 24 hours from generation. A QR image encodes JSON containing the token and OD identifier, and the image is returned as base64 data.
The token verifier checks the signature and maximum age. It does not currently query the stored revocation flag or the current approval state. The pass endpoint regenerates a pass when it is read, so the lifetime is renewed by that operation. These lifecycle behaviors require refinement before campus access use.
Audit records store processing events, actor roles, timestamps, JSON details and optional proof hashes. They support traceability but are ordinary database rows: the repository does not implement an immutable ledger, chained hashes or a signature for every audit event.
The existing My OD screen displays approved request details and history. It does not currently render the backend-generated QR image.


# SYSTEM IMPLEMENTATION (CONTINUED)
SYSTEM IMPLEMENTATION (CONTINUED)
7.5 EXCEL AGENTS AND REPORTING
Table 7.1 Excel agent responsibilities
| Agent | Responsibility | Output |
| 5 | Append student OD record | student_od_log.xlsx / Student_ODs |
| 6 | Append advisor OD record | advisor_od_log.xlsx / Advisor_ODs |
| 7 | Append coordinator OD record | coordinator_od_log.xlsx / sheet for student year |
| 8 | Append HOD OD record | hod_od_log.xlsx / HOD_ODs |
| 9 | Update student, advisor and HOD statuses | Matching request rows become Completed after final approval. |
| 10 | Update coordinator status | Matching request rows across year sheets become Completed. |
The shared workbook utility defines fourteen columns: request ID, roll number, student name, year, department, event name, event type, start date, end date, category, time details, team indicator, team members and status. Student year is derived from semester using the ceiling of semester divided by two.
Agents 5–8 run after the policy node and initially append Pending rows. Agents 9 and 10 are called by the post-approval pipeline to update the rows to Completed. The helper locates columns by their headers and matches request identifiers before changing the status.
This design provides familiar administrative exports. It also introduces consistency concerns: policy-ineligible requests can still receive Pending workbook entries, rejection does not update workbook status, and repeated submission-pipeline execution can append duplicate rows. File locking and an idempotent export strategy are appropriate future improvements.


# SYSTEM IMPLEMENTATION (CONTINUED)
SYSTEM IMPLEMENTATION (CONTINUED)
7.6 FRONTEND MODULES
The login screen authenticates users. The student dashboard lists requests and aggregate counts. The proof form collects event, date, category, time and team details. The approver view displays a queue, expandable details and audit events. The My OD page separates the latest approved request from past approved or rejected requests. Notification polling runs every 30 seconds for students.
7.7 API INTERFACES
Table 7.2 Principal API endpoints
| Method and route | Purpose |
| POST /api/auth/login | Authenticate credentials and issue a JWT. |
| GET /api/auth/me | Return current user identity and role. |
| POST /api/submit-proof | Save proof and create a request; schedule submission processing. |
| GET /api/status/{student_id} | List a student’s OD requests. |
| GET /api/requests | List requests for approver roles or administrator. |
| POST /api/approve/{request_id} | Record approval and advance or complete the request. |
| POST /api/reject/{request_id} | Record rejection and notify the student. |
| GET /api/pass/{student_id} | Generate a pass for the latest approved OD. |
| GET /api/pass/verify/{token} | Validate token signature and age. |
| GET /api/audit/{od_request_id} | Return request audit events. |
| GET /api/notifications | Read the current user’s notifications. |
| POST /api/notifications/read | Mark one or all notifications as read. |
The frontend limits selected files to 10 MB. The backend checks extensions but does not currently enforce the same upload-size limit or content-type inspection.


# SYSTEM IMPLEMENTATION (CONTINUED)
SYSTEM IMPLEMENTATION (CONTINUED)
7.8 ALGORITHM AND EXECUTION MODEL
```python
SUBMISSION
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
10. Return the attendance and pass outcomes to the caller.
```
The LangGraph state carries the request ID, proof path, student data, existing dates, extraction and policy results, outputs, error information and a database session. The graph has six processing nodes: verification, policy and four initial Excel writers.
Human decisions occur later through API calls. Attendance, pass generation and final Excel updates run as sequential functions after final approval. The implementation therefore uses a graph for the submission stage rather than one persistent ten-node graph covering the whole lifecycle.


# SYSTEM TESTING AND MAINTENANCE
CHAPTER 8
SYSTEM TESTING AND MAINTENANCE
8.1 UNIT AND BOUNDARY TESTING
A report-specific validation harness executed the application code with a mock LLM, a new SQLite database, synthetic users and proof, and an isolated workbook directory. It left the project’s existing records unchanged. The following seven checks validate selected functions and rule boundaries.
Table 8.1 Executed unit and boundary checks
| ID | Check and observed outcome | Result |
| U01 | Policy boundary accepted: 75% attendance and four used ODs are eligible in mock mode. | PASS |
| U02 | Low attendance blocked: 74.9% is below the configured 75% minimum. | PASS |
| U03 | OD quota enforced: Five used ODs block another request. | PASS |
| U04 | SHA-256 proof hash: File hash matches the independent SHA-256 calculation. | PASS |
| U05 | Attendance idempotence: Repeating the attendance agent does not increment the counter again. | PASS |
| U06 | Valid QR signature: Freshly issued signed token verifies. | PASS |
| U07 | Modified QR signature: Changing the token invalidates its signature. | PASS |
WHITE-BOX AND BLACK-BOX COVERAGE
Function-level checks examine policy overrides, hashing, repeat attendance updates and signature validation. HTTP-level checks in the next section observe status codes and workflow outputs. Together they provide selected white-box and black-box evidence, without constituting exhaustive coverage.
The synthetic proof is accepted by the mock provider’s fixed response. No OCR accuracy, forgery-detection accuracy, provider quality or model confidence calibration was measured.


# SYSTEM TESTING AND MAINTENANCE (CONTINUED)
SYSTEM TESTING AND MAINTENANCE (CONTINUED)
8.2 INTEGRATION AND FUNCTIONAL TESTING
Table 8.2 Executed integration checks
| ID | Check and observed outcome | Result |
| I01 | Login: Synthetic account receives a bearer token. | PASS |
| I02 | Incorrect password: Invalid credentials return HTTP 401. | PASS |
| I03 | Submission and graph: Synthetic PDF reaches the advisor queue with the mock LLM. | PASS |
| I04 | Student request ownership: A student cannot read another student request list. | PASS |
| I05 | Normal approval sequence: Advisor, coordinator and HOD calls complete in the intended order. | PASS |
| I06 | Attendance and QR outputs: Final approval creates one local override and a signed pass. | PASS |
| I07 | Excel completion updates: All four isolated workbooks contain the request marked Completed. | PASS |
| I08 | Approval notifications: Three in-app notifications record approval progress. | PASS |
| I09 | Unsupported extension: An .exe upload returns HTTP 400. | PASS |
| I10 | Audit events recorded: Verification, policy, decisions, attendance and pass events are recorded. | PASS |
8.3 SYSTEM AND INTERFACE OBSERVATION
Six screenshots were captured from the unchanged React interface using synthetic API fixtures. Login, dashboard, submission, approval and My OD views rendered without JavaScript page errors during that capture. These screenshots illustrate the interface; they are not a full browser-to-database acceptance test.
8.4 RESULT SUMMARY
17 of 17 targeted checks passed. This result applies to the stated local mock configuration. Live provider calls, real OCR quality, concurrency, load, expiry boundary timing and external integrations were not validated.


# SYSTEM TESTING AND MAINTENANCE (CONTINUED)
SYSTEM TESTING AND MAINTENANCE (CONTINUED)
8.5 MAINTENANCE
Maintenance should include database and upload backups, controlled schema migrations, dependency review, secret rotation, monitoring of failed processing and reconciliation of workbook exports with SQL records. OCR and provider failures should be logged without exposing student documents or credentials. Recovery should resume a known request state rather than silently repeat all side effects.
8.6 CURRENT IMPLEMENTATION LIMITATIONS
| Area | Observation from the reviewed source |
| Approval enforcement | The API accepts permitted faculty roles but does not verify that the caller matches current_approver_role; strict ordering and departmental ownership need enforcement. |
| Access and uploads | Audit lookup lacks request ownership checks. Uploaded files are mounted as static content. Filename handling, authenticated file access and backend size/content checks need hardening. |
| Document and policy quality | Mock extraction is fixed; OCR errors still reach the provider. Duplicate-date and date-range validation are incomplete. LLM output requires stronger schema validation. |
| Attendance and team semantics | Only the submitting student receives one override at the start date. Period-wise, multi-day and member-specific attendance updates are not implemented. |
| QR and audit guarantees | Pass reads regenerate tokens; verification ignores revocation state. Audit rows are not cryptographically immutable. The frontend does not display the QR image. |
| Workflow recovery | Background work uses the request session, with separate commits and no durable job queue. Flagged/manual-review routing and recovery from partial completion need development. |
| Workbook consistency | Exports lack locking and duplicate prevention; rejected or ineligible requests can retain misleading Pending workbook status. |
These findings qualify the prototype’s current scope and guide future work; the report does not modify the application implementation.


# FUTURE ENHANCEMENT AND CONCLUSION
CHAPTER 9
FUTURE ENHANCEMENT AND CONCLUSION
9.1 FUTURE ENHANCEMENT
Institutional integration: Connect approved requests to the college’s attendance service with explicit period, date-range and team-member semantics. Add real faculty notifications and delivery receipts, and schedule updates only after confirming the institution’s timing rules.
Workflow reliability: Introduce durable jobs, independent database sessions, transactional completion and safe retries. Add an exception queue for flagged and manual-review requests. Treat the database as the source of truth and generate consistent workbook exports from it.
Security and verification: Enforce approver order, role ownership and request-level access. Validate uploaded content and document dates, inspect LLM output with a strict schema, and implement deterministic duplicate detection. Complete token revocation and expiry checks and protect audit records against unauthorized modification.
Evaluation and experience: Test real, consented proof samples with a documented evaluation set. Measure extraction accuracy, false acceptance and workflow latency. Add an actual QR display and verification interface, clearer status recovery, accessible layouts and mobile-focused usability testing.
9.2 CONCLUSION
OD Sync demonstrates an integrated approach to digital On-Duty management. Its ten specialized modules connect proof submission, policy checks, faculty review, local attendance overrides, signed passes, audit events and Excel records. React and FastAPI provide the user and service layers, while SQLAlchemy and LangGraph organize persistence and submission processing.
The 17 successful local checks support the selected workflow behaviors documented in this report. The project provides a practical foundation for further institutional development, with production authorization, reliable processing and real attendance integration remaining the next priorities.


# APPENDIX A — SOURCE CODE
APPENDIX A — SOURCE CODE
A.1.1 POLICY AND SUBMISSION GRAPH
Selected excerpts from the project source. Unrelated lines are omitted; these excerpts are not standalone programs.
```python
# backend/agents/agent2_policy.py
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
```
```python
# backend/agents/pipeline.py (selected graph construction)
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
```


# APPENDIX A — SOURCE CODE (CONTINUED)
APPENDIX A — SOURCE CODE (CONTINUED)
A.1.2 ATTENDANCE AND SIGNED TOKEN GENERATION
Selected excerpts from agent3_attendance.py and agent4_pass.py; formatting is adjusted for the page.
```python
# Check for an existing attendance override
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
```
```python
# Signed QR payload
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
```
The unique request reference and the existing-record check prevent repeated attendance counting in the tested sequential case. Token verification covers signature and age; stored revocation and event-date validity require additional application checks.


# APPENDIX A — SCREENSHOTS
APPENDIX A — SCREENSHOTS
Actual project interface rendered with synthetic demonstration data. Screen text reflects the current application and may include features whose limitations are explained in Chapters 7 and 8.
Figure A.2.1 Login page
Figure A.2.2 Student dashboard
The login’s “4 AI Agents” wording refers to the original core workflow; the source now contains ten modules. Audit immutability and QR download wording are not treated as verified capabilities in this report.


# APPENDIX A — SCREENSHOTS (CONTINUED)
APPENDIX A — SCREENSHOTS (CONTINUED)
The two captures show different scroll positions of the existing submission form. Demonstration data is illustrative and does not represent a real student request.
Figure A.2.3 OD submission: event details
Figure A.2.4 OD submission: proof upload
The form accepts event dates, category, time options, team details and evidence. The pipeline animation is a frontend presentation; it is not a live stream of backend agent progress.


# APPENDIX A — SCREENSHOTS (CONTINUED)
APPENDIX A — SCREENSHOTS (CONTINUED)
Actual approver and student views, using synthetic request fixtures for report illustration.
Figure A.2.5 Advisor approval queue
Figure A.2.6 My OD: approved request details
The My OD screen displays the latest approved request. Its “live” label does not currently enforce event-date or QR-expiry validity.


# REFERENCES
REFERENCES
[1] Tesseract OCR. Tesseract User Manual. Official project documentation. Accessed 15 November 2026.https://tesseract-ocr.github.io/tessdoc/
[2] LangChain. LangGraph Overview. Official project documentation. Accessed 15 November 2026.https://docs.langchain.com/oss/python/langgraph/overview
[3] FastAPI. FastAPI Documentation. Official project documentation. Accessed 15 November 2026.https://fastapi.tiangolo.com/
[4] SQLAlchemy. ORM Quick Start — SQLAlchemy 2.0 Documentation. Official project documentation. Accessed 15 November 2026.https://docs.sqlalchemy.org/en/20/orm/quickstart.html
[5] React. Quick Start. Official project documentation. Accessed 15 November 2026.https://react.dev/learn
[6] Pallets. Signing With Timestamps — ItsDangerous Documentation. Official project documentation. Accessed 15 November 2026.https://itsdangerous.palletsprojects.com/en/stable/timed/
[7] openpyxl. Tutorial — openpyxl Documentation. Official project documentation. Accessed 15 November 2026.https://openpyxl.readthedocs.io/en/stable/tutorial.html
[8] OD Sync / Agentverse project source. Local source reviewed on 15 November 2026: README.md; backend/agents; backend/api; backend/db/models.py; backend/core; frontend/src; backend/requirements.txt; frontend/package.json. Implementation descriptions are based on code where it differs from the README.
[9] Siva Barath ML Report Final.pdf. User-supplied academic report used as the reference for chapter order, academic presentation, institutional statements and cover emblems. Its project-specific content and results have not been reused as OD Sync findings.
[10] OD Sync report validation artifacts. reports/validate_project.py; reports/validation_results.json; reports/capture_screens.mjs; reports/screenshot_results.json. Seventeen checks executed with mock responses, isolated storage and synthetic records; six interface captures.
Online documentation supports conceptual background. Dependency versions and implementation behavior are taken from the local project, rather than inferred from the current documentation releases.
