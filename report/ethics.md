# ScamXRay — Ethical & Professional Considerations

This document addresses all six ethical and professional areas required by the Software Engineering CCA Guidelines (Section 6), aligned with the **ACM/IEEE Software Engineering Code of Ethics and Professional Practice** and **OWASP** web application security practices.

---

## 1. Ethical Issue, Impact & Mitigation Matrix

| Ethical Area | Key Risks & Questions Relevant to ScamXRay | Potential Impact if Unaddressed | Mitigation Controls Implemented in ScamXRay |
| --- | --- | --- | --- |
| **1. Privacy & Consent** | Users submit screenshots of private WhatsApp/SMS chats, bank alerts, job offer emails, or personal images containing sensitive PII (phone numbers, names, account details). | Unauthorized storage or leakage of personal conversations and private documents; violation of user trust and data minimization principles. | **Zero-Upload Browser OCR:** `Tesseract.js 7` (WASM) extracts text strictly inside the user's browser so raw screenshots are never transmitted during text analysis. **Stateless Backend:** `/analyze` and `/analyze-image` process payloads in memory only—no database, disk logging, or image persistence. **Minimal LLM Context:** Only truncated text (`<= 3,000` chars) and rule flags are sent when optional Groq LLM analysis is enabled; users are informed that analysis is stateless and advised not to submit confidential IDs/OTPs. |
| **2. Security** | The URL inspector probes user-submitted links (risk of **Server-Side Request Forgery / SSRF** against localhost, cloud metadata `169.254.169.254`, or private networks); image uploads risk oversized payloads or decompression bombs; repository could leak API keys. | Compromise of hosting infrastructure (Render), Denial-of-Service (DoS) via huge images, or credential abuse if `GROQ_API_KEY` leaks in Git history. | **SSRF & Private-IP Guards:** `url_checker.py` resolves hostnames and blocks loopback, link-local, RFC 1918 private, and reserved IP ranges before any DNS/TLS/HTTP socket opens (OWASP A10:2021). **Upload Guards:** `/analyze-image` enforces a **5 MB file-size limit** and **25 MP pixel limit** in memory. **Secret Hygiene:** `backend/.env` is excluded via `.gitignore`; only `frontend/.env.example` is tracked, and secrets are injected via platform environment variables. |
| **3. Fairness & Accessibility** | Scam patterns vary across regions and languages (e.g., English vs. Hinglish Indian SMS/UPI/electricity scams); color-only risk indicators or mouse-only tabs exclude visually impaired or keyboard-only users. | Biased false negatives against regional/Hinglish victims, false alarms on genuine Indian banking/delivery SMS, or inaccessible UI for assistive-technology users. | **Regional & Cultural Coverage:** Heuristic rules explicitly cover Indian scam contexts (UPI/KYC, TRAI/SIM, electricity disconnect, scholarship/job scams, Hinglish phrasing) paired with **4 false-positive guards** for genuine bank receipts and advisories. **Accessible UI:** Severity verdicts pair color with explicit text labels (`Low`, `Medium`, `High`), clear numeric scores, span highlights, structured cards, keyboard navigation, and ARIA roles/labels. |
| **4. Intellectual Property & Licensing** | ScamXRay integrates open-source frameworks, ML toolkits, public threat feeds, and pretrained vision models; prior repository contributors also authored code in the shared Git history. | License non-compliance, unattributed reuse of third-party models/feeds, or dishonest academic attribution. | **Proper Licensing & Citations:** All third-party libraries, APIs, feeds, and models are explicitly cited with their respective licenses in Section 3 below. **Originality & Honest Attribution:** All SE diagrams, reports, and extensions are authored by the team, and the README/report transparently documents individual roles and acknowledges prior repository work. |
| **5. Accuracy & Safety** | Automated scam classifiers and AI image detectors are probabilistic—a **false negative** could lead a user to pay a scammer, while a **false positive** could cause a user to distrust a genuine employer or bank alert. | Financial loss, identity theft, or undue panic caused by overconfident or hallucinated AI verdicts. | **Hybrid Defense-in-Depth:** Combines 19 static + 10 compound heuristic rules, TF-IDF + Logistic Regression ML, SSRF-guarded URL telemetry, and grounded LLM reasoning using **40/35/25 renormalization** plus **Evidence (`>= 75`)** and **Agreement (`>= 71`)** floors. **Grounded Explanations & Fallback:** LLM outputs are anchored to matched rule flags and gracefully fall back to deterministic advice if the LLM fails. **Advisory Disclaimer:** UI and reports clarify that ScamXRay is a decision-support aid, not a legal or guaranteed security verdict. |
| **6. Transparency & Accountability** | Black-box risk scores hide *why* a message was flagged, making it difficult for users to verify conclusions or for developers to audit errors. | Blind user reliance on opaque scores, inability to diagnose misclassification, and unclear ownership of defects. | **Explainability UI:** Results expose the exact **Span Highlighter** (exact triggering phrases), **5-Axis Recharts Radar**, individual rule/ML/LLM/URL breakdown, and check cards. **Documented Limitations & Auditability:** Known limitations (e.g., free-tier cold starts, probabilistic AI-image accuracy on heavily compressed images, dependency on OpenPhish/Groq uptime) are documented openly alongside GitHub PR/board accountability. |

---

## 2. Statement of Professional Responsibilities

As student software engineers developing **ScamXRay**, our team commits to the following professional standards inspired by the **ACM/IEEE Software Engineering Code of Ethics**:

1. **Public Interest First:** We prioritize protecting students, job seekers, and everyday citizens from digital fraud without exploiting or monetizing their submitted data.
2. **Privacy by Design:** We default to client-side processing (browser WASM OCR) and stateless server execution so sensitive user content is never retained unnecessarily.
3. **Engineering Honesty & Verification:** We do not misrepresent probabilistic detection as 100% certainty; we validate rules, false-positive guards, and URL checks using automated regression test suites before merging changes.
4. **Secure Development Practices:** We follow OWASP guidance (input validation, SSRF prevention, upload bounds, and zero committed secrets) and review pull requests before merging into `main`.
5. **Accountable Collaboration & Fair Credit:** Every team member maintains verifiable contributions via branches, pull requests, and task-board tracking, while giving honest attribution to all team members, prior contributors, and open-source authors.

---

## 3. Citations, Third-Party Libraries, Models & Licenses

| Asset / Service | Provider / Source | Usage in ScamXRay | License / Terms |
| --- | --- | --- | --- |
| **React 19** | Meta Open Source (`react.dev`) | Frontend Single-Page Application UI | MIT License |
| **Vite** | Evan You & Vite Contributors (`vite.dev`) | Frontend build tool & dev server | MIT License |
| **Tailwind CSS** | Tailwind Labs (`tailwindcss.com`) | Utility-first responsive UI styling | MIT License |
| **Recharts** | Recharts Group (`recharts.org`) | 5-Axis threat radar visualization | MIT License |
| **Tesseract.js 7** | Naptha / Tesseract.js (`tesseract.projectnaptha.com`) | Client-side WASM OCR screenshot text extraction | Apache-2.0 License |
| **Flask 3.1 & Flask-CORS** | Pallets Projects (`flask.palletsprojects.com`) | Python REST API gateway & CORS handling | BSD-3-Clause / MIT |
| **Gunicorn** | Benoit Chesneau (`gunicorn.org`) | Production WSGI HTTP server on Render | MIT License |
| **scikit-learn** | scikit-learn Developers (`scikit-learn.org`) | TF-IDF (5k bigrams) + Logistic Regression ML model | BSD-3-Clause License |
| **tldextract, dnspython, requests, Pillow** | Python Open Source Ecosystem (PyPI) | Domain parsing, DNS/RDAP/HTTP probes, image bounds verification | BSD / ISC / Apache-2.0 / HPND |
| **Groq API (`openai/gpt-oss-20b`)** | Groq Cloud (`console.groq.com`) | Optional grounded LLM explanation & auxiliary risk scoring | Groq API Terms of Service / Apache-2.0 (model) |
| **OpenPhish Community Feed** | OpenPhish (`openphish.com`) | Active phishing URL threat-intelligence feed (12h cache) | OpenPhish Community Feed Terms |
| **Hugging Face `transformers` & PyTorch (ViT / Smaug)** | Hugging Face & PyTorch Foundation (`huggingface.co`, `pytorch.org`) | Lazy-loaded Vision Transformer / Smaug AI-image authenticity detector | Apache-2.0 / BSD-3-Clause |
| **OWASP Top 10 (2021)** | OWASP Foundation (`owasp.org`) | Security checklist reference (SSRF A10, Input Validation, Secret Management) | CC BY-SA 4.0 |
| **ACM/IEEE SE Code of Ethics** | ACM & IEEE Computer Society (`ethics.acm.org`) | Professional ethics framework | Reference Standard |
