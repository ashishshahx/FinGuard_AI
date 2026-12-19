"""Integration and validation tests for the FinGuard AI FastAPI backend."""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client: TestClient):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "processed.csv" in data["datasets_available"]
    assert data["model_available"] is True
    assert data["model_loaded"] is True
    assert data["model_metadata"]["input_dim"] == 14
    assert len(data["model_metadata"]["feature_columns"]) == 14


def test_list_datasets(client: TestClient):
    resp = client.get("/api/datasets")
    assert resp.status_code == 200
    data = resp.json()
    names = {item["name"]: item for item in data["datasets"]}
    assert "processed.csv" in names
    assert names["processed.csv"]["available"] is True
    assert names["processed.csv"]["size_bytes"] > 0


def test_upload_inspect_csv_and_protect_processed_overwrite(client: TestClient):
    csv_content = "TransactionID,isFraud,TransactionAmt,card1\n1001,0,50.5,1111\n1002,1,120.0,1111\n"

    # Inspection mode (does not write to disk)
    resp = client.post(
        "/api/datasets/upload",
        files={"file": ("sample.csv", io.BytesIO(csv_content.encode("utf-8")), "text/csv")},
        data={"save_as": "none", "preview_rows": "5"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["rows"] == 2
    assert body["columns"] == 4
    assert body["validation"]["has_required_columns"] is True
    assert body["validation"]["has_gat_features"] is False
    assert body["saved"] is False

    # Attempt overwrite of processed.csv without confirmation -> 409 Conflict
    conflict_resp = client.post(
        "/api/datasets/upload",
        files={"file": ("sample.csv", io.BytesIO(csv_content.encode("utf-8")), "text/csv")},
        data={"save_as": "processed.csv", "confirm_overwrite": "false"},
    )
    assert conflict_resp.status_code == 409
    assert conflict_resp.json()["error"]["code"] == "OVERWRITE_CONFIRMATION_REQUIRED"

    # Attempt overwrite of processed.csv with confirmation but missing GAT features -> 400
    schema_resp = client.post(
        "/api/datasets/upload",
        files={"file": ("sample.csv", io.BytesIO(csv_content.encode("utf-8")), "text/csv")},
        data={"save_as": "processed.csv", "confirm_overwrite": "true"},
    )
    assert schema_resp.status_code == 400
    assert schema_resp.json()["error"]["code"] == "INCOMPATIBLE_GAT_SCHEMA"


def test_upload_rejects_non_csv_and_empty_file(client: TestClient):
    bad_ext = client.post(
        "/api/datasets/upload",
        files={"file": ("notes.txt", io.BytesIO(b"hello"), "text/plain")},
    )
    assert bad_ext.status_code == 400
    assert bad_ext.json()["error"]["code"] == "INVALID_FILE_TYPE"

    empty_csv = client.post(
        "/api/datasets/upload",
        files={"file": ("empty.csv", io.BytesIO(b""), "text/csv")},
    )
    assert empty_csv.status_code == 400
    assert empty_csv.json()["error"]["code"] == "EMPTY_FILE"


def test_eda_endpoints(client: TestClient):
    summary = client.get("/api/eda/summary?dataset=processed.csv&sample_rows=1000&preview_rows=5")
    assert summary.status_code == 200
    s_data = summary.json()
    assert s_data["total_rows"] == 1000
    assert s_data["total_columns"] == 20
    assert s_data["fraud_analysis"]["available"] is True
    assert len(s_data["preview"]) == 5

    dists = client.get("/api/eda/distributions?dataset=processed.csv&sample_rows=1000")
    assert dists.status_code == 200
    d_data = dists.json()
    assert d_data["has_transaction_amt"] is True
    assert len(d_data["amount_histogram"]) == 50
    assert len(d_data["amount_by_fraud_boxplot"]) >= 1

    corr = client.get("/api/eda/correlation?dataset=processed.csv&sample_rows=1000&max_columns=10")
    assert corr.status_code == 200
    c_data = corr.json()
    assert len(c_data["columns"]) == 10
    assert len(c_data["matrix"]) == 10

    feat = client.get("/api/eda/feature?dataset=processed.csv&sample_rows=1000&column=TransactionAmt")
    assert feat.status_code == 200
    f_data = feat.json()
    assert f_data["feature_type"] == "numeric"
    assert len(f_data["histogram"]) == 50

    bad_feat = client.get("/api/eda/feature?dataset=processed.csv&sample_rows=1000&column=NONEXISTENT")
    assert bad_feat.status_code == 404


def test_transactions_list_and_detail(client: TestClient):
    list_resp = client.get("/api/transactions?dataset=processed.csv&page=1&page_size=10")
    assert list_resp.status_code == 200
    l_data = list_resp.json()
    assert len(l_data["items"]) == 10
    first_tx_id = l_data["items"][0]["TransactionID"]

    search_resp = client.get(
        f"/api/transactions?dataset=processed.csv&search={first_tx_id}&page_size=10"
    )
    assert search_resp.status_code == 200
    assert any(item["TransactionID"] == first_tx_id for item in search_resp.json()["items"])

    detail_resp = client.get(f"/api/transactions/{first_tx_id}?dataset=processed.csv")
    assert detail_resp.status_code == 200
    assert detail_resp.json()["transaction_id"] == first_tx_id

    missing_resp = client.get("/api/transactions/999999999999?dataset=processed.csv")
    assert missing_resp.status_code == 404


def test_predict_single_and_batch_and_parity(client: TestClient):
    tx_list = client.get("/api/transactions?dataset=processed.csv&page=1&page_size=5").json()
    target_tx_id = tx_list["items"][0]["TransactionID"]

    single_resp = client.post(
        "/api/predict/single",
        json={"dataset": "processed.csv", "transaction_id": target_tx_id, "sample_size": 500},
    )
    assert single_resp.status_code == 200
    s_data = single_resp.json()
    assert s_data["transaction_id"] == target_tx_id
    assert s_data["prediction_label"] in {"Fraud", "Non-Fraud"}
    assert 0.0 <= s_data["fraud_probability"] <= 1.0
    assert abs(s_data["fraud_probability"] + s_data["non_fraud_probability"] - 1.0) < 1e-4

    batch_resp = client.post(
        "/api/predict/batch",
        json={"dataset": "processed.csv", "count": 50},
    )
    assert batch_resp.status_code == 200
    b_data = batch_resp.json()
    assert b_data["scored_count"] == 50
    assert b_data["summary"]["Fraud"] + b_data["summary"]["Non-Fraud"] == 50
    assert len(b_data["predictions"]) == 50

    export_resp = client.post(
        "/api/predict/batch/export",
        json={"dataset": "processed.csv", "count": 20},
    )
    assert export_resp.status_code == 200
    assert "text/csv" in export_resp.headers["content-type"]
    assert "prediction_label" in export_resp.text

    # Custom feature vector scoring (14 GAT features from /api/health metadata)
    detail = client.get(f"/api/transactions/{target_tx_id}?dataset=processed.csv").json()
    feature_cols = client.get("/api/health").json()["model_metadata"]["feature_columns"]
    custom_features = {col: float(detail["record"][col]) for col in feature_cols}
    custom_resp = client.post(
        "/api/predict/custom",
        json={"dataset": "processed.csv", "features": custom_features, "sample_size": 300},
    )
    assert custom_resp.status_code == 200
    c_data = custom_resp.json()
    assert c_data["prediction_label"] in {"Fraud", "Non-Fraud"}
    assert c_data["classification_threshold"] == 0.5

    # Ad-hoc CSV batch prediction upload + incompatible schema check
    sample_rows = client.get("/api/transactions?dataset=processed.csv&page=1&page_size=5").json()["items"]
    cols = list(sample_rows[0].keys())
    csv_lines = [",".join(cols)]
    for r in sample_rows:
        csv_lines.append(",".join(str(r[c]) for c in cols))
    csv_bytes = "\n".join(csv_lines).encode("utf-8")

    batch_upload_resp = client.post(
        "/api/predict/batch/upload",
        files={"file": ("batch_sample.csv", io.BytesIO(csv_bytes), "text/csv")},
        data={"count": "5"},
    )
    assert batch_upload_resp.status_code == 200
    bu_data = batch_upload_resp.json()
    assert bu_data["scored_count"] == 5
    assert bu_data["total_rows_in_file"] == 5

    bad_upload = client.post(
        "/api/predict/batch/upload",
        files={"file": ("bad_batch.csv", io.BytesIO(b"TransactionID,TransactionAmt\n1,50.0\n"), "text/csv")},
        data={"count": "5"},
    )
    assert bad_upload.status_code == 400
    assert bad_upload.json()["error"]["code"] == "INCOMPATIBLE_GAT_SCHEMA"


def test_graph_network_and_export(client: TestClient):
    resp = client.get("/api/graph/network?dataset=processed.csv&entity_column=card1&limit=100&layout=spring")
    assert resp.status_code == 200
    g_data = resp.json()
    assert g_data["entity_column"] == "card1"
    assert g_data["statistics"]["nodes"] > 0
    assert len(g_data["nodes"]) == g_data["statistics"]["nodes"]
    assert len(g_data["links"]) == g_data["statistics"]["edges"]
    assert len(g_data["components"]) > 0
    node_id_set = {n["id"] for n in g_data["nodes"]}
    assert all(l["source"] in node_id_set and l["target"] in node_id_set for l in g_data["links"])

    export_resp = client.get("/api/graph/export?dataset=processed.csv&entity_column=card1&limit=100")
    assert export_resp.status_code == 200
    assert "Source,Target,Relationship" in export_resp.text

    # Combined card1+addr1 relationship graph (matching utils/config.py RELATIONSHIP_COLUMNS)
    assert "card1+addr1" in g_data["available_entity_columns"]
    combined_resp = client.get(
        "/api/graph/network?dataset=processed.csv&entity_column=card1%2Baddr1&limit=100&layout=spring"
    )
    assert combined_resp.status_code == 200
    c_graph = combined_resp.json()
    assert c_graph["entity_column"] == "card1+addr1"
    assert c_graph["statistics"]["nodes"] > 0
    assert c_graph["components"][0]["sample_node_id"] in {n["id"] for n in c_graph["nodes"]}

    combined_export = client.get(
        "/api/graph/export?dataset=processed.csv&entity_column=card1%2Baddr1&limit=100"
    )
    assert combined_export.status_code == 200
    assert "Source,Target,Relationship" in combined_export.text


def test_explain_transaction_endpoint(client: TestClient):
    tx_list = client.get("/api/transactions?dataset=processed.csv&page=1&page_size=5").json()
    target_tx_id = tx_list["items"][0]["TransactionID"]

    resp = client.post(
        "/api/explain",
        json={
            "dataset": "processed.csv",
            "transaction_id": target_tx_id,
            "entity_column": "card1",
            "max_neighbors": 20,
            "sample_size": 200,
            "top_k": 5,
        },
    )
    assert resp.status_code == 200
    e_data = resp.json()
    assert e_data["transaction_id"] == target_tx_id
    assert e_data["prediction"]["label"] in {"Fraud", "Non-Fraud"}
    assert len(e_data["feature_importance"]) == 5
    assert e_data["feature_importance"][0] is not None
    assert "feature_name" in e_data["feature_importance"][0]
    assert e_data["local_graph"]["local_nodes"] >= 1
    local_node_ids = {n["id"] for n in e_data["local_graph"]["nodes"]}
    assert all(
        l["source"] in local_node_ids and l["target"] in local_node_ids
        for l in e_data["local_graph"]["links"]
    )
    if e_data["edge_importance"]:
        assert e_data["edge_importance"][0]["source_transaction_id"] is not None


def test_batch_upload_export_and_streaming_size_limit(client: TestClient, monkeypatch):
    sample_rows = client.get("/api/transactions?dataset=processed.csv&page=1&page_size=3").json()["items"]
    cols = list(sample_rows[0].keys())
    csv_lines = [",".join(cols)]
    for r in sample_rows:
        csv_lines.append(",".join(str(r[c]) for c in cols))
    csv_bytes = "\n".join(csv_lines).encode("utf-8")

    # Export keeps original CSV columns + prediction columns
    export_resp = client.post(
        "/api/predict/batch/upload/export",
        files={"file": ("batch_sample.csv", io.BytesIO(csv_bytes), "text/csv")},
        data={"count": "3"},
    )
    assert export_resp.status_code == 200
    assert "text/csv" in export_resp.headers["content-type"]
    assert "TransactionID" in export_resp.text
    assert "prediction_label" in export_resp.text

    # Streaming upload limit enforcement on dataset & batch upload endpoints
    monkeypatch.setattr("backend.services.dataset_service.MAX_UPLOAD_BYTES", 64)
    monkeypatch.setattr("backend.services.prediction_service.MAX_UPLOAD_BYTES", 64)
    oversized = b"TransactionID,isFraud,TransactionAmt,card1\n" + b"1001,0,50.0,1111\n" * 10

    up_resp = client.post(
        "/api/datasets/upload",
        files={"file": ("too_big.csv", io.BytesIO(oversized), "text/csv")},
        data={"save_as": "none"},
    )
    assert up_resp.status_code == 413
    assert up_resp.json()["error"]["code"] == "FILE_TOO_LARGE"

    batch_big_resp = client.post(
        "/api/predict/batch/upload",
        files={"file": ("too_big.csv", io.BytesIO(oversized), "text/csv")},
        data={"count": "3"},
    )
    assert batch_big_resp.status_code == 413
    assert batch_big_resp.json()["error"]["code"] == "FILE_TOO_LARGE"


def test_http_500_redacts_internal_exception_details(monkeypatch):
    def boom(*_args, **_kwargs):
        raise RuntimeError("SECRET_INTERNAL_TRACE_DO_NOT_EXPOSE")

    monkeypatch.setattr("backend.routers.health.list_datasets", boom)
    with TestClient(app, raise_server_exceptions=False) as safe_client:
        resp = safe_client.get("/api/health")
    assert resp.status_code == 500
    body = resp.json()
    assert body["error"]["code"] == "INTERNAL_SERVER_ERROR"
    assert body["error"]["details"] is None
    assert "SECRET_INTERNAL_TRACE_DO_NOT_EXPOSE" not in resp.text


def test_explain_http_500_redacts_internal_exception_details(monkeypatch):
    def boom(*_args, **_kwargs):
        raise RuntimeError("SECRET_EXPLAIN_STACK_LEAK")

    monkeypatch.setattr("backend.services.explain_service.explain_transaction", boom)
    with TestClient(app, raise_server_exceptions=False) as safe_client:
        tx_list = safe_client.get("/api/transactions?dataset=processed.csv&page=1&page_size=1").json()
        target_tx_id = tx_list["items"][0]["TransactionID"]
        resp = safe_client.post(
            "/api/explain",
            json={
                "dataset": "processed.csv",
                "transaction_id": target_tx_id,
                "sample_size": 50,
                "top_k": 5,
            },
        )
    assert resp.status_code == 500
    body = resp.json()
    assert body["error"]["code"] == "EXPLANATION_FAILED"
    assert "SECRET_EXPLAIN_STACK_LEAK" not in resp.text


def test_saved_uploaded_dataset_accessible_across_modules(tmp_path, monkeypatch):
    """Verify save_as='uploaded_data.csv' persists cleanly in an isolated temp dir and works across EDA, Predict, Graph, and Explain."""
    import pandas as pd
    from backend.core.state import app_state

    source_csv = Path("dataset/processed.csv")
    sample_df = pd.read_csv(source_csv, nrows=40)
    csv_bytes = sample_df.to_csv(index=False).encode("utf-8")

    monkeypatch.setattr("backend.core.state.DATASET_DIR", tmp_path)
    monkeypatch.setattr("backend.services.dataset_service.DATASET_DIR", tmp_path)
    app_state.invalidate_dataset_cache()

    try:
        with TestClient(app) as isolated_client:
            up_resp = isolated_client.post(
                "/api/datasets/upload",
                files={"file": ("uploaded_fixture.csv", io.BytesIO(csv_bytes), "text/csv")},
                data={"save_as": "uploaded_data.csv", "confirm_overwrite": "false", "preview_rows": "5"},
            )
            assert up_resp.status_code == 200
            up_data = up_resp.json()
            assert up_data["saved"] is True
            assert up_data["saved_as"] == "uploaded_data.csv"

            ds_resp = isolated_client.get("/api/datasets").json()
            ds_map = {d["name"]: d for d in ds_resp["datasets"]}
            assert ds_map["uploaded_data.csv"]["available"] is True

            eda_resp = isolated_client.get("/api/eda/summary?dataset=uploaded_data.csv&sample_rows=100&preview_rows=5")
            assert eda_resp.status_code == 200
            assert eda_resp.json()["total_rows"] == 40

            tx_id = int(sample_df["TransactionID"].iloc[0])
            pred_resp = isolated_client.post(
                "/api/predict/single",
                json={"dataset": "uploaded_data.csv", "transaction_id": tx_id, "sample_size": 40},
            )
            assert pred_resp.status_code == 200
            assert pred_resp.json()["dataset"] == "uploaded_data.csv"

            graph_resp = isolated_client.get(
                "/api/graph/network?dataset=uploaded_data.csv&entity_column=card1%2Baddr1&limit=40"
            )
            assert graph_resp.status_code == 200
            assert graph_resp.json()["statistics"]["nodes"] > 0

            explain_resp = isolated_client.post(
                "/api/explain",
                json={"dataset": "uploaded_data.csv", "transaction_id": tx_id, "sample_size": 40, "top_k": 5},
            )
            assert explain_resp.status_code == 200
            assert explain_resp.json()["dataset"] == "uploaded_data.csv"
    finally:
        app_state.invalidate_dataset_cache()
