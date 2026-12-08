# ScamXRay

**Multi-Layer Threat Intelligence & Scam Detection Platform** for digital messages, suspicious links, screenshots, and AI-generated images.

> **Course:** Software Engineering — Continuous Comprehensive Assessment (CCA Team Project, 20 Marks)  
> **Mapping:** CO1, CO3, CO5 | **SDG 9** (Industry, Innovation & Infrastructure)  
> **Repository:** [https://github.com/Vidyashree-Patil489/ScamXRay](https://github.com/Vidyashree-Patil489/ScamXRay)  
> **Project Board:** [https://github.com/Vidyashree-Patil489/ScamXRay/projects](https://github.com/Vidyashree-Patil489/ScamXRay/projects)

---

## Overview

ScamXRay enables students, job seekers, and everyday users in India to verify suspicious recruitment notices, SMS/WhatsApp messages, URLs, screenshots, and images before clicking, paying, or sharing sensitive credentials. It combines a deterministic heuristic rule engine, a machine learning classifier, live URL infrastructure verification, grounded LLM explanations, and in-memory AI-image forensics—with **no user accounts, no database, and zero server-side storage** of user inputs.

---

## Team Contributions

ScamXRay was developed collaboratively by a four-member team across implementation, testing, system design, planning, and documentation.

| # | Team Member | Primary Focus Areas |
| :---: | :--- | :--- |
| **1** | **Vidyashree Patil** (`@Vidyashree-Patil489`) | Backend API, Scam Detection Engine, ML/LLM Integration & Deployment |
| **2** | **Preeksha Kumari** (`@prekshaku`) | URL Security & SSRF, AI Image Detection, Automated Testing, Design Diagrams & Planning |
| **3** | **Riya Raj** | React Frontend, Client-Side OCR, Span Highlighting, Requirements, Report & Presentation |
| **4** | **V Sanjana** | Team Coordination, Reviews, Collaborative Discussions & Project Support |

### Detailed Breakdown

#### 1. Vidyashree Patil — Backend Development, Scam Detection Engine & Deployment
- **REST API & Composite Scoring:** Built the Flask REST API (`/health`, `/analyze`, `/analyze-image`) and weighted composite scoring (**40% Rules / 35% AI / 25% ML**) with dynamic weight renormalization, **Evidence Floor (`>= 75`)**, and **AI/ML Agreement Floor (`>= 71`)**.
- **Rule Engine & False-Positive Guards:** Implemented multi-category detection (job, KYC, UPI, digital arrest, parcel, utility, investment, scholarship, task, remote-access, loan extortion) alongside negation and transactional safeguards for genuine bank OTPs, delivery updates, and campus placement emails.
- **ML, LLM & Threat Analysis:** Integrated the serialized TF-IDF + Logistic Regression classifier (`model.pkl`, `vectorizer.pkl`), Groq LLM (`openai/gpt-oss-20b`) grounded explanations with deterministic fallback, category classification, and exact character-offset span/link highlighting.
- **Deployment & Repo Setup:** Configured Render backend deployment (`render.yaml`, Gunicorn `Procfile`), split light/image dependency files, Vercel frontend wiring, and repository management.

#### 2. Preeksha Kumari — URL Security, AI Image Detection, System Design & Planning
- **URL Security & SSRF Protection:** Built the URL threat pipeline integrating the 12-hour cached OpenPhish feed, 15 structural indicators (lookalikes, punycode, `@` userinfo, shorteners, redirects, executable downloads), and strict SSRF blocking for private, loopback, link-local, and cloud metadata IPs.
- **Infrastructure Telemetry:** Implemented concurrent DNS, TLS certificate, RDAP domain age (`> 365` days established check), and HTTP reachability probes resolving 4 verdicts (`Malicious`, `Suspicious`, `No threat found`, `Unknown`).
- **AI Image Detection & Backend Tests:** Implemented Pillow byte-level validation (`5 MB` / `25 MP` guards), in-memory AI image model integration, and backend `unittest` suites/fixtures.
- **System Design & Planning:** Contributed to architecture, DFDs, UML diagrams, WBS, Kanban project board, 6-week Gantt schedule, RACI, and Risk Register.

#### 3. Riya Raj — Frontend Development, OCR, Testing & Documentation
- **React UI & Results Dashboard:** Built the React 19 + Vite interface across Text, URL, Screenshot OCR, and AI Image workflows, featuring circular risk gauges, layer score cards, 5-axis Recharts Risk Radar, and URL check cards.
- **Client-Side OCR & Span Highlighting:** Integrated browser-side `Tesseract.js` via `useOCR` (zero-upload privacy) and Unicode-safe overlapping span highlighting for high-risk and cautionary phrases.
- **Frontend Testing & Documentation:** Contributed to frontend automated tests (`node --test`), linting, production builds, Requirements documentation, Final CCA Report assembly, and presentation slides/demo rehearsal.

#### 4. V Sanjana — Collaborative Project Support
- Contributed to team coordination, collaborative project discussions, review feedback, and development/demonstration support activities.

> *All four members collaborated throughout integration, verification, project reviews, and final live demonstration preparation.*

---

## CCA Deliverables & Repository Structure

```text
ScamXRay/
├── requirements/
│   └── requirements.md              # Problem statement, stakeholders, scope, FR/NFR & process justification
├── planning/
│   ├── WBS.md                       # Work Breakdown Structure (1.1–5.2) & Milestones (M1–M6)
│   ├── Gantt_Chart.xlsx             # 6-Week Schedule, Gantt bars & Team Effort summary
│   ├── RACI.md                      # Responsibility Allocation Matrix
│   └── Risk_Register.md             # Scored technical & project risks (R-01–R-08) with mitigations
├── diagrams/
│   ├── architecture.png / .drawio / .md     # Layered architecture, tech stack, deployment & scalability
│   ├── process_model.png / .drawio          # Iterative & Incremental 5-increment process model
│   ├── DFD_Level_0.png / .drawio            # Context Diagram
│   ├── DFD_Level_1.png / .drawio            # Major Processes (1.0–5.0) & Data Stores (D1–D3)
│   ├── DFD_Level_2_Text.png / .drawio       # Decomposition of Process 2.0 (Text/OCR Analysis)
│   ├── DFD_Level_2_URL.png / .drawio        # Decomposition of Process 3.0 (URL/Infra Inspection)
│   ├── data-dictionary.md                   # Entities, Data Stores (D1–D3), Flows & Elements
│   └── sequence_diagram.png / .drawio       # End-to-end /analyze sequence, states & fallback/error flows
├── report/
│   ├── ethics.md                            # 6-area Ethical & Professional checklist + citations
│   └── ScamXRay_CCA_Report.pdf              # Complete CCA Team Project Report
├── presentation/                            # Team presentation slides
├── backend/                                 # Python Flask 3.1 API, ML/Rule/URL/Image engines & tests
├── frontend/                                # React 19 + Vite SPA, Tesseract.js WASM OCR & tests
├── render.yaml                              # Render deployment blueprint (light tier)
└── README.md
```

---

## Key Features & Technical Highlights

- **Multi-Modal Analysis:** Text/SMS/Email, URLs, Screenshots (zero-upload browser WASM OCR via `Tesseract.js 7`), and AI-Generated Images (`POST /analyze-image`).
- **Explainable Hybrid Scoring:** `40%` Heuristic Rules + `35%` Groq LLM (`openai/gpt-oss-20b`) + `25%` ML (`TfidfVectorizer` 5k bigrams + balanced `LogisticRegression`), with automatic weight renormalization, Evidence Floor (`>= 75`), Agreement Floor (`>= 71`), character-offset `highlight_spans`, and a 5-axis Recharts threat radar.
- **URL & SSRF Defense:** 12h cached OpenPhish lookup, 15 structural syntax indicators, pre-socket SSRF/private-IP blocking (OWASP A10), and parallel DNS / TLS / RDAP / HTTP telemetry.
- **Privacy by Design:** Zero database, zero disk writes for uploads, browser-only OCR, and explicit Indian cybercrime reporting guidance (**Helpline 1930**, [cybercrime.gov.in](https://cybercrime.gov.in), [sancharsaathi.gov.in/sfc](https://sancharsaathi.gov.in/sfc)).

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React 19, Vite 8, Tailwind CSS 4, React Router 7, Recharts 3, Framer Motion 12, Tesseract.js 7 (WASM) |
| **Backend** | Python 3.10+, Flask 3.1, Flask-CORS, Gunicorn, scikit-learn (TF-IDF + Logistic Regression), `tldextract`, Pillow |
| **AI & Telemetry** | Groq API (`openai/gpt-oss-20b`), OpenPhish Community Feed, Public DNS/TLS/RDAP, PyTorch / Hugging Face (Smaug / ViT) |
| **Deployment & Tools** | Vercel (Frontend), Render (Backend via `render.yaml`), GitHub, GitHub Projects (Kanban), draw.io |

---

## Quick Setup & Running Locally

### 1. Backend (`http://127.0.0.1:5000`)
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt          # Light stack (Text, URL, OCR)
# pip install -r requirements-image.txt  # Optional: adds PyTorch/Transformers for AI Image Detection
Copy-Item .env.example .env              # Optional: add GROQ_API_KEY
python app.py
```

### 2. Frontend (`http://localhost:5173`)
```powershell
cd frontend
npm install
npm run dev
```
*(Configure `VITE_API_URL` in `frontend/.env` for deployed backends; defaults to `http://127.0.0.1:5000` via `frontend/src/config.js`.)*

### 3. Automated Tests
```powershell
# Backend tests (from repo root)
python -m unittest discover backend/tests

# Frontend tests, lint & build
cd frontend
npm test
npm run lint
npm run build
```

---

## Privacy & Ethical Disclaimer

ScamXRay is stateless and stores no submitted messages, URLs, or images. Automated risk scores and AI-image verdicts are probabilistic decision-support aids—never a legal or security guarantee. See [report/ethics.md](./report/ethics.md) for the full 6-area ethical assessment, OWASP security controls, and open-source license citations.
