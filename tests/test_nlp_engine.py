import pandas as pd
from src.nlp_engine import (
    answer_question,
    interpret_question,
    answer_question_ai,
    interpret_question_ai,
    set_llm_api_key,
)


def sample_data():
    return pd.DataFrame([
        ["A001", "Laptop", "Johor", "Available", 3000],
        ["A002", "Laptop", "Johor", "In use", 3500],
        ["A003", "Projector", "Johor", "Maintenance", 2200],
        ["A004", "Laptop", "Kuala Lumpur", "Available", 4000],
        ["A005", "Projector", "Kuala Lumpur", "Available", 2500],
        ["A006", "Printer", "Kuala Lumpur", "Maintenance", 1800],
        ["A007", "Projector", "Selangor", "In use", 2400],
        ["A008", "Scanner", "Selangor", "Available", 1200],
    ], columns=["Asset ID", "Asset", "Centre", "Status", "Value (RM)"])


def test_johor_laptops():
    result = answer_question("How many laptops are at the Johor centre?", sample_data())
    assert result["success"]
    assert result["result"] == 2
    assert set(result["records"]["Asset ID"]) == {"A001", "A002"}


def test_maintenance_assets():
    result = answer_question("Which assets need maintenance?", sample_data())
    assert result["success"]
    assert set(result["records"]["Asset ID"]) == {"A003", "A006"}


def test_kuala_lumpur_value():
    result = answer_question("What is the total acquisition value in Kuala Lumpur?", sample_data())
    assert result["success"]
    assert result["result"] == 8300


def test_available_projectors():
    result = answer_question("Which projectors are available?", sample_data())
    assert result["success"]
    assert set(result["records"]["Asset ID"]) == {"A005"}


def test_missing_warranty():
    result = answer_question("When does the warranty for A001 expire?", sample_data())
    assert not result["success"]
    assert result["interpretation"]["intent"] == "unsupported"


def test_changed_dataset_value():
    data = sample_data()
    data.loc[data["Asset ID"] == "A001", "Value (RM)"] = 5000
    result = answer_question("What is the total acquisition value in Johor?", data)
    assert result["result"] == 10700


def test_changed_dataset_status():
    data = sample_data()
    data.loc[data["Asset ID"] == "A001", "Status"] = "Maintenance"
    result = answer_question("Which assets need maintenance?", data)
    assert set(result["records"]["Asset ID"]) == {"A001", "A003", "A006"}


def test_unknown_question():
    result = answer_question("What is the weather forecast tomorrow?", sample_data())
    assert not result["success"]
    assert result["interpretation"]["intent"] == "unknown"


def test_llm_fallback_disabled_when_no_key():
    set_llm_api_key(None)
    interpretation = interpret_question_ai("How many laptops are in Johor?")
    assert interpretation["source"] == "tfidf"
    assert interpretation["intent"] == "count"


def test_llm_fallback_rejects_unknown_when_llm_unavailable(monkeypatch):
    """With TF-IDF returning unknown and no LLM reachable, intent stays unknown."""
    from unittest.mock import patch
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    set_llm_api_key(None)
    fake_tfidf = {
        "intent": "unknown",
        "confidence": 0.0,
        "filters": {"asset": None, "centre": None, "status": None, "asset_id": None},
        "message": "unknown",
    }
    with patch("src.nlp_engine.interpret_question", return_value=fake_tfidf), \
         patch("src.nlp_engine._llm_plan", return_value=None):
        interpretation = interpret_question_ai("What equipment is broken?")
    assert interpretation["intent"] == "unknown"
    assert interpretation["source"] in ("tfidf", "none")


