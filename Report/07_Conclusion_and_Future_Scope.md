# Chapter 7: Conclusion and Future Scope

## 7.1 Project Summary

**FinGuard AI** demonstrates an end-to-end, graph-based financial fraud detection and explainability platform built around the IEEE-CIS Fraud Detection dataset (`590,540` transactions). By representing payments as nodes linked through shared entity attributes (`card1` and `addr1`), scoring them with a two-layer PyTorch Geometric Graph Attention Network (`GATFraudDetector`), visualizing multi-transaction clusters in an interactive 2D force-directed canvas, and generating post-hoc explanations with `GNNExplainer`, the project bridges relational deep learning and practical analyst workflows.

The system is delivered as a decoupled web application pairing a **Next.js 15** TypeScript frontend (`6` routes) with a **FastAPI** backend (`18` endpoints across `7` routers) and a modular Python ML/Graph/XAI core, alongside a preserved legacy Streamlit reference interface (`app.py`).

---

## 7.2 Objectives Achieved

| Objective | Status | Summary of Realization |
| :--- | :--- | :--- |
| Data Loading, Cleaning & Feature Engineering | **Achieved** | Offline scripts (`preprocessing/`) and `02_Feature_Engineering.ipynb` merged IEEE-CIS tables (`590,540 × 434`) into a clean `20`-column numeric dataset (`dataset/processed.csv`) with zero missing values. |
| Transaction Relationship Graph Construction | **Achieved** | `FraudGraphBuilder` and `GraphUtils` (`graph/`) construct undirected NetworkX graphs over shared attributes with degree-bounded star protection (`max_group_size = 30`). |
| GNN / GAT Fraud Scoring | **Achieved** | `GATFraudDetector` (`14` input features, `4` attention heads, `21,058` parameters) is preloaded at FastAPI startup and supports single lookup, custom manual scoring, and batch scoring up to `1,500` rows. |
| Explainable AI (`GNNExplainer`) | **Achieved** | `FraudGNNExplainer` computes feature, edge, and neighbor importance magnitudes (`0..1`) paired with local entity subgraph context and CSV/JSON downloads. |
| Interactive Web Application & REST API | **Achieved** | Six Next.js workspaces communicate cleanly with `18` FastAPI endpoints with upload validation (`200 MB` streaming cap), `.bak` backups, and error redaction. |
| Automated Verification | **Partially Achieved** | Backend `pytest` (`11/11`), frontend `vitest` (`15/15`), ESLint (`0` errors), and desktop Chrome workflows (`6/6`) pass; orphaned files (`Sidebar.tsx`, `OverviewDashboard.tsx`) require cleanup to unblock `tsc` and `npm run build`. |

---

## 7.3 Overall System Contribution

1. **Unified Graph + XAI Pipeline:** Integrates preprocessing, graph construction, GAT scoring, and `GNNExplainer` behind a consistent Python pipeline (`utils/gnn_pipeline.py`) and typed REST contract.
2. **Transparent Attribution Design:** Separates neural `GNNExplainer` importance magnitudes (`0..1`) from deterministic graph neighborhood counts and explicitly discloses sample-size sensitivity in the UI.
3. **Engineering Safeguards:** Implements chunked upload size enforcement (`413`), schema validation (`400`), overwrite confirmation (`409` + `.bak`), canonical node ID normalization, and HTTP `500` error redaction.

---

## 7.4 Practical Applications

- **Academic & Research Demonstration:** Teaching and evaluating relational fraud detection, graph attention mechanisms, and post-hoc GNN explainability on financial transaction data.
- **Analyst Investigation Prototyping:** Exploring how shared card identifiers (`card1`) or billing addresses (`addr1`) connect transactions into candidate fraud rings.
- **CSV Risk Triage:** Allowing non-technical reviewers to upload formatted payment batches (up to `1,500` rows per batch) and export risk scores for manual review.

---

## 7.5 Current Limitations

The following constraints characterize the **currently implemented** system:

1. **Sampled Subgraph Inference:** Scoring and explainability operate on bounded stratified samples (`200`–`5,000` rows) rather than the full `590,540`-node graph, causing probability variation across sample sizes.
2. **Fixed 14-Feature Checkpoint Schema:** Inference is strictly tied to the `14` numeric columns and `StandardScaler` stored in `saved_models/fraud_gat_model.pt`.
3. **Binary Decision Cutoff & Unsigned XAI:** Classification uses a fixed `0.50` threshold (`Low Risk` / `High Risk`), and `GNNExplainer` masks provide unsigned magnitudes (`0..1`) without directional polarity.
4. **No Persistent Database or Authentication:** Predictions, explanations, and audit histories are stateless and disappear on reload/restart; no login or RBAC exists.
5. **Unrecorded Historical Training Metrics & Unused Legacy UI Type Errors:** Saved model evaluation metrics on the real dataset are not persisted in the repository, and two unused legacy React components (`Sidebar.tsx`, `OverviewDashboard.tsx`) currently break `tsc` / `next build`.

---

## 7.6 Future Enhancements *(Proposed — Not Yet Implemented)*

All items below represent realistic future work clearly separated from current functionality:

1. **Codebase Hygiene & Build Restoration:** Remove or update unused `Sidebar.tsx` and `OverviewDashboard.tsx` (and the unused `Badge` import in `ExplainabilityWorkspace.tsx`) so `npx tsc --noEmit` and `npm run build` pass cleanly.
2. **Benchmark Evaluation & Calibration Study:** Retrain and evaluate `GATFraudDetector` alongside the existing `GCNFraudDetector` and `GraphSAGEFraudDetector` implementations on a reproducible temporal/stratified split of `processed.csv`, logging AUROC, PR-AUC, F1, confusion matrices, and threshold sensitivity curves.
3. **Model Architecture Improvements:**
   - **Temporal & Heterogeneous Graphs:** Incorporate `TransactionDT` directly via temporal edge encoding (TGN / TGAT) or bipartite heterogeneous graphs (`Transaction`–`Card`–`Address`–`Device`) instead of homogeneous `Transaction`–`Transaction` projections.
   - **Inductive Mini-Batch Sampling:** Adopt PyTorch Geometric `NeighborLoader` to enable inductive scoring on large graphs without full-sample memory bottlenecks.
   - **Probability Calibration & Multi-Tier Alerting:** Apply temperature scaling or isotonic calibration and configurable review tiers (e.g., Low / Review / High Risk) based on analyst precision-recall targets.
4. **Scalability & Persistence Upgrades:**
   - **Database & Graph Store:** Add PostgreSQL for prediction audit logs/user accounts and optionally Neo4j or RedisGraph for persistent multi-hop fraud ring queries.
   - **Asynchronous Task Queue:** Offload long `GNNExplainer` runs and large batch CSV scoring (`>1,500` rows) to background workers (e.g., Celery or RQ) with job status polling.
5. **Production & Real-World Integration:**
   - **Streaming Scoring API:** Integrate with event streams (Kafka) for near-real-time payment scoring paired with analyst feedback loops (human-in-the-loop labels for drift detection and periodic retraining).
   - **Authentication & Deployment:** Add OAuth2/JWT authentication, TLS termination, Docker Compose containerization for Next.js + FastAPI, and automated CI/CD regression pipelines.
