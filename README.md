# IncidentIQ

**An AI-Powered Incident Response and Root-Cause Analysis Tool**

Final Project — Computer Science: Critical Thinking, Problem Solving, and
21st-Century Skills

**Authors:** Ahmad Sublaban 322946690
             Leen Alwawi 212419147

---

## Overview

IncidentIQ helps a development/DevOps/SRE team investigate a simulated
production incident using AI — critically, not automatically. The system
never claims to have found "the" root cause; it generates multiple ranked
hypotheses, surfaces supporting and contradicting evidence, flags cognitive
biases in the investigation, and drafts a postmortem report, while keeping
facts, assumptions, hypotheses, and recommended actions clearly separated.

**Sample scenario used:** An e-commerce checkout flow failing after
deployment v2.4.1 (see `data/sample_logs/checkout_failure.json`).

---

## Features

1. **Input Interface** — paste incident logs, error traces, deployment
   notes, user complaints, and a description (React frontend).
2. **AI-Powered Incident Summary** — `POST /api/summary`
3. **Timeline Reconstruction** — `POST /api/timeline`, with a source cited
   for every event.
4. **Root-Cause Hypothesis Generator** — `POST /api/hypotheses`, 3–5 ranked
   hypotheses with confidence, supporting evidence, contradicting evidence,
   and a recommended test for each.
5. **Bias & Fallacy Detector** — `POST /api/biases`
6. **Suggested Next Actions** — `POST /api/actions`, evidence-linked, with
   open questions.
7. **Draft Incident Report / Postmortem** — `POST /api/report`

---

## Tech Stack

- **Backend:** Python, FastAPI
- **AI:** Groq API, model `openai/gpt-oss-120b` (see `docs/ai_tools_used.md`)
- **Frontend:** React (Vite)
- **Data:** JSON, no persistent database

---

## Setup & Running Instructions

### Backend

```powershell
cd backend
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file in the project root with:
```
GROQ_API_KEY=your_groq_api_key_here
```

Run the API:
```powershell
uvicorn main:app --reload
```

- API base: `http://127.0.0.1:8000`
- Interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

- App: `http://localhost:5173`

**Both servers must run at the same time**, in separate terminals, for the
frontend to reach the backend.

---

## Example Input / Output

Sample incident data: [`data/sample_logs/checkout_failure.json`](data/sample_logs/checkout_failure.json)

This file intentionally contains **four plausible root causes** (a reverted
timeout env variable, a major payment-library version bump, new SSL
certificate pinning, and increased retry attempts) with no single obvious
answer, to properly test the Hypothesis Generator and Bias Detector.

Paste its `logs`, `error_traces`, `deployment_notes`, `user_complaints`, and
`description` fields into any endpoint via `/docs`, or load it through the
frontend's "Load Sample Incident" button.

---

## Documentation

| File | Contents |
|---|---|
| [`docs/ai_tools_used.md`](docs/ai_tools_used.md) | AI provider, model, and where each is used |
| [`docs/prompts_used.md`](docs/prompts_used.md) | Every system/user prompt, plus the prompt-variation experiment (V1 vs V2 hypothesis generation) |
| [`docs/ai_evaluation.md`](docs/ai_evaluation.md) | Documented findings: a truncation bug, hallucinations under missing data, cross-endpoint inconsistencies, a prompt-rule violation, and a severe case of the AI fabricating non-existent technical evidence |
| [`docs/ethical_questions.md`](docs/ethical_questions.md) | Answers to the brief's seven ethical/professional questions, grounded in the findings above |

---

## Demo Video

*(link to be added)*

## Reflective Report

*(link/filename to be added)*

---

## Repository

GitHub: *(link to be added)*
