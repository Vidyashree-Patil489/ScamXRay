# ScamXRay — Project & Technical Risk Register

**Project:** ScamXRay — Multi-Layer Threat Intelligence & Scam Detection System  
**Owner:** Preeksha Kumari (`@prekshaku`) | **Review Cadence:** Weekly (every increment gate)

---

## 1. Risk Scoring Scale

- **Likelihood:** `Low` (1) | `Medium` (2) | `High` (3)
- **Impact:** `Low` (1) | `Medium` (2) | `High` (3)
- **Severity Score (`L × I`):** `1–2` Low | `3–4` Medium | `6–9` High

---

## 2. Active Risk Register

| Risk ID | Category | Risk Description | Likelihood | Impact | Severity | Preventive Mitigation Strategy | Contingency / Fallback Plan | Owner | Status |
| --- | --- | --- | :---: | :---: | :---: | --- | --- | --- | --- |
| `R-01` | External API | **Groq LLM rate-limit, quota exhaustion, or network timeout** during live user scans or oral demo | Medium (2) | High (3) | **6 (High)** | Set tight HTTP timeouts; keep Groq optional; pass compact grounded prompts (`<= 3,000` chars). | Automatically trigger **40/35/25 weight renormalization** (Rule + ML only) and return deterministic grounded explanations & safety tips with HTTP 200. | Vidyashree | Mitigated |
| `R-02` | Accuracy / Safety | **False positives on legitimate Indian banking, OTP, or courier SMS** reducing user trust | Medium (2) | High (3) | **6 (High)** | Maintain **4 explicit false-positive guards** (negation/advisory, bank receipts, benign logistics, non-scam phrasing) and require passing control tests on every PR. | Tune rule thresholds immediately and add failing benign sample to `backend/tests/` regression suite. | Sanjana | Mitigated |
| `R-03` | Security | **SSRF exploitation via crafted URLs** targeting localhost (`127.0.0.1`), cloud metadata (`169.254.169.254`), or RFC 1918 private IPs | Low (1) | High (3) | **3 (Medium)** | Resolve DNS before opening any HTTP/TLS socket in `url_checker.py` (Process `3.2`) and reject loopback, link-local, multicast, and private IP ranges (OWASP A10). | Return safe `"Blocked / Unreachable"` verdict card without making outbound probes; log blocked category in test suite. | Preeksha | Mitigated |
| `R-04` | Cloud / Infra | **Free-tier RAM exhaustion (~512 MB)** on Render if PyTorch / ViT vision weights load at startup | High (3) | Medium (2) | **6 (High)** | Split `backend/requirements.txt` (lightweight text/URL service) from `backend/requirements-image.txt` (full vision); lazy-load ViT/Smaug only on `/analyze-image` calls. | Deploy light tier on Render for guaranteed stability and run full image-detection model on dedicated/local demo runtime. | Vidyashree | Mitigated |
| `R-05` | Security / Git | **Accidental commit of `backend/.env` or API keys** into GitHub repository history | Low (1) | High (3) | **3 (Medium)** | Enforce `.gitignore` exclusion of `.env`, enable branch protection on `main`, stage explicit file paths (avoid blind `git add .`), and inspect diffs during PR reviews. | Immediately revoke/rotate leaked key in Groq Console and purge secret from repository history. | Vidyashree | Monitored |
| `R-06` | Accuracy / OCR | **Noisy or line-wrapped Tesseract.js OCR output** from blurry mobile screenshots breaking regex matching | Medium (2) | Medium (2) | **4 (Medium)** | Normalize OCR line breaks and whitespace in Process `2.1` before rule matching; include OCR-wrapped test fixtures (e.g., `AX-POWERB` SMS) in `test_round2_scams.py`. | Allow users to edit extracted OCR text in the analyzer box before submitting to `/analyze`. | Sanjana | Mitigated |
| `R-07` | External Telemetry | **OpenPhish feed or RDAP endpoint downtime** delaying or stalling URL inspection | Medium (2) | Medium (2) | **4 (Medium)** | Persist a **12-hour local OpenPhish cache (`D2`)** and run DNS, TLS, RDAP, and HTTP checks concurrently with strict per-probe timeouts. | Serve stale cache if refresh fails; mark timed-out telemetry checks as `"Unavailable"` and resolve URL verdict from remaining checks + 15 syntax cues. | Preeksha | Mitigated |
| `R-08` | Schedule / Team | **Late PR merges or diagram/report inconsistencies** right before the CCA submission deadline | Medium (2) | High (3) | **6 (High)** | Enforce an internal PR freeze prior to Week 6; track all deliverables on Kanban board (`Backlog`→`Done`); verify DFD balancing across Levels 0, 1, and 2. | Reassign review/formatting tasks across all 4 members and rehearse oral demo segments early. | Preeksha & Riya | Active / Controlled |

---

## 3. Summary Distribution

- **High Severity (`6–9`):** 4 risks (`R-01`, `R-02`, `R-04`, `R-08`) — all have active architectural or process mitigations verified in code and tests.
- **Medium Severity (`3–4`):** 4 risks (`R-03`, `R-05`, `R-06`, `R-07`) — guarded by SSRF checks, `.gitignore` hygiene, OCR normalization, and 12h caching.
- **Low Severity (`1–2`):** 0 unaddressed risks.
