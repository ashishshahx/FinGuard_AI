# Component Diagram — FinGuard AI

This diagram shows the structural decomposition and dependency relationships across the frontend modules, backend routers/services, and Python ML packages.

## Component Diagram

```mermaid
flowchart TB
    subgraph Frontend["frontend/src/"]
        Layout["components/layout/ (AppShell, Header, MobileSidebar, NavIcon)"]
        Overview["components/overview/HomeLanding.tsx"]
        UploadUI["components/upload/ (UploadWorkspace, UploadDropzone, StoredDatasetsPanel, UploadResultPanel, OverwriteConfirmDialog)"]
        EdaUI["components/eda/ (EdaWorkspace, EdaOverviewSection, EdaDistributionsSection, EdaQualitySection, EdaStatisticalSection)"]
        PredUI["components/prediction/ (PredictionWorkspace, SinglePredictionPanel, BatchPredictionPanel, PredictionResultCard)"]
        GraphUI["components/graph/ (GraphWorkspace, ForceGraphCanvas, ForceGraphCanvasInner, GraphAnalyticsPanels)"]
        ExplainUI["components/explainability/ (ExplainabilityWorkspace, ExplainSummaryCard, ExplainFeatureChart)"]
        SharedUI["components/shared/ & components/ui/ (CheckFraudModal, DatasetSelectBar, KpiCard, ErrorBanner, SegmentedTabs)"]
        Lib["lib/api.ts, lib/constants.ts, lib/upload-validation.ts, lib/csv-export.ts, hooks/useBackendStatus.tsx"]
    end

    subgraph Backend["backend/"]
        Entry["main.py (FastAPI + Lifespan + CORS)"]
        Core["core/ (config.py, state.py, exceptions.py, logging.py)"]
        Routers["routers/ (health, datasets, eda, transactions, prediction, graph, explainability)"]
        Services["services/ (dataset_service, eda_service, transaction_service, prediction_service, graph_service, explain_service, serializers, upload_utils)"]
        Schemas["schemas/ (common, datasets, eda, transactions, prediction, graph, explainability)"]
    end

    subgraph CoreML["ML, Graph & XAI Packages"]
        Utils["utils/ (gnn_pipeline.py, config.py, metrics.py, helper.py, logger.py)"]
        Models["models/ (gat_model.py, gcn_model.py, graphsage_model.py, train.py, evaluate.py, predict.py)"]
        GraphPkg["graph/ (graph_builder.py, graph_utils.py, graph_visualizer.py)"]
        XaiPkg["explainability/ (gnn_explainer.py, explanation_visualizer.py)"]
        PrepPkg["preprocessing/ (data_loader.py, cleaning.py, feature_engineering.py, encoding.py)"]
    end

    Layout --> SharedUI
    Overview --> SharedUI
    UploadUI --> Lib
    EdaUI --> Lib
    PredUI --> Lib
    GraphUI --> Lib
    ExplainUI --> GraphUI
    ExplainUI --> Lib
    SharedUI --> Lib

    Lib -- "REST + Multipart HTTP" --> Entry
    Entry --> Core
    Entry --> Routers
    Routers --> Schemas
    Routers --> Services
    Services --> Core

    Services --> Utils
    Services --> GraphPkg
    Utils --> Models
    Utils --> GraphPkg
    Utils --> XaiPkg
    Models --> GraphPkg
    PrepPkg --> Utils
```

## Component Coupling Observations

- **Clean Frontend–Backend Contract:** Frontend components never import Python or filesystem paths directly; all server interactions pass through `apiClient` in `frontend/src/lib/api.ts` and TypeScript interfaces in `frontend/src/types/api.ts` mirroring `backend/schemas/*.py`.
- **Client-Only Canvas Isolation:** `ForceGraphCanvas.tsx` wraps `ForceGraphCanvasInner.tsx` using `next/dynamic(..., { ssr: false })` because `react-force-graph-2d` depends on browser `<canvas>` and `window` APIs.
- **Shared Graph & Pipeline Reuse:** Both `graph_service.py` and `explain_service.py` reuse `FraudGraphBuilder` and `canonical_node_id()`, while `prediction_service.py` and `explain_service.py` reuse `utils/gnn_pipeline.py` with the preloaded `AppState` model bundle.
- **Note on Unused Legacy Frontend Components:** `frontend/src/components/layout/Sidebar.tsx` and `frontend/src/components/overview/OverviewDashboard.tsx` remain in the repository from an earlier UI iteration and reference an obsolete `stepNumber` field on `NavRouteItem`. Active routes render `Header.tsx` and `HomeLanding.tsx`.
