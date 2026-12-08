# ScamXRay — Software Requirements Specification (SRS) & Process Model Justification

**Project:** ScamXRay — Multi-Layer Threat Intelligence & Scam Detection System  
**Course:** Software Engineering (CCA Team Project — CO1, CO3, CO5 | SDG 9)  
**Repository:** [https://github.com/Vidyashree-Patil489/ScamXRay](https://github.com/Vidyashree-Patil489/ScamXRay)  
**Primary Author:** V Sanjana (reviewed by Vidyashree Patil, Preeksha Kumari, Riya Raj)

---

## 1. Problem Statement

Students, job seekers, and everyday citizens in India encounter a growing wave of digital scams across WhatsApp, SMS, email, social media, and malicious URLs—including fake internship and placement fee demands, UPI/bank KYC suspension threats, electricity/utility disconnection SMS hoaxes, TRAI/SIM deactivation threats, investment/crypto multiplier traps, scholarship/prize fraud, phishing domains, and AI-generated deceptive images. Existing spam filters typically act as opaque black boxes, fail on regional/Hinglish phrasing, or require uploading sensitive personal screenshots to remote servers.

**ScamXRay** solves this problem by providing a transparent, privacy-first, multi-layer threat intelligence web application that analyzes pasted messages, screenshots (via browser-side WASM OCR), suspicious URLs, and images in seconds—returning an explainable risk score, highlighted red-flag phrases, a 5-axis threat radar, and concrete safety advice.

---

## 2. Project Objectives

1. **Multi-Modal Scam Verification:** Inspect message text, chat/SMS screenshots, standalone URLs, and potentially AI-generated images from one unified web interface.
2. **Hybrid Explainable Detection:** Combine heuristic rules (`19` static + `10` compound rules with `4` false-positive guards), TF-IDF + Logistic Regression ML scoring, SSRF-guarded URL infrastructure inspection, and grounded Groq LLM explanations.
3. **Privacy & Security by Design:** Perform screenshot OCR strictly in the user's browser (`Tesseract.js 7` WASM, zero screenshot upload), process backend requests statelessly in memory, and enforce strict SSRF and upload-size guards.
4. **Actionable User Education:** Present clear `Low / Medium / High` verdicts, exact phrase highlights (`highlight_spans`), a 5-axis Recharts threat radar, tailored safety tips, and a Scam Awareness guide.

---

## 3. Stakeholders & Intended Users

| Stakeholder | Role / Profile | Primary Goals & Expectations |
| --- | --- | --- |
| **Students & Job Seekers** | Primary end users targeted by fake internship, placement, and scholarship scams | Quickly verify WhatsApp/email job offers and links without sharing private screenshots with remote servers |
| **Everyday Citizens** | General users receiving UPI/KYC, electricity bill, courier, or lottery SMS/links | Understand *why* a message is suspicious via plain-language explanations, highlights, and simple next steps |
| **Development Team** | 4 Software Engineering students (Vidyashree, Sanjana, Preeksha, Riya) | Maintain modular code, balanced SE design artifacts, automated regression tests, and clean PR history |
| **Course Instructor** | Software Engineering CCA evaluator | Verify traceable requirements, justified process model, realistic project plan, accurate models, ethical controls, and live demo |

---

## 4. Project Scope

### In Scope
- **Text & OCR Scam Analysis:** Multi-category detection covering Job/Internship, UPI/Bank KYC, Electricity/Utility Disconnect, TRAI/SIM, Investment/Crypto Multiplier, Scholarship/Grant/Prize, Delivery/Customs, and Impersonation scams (English & Hinglish).
- **Client-Side OCR:** Zero-upload browser text extraction from screenshots using `Tesseract.js 7` (WebAssembly).
- **URL & Infrastructure Inspection:** URL normalization, punycode decoding, SSRF & private-IP blocking, 15 structural syntax cues, 12-hour cached OpenPhish lookup, and parallel DNS / TLS / RDAP / HTTP probes yielding a 4-tier verdict.
- **AI-Generated Image Detection:** `POST /analyze-image` guarded by 5 MB / 25 MP limits using lazily loaded Vision Transformer (`ViT` / `Smaug`) in-memory inference.
- **Explainability & Awareness UI:** Span Highlighter, Recharts 5-Axis Radar, URL check cards, grounded safety tips, and Scam Awareness hub.

### Out of Scope
- Persistent user accounts, authentication databases, or server-side storage of scanned messages/images.
- OS-level SMS/WhatsApp interception or telecom-level blocking.
- Automated filing of complaints with cybercrime portals or financial recovery workflows.
- Audio/video deepfake stream analysis or paid enterprise threat-intelligence feeds.

---

## 5. Functional Requirements

| ID | Category | Requirement Statement | Verification Method |
| --- | --- | --- | --- |
| `FR-01` | Input Modes | The React 19 SPA shall accept pasted message text, standalone URLs, message screenshots (for OCR), and images (for AI-authenticity verification). | Manual UI + E2E check |
| `FR-02` | Client-Side OCR | The frontend shall extract text from screenshots locally in the browser using `Tesseract.js 7` (WASM) without uploading the raw screenshot to the backend. | Network tab inspection |
| `FR-03` | Heuristic Rules & FP Guards | The backend (`rules.py`) shall evaluate 19 static + 10 compound rules, apply 4 false-positive guards (negation/advisory, bank receipts/OTPs, benign logistics, non-scam phrasing), and extract non-overlapping `highlight_spans`. | `pytest` (`test_non_job_scams.py`, `test_round2_scams.py`) |
| `FR-04` | ML Prediction | The backend (`ml_model.py`) shall compute a fraud probability score (`0`–`100`) using local serialized TF-IDF (5k bigrams) and Logistic Regression artifacts (`model.pkl`, `vectorizer.pkl`). | `pytest` unit tests |
| `FR-05` | URL & SSRF Inspection | The backend (`url_checker.py`) shall normalize URLs, decode punycode, block loopback/link-local/RFC 1918 private IPs, check 15 structural indicators, query the 12h OpenPhish cache, and run parallel DNS/TLS/RDAP/HTTP telemetry to produce a 4-tier verdict. | URL & SSRF unit tests |
| `FR-06` | Composite Scoring & Floors | `POST /analyze` shall compute a 40/35/25 weighted composite score (Rule/ML/LLM) with automatic renormalization when LLM is unavailable, enforcing an Evidence Floor (`>= 75`) and an Agreement Floor (`>= 71`). | `pytest` scoring tests |
| `FR-07` | Grounded AI Explanation | The backend (`analyzer.py`) shall query Groq LLM (`openai/gpt-oss-20b`) with text (`<= 3,000` chars), detected flags, and ML score, and return a deterministic grounded fallback explanation and safety tips if Groq fails or is unconfigured. | Mocked API / offline test |
| `FR-08` | Scam Categorization & Radar | The backend (`category_classifier.py`) shall classify threats into primary scam families and output 5-axis radar values (`Urgency`, `Financial`, `Links`, `Trust`, `Tone`). | `pytest` classifier tests |
| `FR-09` | AI Image Forensics | `POST /analyze-image` shall enforce a 5 MB file-size limit and 25 MP resolution guard, lazily load ViT/Smaug weights from local Hugging Face cache, and return AI vs. real probabilities in memory. | API boundary & inference tests |
| `FR-10` | Explainability UI & Health | `GET /health` shall report API readiness; the Results view shall highlight `highlight_spans` without mutating verdicts, render the 5-Axis Radar, display URL check cards, and present actionable safety tips. | `frontend/tests/highlight.test.js` + `npm run build` |

---

## 6. Non-Functional Requirements

| ID | Attribute | Target Specification |
| --- | --- | --- |
| `NFR-01` | **Performance** | Text + Rule + ML analysis completes in `< 1.5 s` without LLM and `< 4.0 s` with Groq LLM; parallel URL probes enforce strict per-probe timeouts. |
| `NFR-02` | **Privacy** | Zero database or disk storage of user inputs; browser-side WASM OCR guarantees zero-upload extraction for text screenshots. |
| `NFR-03` | **Security** | Pre-socket SSRF/private-IP blocking (OWASP A10:2021), 5 MB / 25 MP image guard, CORS controls, and zero secrets committed to Git. |
| `NFR-04` | **Reliability & Graceful Degradation** | System stays fully functional when Groq API, RDAP, or OpenPhish are unreachable via 40/35/25 renormalization, cached feeds, and deterministic fallbacks. |
| `NFR-05` | **Usability & Accessibility** | Responsive UI pairing color cues with explicit text verdicts (`Low`, `Medium`, `High`), clear contrast, ARIA labels, and keyboard navigation. |
| `NFR-06` | **Maintainability & Portability** | Decoupled Python modules, automated `pytest` and Node tests, and split `requirements.txt` (light) vs. `requirements-image.txt` (vision) for Vercel + Render deployment. |

---

## 7. Assumptions & Constraints

1. **Browser Capability:** End users run a modern desktop or mobile browser supporting WebAssembly for `Tesseract.js 7`.
2. **Backend Connectivity:** The Flask host has outbound internet access for public DNS, TLS, RDAP, HTTP probes, 12-hour OpenPhish refresh, optional Groq API calls, and first-time Hugging Face model downloads.
3. **Hosting Resource Limits:** Free-tier cloud hosting (Render) has constrained RAM (~512 MB on light tier) and cold starts, requiring split dependency files and lazy vision-model loading.
4. **Advisory Nature:** Detection scores are probabilistic decision-support aids rather than legally binding security guarantees.

---

## 8. Selected Process Model & Written Justification

**Selected Model:** **Iterative & Incremental Software Process Model** (see [process_model.drawio](../diagrams/process_model.drawio))

### Five Delivered Increments
1. **Increment 1 — Core Text & ML (`v0.1`):** Flask REST gateway, base regex heuristics, TF-IDF + Logistic Regression predictor, React Analyzer UI.
2. **Increment 2 — Browser OCR & Grounded LLM (`v0.2`):** Client-side `Tesseract.js 7` WASM OCR, Groq grounded explainer, 40/35/25 renormalization & fallback.
3. **Increment 3 — URL & SSRF Engine (`v0.3`):** Punycode decoding, SSRF private-IP guards, 15 structural syntax cues, OpenPhish 12h cache, parallel DNS/TLS/RDAP/HTTP telemetry.
4. **Increment 4 — AI Image Forensics (`v0.4`):** Lazy ViT/Smaug pipeline, 5 MB / 25 MP guards, in-memory inference endpoint.
5. **Increment 5 — Multi-Scam Calibration, Explainability & Cloud Deployment (`v1.0`):** 12+ Indian scam patterns, 4 false-positive guards, character `highlight_spans`, 5-axis radar, Vercel + Render deployment, and full CCA documentation.

### Why Iterative & Incremental Fits ScamXRay
- **Rapidly Evolving Threat Patterns:** Indian scam scripts evolve constantly (e.g., Hinglish electricity disconnection SMS, scholarship fees, new URL shorteners). Freezing requirements up front in a Waterfall model would prevent iterative false-positive calibration and rule expansion.
- **Independent Vertical Modules:** Because Text/OCR, URL/SSRF, and AI-Image engines are decoupled behind REST endpoints, each increment produces a runnable, testable release early.
- **4-Member Git Workflow Alignment:** Each increment maps cleanly to feature branches, Pull Requests, automated regression tests, and Kanban board cards—minimizing integration risk while surfacing cloud RAM and API timeout risks early.
