import re
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .llm_provider import ask_json as llm_ask_json


INTENT_EXAMPLES = {
    "count": [
        "how many laptops are available",
        "count all assets in johor",
        "number of projectors in the centre",
        "how many assets do we have",
        "give me the quantity of printers",
        "total number of scanners",
        "count laptops at johor centre",
        "how many devices are in use",
    ],
    "sum": [
        "what is the total acquisition value",
        "calculate the total asset value",
        "how much are the assets worth",
        "total value in kuala lumpur",
        "sum all acquisition costs",
        "what is the monetary value of assets",
        "calculate the value of available laptops",
        "total acquisition amount for johor",
    ],
    "list": [
        "show me all available projectors",
        "which assets need maintenance",
        "list the laptops in johor",
        "find all printers",
        "show assets in selangor",
        "which projectors are available",
        "display matching asset records",
        "show the asset details",
    ],
}

vectorizer = TfidfVectorizer(
    lowercase=True,
    ngram_range=(1, 2),
    sublinear_tf=True,
    strip_accents="unicode",
)

training_texts = []
training_labels = []

for intent, examples in INTENT_EXAMPLES.items():
    for example in examples:
        training_texts.append(example)
        training_labels.append(intent)

training_matrix = vectorizer.fit_transform(training_texts)


ASSET_ALIASES = {
    "laptop": ["laptop", "laptops", "computer", "computers"],
    "projector": ["projector", "projectors"],
    "printer": ["printer", "printers"],
    "scanner": ["scanner", "scanners"],
    "desktop": ["desktop", "desktops", "pc", "pcs"],
    "tablet": ["tablet", "tablets"],
    "router": ["router", "routers"],
    "monitor": ["monitor", "monitors", "screen", "screens"],
    "switch": ["switch", "switches"],
    "server": ["server", "servers"],
}

CENTRES = {
    "johor": "Johor",
    "kuala lumpur": "Kuala Lumpur",
    "kl": "Kuala Lumpur",
    "selangor": "Selangor",
    "pahang": "Pahang",
    "kedah": "Kedah",
    "sarawak": "Sarawak",
    "sabah": "Sabah",
    "melaka": "Melaka",
    "malacca": "Melaka",
    "penang": "Penang",
    "pulau pinang": "Penang",
    "perak": "Perak",
}

STATUSES = {
    "available": "Available",
    "in use": "In use",
    "in-use": "In use",
    "maintenance": "Maintenance",
    "under maintenance": "Maintenance",
    "under repair": "Maintenance",
    "retired": "Retired",
    "retire": "Retired",
    "decommissioned": "Retired",
}


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", " ", text)
    return re.sub(r"\s+", " ", text)


def classify_intent(question: str) -> dict[str, Any]:
    normalized = normalize_text(question)

    if not normalized:
        return {"intent": "unknown", "confidence": 0.0}

    query_vector = vectorizer.transform([normalized])
    similarities = cosine_similarity(query_vector, training_matrix)[0]

    scores = {}
    for intent in INTENT_EXAMPLES:
        indexes = [i for i, label in enumerate(training_labels) if label == intent]
        scores[intent] = float(max(similarities[indexes]))

    if re.search(r"\b(how many|count|number of|quantity)\b", normalized):
        scores["count"] += 0.20
    if re.search(r"\b(total value|acquisition value|worth|sum|amount|cost)\b", normalized):
        scores["sum"] += 0.20
    if re.search(r"\b(show|list|find|display|identify)\b", normalized):
        scores["list"] += 0.10

    intent = max(scores, key=scores.get)
    confidence = min(scores[intent], 1.0)

    domain_words = (
        r"\b(laptop|laptops|computer|computers|projector|projectors|"
        r"printer|printers|scanner|scanners|"
        r"johor|kuala\s+lumpur|kl|selangor|"
        r"available|in\s+use|in-use|maintenance|under\s+maintenance|under\s+repair|"
        r"a\d{3}|"
        r"how\s+many|count|number\s+of|quantity|"
        r"total|sum|worth|amount|cost|acquisition|"
        r"show|list|find|display|identify|which)\b"
    )

    has_domain_word = re.search(domain_words, normalized) is not None

    if (not has_domain_word) or confidence < 0.20:
        intent = "unknown"

    return {"intent": intent, "confidence": round(confidence, 3), "scores": scores}


def extract_filters(question: str) -> dict[str, Any]:
    normalized = normalize_text(question)
    filters = {"asset": None, "centre": None, "status": None, "asset_id": None}

    asset_id = re.search(r"\bA\d{3}\b", question.upper())
    if asset_id:
        filters["asset_id"] = asset_id.group(0)

    for asset, aliases in ASSET_ALIASES.items():
        if any(re.search(r"\b" + re.escape(alias) + r"\b", normalized) for alias in aliases):
            filters["asset"] = asset.title()
            break

    for alias in sorted(CENTRES, key=len, reverse=True):
        if re.search(r"\b" + re.escape(alias) + r"\b", normalized):
            filters["centre"] = CENTRES[alias]
            break

    for alias in sorted(STATUSES, key=len, reverse=True):
        if re.search(r"\b" + re.escape(alias) + r"\b", normalized):
            filters["status"] = STATUSES[alias]
            break

    return filters


def interpret_question(question: str) -> dict[str, Any]:
    normalized = normalize_text(question)

    if re.search(r"\bwarrant(y|ies)\b", normalized):
        return {
            "intent": "unsupported",
            "confidence": 1.0,
            "filters": extract_filters(question),
            "message": "Warranty information is unavailable because the dataset does not contain warranty fields.",
        }

    classification = classify_intent(question)
    filters = extract_filters(question)

    if classification["intent"] == "unknown":
        return {
            "intent": "unknown",
            "confidence": classification["confidence"],
            "filters": filters,
            "message": "I could not confidently identify the requested operation. Try asking for an asset count, a list of matching assets, or a total acquisition value.",
        }

    return {
        "intent": classification["intent"],
        "confidence": classification["confidence"],
        "filters": filters,
        "message": None,
    }


_LLM_API_KEY = None


def set_llm_api_key(key: str | None) -> None:
    """Configure the optional Gemini API key."""
    global _LLM_API_KEY
    _LLM_API_KEY = key


def _llm_plan(question: str) -> dict[str, Any] | None:
    """Try to interpret the question with LLM if the key is available."""
    if not _LLM_API_KEY:
        return None
    return interpret_with_llm(question, _LLM_API_KEY)


def interpret_question_ai(question: str) -> dict[str, Any]:
    """Interpret a question with TF-IDF first, then fall back to Groq."""
    base = interpret_question(question)
    if base.get("intent") not in ("unknown",):
        base.setdefault("source", "tfidf")
        return base

    # Guard: no key configured -> do not call the LLM at all.
    if _LLM_API_KEY is None:
        base.setdefault("source", "none")
        return base

    plan, src = llm_ask_json(
        question,
        'Return ONLY JSON. Shape: {"intent": one of "count"|"sum"|"list"|"unknown", '
        '"filters": {"asset": one of "Laptop"|"Projector"|"Printer"|"Scanner"|"Desktop"|"Tablet"|"Router"|"Monitor"|"Switch"|"Server"|null, '
        '"centre": one of "Johor"|"Kuala Lumpur"|"Selangor"|"Pahang"|"Kedah"|"Sarawak"|"Sabah"|"Melaka"|"Penang"|"Perak"|null, '
        '"status": one of "Available"|"In use"|"Maintenance"|"Retired"|null, '
        '"asset_id": "A###" or null}}. '
        'Use ONLY those exact values. No numbers. No extra keys. '
        'If nothing matches, intent "unknown".',
    )

    if not isinstance(plan, dict) or plan.get("intent") in (None, "unknown"):
        base.setdefault("source", "none")
        return base

    return {
        "intent": plan["intent"],
        "confidence": 0.75,
        "filters": plan.get("filters") or {
            "asset": None, "centre": None, "status": None, "asset_id": None
        },
        "message": None,
        "source": src if src in ("groq", "none") else "none",
    }


def _compute_from_interpretation(interpretation: dict[str, Any], dataframe) -> dict[str, Any]:
    """Core logic to filter data and compute result based on interpretation."""
    if interpretation["intent"] in ("unknown", "unsupported"):
        return {
            "success": False,
            "message": interpretation["message"],
            "interpretation": interpretation,
            "records": dataframe.iloc[0:0],
            "result": None,
        }

    filters = interpretation["filters"]
    matched = dataframe.copy()

    if filters["asset"]:
        matched = matched[matched["Asset"].str.lower() == filters["asset"].lower()]
    if filters["centre"]:
        matched = matched[matched["Centre"].str.lower() == filters["centre"].lower()]
    if filters["status"]:
        matched = matched[matched["Status"].str.lower() == filters["status"].lower()]
    if filters["asset_id"]:
        matched = matched[matched["Asset ID"].str.upper() == filters["asset_id"].upper()]

    if matched.empty:
        return {
            "success": True,
            "message": "No matching assets were found in the current dataset.",
            "interpretation": interpretation,
            "records": matched,
            "result": 0,
        }

    intent = interpretation["intent"]
    if intent == "count":
        result = len(matched)
        message = f"Found {result} matching asset(s)."
    elif intent == "sum":
        result = int(matched["Value (RM)"].sum())
        message = f"Total acquisition value: RM {result:,.2f}"
    else:
        result = len(matched)
        message = f"Found {result} matching asset record(s)."

    return {
        "success": True,
        "message": message,
        "interpretation": interpretation,
        "records": matched,
        "result": result,
    }


def answer_question(question: str, dataframe):
    """Answers a question using the base TF-IDF engine."""
    interpretation = interpret_question(question)
    interpretation["source"] = "tfidf"
    return _compute_from_interpretation(interpretation, dataframe)


def answer_question_ai(question: str, dataframe):
    """Answers a question using TF-IDF with optional LLM fallback."""
    interpretation = interpret_question_ai(question)
    return _compute_from_interpretation(interpretation, dataframe)
