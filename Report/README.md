# FinGuard AI — Academic & Technical Project Documentation

## 1. Purpose of This Documentation

This `Report/` directory contains the complete technical and academic documentation package for **FinGuard AI** (*AI-Powered Fraud Detection & Graph Intelligence Platform*). It has been prepared directly from an inspection of the live source code, model checkpoint, dataset artifacts, and executed test suites in the repository so that it can serve two roles:

1. **Technical Reference:** A reliable guide for developers and maintainers to understand the Next.js App Router frontend, the FastAPI backend API, the PyTorch Geometric Graph Attention Network (`GATFraudDetector`) pipeline, the NetworkX transaction graph builder, and the `GNNExplainer` attribution subsystem.
2. **Academic Report & Viva Preparation:** Structured, formal chapter material suitable for compiling a final-year undergraduate engineering project report and preparing for oral examination (viva voce).

---

## 2. Documentation Structure and Chapter Overview

| File | Chapter / Document | Summary of Contents |
| :--- | :--- | :--- |
| [`01_Introduction.md`](01_Introduction.md) | Chapter 1: Introduction | Project background, relevance of graph-based fraud detection, problem statement, motivation, objectives, proposed solution, scope, key features, advantages, and limitations/assumptions. |
| [`02_System_Requirement_and_Analysis.md`](02_System_Requirement_and_Analysis.md) | Chapter 2: System Requirement & Analysis | Existing vs. proposed systems, functional and non-functional requirements, verified hardware/software specifications, technology stack, feasibility study, user requirements, constraints, and dataset assumptions. |
| [`03_System_Design.md`](03_System_Design.md) | Chapter 3: System Design | Overall layered architecture, frontend/backend design, 2-layer GAT architecture, graph construction methodology, preprocessing pipeline, scoring/XAI workflows, API contract, error handling, and security controls. |
| [`04_Implementation.md`](04_Implementation.md) | Chapter 4: Implementation | Step-by-step walkthrough of environment setup, frontend routes/components, FastAPI routers/services, CSV validation, PyTorch Geometric tensorization, GAT scoring, Force-Graph visualization, GNNExplainer integration, and key design decisions. |
| [`05_Testing.md`](05_Testing.md) | Chapter 5: Testing | Testing strategy, unit/integration/API/E2E/responsive checks, verified execution results (`pytest`, `vitest`, `eslint`, `tsc`, `next build`, Playwright Chrome QA, `models/evaluate.py`), structured test case tables, and known defects. |
| [`06_Results_and_Discussion.md`](06_Results_and_Discussion.md) | Chapter 6: Results & Discussion | Implemented feature overview, dataset processing outcomes, genuine runtime API predictions, graph analytics, GNNExplainer outputs, live application screenshots, model evaluation status, limitations, and objective attainment. |
| [`07_Conclusion_and_Future_Scope.md`](07_Conclusion_and_Future_Scope.md) | Chapter 7: Conclusion & Future Scope | Summary of work completed, achieved objectives, practical applicability, clearly separated current limitations, and realistic future enhancements (model, scalability, persistence, deployment). |
| [`08_References.md`](08_References.md) | Chapter 8: References | Verifiable academic papers (GNN, GAT, GraphSAGE, GCN, GNNExplainer), IEEE-CIS dataset reference, and official framework/library documentation. |
| [`DOCUMENTATION_AUDIT.md`](DOCUMENTATION_AUDIT.md) | Verification & Audit Report | Complete post-generation audit tracking verified facts, source files inspected, test discrepancies, screenshot inventory, and items needing manual confirmation. |

---

## 3. Diagram Locations (`Report/diagrams/`)

All system diagrams are authored in Mermaid syntax inside `Report/diagrams/` and referenced from the main chapters:

- [`diagrams/system_architecture.md`](diagrams/system_architecture.md) — End-to-end layered architecture (Next.js 15, FastAPI, Python ML/Graph/XAI, filesystem storage, legacy Streamlit reference).
- [`diagrams/system_workflow.md`](diagrams/system_workflow.md) — Offline data/training pipeline and live web application workflows.
- [`diagrams/use_case_diagram.md`](diagrams/use_case_diagram.md) — Analyst and ML Operator use cases across the 6 web routes and CLI/notebook tools.
- [`diagrams/data_flow_diagram.md`](diagrams/data_flow_diagram.md) — Level-0 Context DFD and Level-1 detailed Data Flow Diagram.
- [`diagrams/component_diagram.md`](diagrams/component_diagram.md) — Module and package dependency map across `frontend/`, `backend/`, `utils/`, `models/`, `graph/`, `explainability/`, and `preprocessing/`.
- [`diagrams/sequence_diagram.md`](diagrams/sequence_diagram.md) — Sequence diagrams for single-transaction GAT prediction and `GNNExplainer` execution.

---

## 4. Recommended Reading Order

1. **Academic / Viva Review:** Read `01_Introduction.md` through `08_References.md` sequentially, consulting `diagrams/` alongside Chapters 3 and 4.
2. **Developer Onboarding:** Start with `diagrams/system_architecture.md`, `03_System_Design.md`, and `04_Implementation.md`, then review `05_Testing.md` and `DOCUMENTATION_AUDIT.md` for current build/test status.

---

## 5. Important Verification Notes

- **Source of Truth:** All architectural descriptions, API endpoints, schema fields, package versions, and dataset dimensions in this documentation were verified directly from the repository source files, `saved_models/fraud_gat_model.pt`, `dataset/processed.csv`, and live command executions.
- **Discrepancies with Older Docs:** Earlier documents in the repository (such as root `README.md`, `AGENT.md`, and `DEVELOPMENT_CHECKLIST.md`) contained several outdated descriptions (for example, dark-theme color tokens that have since been replaced by a light theme in `frontend/src/app/globals.css`, a 14-feature list in `AGENT.md` that differed slightly from the checkpoint's actual `feature_columns`, and pre-existing unused-file TypeScript errors). Those differences are documented transparently in Chapters 4, 5, and `DOCUMENTATION_AUDIT.md`.
- **No Fabricated Metrics:** No training-split accuracy, precision, recall, F1, or AUROC report from the saved checkpoint's original training run is persisted in the repository. Consequently, this documentation reports only directly observed runtime outputs, the synthetic smoke evaluation from `models/evaluate.py`, and explicitly marks unverified real-dataset test metrics as unavailable without retraining.
