# OD Sync: Complete Project Details

**Project title:** Autonomous On-Duty Regulation and Attendance Synchronization System  
**Short name:** OD Sync  
**Source workspace:** Agentverse  
**Prepared:** 19 November 2026  
**Purpose:** Reference content for a project report, presentation and viva.

This document describes the available implementation and existing validation records. The current local configuration uses a mock language-model provider. External model integrations exist in code, but their live operation and extraction quality have not been established by the recorded tests. Proposed enhancements are identified separately.

## 1. Project overview

OD Sync is a web application for managing college On-Duty (OD) requests. Students submit event details and supporting documents, faculty review requests, and final approval triggers local attendance records, signed QR passes and spreadsheet updates.

The project combines a React interface, a Python FastAPI backend, relational storage, a LangGraph submission workflow and ten specialized processing modules called agents. Two modules use a configurable language-model interface; the remaining modules perform programmed database, pass, audit and spreadsheet operations.

Its present classification is a full-stack workflow automation prototype with OCR and optional pretrained language-model integration. It does not include a model trained on a project-specific dataset. Human faculty members retain approval responsibility.

## 2. Abstract

On-Duty permission allows students to attend approved academic, technical and extracurricular events while maintaining the relevant attendance entitlement. A manual process can require repeated document submission, separate faculty approvals and later attendance corrections. These disconnected activities make request tracking and record reconciliation difficult.

OD Sync integrates these activities within a web application. Students upload proof documents and provide event information. A submission workflow attempts text extraction, requests structured document interpretation through a configurable language-model interface, applies eligibility rules and creates role-specific spreadsheet records. Faculty members review requests through an approval interface. Final approval creates a local attendance override, generates a signed QR pass and updates spreadsheet completion statuses. Audit events and in-app notifications provide visibility into the process.

The implementation uses React, Vite and Tailwind CSS for the frontend; FastAPI and SQLAlchemy for backend services and persistence; LangGraph for submission orchestration; and Tesseract integration for OCR. The model interface supports a deterministic mock provider and external OpenAI or Anthropic calls. Existing validation records show 17 successful targeted checks using mock responses, synthetic records and isolated SQLite storage. These results support selected application behaviors; they do not measure document authenticity, OCR quality or live model accuracy. Institutional ERP integration, stronger authorization, reliable background processing and evaluated AI extraction are future work.

**Keywords:** On-Duty management, attendance records, workflow automation, OCR, language models, LangGraph, human approval, QR passes, Excel reporting.

## 3. Problem statement and motivation

The project addresses a manual-process scenario in which event proof, faculty decisions and attendance corrections are maintained separately. This baseline is a design assumption, not a measured survey of the institution.

| Problem | Project response |
| --- | --- |
| Repeated entry of student and event information | Store one request with associated proof and processing results. |
| Unclear approval progress | Show the request status and current approver role. |
| Separate attendance correction | Create a local OD attendance override after final approval. |
| Different records held by different faculty roles | Generate student, advisor, coordinator and HOD workbook records. |
| Difficult reconstruction of decisions | Store approval actions and timestamped audit events. |
| Manual reading of supporting documents | Provide an OCR and language-model extraction path. |

## 4. Objectives and scope

The objectives are to digitize OD submission, centralize request information, assist document interpretation, apply attendance and quota rules, support faculty review, record approved OD attendance locally, produce signed passes and maintain administrative records.

Implemented inputs include internal or external OD category, event dates, full-day/half-day/custom time options and team-member details. These fields describe the request. Team-member details do not create separate requests or attendance updates for every member, and time options do not yet produce period-wise attendance entries.

The current scope is a local application prototype. A live college ERP connection, automatic period scheduling, a trained institutional ML model and a completed production deployment are outside the demonstrated scope.

## 5. Users and principal features

| User role | Application responsibility |
| --- | --- |
| Student | Submit proof, enter event details, view requests, read notifications and view approved OD information. |
| Class advisor | Review requests, record decisions and forward approvals. |
| Coordinator | Review the next stage and maintain coordinator records. |
| Head of Department | Perform the intended final approval stage. |
| Administrator | View requests across the application through the implemented admin listing. |

Principal features include login, role checks, a student dashboard, proof submission, an approval queue, status history, in-app notifications, local attendance overrides, backend QR generation, audit events and four Excel workbooks. The existing My OD screen shows approved request details; it does not currently render the generated QR image.

## 6. Technology stack and software used

Versions below are declarations in the repository manifests, not claims about the newest release or the exact version installed on every machine. A caret in frontend declarations permits compatible version resolution.

| Layer or purpose | Technology recorded in the project | Use |
| --- | --- | --- |
| Programming languages | Python, JavaScript/JSX, HTML and CSS | Backend logic and browser interface. |
| User interface | React ^18.3.1, React DOM ^18.3.1 | Component-based pages and state. |
| Frontend build tools | Vite ^5.3.1, React plugin ^4.3.1 | Local development and production asset builds. |
| Styling | Tailwind CSS ^3.4.4, PostCSS, Autoprefixer | Layout, styling and CSS processing. |
| Navigation | React Router DOM ^6.23.1 | Page routing. |
| Browser HTTP client | Axios ^1.7.2 | Calls to the backend API. |
| Interface helpers | React Dropzone, React Hot Toast, Lucide React, date-fns, clsx | Upload interaction, feedback, icons and formatting. |
| Backend framework | FastAPI 0.111.0 | HTTP endpoints and request handling. |
| Backend server | Uvicorn 0.29.0 | Serve the FastAPI application. |
| Data validation/configuration | Pydantic 2.7.1, pydantic-settings 2.2.1, python-dotenv | Schemas and environment-based settings. |
| Database access | SQLAlchemy 2.0.30 | Relational models and database sessions. |
| Database options | SQLite and PostgreSQL configuration support | Local persistence; SQLite was used in recorded validation. |
| Database support packages | psycopg2-binary 2.9.9, Alembic 1.13.1 | PostgreSQL connectivity and migration tooling dependencies. |
| Submission orchestration | LangGraph 0.1.1 | Nodes, shared state and conditional routing. |
| Language-model adapters | LangChain 0.2.1, langchain-openai 0.1.8, langchain-anthropic 0.1.15 | External provider calls. |
| OCR interface | pytesseract 0.3.10 with an external Tesseract installation | Convert document images into text. |
| PDF/image preparation | pdf2image 1.17.0, external Poppler utilities, Pillow 10.3.0 | Render PDF pages and open images. |
| Authentication | python-jose 3.3.0 and bcrypt | JWT tokens and password hashing. |
| QR generation/signing | qrcode 7.4.2, itsdangerous 2.2.0 | QR image creation and timestamped signed tokens. |
| Spreadsheet output | openpyxl 3.1.2 | Write and update Excel workbooks. |
| Upload handling | python-multipart, aiofiles 23.2.1 | Multipart forms and asynchronous file writes. |
| Validation/report tooling | HTTPX, Playwright, ReportLab, PyMuPDF | API checks, interface captures, report generation and PDF inspection. |
| Messaging dependency | Twilio 9.1.0 | Listed dependency; live SMS delivery is not implemented in the reviewed flow. |

The README lists Python 3.11+ and Node.js 18+ as development prerequisites. Node.js and npm support the frontend toolchain; Python and pip support the backend. A browser is needed to use the interface. An editor such as VS Code is optional tooling rather than a runtime dependency.

Tesseract and Poppler must be installed separately for the document-processing path. A live model provider requires an appropriate account, credentials, network access and a supported model identifier. The existing model identifiers require verification before live use. No measured minimum RAM, CPU, storage requirement or GPU requirement has been established. No local language-model training is performed.

## 7. Models, their use and current status

| Provider setting | Model or behavior in source | Intended use | Demonstrated status |
| --- | --- | --- | --- |
| mock | Fixed JSON sample responses | Exercise the application workflow without a model API call. | Current local configuration and recorded validation mode. |
| openai | GPT-4o; identifier gpt-4o | Extract document fields and assist eligibility/routing assessment. | Integration code exists; live behavior was not validated in the report. |
| anthropic | Claude 3.5 Sonnet; identifier claude-3-5-sonnet-20241022 | Alternative provider for the same tasks. | Integration code exists; live behavior was not validated in the report. |

The selected provider supplies responses for both model-using modules. The code does not run GPT and Claude together or compare their outputs. Model names above describe the repository; they are not a statement that those identifiers remain available from the providers.

**Document interpretation:** OCR first produces text. Agent 1 sends up to the first 3,000 extracted characters and the filename to the selected provider. The requested JSON includes student name, event name, event type, start/end dates, location, organizer, confidence, flags and a verified indicator. The current integration sends text rather than directly sending the uploaded image to a vision model.

**Policy assistance:** Agent 2 sends attendance, semester OD count, extracted event information and existing approved dates. It requests eligibility, individual rule outcomes, duplicate status, an approval route and notes. Python rules then force ineligibility if attendance is below 75% or five ODs have already been used.

**Meaning of pretrained:** The external provider has already trained the model. This project would use that model for inference through an API. It contains no language-model training or fine-tuning pipeline, and its prompts do not train the model.

**Meaning of mock:** The response is supplied by ordinary Python code. For document prompts, the sample contains an event such as Smart India Hackathon 2024 and a fixed confidence of 0.92. That number is not measured 92% accuracy. The mock does not understand or validate the uploaded document. The verification function still attempts OCR, but mock output does not depend meaningfully on the extracted content.

An LLM-generated verified flag is a processing result, not proof that a document is genuine. A file hash identifies file bytes; it does not establish who issued the document. Strong authenticity claims require additional evidence and evaluation.

## 8. System architecture

The browser sends requests to FastAPI. FastAPI authenticates users, stores data through SQLAlchemy and invokes processing functions. LangGraph organizes the submission stage. Database records preserve request state between submission and later faculty decisions. OCR, provider adapters, workbook writers and pass-generation functions form supporting services.

| Processing stage | Main sequence |
| --- | --- |
| Submission | Student form -> FastAPI -> saved proof and request -> verification -> policy -> four Excel writers. |
| Faculty review | Class advisor -> coordinator -> HOD, through separate approval API calls. |
| Finalization | Final approval -> local attendance override -> signed QR pass -> Excel completion updates. |
| Visibility | Request records, audit events and in-app notifications -> role-specific interface views. |

The source contains ten agent modules, but the compiled submission graph contains six nodes: verification, policy and four Excel writers. Attendance, pass generation and two completion-update agents run as sequential functions after approval. Human review is handled by application state and API calls, without a persistent LangGraph approval checkpoint.

## 9. Agent/module responsibilities

| Agent | Responsibility | Uses the LLM interface? |
| --- | --- | --- |
| 1. Document verification | Attempt OCR, hash proof and request structured extraction/flags. | Yes; currently receives mock responses. |
| 2. Policy and routing | Request eligibility/routing output and enforce attendance/quota limits. | Yes; currently receives mock responses. |
| 3. Attendance override | Create a local OD_VERIFIED entry and increment the submitting student's OD count once. | No. |
| 4. Pass and audit | Generate signed QR tokens/images and store audit events. | No. |
| 5. Student Excel | Append the request to the student workbook. | No. |
| 6. Advisor Excel | Append the request to the advisor workbook. | No. |
| 7. Coordinator Excel | Append the request to the relevant student-year worksheet. | No. |
| 8. HOD Excel | Append the request to the HOD workbook. | No. |
| 9. Student/advisor/HOD completion | Update matching records in those three workbooks. | No. |
| 10. Coordinator completion | Update matching coordinator workbook records. | No. |

Here, agent is the repository's name for a specialized module. Ten modules do not mean ten trained models or ten autonomous reasoning systems.

## 10. Methodology

The implementation follows a modular workflow methodology combining document processing, optional model inference, deterministic policy checks and human approval. This describes the implemented processing method, not an unrecorded claim that a particular development lifecycle such as Agile or Waterfall was followed.

1. **Authenticate the user.** Check login credentials and issue a JWT. Protected endpoints identify the current user and apply role checks.
2. **Collect request data.** Accept event information, dates, OD category, time options, team information and a PDF or supported image.
3. **Create the request.** Save the proof, insert a request with submitted status and load attendance, OD count and existing approved dates.
4. **Start submission processing.** Schedule the submission graph through a FastAPI background task.
5. **Prepare document text.** Render PDF pages at 200 DPI and run OCR, or run OCR on an image. Calculate the uploaded file's SHA-256 hash.
6. **Interpret document text.** Request structured JSON from the selected provider, parse it, store the result and create an audit event. Invalid JSON produces a flagged extraction result. A failed or unverified result ends the graph at this stage.
7. **Assess eligibility.** Request policy output, then enforce the 75% attendance and five-OD limits. Store eligible requests as pending_approval; policy-ineligible requests enter manual_review.
8. **Create workbook entries.** Write initial student, advisor, coordinator and HOD records. The current implementation can write Pending rows even for a policy-ineligible request.
9. **Collect faculty decisions.** Record approvals or rejection, remarks and audit events. The intended route is advisor, coordinator and HOD. Student notifications reflect progress.
10. **Finalize an approved request.** Create an attendance override for the submitting student and request start date if one does not already exist. Increment the OD count only when creating that override.
11. **Produce outputs.** Generate a signed QR pass and update matching workbook rows to Completed. The SQL request status remains approved.
12. **Expose results.** Provide status, decisions and notification information through the user interface and APIs.

Duplicate-date and date-range validation are incomplete. The approval API also needs a check that the acting faculty role matches the request's current approver. The intended route therefore describes the normal flow, not a fully enforced authorization guarantee.

## 11. Data, inputs and outputs

| Category | Information |
| --- | --- |
| Student input | Event name/type, start/end dates, OD category, time details, team details and proof file. |
| Existing student data | Identity, roll number, semester, department, attendance percentage and OD count. |
| Accepted proof extensions | PDF, PNG, JPG, JPEG and WEBP. |
| Extracted/model output | Event/student fields, flags, confidence, verification indicator and policy JSON. |
| Workflow output | Request status, current approver, decisions, remarks and notifications. |
| Administrative output | Local attendance override, signed pass, audit rows and four Excel workbooks. |

The project does not contain a documented ML training dataset or train/validation/test split. Existing tests use synthetic users and proof with fixed model responses. These are workflow fixtures, not evidence of learned classification or document-authenticity performance.

The frontend applies a 10 MB file-selection limit. The backend checks file extensions but does not independently enforce equivalent size and content checks.

## 12. Database design

| Table | Main contents |
| --- | --- |
| users | Name, email, password hash, role, phone and department. |
| students | User reference, roll number, section, semester, attendance percentage and OD count. |
| od_requests | Student/event/proof details, team/time fields, model outputs, status and current approver. |
| approvals | Request, approver identity/role, action, remarks and action time. |
| audit_log | Request, actor, event, details, proof hash and timestamp. |
| attendance_overrides | Request/student references, override date, OD_VERIFIED status and notification flag. |
| qr_passes | Request/student references, signed token, expiry and revocation flag. |
| notifications | Recipient, message, read status and timestamp. |

A user can have a student profile and multiple requests. Each request can have multiple approval and audit entries. Attendance overrides and QR passes each have a unique request reference. Team members are stored as JSON within the submitting student's request.

## 13. Interfaces and API endpoints

Principal screens are login, student dashboard, proof submission, faculty approval queue and My OD. Student notification polling runs every 30 seconds.

| Method and endpoint | Purpose |
| --- | --- |
| POST /api/auth/login | Authenticate and return a bearer token. |
| GET /api/auth/me | Return the current user's identity and role. |
| POST /api/submit-proof | Save proof and schedule request processing. |
| GET /api/status/{student_id} | List a student's requests. |
| GET /api/requests | List requests for faculty/admin views. |
| POST /api/approve/{request_id} | Record approval and advance or finalize. |
| POST /api/reject/{request_id} | Record rejection and notify the student. |
| GET /api/pass/{student_id} | Generate a pass for the latest approved request. |
| GET /api/pass/verify/{token} | Check the token's signature and age. |
| GET /api/audit/{od_request_id} | Return stored audit events. |
| GET /api/notifications | List the current user's notifications. |
| POST /api/notifications/read | Mark one or all notifications as read. |

The development API exposes interactive documentation at /docs and a health endpoint at /health.

## 14. Security and record-handling mechanisms

Implemented mechanisms include bcrypt password hashing, JWT authentication, selected role/ownership checks, SHA-256 proof hashing and timestamped signed QR tokens. The configured QR lifetime defaults to 24 hours from generation. Stored audit events support traceability.

These mechanisms have specific boundaries. QR verification checks token signature and age but does not consult the stored revocation flag or current request approval state. Fetching a pass regenerates it. Audit entries are ordinary database rows, without a cryptographically immutable ledger. A proof hash does not itself prevent duplicate submissions. Uploaded files are currently exposed through a static mount and need authenticated access before institutional use.

## 15. Testing and available results

The existing validation artifact reports **17 of 17 targeted checks passed** with a mock LLM, isolated SQLite database, synthetic records and isolated Excel files. These are previously recorded results; application tests were not rerun for this documentation update.

| Test group | Recorded coverage |
| --- | --- |
| Policy boundaries | 75% attendance/four prior ODs accepted; 74.9% attendance blocked; five prior ODs blocked. |
| Proof hashing | SHA-256 output matches an independently calculated hash. |
| Repeat attendance processing | A repeated call does not increment the OD count again. |
| QR signatures | Fresh token accepted; modified token rejected. |
| Authentication | Valid login succeeds; an incorrect password returns HTTP 401. |
| Submission/access | Synthetic proof reaches the advisor queue; another student's request list is blocked. |
| Approval/output integration | Normal three-stage approval creates attendance/pass outputs and completed workbook records. |
| Notifications/uploads/audit | Approval notifications recorded; EXE extension rejected; expected audit events recorded. |

Six existing interface captures used synthetic API fixtures and reported no JavaScript page errors. They illustrate the interface; they are not a complete browser-to-database acceptance test.

No measured OCR accuracy, extraction precision/recall, document-forgery detection, confidence calibration, live provider quality, load capacity or time saving is available. Passing workflow checks is not equivalent to 100% model accuracy.

## 16. Benefits and project contribution

The main contribution is integration of the OD lifecycle: submission, document-processing hooks, explicit policy rules, human decisions, local attendance records and administrative outputs. The module boundaries make responsibilities easier to explain and extend.

The design can reduce repeated data entry, improve request visibility and make decisions easier to trace. These are intended benefits supported by the feature design; their size has not been established through a comparative user study. The work demonstrates web development, API design, relational modeling, workflow orchestration and AI integration concepts.

## 17. Current limitations

| Area | Limitation |
| --- | --- |
| Model use | Current responses are mocked; live extraction and model quality are unvalidated. |
| Document processing | OCR failures become diagnostic text passed to the provider; output schema checks and authenticity assessment need improvement. |
| Eligibility | Duplicate/date-overlap rules are incomplete; manual-review handling needs a usable exception queue. |
| Approval authorization | Current-stage and departmental ownership checks are incomplete. |
| Attendance | One local start-date override for the submitting student; no live ERP, multi-day, period-wise or team-wide sync. |
| Faculty messaging | Faculty notification prints to the console; a stored notification flag does not prove message delivery. |
| QR experience | No QR image in the current frontend; pass reads regenerate tokens and revocation is not checked. |
| File and audit access | Private file access, upload validation and request-level audit authorization need improvement. |
| Background processing | No durable job queue/checkpoint; partial completion and retries need deliberate handling. |
| Excel consistency | No locking/duplicate prevention; rejected or ineligible requests can retain Pending entries. |

## 18. Future enhancements

| Enhancement | Proposed work and expected purpose |
| --- | --- |
| Evaluated live AI extraction | Select a supported provider/model, validate structured outputs and evaluate fields against labelled documents. |
| Trainable ML component | Add event-category classification using labelled document text, a baseline model and a held-out test set. |
| Better proof assessment | Add issuer verification, deterministic date/name checks and evaluated review flags rather than trusting an LLM verified flag. |
| College ERP integration | Update the actual attendance service with explicit multi-day, period and team-member rules. |
| Reliable faculty messaging | Implement email/SMS/push delivery, retries and delivery status. |
| Stronger review workflow | Enforce the current approver and department, and provide a queue for exceptions and flagged documents. |
| Reliable background work | Add durable jobs, independent database sessions, safe retries and partial-failure recovery. |
| Consistent exports | Generate workbooks from authoritative database state with duplicate prevention and appropriate locking. |
| Complete QR lifecycle | Display/scan QR images, check revocation/current approval, and control renewal and expiry. |
| Safer access and uploads | Protect documents, check request ownership, enforce server-side size/content limits and improve filename handling. |
| Better user experience | Improve mobile layouts, accessibility, error recovery, filters and meaningful request analytics. |
| Operational readiness | Add deployment configuration, monitoring, backups and measured concurrency/load validation. |

These items are proposed work, not current features or completed experiments.

## 19. How to extend it into an evaluated ML project

A suitable bounded extension is **event-category classification from document text**. For example, the system could learn to classify an invitation as hackathon, sports, industrial visit, paper presentation or other. Class labels should match a documented project taxonomy.

The proposed method is to collect appropriately authorized documents, annotate their categories, extract text, and split the data before model selection. Related copies or templates from the same event should not leak across training and test sets. A simple text-feature/classifier baseline can be compared with another approach. Report class counts, the split strategy, macro-F1, per-class precision/recall and a confusion matrix on unseen documents. Use separate validation data for tuning and reserve the test set for final evaluation.

Integrate the classifier into submission as a suggested category that the user or faculty can review. Keep mandatory attendance and OD-quota rules as explicit policy logic. This enhancement would demonstrate data preparation, training, evaluation and integration without pretending to learn rules that the institution has already specified.

A pretrained-model-only route is also possible: enable real document extraction, build a labelled evaluation set, measure field-level correctness and missing/incorrect outputs, and explain that the contribution is applied model integration and evaluation. Whether that satisfies an ML course depends on its assessment requirements.

## 20. Presentation and viva wording

**Short introduction:** "OD Sync is a web-based system for managing student On-Duty requests. It connects proof submission, eligibility checks, faculty approval, local attendance updates, signed passes and Excel records in one workflow."

**What AI is used?** "The code supports pretrained language models for interpreting OCR text and assisting policy assessment. The current demonstration uses fixed mock responses; real model performance has not yet been evaluated."

**Did you train a model?** "No project-specific model was trained in the current implementation. The external integration uses pretrained models for inference. A trained event classifier is a possible extension."

**Why ten agents?** "The ten modules separate responsibilities. Two use the model interface; eight handle programmed attendance, pass, audit and spreadsheet work."

**How does approval work?** "The intended flow is class advisor, coordinator and HOD. Final approval invokes local attendance and pass functions. Stronger enforcement of the current approver is future work."

**What results can you claim?** "The existing report records 17 successful targeted workflow checks in mock mode. It does not report ML accuracy or prove document authenticity."

**What is the main achievement?** "Integrating the OD request lifecycle across student and faculty interfaces, processing modules, database records and administrative outputs."

## 21. Project source references

These local files support the implementation facts in this document:

- Project description and development setup: [README](../README.md).
- Dependency declarations: [backend requirements](../backend/requirements.txt) and [frontend package manifest](../frontend/package.json).
- Model names, provider selection and mock behavior: [LLM interface](../backend/agents/llm_interface.py).
- Document processing and policy: [Agent 1](../backend/agents/agent1_verification.py) and [Agent 2](../backend/agents/agent2_policy.py).
- Submission graph and post-approval calls: [pipeline](../backend/agents/pipeline.py).
- Attendance and pass behavior: [Agent 3](../backend/agents/agent3_attendance.py) and [Agent 4](../backend/agents/agent4_pass.py).
- Request handling and pass endpoints: [OD API](../backend/api/od.py) and [pass API](../backend/api/pass_routes.py).
- Storage and authentication: [database models](../backend/db/models.py) and [security helpers](../backend/core/security.py).
- Existing results: [validation results](validation_results.json) and [interface capture results](screenshot_results.json).
- Existing academic report: [project report PDF](OD_Sync_Project_Report.pdf) and [report source](OD_Sync_Report_Source.md).

When a high-level description or comment differs from executable behavior, this write-up follows the reviewed implementation. It does not assume that calling a module an agent, storing a confidence value or listing a package proves a trained or evaluated ML system.
