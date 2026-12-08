# ScamXRay — System Architecture & Engineering Design

![ScamXRay System Architecture](./architecture.png)

*(Editable source: [architecture.drawio](./architecture.drawio))*

---

## 1. Architectural Pattern

ScamXRay uses a **two-tier client–server architecture with a modular pipeline backend**, separating privacy-sensitive browser preprocessing from multi-engine threat intelligence:

1. **Presentation & Client-Side Processing Tier (Browser)**
   - **React 19 SPA** (`frontend/src/pages/`): Analyzer, AI Image UI, Results, Awareness, and Settings views built with Vite and Tailwind CSS.
   - **Client-Side OCR** (`Tesseract.js 7` WASM): Performs **zero-upload extraction** directly in the user's browser for screenshots of WhatsApp/SMS/email scams—raw screenshot images never leave the user's device during text analysis.
   - **Explainability UI**: Interactive **Span Highlighter** (marking exact matched phrases without mutating risk verdicts) and **Recharts 5-Axis Radar** visualizing threat dimensions (`Urgency`, `Financial`, `Links`, `Trust`, `Tone`).
2. **Application & Threat Intelligence Tier (Python Flask)**
   - **Flask 3.1 REST API Gateway (`backend/app.py`)**: Stateless JSON/multipart API exposing:
     - `GET /health` — liveness & model readiness probe
     - `POST /analyze` — dual-path threat analysis (**Path A: URL-Only**, **Path B: Text / OCR**)
     - `POST /analyze-image` — AI-generated image verification protected by a **5 MB / 25 MP Guard**
   - **Heuristic Rule Engine (`backend/rules.py`)**: **19 static pattern rules + 10 compound cross-category rules**, protected by **4 false-positive (FP) guards** (negation/advisory, transactional receipt/OTP, benign delivery/logistics, and non-scam phrasing) plus character-offset **highlight span extraction**.
   - **ML Predictor (`backend/ml_model.py`)**: **TF-IDF (5k bigrams) + Logistic Regression** classifier served from local serialized artifacts (`model.pkl`, `vectorizer.pkl`) for millisecond-latency fraud probability scoring.
   - **URL & SSRF Engine (`backend/url_checker.py`)**: **15 structural syntax cues** combined with SSRF/private-IP blocking and parallel **DNS / TLS / RDAP / HTTP** telemetry plus 12-hour cached **OpenPhish** reputation lookup, resolving a 4-verdict URL assessment.
   - **AI Image Detector (`backend/image_detector.py`)**: **Lazy ViT / Smaug** (`Smaug` / Vision Transformer) classifier loaded on first request and executed with **in-memory inference** (no uploaded image bytes are written to disk).
   - **Composite Scorer, Category Classifier & Grounded Explainer (`app.py`, `category_classifier.py`, `analyzer.py`)**:
     - **40 / 35 / 25 Renormalization** blending Heuristic Rule Score (40%), ML Probability (35%), and Grounded LLM Score (25%)—automatically renormalizing weights when the optional Groq LLM is unavailable.
     - **Evidence Floor (`>= 75`)** when strong multi-signal scam evidence is present and **Agreement Floor (`>= 71`)** when both ML and LLM independently agree on high risk.
     - **Category Classifier** mapping matches into specific scam families and generating the 5-axis radar breakdown.
     - **Grounded Explainer** invoking **Groq LLM API (`openai/gpt-oss-20b`)** with matched flags and rule context, falling back to deterministic grounded explanations and safety tips on timeout/quota errors.
3. **Local Artifacts & External Integrations**
   - **Local Artifacts**: `model.pkl`, `vectorizer.pkl`, and the `OpenPhish 12h Cache`.
   - **Groq LLM API**: `openai/gpt-oss-20b` (optional with deterministic fallback).
   - **External Telemetry**: OpenPhish feed service, public DNS resolvers, RDAP registries, and target TLS/HTTP endpoints.
   - **Hugging Face Hub**: Pretrained ViT / Smaug model weights cached locally after first download.

---

## 2. Technology Stack

| Layer | Technology | Role in ScamXRay |
| --- | --- | --- |
| Frontend SPA | React 19, Vite, Tailwind CSS, Recharts | Analyzer, AI Image UI, Results (Span Highlighter + 5-Axis Radar), Awareness, Settings |
| Browser OCR | Tesseract.js 7 (WebAssembly) | Privacy-preserving zero-upload screenshot text extraction |
| API Gateway | Python 3, Flask 3.1, Gunicorn, Flask-CORS | Stateless REST endpoints (`/health`, `/analyze`, `/analyze-image`) |
| Heuristic & ML | Regex Rule Engine, scikit-learn (TF-IDF 5k bigrams + Logistic Regression) | Fast, deterministic red-flag detection, FP guards, and probability scoring |
| URL & Infra Intel | `tldextract`, `requests`, `dnspython`, `ssl`, `socket`, RDAP, OpenPhish | SSRF-guarded URL inspection across 15 syntax cues and live telemetry |
| AI Explanation | Groq API (`openai/gpt-oss-20b`) + deterministic fallback | Grounded plain-language explanation and actionable safety tips |
| Vision Forensics | PyTorch, Hugging Face `transformers` (ViT / Smaug), Pillow | Lazy-loaded, in-memory AI-generated image authenticity check |
| Verification | `pytest`, Node test runner (`frontend/tests/highlight.test.js`) | Automated regression tests for scam variants, FP guards, spans, and URL checks |

---

## 3. Deployment Topology

- **Frontend (Vercel)**: Static production bundle built from `frontend/` via `vite build`, configured with `VITE_API_BASE_URL` pointing to the backend API URL.
- **Backend (Render)**: Deployed via repository-root `render.yaml` and `backend/Procfile` running Gunicorn (`gunicorn app:app`).
  - Lightweight deployment uses `backend/requirements.txt` (excludes PyTorch for fast cold starts and low RAM).
  - Full image-forensics deployment uses `backend/requirements-image.txt` with Hugging Face weights cached locally on first inference.
- **Secrets Management**: `GROQ_API_KEY` and runtime configuration are injected via environment variables (`backend/.env` locally, excluded via `.gitignore`).

---

## 4. Scalability, Bottlenecks & Security Controls

| Concern | Bottleneck / Risk | Architectural Mitigation |
| --- | --- | --- |
| **SSRF Attacks via URL Checker** | Malicious users submitting `127.0.0.1`, `169.254.169.254`, or internal RFC 1918 hosts | `url_checker.py` resolves hostnames and enforces strict SSRF / private-IP guards before opening any HTTP/TLS socket |
| **LLM Rate Limits & Latency** | Groq API timeouts or missing API key | Strict request timeouts, 40/35/25 weight renormalization, and a grounded deterministic fallback explainer |
| **Image DoS / Memory Exhaustion** | Oversized uploads or decompression bombs to `/analyze-image` | Enforced **5 MB file size / 25 MP pixel guard** plus in-memory streaming with zero disk persistence |
| **Privacy of User Screenshots** | Sensitive chats/bank SMS screenshots uploaded to servers | **Tesseract.js 7 WASM** runs OCR strictly inside the browser (zero-upload extraction for text mode) |
| **Cold Start / Heavy Vision Weights** | Loading PyTorch/ViT at process startup stalls `/analyze` | **Lazy loading** in `image_detector.py` + split `requirements.txt` vs. `requirements-image.txt` |
| **External Telemetry Latency** | Sequential DNS, TLS, RDAP, and HTTP probes slow URL analysis | Parallel execution of DNS/TLS/RDAP/HTTP checks with short per-probe timeouts and a 12-hour local OpenPhish cache |

---

## 5. System Development & Verification

- **Iterative & Incremental Lifecycle**: Delivered across 5 increments (see [process_model.drawio](./process_model.drawio))—starting from core text heuristics + ML, expanding to client-side OCR, URL/SSRF telemetry, AI image forensics, and finally Indian multi-scam rules, highlight spans, and explainability.
- **Balanced Data Flow & Behavioral Models**:
  - [DFD_Level_0.png](./DFD_Level_0.png) — Context diagram (`(0) ScamXRay`)
  - [DFD_Level_1.png](./DFD_Level_1.png) — 5 core processes (`1.0`–`5.0`) and 3 data stores (`D1`–`D3`)
  - [DFD_Level_2_Text.png](./DFD_Level_2_Text.png) — Decomposition of Process `2.0` (`2.1`–`2.6`)
  - [DFD_Level_2_URL.png](./DFD_Level_2_URL.png) — Decomposition of Process `3.0` (`3.1`–`3.6`)
  - [sequence_diagram.png](./sequence_diagram.png) — End-to-end `/analyze` interaction sequence
  - [data-dictionary.md](./data-dictionary.md) — Formal definitions of all entities, stores, flows, and data elements
