import pytest
from fastapi.testclient import TestClient
from api.main import app
import pandas as pd
import os
import time
from unittest.mock import patch, MagicMock

client = TestClient(app)


@pytest.fixture
def mock_assets_csv(tmp_path):
    d = tmp_path / "data"
    d.mkdir()
    f = d / "assets.csv"
    df = pd.DataFrame([
        ["A001", "Laptop", "Johor", "Available", 3000],
        ["A002", "Laptop", "Johor", "In use", 3500],
        ["A003", "Projector", "Johor", "Maintenance", 2200],
        ["A004", "Laptop", "Kuala Lumpur", "Available", 4000],
        ["A005", "Projector", "Kuala Lumpur", "Available", 2500],
        ["A006", "Printer", "Kuala Lumpur", "Maintenance", 1800],
        ["A007", "Projector", "Selangor", "In use", 2400],
        ["A008", "Scanner", "Selangor", "Available", 1200],
    ], columns=["Asset ID", "Asset", "Centre", "Status", "Value (RM)"])
    df.to_csv(f, index=False)
    os.environ["ADILE_DATA_FILE"] = str(f)
    yield f
    if "ADILE_DATA_FILE" in os.environ:
        del os.environ["ADILE_DATA_FILE"]
    # teardown: remove any uploaded.csv created during tests
    try:
        from pathlib import Path as _P
        up = _P("data/uploaded.csv")
        if up.exists():
            up.unlink()
    except Exception:
        pass


def test_health_ok(mock_assets_csv):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ask_count_johor_laptops_returns_2(mock_assets_csv):
    response = client.post("/ask", json={"question": "How many laptops are at the Johor centre?"})
    assert response.status_code == 200
    assert response.json()["result"] == 2


def test_ask_maintenance_returns_A003_A006(mock_assets_csv):
    response = client.post("/ask", json={"question": "Which assets need maintenance?"})
    assert response.status_code == 200
    ids = [r["Asset ID"] for r in response.json()["records"]]
    assert set(ids) == {"A003", "A006"}


def test_ask_kl_total_returns_8300_and_calculation_string(mock_assets_csv):
    response = client.post("/ask", json={"question": "What is the total acquisition value in Kuala Lumpur?"})
    assert response.status_code == 200
    assert response.json()["result"] == 8300
    assert "RM 4,000 + RM 2,500 + RM 1,800" in response.json()["calculation"]


def test_ask_available_projectors_returns_A005(mock_assets_csv):
    response = client.post("/ask", json={"question": "Which projectors are available?"})
    assert response.status_code == 200
    ids = [r["Asset ID"] for r in response.json()["records"]]
    assert ids == ["A005"]


def test_ask_warranty_returns_unsupported(mock_assets_csv):
    response = client.post("/ask", json={"question": "When does the warranty for A001 expire?"})
    assert response.status_code == 200
    assert response.json()["intent"] == "unsupported"


def test_ask_weather_returns_unknown(mock_assets_csv):
    response = client.post("/ask", json={"question": "What is the weather forecast tomorrow?"})
    assert response.status_code == 200
    assert response.json()["intent"] == "unknown"


def test_put_assets_mutates_csv_and_reflects_in_ask(mock_assets_csv):
    client.put("/assets", json={"replace": False, "rows": [
        {"Asset ID": "A001", "Asset": "Laptop", "Centre": "Johor", "Status": "Available", "Value (RM)": 5000}
    ]})
    response = client.post("/ask", json={"question": "What is the total acquisition value in Johor?"})
    assert response.status_code == 200
    assert response.json()["result"] == 10700


def test_upload_csv_rejects_bad_schema(mock_assets_csv, tmp_path):
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("Wrong,Header,Format\n1,2,3")
    with open(bad_csv, "rb") as f:
        response = client.post("/upload-csv", files={"file": ("bad.csv", f, "text/csv")})
    assert response.status_code == 400


def test_upload_csv_accepts_good_file_and_replaces_data(mock_assets_csv, tmp_path):
    good_csv = tmp_path / "good.csv"
    df = pd.DataFrame([["A001", "Laptop", "Johor", "Available", 5000]], columns=["Asset ID", "Asset", "Centre", "Status", "Value (RM)"])
    df.to_csv(good_csv, index=False)
    with open(good_csv, "rb") as f:
        response = client.post("/upload-csv", files={"file": ("good.csv", f, "text/csv")})
    assert response.status_code == 200
    assert response.json()["ok"] is True
    assert response.json()["rows"] == 1



def test_ask_caps_records_and_sets_truncated_flag(mock_assets_csv, tmp_path):
    rows = [
        [f"A{i:03d}", "Laptop", "Johor", "Available", 1000]
        for i in range(1, 501)
    ]
    df = pd.DataFrame(rows, columns=["Asset ID", "Asset", "Centre", "Status", "Value (RM)"])
    f = tmp_path / "large_assets.csv"
    df.to_csv(f, index=False)
    os.environ["ADILE_DATA_FILE"] = str(f)

    response = client.post("/ask", json={"question": "How many laptops are available?"})
    assert response.status_code == 200
    data = response.json()
    assert len(data["records"]) == 200
    assert data["records_truncated"] is True
    assert data["total_matched"] == 500


def test_assets_pagination_and_filters(mock_assets_csv, tmp_path):
    rows = [
        [f"A{i:03d}", "Laptop" if i % 2 == 0 else "Projector", "Johor" if i % 3 == 0 else "Selangor", "Available", 1000]
        for i in range(1, 251)
    ]
    df = pd.DataFrame(rows, columns=["Asset ID", "Asset", "Centre", "Status", "Value (RM)"])
    f = tmp_path / "paginated.csv"
    df.to_csv(f, index=False)
    os.environ["ADILE_DATA_FILE"] = str(f)

    response = client.get("/assets?page=1&page_size=50&centre=Johor")
    assert response.status_code == 200
    data = response.json()
    assert len(data["rows"]) == 50
    assert data["total_rows"] == 83  # 250 // 3


def test_assets_put_delta_updates_only_changed(mock_assets_csv, tmp_path):
    rows = [
        [f"A{i:03d}", "Laptop", "Johor", "Available", 1000]
        for i in range(1, 251)
    ]
    df = pd.DataFrame(rows, columns=["Asset ID", "Asset", "Centre", "Status", "Value (RM)"])
    f = tmp_path / "delta.csv"
    df.to_csv(f, index=False)
    os.environ["ADILE_DATA_FILE"] = str(f)

    client.put("/assets", json={"replace": False, "rows": [
        {"Asset ID": "A001", "Asset": "Laptop", "Centre": "Johor", "Status": "Available", "Value (RM)": 9999}
    ]})

    response = client.get("/assets?page=1&page_size=50&q=A001")
    assert response.status_code == 200
    assert response.json()["rows"][0]["Value (RM)"] == 9999


def test_upload_rejects_oversize(mock_assets_csv, tmp_path):
    os.environ["ADILE_MAX_UPLOAD_MB"] = "0"  # Set to 0MB max limit
    good_csv = tmp_path / "oversize.csv"
    df = pd.DataFrame([["A001", "Laptop", "Johor", "Available", 5000]], columns=["Asset ID", "Asset", "Centre", "Status", "Value (RM)"])
    df.to_csv(good_csv, index=False)
    with open(good_csv, "rb") as f:
        response = client.post("/upload-csv", files={"file": ("oversize.csv", f, "text/csv")})
    assert response.status_code == 400
    if "ADILE_MAX_UPLOAD_MB" in os.environ:
        del os.environ["ADILE_MAX_UPLOAD_MB"]


def test_query_large_fixture_completes_fast(mock_assets_csv, tmp_path):
    # Use 999 rows with valid A### IDs (A001-A999)
    rows = [
        [f"A{i:03d}", "Laptop" if i % 2 == 0 else "Projector", "Johor", "Available", 1000]
        for i in range(1, 1000)
    ]
    df = pd.DataFrame(rows, columns=["Asset ID", "Asset", "Centre", "Status", "Value (RM)"])
    f = tmp_path / "large_10k.csv"
    df.to_csv(f, index=False)
    os.environ["ADILE_DATA_FILE"] = str(f)

    start = time.time()
    response = client.post("/ask", json={"question": "How many laptops are available?"})
    elapsed = time.time() - start

    assert response.status_code == 200
    assert elapsed < 2.0


def test_rag_verified_when_llm_repeats_8300(mock_assets_csv):
    """Groq (mocked) returns an answer that matches the deterministic RM 8,300."""
    from unittest.mock import patch
    with patch(
        "src.rag_engine._llm_ask_text",
        return_value=(
            "Total acquisition value in Kuala Lumpur is RM 8,300 for assets A004, A005, A006.",
            "groq",
        ),
    ):
        response = client.post(
            "/rag-ask",
            json={"question": "What is the total acquisition value in Kuala Lumpur?"},
        )
    assert response.status_code == 200
    data = response.json()
    assert data["rag_available"] is True
    assert data["rag_verified"] is True
    assert data["rag_source"] in ("gemini", "groq")
    assert "8,300" in data["rag_answer"].replace("\u202f", "").replace(" ", "")


def test_rag_rejected_when_llm_invents_9999(mock_assets_csv):
    """Groq (mocked) invents RM 9,999 + A999 — verification must reject."""
    from unittest.mock import patch
    with patch(
        "src.rag_engine._gemini_generate_text",
        return_value="The total value is RM 9,999 for asset A999.",
    ), patch(
        "src.rag_engine._llm_ask_text",
        return_value=("The total value is RM 9,999 for asset A999.", "groq"),
    ):
        response = client.post(
            "/rag-ask",
            json={"question": "What is the total acquisition value in Kuala Lumpur?"},
        )
    assert response.status_code == 200
    data = response.json()
    assert data["rag_available"] is True
    assert data["rag_verified"] is False
    assert data["rag_answer"] is None


def test_rag_disabled_without_key(mock_assets_csv, monkeypatch):
    """With no LLM provider available, RAG returns rag_available=False."""
    from unittest.mock import patch
    monkeypatch.setenv("GROQ_API_KEY", "")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with patch("src.rag_engine._gemini_generate_text", return_value=None), patch(
        "src.rag_engine._llm_provider",
        return_value={"name": "groq", "available": False},
    ):
        response = client.post(
            "/rag-ask",
            json={"question": "What is the total acquisition value in Kuala Lumpur?"},
        )
    assert response.status_code == 200
    data = response.json()
    assert data["rag_available"] is False
    assert data["deterministic"]["result"] == 8300

