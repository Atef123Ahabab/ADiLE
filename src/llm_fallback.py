"""Optional Gemini LLM fallback for paraphrased asset questions.

This module NEVER produces numbers, IDs, or rows. It only extracts an
intent and filter keywords from the question. All numeric answers are
computed by pandas from the dataset (src/nlp_engine.py), so FR-03 and
FR-04 remain intact.
"""

import json
import re
from typing import Any

try:
    import google.generativeai as genai
except ImportError:  # pragma: no cover - optional dependency
    genai = None

# Free-tier model; change this single constant if Google renames the model.
GEMINI_MODEL = "gemini-1.5-flash"

ALLOWED_INTENTS = ("count", "sum", "list", "unknown")

ALLOWED_ASSETS = ("Laptop", "Projector", "Printer", "Scanner")
ALLOWED_CENTRES = ("Johor", "Kuala Lumpur", "Selangor")
ALLOWED_STATUSES = ("Available", "In use", "Maintenance")

ASSET_ID_PATTERN = re.compile(r"A\d{3}")

SYSTEM_INSTRUCTION = (
    "You are a strict JSON classifier for an asset-management query system. "
    "You extract only an intent and filter values. You never compute anything "
    "and never invent data. You reply with JSON only."
)

PROMPT_TEMPLATE = """\
Extract the intent and filters from the asset question below.

Return ONLY a JSON object with exactly this shape:
{{"intent": <one of "count", "sum", "list", "unknown">, "filters": {{"asset": <string or null>, "centre": <string or null>, "status": <string or null>, "asset_id": <string or null>}}}}

Rules:
- "intent" must be one of: "count", "sum", "list", "unknown".
- Use "count" for how-many / quantity questions.
- Use "sum" for total-value / total-acquisition-cost questions.
- Use "list" for showing, listing, finding, which, or identifying assets.
- "asset" must be one of: Laptop, Projector, Printer, Scanner; otherwise null.
- "centre" must be one of: Johor, Kuala Lumpur, Selangor; otherwise null.
- "status" must be one of: Available, In use, Maintenance; otherwise null.
- "asset_id" must match ^A\\d{{3}}$; otherwise null.
- Status synonyms: "broken", "not working", "down", "under repair",
  "needs fixing", "faulty" mean "Maintenance". "free" or "unused" mean
  "Available". "deployed" or "being used" mean "In use".
- Asset synonyms: "computer" means "Laptop". "device", "equipment", and
  "machine" are generic words, not asset filters; leave "asset" null for them.
- If the question is about anything not in the dataset (weather, warranty,
  purchase date, prices not in the CSV, or any general-knowledge topic),
  return {{"intent": "unknown", "filters": {{"asset": null, "centre": null, "status": null, "asset_id": null}}}}.
- NEVER return numbers, counts, sums, or asset IDs that the user did not
  explicitly mention in the question.
- Output JSON only: no markdown fences, no explanations.

QUESTION: {question}
"""


def _null_filters() -> dict[str, Any]:
    return {"asset": None, "centre": None, "status": None, "asset_id": None}


def _canonical_filter(key: str, value: Any) -> str | None:
    """Validate one filter value against the allowed vocabulary.

    Returns the canonical value, or None to reject the whole response
    (a hallucinated filter must never reach the pandas pipeline).
    """
    if not isinstance(value, str):
        return None

    text = value.strip()
    if key == "asset_id":
        candidate = text.upper()
        return candidate if ASSET_ID_PATTERN.fullmatch(candidate) else None
    if key == "asset":
        allowed = ALLOWED_ASSETS
    elif key == "centre":
        allowed = ALLOWED_CENTRES
    elif key == "status":
        allowed = ALLOWED_STATUSES
    else:
        return None

    for canonical in allowed:
        if text.lower() == canonical.lower():
            return canonical
    return None


def _parse_json_response(text: str) -> dict[str, Any] | None:
    """Parse the model reply into {"intent", "filters"}.

    Tolerates markdown code fences and surrounding whitespace. Returns
    None when the reply is missing, malformed, or violates the schema.
    """
    if not isinstance(text, str):
        return None

    cleaned = text.strip()

    # Strip markdown code fences such as ```json ... ```.
    if cleaned.startswith("```"):
        newline = cleaned.find("\n")
        if newline != -1:
            cleaned = cleaned[newline + 1:]
        cleaned = cleaned.strip()
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3].strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end <= start:
        return None

    try:
        data = json.loads(cleaned[start:end + 1])
    except (json.JSONDecodeError, TypeError, ValueError):
        return None

    if not isinstance(data, dict):
        return None

    intent = data.get("intent")
    if intent not in ALLOWED_INTENTS:
        return None

    raw_filters = data.get("filters")
    if not isinstance(raw_filters, dict):
        return None

    filters = _null_filters()
    for key in filters:
        value = raw_filters.get(key)
        if value is None:
            continue
        canonical = _canonical_filter(key, value)
        if canonical is None:
            return None  # hallucinated value: reject the whole response
        filters[key] = canonical

    return {"intent": intent, "filters": filters}


def _call_gemini(prompt: str, api_key: str) -> str:
    """Call Gemini and return the raw response text. Raises on any failure."""
    if genai is None:
        raise ImportError("google-generativeai is not installed")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name=GEMINI_MODEL,
        system_instruction=SYSTEM_INSTRUCTION,
    )
    response = model.generate_content(
        prompt,
        generation_config=genai.GenerationConfig(
            response_mime_type="application/json",
            temperature=0.0,
        ),
    )
    text = response.text  # raises ValueError when the reply is empty/blocked
    if not text or not text.strip():
        raise ValueError("Gemini returned no usable text content")
    return text


def interpret_with_llm(question: str, api_key: str) -> dict[str, Any]:
    """Extract {"intent", "filters"} from a question using Gemini.

    Never raises and never returns numbers or rows. On any failure the
    result is {"intent": "unknown"} with all filters null, which the
    caller treats exactly like a TF-IDF "unknown".
    """
    fallback = {"intent": "unknown", "filters": _null_filters()}
    try:
        prompt = PROMPT_TEMPLATE.format(question=question)
        raw_text = _call_gemini(prompt, api_key)
        parsed = _parse_json_response(raw_text)
        if parsed is None:
            raise ValueError("Gemini reply violated the JSON schema")
        return parsed
    except Exception:
        return fallback
