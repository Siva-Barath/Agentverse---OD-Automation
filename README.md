# Autonomous OD Regulation & Attendance Synchronization System

A full-stack, multi-agent AI system that eliminates manual On-Duty (OD) approval friction in college academic operations.

---

## Architecture

```
Student Upload → Agent 1 (Verify) → Agent 2 (Policy) → Human Approvals → Agent 3 (Sync DB) → Agent 4 (QR Pass)
```

### 4 Cooperating LangGraph Agents

| Agent | Role | Tech |
|-------|------|------|
| **Agent 1** — Document & Verification | OCR + LLM extracts event details, flags discrepancies | GPT-4o / Claude / Mock |
| **Agent 2** — Policy & Routing | Checks attendance %, OD count, dispatches approval chain | LangGraph node |
| **Agent 3** — Attendance Override | Writes `OD_VERIFIED` to DB before Period 1 | SQLAlchemy + PostgreSQL |
| **Agent 4** — Pass & Audit | Generates signed QR pass, writes immutable audit log | itsdangerous + qrcode |

---

## Project Structure

```
Agentverse/
├── backend/
│   ├── agents/
│   │   ├── agent1_verification.py   # OCR + LLM document parser
│   │   ├── agent2_policy.py         # Eligibility & routing logic
│   │   ├── agent3_attendance.py     # ERP attendance sync
│   │   ├── agent4_pass.py           # QR pass + audit log
│   │   ├── pipeline.py              # LangGraph graph wiring
│   │   └── llm_interface.py         # Pluggable LLM (mock/openai/anthropic)
│   ├── api/
│   │   ├── auth.py                  # JWT login/me
│   │   ├── od.py                    # submit-proof, approve, reject, status
│   │   └── pass_routes.py           # QR pass + audit endpoints
│   ├── core/
│   │   ├── config.py                # Pydantic settings
│   │   └── security.py              # JWT + RBAC
│   ├── db/
│   │   ├── database.py              # SQLAlchemy engine
│   │   ├── models.py                # All ORM models
│   │   └── seed.py                  # Demo data seeder
│   ├── main.py                      # FastAPI app entry
│   └── requirements.txt
└── frontend/
    └── src/
        ├── pages/
        │   ├── LoginPage.jsx
        │   ├── StudentDashboard.jsx
        │   ├── SubmitProof.jsx
        │   ├── PassPage.jsx
        │   └── ApproverDashboard.jsx
        ├── components/
        │   ├── Layout.jsx
        │   └── StatusBadge.jsx
        ├── hooks/useAuth.jsx
        ├── lib/api.js
        └── App.jsx
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL (or use SQLite by changing `DATABASE_URL`)

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env — set DATABASE_URL at minimum

# Seed demo data
python db/seed.py

# Start API server
uvicorn main:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend available at: http://localhost:5173

---

## Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Student | alice@college.edu | password123 |
| Student | bob@college.edu | password123 |
| Class Advisor | priya@college.edu | password123 |
| Coordinator | rajan@college.edu | password123 |
| HOD | meena@college.edu | password123 |
| Admin | admin@college.edu | password123 |

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/login` | — | Get JWT token |
| GET | `/api/auth/me` | Any | Current user info |
| POST | `/api/submit-proof` | student | Upload OD proof, triggers pipeline |
| GET | `/api/status/{student_id}` | Any | List student's OD requests |
| GET | `/api/requests` | Approver | List pending requests |
| POST | `/api/approve/{id}` | Approver | Approve a request |
| POST | `/api/reject/{id}` | Approver | Reject a request |
| GET | `/api/pass/{student_id}` | Any | Get QR pass |
| GET | `/api/pass/verify/{token}` | — | Verify QR token |
| GET | `/api/audit/{od_id}` | Any | Get audit trail |

---

## LLM Configuration

Set `LLM_PROVIDER` in `.env`:

```env
# Use mock (no API key needed — default)
LLM_PROVIDER=mock

# Use OpenAI GPT-4o
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...

# Use Anthropic Claude 3.5 Sonnet
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
```

The mock provider returns deterministic plausible responses so the full pipeline runs without any API keys.

---

## Database Schema

```
users           → id, name, email, role, department
students        → user_id, roll_number, attendance_percentage, od_count_this_semester
od_requests     → student_user_id, event details, extraction_result (JSON), policy_check_result (JSON), status
approvals       → od_request_id, approver_id, action, remarks, actioned_at
audit_log       → od_request_id, actor_id, event, details (JSON), proof_hash, timestamp
attendance_overrides → od_request_id, override_date, status=OD_VERIFIED
qr_passes       → od_request_id, token (signed), expires_at
```

---

## Assumptions

1. **OCR**: `pytesseract` requires Tesseract installed separately (`choco install tesseract` on Windows). The mock LLM bypasses OCR entirely.
2. **PDF rendering**: `pdf2image` requires Poppler (`choco install poppler`). Again, mock mode skips this.
3. **Messaging**: Twilio integration is stubbed — faculty notifications print to console. Wire `TWILIO_*` env vars to enable SMS.
4. **Approval chain**: Default route is `class_advisor → coordinator → hod`. Configurable via `policy_check_result.route`.
5. **QR TTL**: Passes expire after 24 hours by default (`QR_PASS_TTL_HOURS`).
6. **SQLite fallback**: Change `DATABASE_URL=sqlite:///./od_system.db` to run without PostgreSQL.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Orchestration | LangGraph 0.1 |
| Backend | FastAPI + SQLAlchemy |
| Database | PostgreSQL (Supabase-compatible) |
| Auth | JWT (python-jose) + bcrypt |
| LLM | GPT-4o / Claude 3.5 / Mock |
| QR | qrcode + itsdangerous signed tokens |
| Frontend | React 18 + Vite + Tailwind CSS |
| Messaging | Twilio (stubbed) |
