# ScamXRay — Data Dictionary

This Data Dictionary formally defines every **External Entity**, **Data Store**, **Process**, **Data Flow**, and **Core Data Element** appearing across the balanced ScamXRay Data Flow Diagrams:
- [DFD_Level_0.png](./DFD_Level_0.png) (`DFD_Level_0.drawio`)
- [DFD_Level_1.png](./DFD_Level_1.png) (`DFD_Level_1.drawio`)
- [DFD_Level_2_Text.png](./DFD_Level_2_Text.png) (`DFD_Level_2_Text.drawio`)
- [DFD_Level_2_URL.png](./DFD_Level_2_URL.png) (`DFD_Level_2_URL.drawio`)

---

## 1. External Entities

| Entity Name | Description | Flows Out of Entity | Flows Into Entity |
| --- | --- | --- | --- |
| **END USER (Student / Citizen)** | Any person submitting a suspicious message, URL, screenshot, or image through the React 19 SPA to verify authenticity. | `Message Text, URL, Screenshot / Image` | `Risk Report, Highlights, Verdicts & Safety Tips` (`Unified Risk Report, Highlights & Advice`) |
| **GROQ LLM SERVICE** | External LLM inference API running `openai/gpt-oss-20b` to generate grounded explanations, safety advice, and an auxiliary LLM risk score. | `LLM Score & Advice` (`JSON Advice`) | `Text, Flags & Prompt` (`Text + Rule Flags`, `Prompt`) |
| **INTERNET INFRASTRUCTURE (DNS / TLS / RDAP)** | Public DNS resolvers, RDAP domain registration services, and target web servers queried for live URL verification. | `IPs, Cert, Domain Age, Status` (`Infra Telemetry`, `Telemetry`) | `DNS / TLS / RDAP / HTTP Probes` (`DNS/TLS/RDAP/HTTP`, `Probes`) |
| **OPENPHISH FEED SERVICE** | Public phishing threat-intelligence feed providing active malicious URL lists on a 12-hour refresh cycle. | `Active Phishing List` | `Feed Refresh Request` (`12h Feed Sync`, `12h Refresh`) |
| **HUGGING FACE MODEL HUB** | External model repository hosting pretrained Vision Transformer (`ViT` / `Smaug`) weights for AI-generated image detection. | `Pretrained ViT / Smaug Weights` (`ViT / Smaug Files`) | `Model Weights Fetch Request` (`Download Weights`) |

---

## 2. Data Stores

| Store ID | Name | Storage Mechanism | Data Held | Accessed By |
| --- | --- | --- | --- | --- |
| **D1** | **ML Model & Vectorizer Store** | Local disk pickle artifacts (`backend/model.pkl`, `backend/vectorizer.pkl`) | Serialized TF-IDF vectorizer (5,000 bigram features) and trained Logistic Regression classifier weights | Read by `2.0` (`2.3 Predict ML Fraud Probability`) |
| **D2** | **OpenPhish Cache** | Local backend cache file with 12-hour TTL | Normalized set of known phishing URLs and domains synced from OpenPhish Feed Service | Read/Write by `3.0` (`3.4 Query OpenPhish Reputation`) |
| **D3** | **Vision Model Weights Store** | Local Hugging Face cache directory (`~/.cache/huggingface`) | Downloaded pretrained `ViT` / `Smaug` checkpoint weights and processor configs | Read/Write by `4.0 Detect AI Generated Image` |

---

## 3. Process Summary (Level 0 → Level 1 → Level 2)

| Process ID | Process Name | Parent | Summary |
| --- | --- | --- | --- |
| `0` | ScamXRay Threat Intelligence & Scam Detection System | Root | Top-level context process |
| `1.0` | Receive Input & Run Local OCR | `0` | Accepts text, URL, or image in React SPA; runs browser-side Tesseract.js 7 WASM OCR on screenshots; validates payload/size/pixel bounds |
| `2.0` | Analyze Text & OCR Content | `0` | Hybrid heuristic + ML + grounded LLM threat analysis pipeline |
| `2.1` | Apply Context & Negation Guards | `2.0` | Normalizes OCR line-wraps/whitespace and applies 4 false-positive guards (negation/advisory, bank receipts, etc.) |
| `2.2` | Evaluate Rules & Extract Spans | `2.0` | Runs 19 static + 10 compound rules and extracts exact character highlight spans |
| `2.3` | Predict ML Fraud Probability | `2.0` | Vectorizes tokens using `D1` (TF-IDF 5k bigrams) and predicts fraud probability via Logistic Regression |
| `2.4` | Generate Grounded AI Explanation | `2.0` | Sends grounded prompt (text `<= 3k` chars, rule flags, ML score) to Groq LLM API or triggers deterministic fallback |
| `2.5` | Compute Composite Score & Floors | `2.0` | Computes 40/35/25 weighted composite score (with renormalization) plus Evidence Floor (`>= 75`) and Agreement Floor (`>= 71`) |
| `2.6` | Classify Scam Category & Radar | `2.0` | Assigns primary scam category and builds 5-axis Recharts radar scores |
| `3.0` | Inspect URL & Verify Infra | `0` | Comprehensive URL syntax, SSRF-guarded telemetry, and OpenPhish check |
| `3.1` | Normalize URL & Decode Punycode | `3.0` | Canonicalizes scheme/host/path and decodes IDN/punycode homograph domains |
| `3.2` | Enforce SSRF & Private IP Guards | `3.0` | Resolves host IPs and blocks loopback, link-local, metadata, and RFC 1918 private ranges |
| `3.3` | Extract 15 Structural Indicators | `3.0` | Evaluates 15 lexical/structural phishing cues (brand impersonation, suspicious TLDs, `@` obfuscation, excess subdomains, etc.) |
| `3.4` | Query OpenPhish Reputation | `3.0` | Checks URL/domain against `D2: OpenPhish Cache`, refreshing from OpenPhish Feed Service every 12h |
| `3.5` | Run Parallel DNS/TLS/RDAP/HTTP | `3.0` | Executes parallel public DNS, TLS certificate, RDAP domain age, and HTTP redirect/status probes |
| `3.6` | Resolve 4-Verdict URL Assessment | `3.0` | Combines feed match, structural points, and check statuses into a 4-tier verdict and URL threat score |
| `4.0` | Detect AI Generated Image | `0` | Lazily loads ViT/Smaug from `D3` (fetching from Hugging Face if uncached) and runs in-memory AI vs. real inference |
| `5.0` | Aggregate Report & Awareness | `0` | Merges text, URL, and/or AI-image results into unified JSON report, span highlights, radar chart data, and awareness guidance |

---

## 4. Data Flows (Balanced Across Levels 0, 1, and 2)

| Flow Name | Origin → Destination | Level | Composition |
| --- | --- | --- | --- |
| `Message Text, URL, Screenshot / Image` | `END USER` → `(0)` / `1.0` | L0, L1 | `{ text?: string, url?: string, input_type: "text"\|"url"\|"screenshot"\|"image", image_file?: binary }` |
| `Sanitized Text / OCR` (`Normalized Text`) | `1.0` → `2.0` (`2.1`) | L1, L2 | Trimmed UTF-8 message text or Tesseract.js OCR output (`<= 10,000` chars) |
| `Validated URL` (`Raw URL`) | `1.0` → `3.0` (`3.1`) | L1, L2 | HTTP/HTTPS URL string extracted from URL input or embedded in text |
| `Validated Image Bytes` | `1.0` → `4.0` | L1 | Verified image buffer passing `<= 5 MB` and `<= 25 MP` guards |
| `Guarded Text` | `2.1` → `2.2` | L2 | Normalized text annotated with active FP guard flags |
| `Text Tokens` | `2.1` → `2.3` | L2 | Lowercased token stream for TF-IDF bigrams |
| `TF-IDF & LR Weights` (`TF-IDF / LR`) | `D1` → `2.0` (`2.3`) | L1, L2 | Deserialized `TfidfVectorizer` + `LogisticRegression` objects |
| `Rule Flags + Spans` / `Rule Score` / `Matched Rules & Spans` | `2.2` → `2.4`, `2.5`, `2.6` | L2 | `{ rule_score: 0..100, matches: string[], highlight_spans: HighlightSpan[] }` |
| `ML Score` | `2.3` → `2.4`, `2.5` | L2 | `{ ml_score: 0..100 }` (scaled fraud probability) |
| `Text, Flags & Prompt` (`Prompt`) | `2.0` (`2.4`) → `GROQ LLM SERVICE` | L0, L1, L2 | Grounded prompt with text (`<= 3,000` chars), detected rule flags, and ML score |
| `LLM Score & Advice` (`JSON Advice`) | `GROQ LLM SERVICE` → `2.0` (`2.4`) | L0, L1, L2 | `{ llm_score: 0..100, explanation: string, safety_tips: string[] }` |
| `Final Score` | `2.5` → `2.6` | L2 | `{ risk_score: 0..100, risk_level: "Low"\|"Medium"\|"High", floors_applied: string[] }` |
| `Rule/ML/LLM Scores, Spans & Category` (`Category, Radar, Spans & Advice`) | `2.0` (`2.6`) → `5.0` | L1, L2 | Complete text threat result including `scam_category`, 5-axis `radar`, `highlight_spans`, and `advice` |
| `Parsed Host` | `3.1` → `3.2` | L2 | Normalized scheme, punycode-decoded hostname, port, path |
| `Safe URL` / `Public URL` / `Public Host` | `3.2` → `3.4`, `3.3`, `3.5` | L2 | SSRF-cleared URL/hostname confirmed to resolve only to public IPs |
| `Feed Refresh Request` (`12h Feed Sync` / `12h Refresh`) | `3.0` (`3.4`) → `OPENPHISH FEED SERVICE` | L0, L1, L2 | HTTPS GET refresh when `D2` TTL (`12h`) expires |
| `Active Phishing List` | `OPENPHISH FEED SERVICE` → `(0)` / `3.0` (`3.4`) | L0, L1, L2 | Newline-delimited list of active phishing URLs stored in `D2` |
| `Lookup / Cache` (`Read / Write`) | `3.0` (`3.4`) ↔ `D2` | L1, L2 | Cache hit/miss lookup and atomic cache refresh write |
| `DNS / TLS / RDAP / HTTP Probes` (`Probes`) | `3.0` (`3.5`) → `INTERNET INFRASTRUCTURE` | L0, L1, L2 | Parallel DNS A/AAAA/MX, TLS handshake, RDAP lookup, and HTTP HEAD/GET probes |
| `IPs, Cert, Domain Age, Status` (`Infra Telemetry` / `Telemetry`) | `INTERNET INFRASTRUCTURE` → `3.0` (`3.5`) | L0, L1, L2 | Resolved IPs, TLS issuer/expiry, domain registration age, HTTP redirect chain & status |
| `Feed Match` / `Structural Syntax Points` / `Check Statuses` | `3.4`, `3.3`, `3.5` → `3.6` | L2 | Boolean OpenPhish hit, weighted syntax points (15 indicators), and per-check pass/warn/fail statuses |
| `URL Score, Verdict & Checks` (`Verdict & Score`) | `3.0` (`3.6`) → `5.0` | L1, L2 | `{ url_verdict: 4-tier enum, threat_score: 0..100, checks: CheckCard[] }` |
| `Model Weights Fetch Request` (`Download Weights`) | `4.0` → `HUGGING FACE MODEL HUB` | L0, L1 | Model repo ID & revision request on cold cache |
| `Pretrained ViT / Smaug Weights` (`ViT / Smaug Files`) | `HUGGING FACE MODEL HUB` → `4.0` | L0, L1 | Model safetensors/config files cached into `D3` |
| `Cache Weights` / `Loaded Pipeline` | `4.0` ↔ `D3` | L1 | Local model checkpoint write and in-memory pipeline load |
| `AI Image Verdict & Probabilities` | `4.0` → `5.0` | L1 | `{ verdict: string, ai_probability: float, real_probability: float, model_name: string }` |
| `Risk Report, Highlights, Verdicts & Safety Tips` (`Unified Risk Report, Highlights & Advice`) | `5.0` → `END USER` | L0, L1 | Final HTTP 200 JSON response rendered by Explainability UI |

---

## 5. Core Data Element Definitions

| Data Element | Type & Constraints | Description |
| --- | --- | --- |
| `risk_score` | Integer (`0`–`100`) | Composite threat score after 40/35/25 renormalization and Evidence (`>= 75`) / Agreement (`>= 71`) floors |
| `risk_level` | Enum (`Low`, `Medium`, `High`) | Human-readable severity tier derived from `risk_score` |
| `rule_score` | Integer (`0`–`100`) | Score produced by the 19 static + 10 compound heuristic rules after 4 FP guards |
| `ml_score` | Integer (`0`–`100`) | Scaled fraud probability from TF-IDF (5k bigrams) + Logistic Regression |
| `llm_score` | Integer (`0`–`100`) \| `null` | Risk score from Groq `openai/gpt-oss-20b` (`null` when fallback mode is active) |
| `matches` | `string[]` | Human-readable list of triggered red-flag indicators driving the verdict |
| `highlight_spans` | `Array<{ start: int, end: int, label: string, category: string, severity: string }>` | Non-overlapping character offset ranges used exclusively by the Explainability UI Span Highlighter |
| `scam_category` | `string` | Primary threat classification (e.g., `Job & Internship Scam`, `UPI / Bank KYC Fraud`, `Electricity / Utility Disconnect Scam`, `Investment / Crypto Multiplier Scam`, `Scholarship / Grant / Prize Scam`, `Safe / Low Risk`) |
| `radar_data` | `Array<{ axis: string, score: int }>` (5 axes) | Scores for the Recharts 5-Axis Radar (`Urgency`, `Financial`, `Links`, `Trust`, `Tone`) |
| `url_verdict` | Enum (4 verdicts: `Safe`, `Suspicious`, `High Risk / Phishing`, `Unreachable / Blocked`) | Resolved URL assessment from Process `3.6` |
| `explanation` | `string` | Grounded plain-language summary citing detected evidence (from Groq LLM or deterministic fallback) |
| `safety_tips` | `string[]` | Actionable next steps tailored to the detected scam category |
| `ai_probability` | Float (`0.0`–`1.0`) | Estimated probability that an uploaded image is AI-generated from the lazy ViT / Smaug detector |
