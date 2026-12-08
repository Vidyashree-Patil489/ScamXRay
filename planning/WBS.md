# ScamXRay — Work Breakdown Structure (WBS)

**Project:** ScamXRay — Multi-Layer Threat Intelligence & Scam Detection System  
**Planning Owner:** Preeksha Kumari (`@prekshaku`)  
**Timeline:** 6 Weeks (6 Milestones: `M1`–`M6`) | **Board:** GitHub Projects (Kanban: `Backlog` → `To Do` → `In Progress` → `Review` → `Done`)

---

## 1. Hierarchical WBS Overview

```text
ScamXRay CCA Project (100%)
├── 1.0 Project Initiation, Repository & Core Platform
│   ├── 1.1 Repository Setup, Branch Protection & Core Platform Integration
│   └── 1.2 Project Management Board, WBS, Schedule & Risk Register
├── 2.0 Requirements & Software Process Engineering
│   ├── 2.1 Problem Statement, Stakeholders, Scope, FR/NFR & Assumptions
│   └── 2.2 Iterative & Incremental Process Model Diagram & Justification
├── 3.0 Software Design & System Modelling
│   ├── 3.1 Layered System Architecture, Tech Stack, Deployment & Scalability
│   ├── 3.2 Balanced Data Flow Diagrams (Level 0, Level 1, Level 2 Text & URL) & Data Dictionary
│   └── 3.3 UML Sequence Diagram, State Transitions & Alternative/Error Flows
├── 4.0 Feature Extensions, Security Hardening & Verification
│   ├── 4.1 Multi-Scam Category Rule Extension & Regression Tests
│   ├── 4.2 URL / SSRF Security Extensions, AI Image Checks & Unit Tests
│   └── 4.3 Frontend Accessibility (ARIA / Keyboard) & Highlight Span Tests
└── 5.0 Ethics Audit, Integration, Final Report & Oral Demo
    ├── 5.1 Ethical Issue-Mitigation Matrix, Professional Statement & Citations
    └── 5.2 Final CCA Report PDF, Presentation Slides & Live Team Demo
```

---

## 2. Detailed Work Packages, Dependencies & Deliverables

| WBS ID | Work Package | Primary Owner | Support | Effort (Hrs) | Schedule | Dependencies | Deliverable / Acceptance Criteria |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `1.1` | Repo Setup, Branch Protection & Core Platform | Vidyashree Patil | All | 14 | W1–W2 | None | `backend/`, `frontend/`, `README.md`, `.gitignore`, `render.yaml`, `Procfile`, collaborator invites |
| `1.2` | Project Board, WBS, Gantt Schedule & Risk Register | Preeksha Kumari | Vidyashree | 8 | W1–W2 | `1.1` | Kanban board (`Backlog`→`Done`), `planning/WBS.md`, `Gantt_Chart.xlsx`, `RACI.md`, `Risk_Register.md` |
| `2.1` | Requirements Specification (SRS) | V Sanjana | Vidyashree | 8 | W2–W3 | `1.1` | `requirements/requirements.md` (Problem, Stakeholders, Scope, `FR-01`–`FR-10`, `NFR-01`–`NFR-06`) |
| `2.2` | Process Model Diagram & Justification | V Sanjana | Preeksha | 5 | W2–W3 | `2.1` | `diagrams/process_model.drawio` + written justification in `requirements.md` |
| `3.1` | System Architecture, Stack & Scalability | Vidyashree Patil | Riya | 8 | W3–W4 | `2.1` | `diagrams/architecture.png`, `architecture.drawio`, `architecture.md` |
| `3.2` | Balanced DFDs (L0/L1/L2 Text & URL) & Data Dictionary | Riya Raj | Vidyashree | 12 | W3–W4 | `2.1` | `DFD_Level_0`, `DFD_Level_1`, `DFD_Level_2_Text`, `DFD_Level_2_URL` (`.png` + `.drawio`), `data-dictionary.md` |
| `3.3` | UML Sequence Diagram & State Transitions | Riya Raj | Vidyashree | 6 | W4 | `3.1`, `3.2` | `diagrams/sequence_diagram.png`, `sequence_diagram.drawio`, normal + fallback/error flows |
| `4.1` | Scam Category Rules, Classifier & Regression Tests | V Sanjana | Vidyashree | 10 | W4–W5 | `2.1` | Feature branch PR + `pytest` coverage (scam variants + Hinglish/OCR + genuine controls) |
| `4.2` | URL Security / SSRF & AI Image Verification Tests | Preeksha Kumari | Vidyashree | 10 | W4–W5 | `3.1` | Feature branch PR + URL shortener/brand/SSRF & AI image detector tests |
| `4.3` | Frontend Accessibility (ARIA / Keyboard) & Span Tests | Riya Raj | Vidyashree | 10 | W4–W5 | `3.1` | Feature branch PR + ARIA/keyboard enhancements + `frontend/tests/highlight.test.js` + clean build |
| `5.1` | Ethical Checklist, Impact-Mitigation Table & Citations | V Sanjana | All | 6 | W5 | `3.1`–`4.3` | `report/ethics.md` covering all 6 CCA ethical areas + OWASP/ACM alignment + licenses |
| `5.2` | Final CCA Report PDF, Slides & Team Demo Rehearsal | Preeksha Kumari | Riya, All | 11 | W6 | `1.1`–`5.1` | `report/ScamXRay_CCA_Report.pdf`, presentation slides, full 4-member oral demo rehearsal |

---

## 3. Project Milestones

| Milestone | Target Week | Completion Gate | Status |
| --- | --- | --- | --- |
| **M1 — Platform & Board Ready** | End of Week 2 | Core codebase, `.gitignore`, README, and Kanban board live with all cards assigned | Completed |
| **M2 — Requirements & Process Baseline** | End of Week 3 | `requirements.md` and `process_model.drawio` reviewed and merged | Completed |
| **M3 — Design Models Frozen** | End of Week 4 | Architecture, balanced DFD L0/L1/L2 (Text & URL), Data Dictionary, and Sequence Diagram verified | Completed |
| **M4 — Feature PRs & Automated Tests Green** | End of Week 5 | All backend `pytest` and frontend `npm test` / `npm run build` checks green | Completed |
| **M5 — Ethics Audit & Integration Review** | End of Week 5 | `report/ethics.md` finalized, zero secrets in repo, consistency audit passed | Completed |
| **M6 — Final Submission & Oral Demo** | End of Week 6 | `ScamXRay_CCA_Report.pdf` exported, slides finalized, all 4 speakers rehearsed | Ready |
