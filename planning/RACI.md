# ScamXRay — Responsibility Allocation Matrix (RACI)

**Project:** ScamXRay — Multi-Layer Threat Intelligence & Scam Detection System  
**Team Members:**
- **VP** — Vidyashree Patil (`@Vidyashree-Patil489`) — Team Lead & Core Platform Architect
- **VS** — V Sanjana — Requirements, Process & Ethics Lead
- **PK** — Preeksha Kumari (`@prekshaku`) — Project Planning, URL/Image & Report Lead
- **RR** — Riya Raj — Design Modeling, UI Accessibility & Presentation Lead

---

## 1. RACI Legend

| Code | Meaning | Definition |
| --- | --- | --- |
| **R** | **Responsible** | Executes the deliverable / writes the code, diagram, or document |
| **A** | **Accountable** | Final reviewer / approver ensuring quality, consistency, and rubric compliance (exactly one per task) |
| **C** | **Consulted** | Provides domain input, technical context, or peer review before merge |
| **I** | **Informed** | Kept updated on progress and final merged state via Kanban board & PRs |

---

## 2. Deliverable-Level RACI Matrix

| WBS ID | Work Package / Deliverable | Vidyashree (VP) | Sanjana (VS) | Preeksha (PK) | Riya (RR) |
| --- | --- | :---: | :---: | :---: | :---: |
| `1.1` | Repository Setup, Core Platform & Deployment (`render.yaml`, `README.md`) | **R / A** | I | C | C |
| `1.2` | Kanban Board, WBS, Gantt Schedule, RACI & Risk Register | C | C | **R / A** | C |
| `2.1` | Requirements Specification (`requirements/requirements.md`) | C | **R / A** | I | C |
| `2.2` | Iterative & Incremental Process Model (`diagrams/process_model.drawio`) | C | **R / A** | C | I |
| `3.1` | Layered System Architecture (`architecture.png/.drawio/.md`) | **R / A** | I | C | C |
| `3.2` | Balanced DFDs (L0, L1, L2 Text & URL) & Data Dictionary | C | I | C | **R / A** |
| `3.3` | UML Sequence Diagram & State Transitions (`sequence_diagram.*`) | C | I | I | **R / A** |
| `4.1` | Scam Category Rules, Classifier & `pytest` Regression Tests | **A** | **R** | I | I |
| `4.2` | URL / SSRF Security Extensions, AI Image Checks & Unit Tests | **A** | I | **R** | I |
| `4.3` | Frontend Accessibility (ARIA/Keyboard) & Highlight Span Tests | **A** | I | I | **R** |
| `5.1` | Ethical Issue-Mitigation Matrix & Citations (`report/ethics.md`) | C | **R / A** | C | C |
| `5.2` | Final CCA Report PDF (`report/ScamXRay_CCA_Report.pdf`) | C | C | **R / A** | C |
| `5.3` | Presentation Slides & Visual Walkthrough | C | C | C | **R / A** |
| `5.4` | Pull Request Reviews, Test Verification & Merges into `main` | **R / A** | C | C | C |
| `5.5` | Live Oral Demonstration & Instructor Q&A | **R / A** | **R** | **R** | **R** |

---

## 3. Balanced Workload & Oral Demo Distribution

| Member | Primary Ownership Summary | Estimated Effort | Oral Demonstration Speaking Slot |
| --- | --- | :---: | --- |
| **Vidyashree Patil** | Core Platform, Architecture, Deployment, Scalability, PR Merges | 28 hrs (26%) | Architecture, Tech Stack, Deployment/Scalability, GitHub Repo Walkthrough & Live Demo |
| **V Sanjana** | Requirements, Process Model, Ethics Checklist, Scam Category Feature PR | 29 hrs (27%) | Problem Statement, Users & Scope, Process Model Justification & Ethics Mitigations |
| **Preeksha Kumari** | Project Board, WBS/Gantt/RACI/Risks, URL/Image Feature PR, Final Report PDF | 29 hrs (27%) | Project Planning Board (Tasks, Owners, Milestones, Risks) & URL/Testing Q&A |
| **Riya Raj** | DFD L0/L1/L2 (Text & URL), Data Dictionary, Sequence Diagram, UI A11y PR, Slides | 28 hrs (26%) | Balanced DFD Decomposition (`0 → 1 → 2`) & Sequence Scenario + State Transitions |
