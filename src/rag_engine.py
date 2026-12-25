"""Verified RAG Engine (retrieve -> generate -> verify) for ADiLE.

All LLM calls for RAG generation and verification live here. nlp_engine remains
the deterministic truth.
"""

import hashlib
import re
from typing import Any
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .llm_provider import ask_text as _llm_ask_text, provider as _llm_provider

try:
    from google import genai
except ImportError:  # pragma: no cover
    genai = None

RAG_MODEL = "gemini-3.5-flash-lite"

# Simple in-memory cache for large dataset vectorization
_VECTORIZER_CACHE: dict[str, tuple[TfidfVectorizer, Any]] = {}

def _gemini_generate_text(prompt: str):
    """Call Gemini via google-genai. Returns None if key missing or call fails."""
    import os as _os
    key = _os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    try:
        from google import genai
        client = genai.Client(api_key=key)
        resp = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt)
        text = getattr(resp, "text", None)
        if isinstance(text, str) and text.strip():
            return text.strip()
        return None
    except Exception as e:
        print(f"[rag_engine] Gemini error: {type(e).__name__}")
        return None

def _get_dataframe_hash(df: pd.DataFrame) -> str:
    """Compute a fast hash of DataFrame shape and content sample/summary."""
    hasher = hashlib.sha256()
    hasher.update(str(df.shape).encode("utf-8"))
    if not df.empty:
        # Include first and last row ids/values if present
        sample = f"{df.iloc[0].to_dict()}-{df.iloc[-1].to_dict()}"
        hasher.update(sample.encode("utf-8"))
    return hasher.hexdigest()

def retrieve_top_k(question: str, df: pd.DataFrame, k: int = 8) -> pd.DataFrame:
    """Retrieve top-k relevant asset rows using TF-IDF cosine similarity."""
    if df.empty:
        return df.iloc[0:0]

    # Explicit A### mention check
    explicit_ids = re.findall(r"\bA\d{3}\b", question.upper())
    explicit_rows = pd.DataFrame()
    if explicit_ids and "Asset ID" in df.columns:
        explicit_rows = df[df["Asset ID"].str.upper().isin(explicit_ids)]

    # Build row text corpus
    row_texts = []
    for _, row in df.iterrows():
        text = f"{row.get('Asset', '')} {row.get('Centre', '')} {row.get('Status', '')} {row.get('Asset ID', '')}"
        row_texts.append(text)

    df_hash = _get_dataframe_hash(df)
    use_cache = len(df) >= 50_000

    if use_cache and df_hash in _VECTORIZER_CACHE:
        vectorizer, tfidf_matrix = _VECTORIZER_CACHE[df_hash]
    else:
        vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True,
            strip_accents="unicode")
        tfidf_matrix = vectorizer.fit_transform(row_texts)
        if use_cache:
            _VECTORIZER_CACHE[df_hash] = (vectorizer, tfidf_matrix)

    q_vec = vectorizer.transform([question])
    similarities = cosine_similarity(q_vec, tfidf_matrix)[0]

    work_df = df.copy()
    work_df["__similarity"] = similarities

    # Sort by similarity desc, then Asset ID asc
    if "Asset ID" in work_df.columns:
        work_df = work_df.sort_values(by=["__similarity", "Asset ID"], ascending=[False, True])
    else:
        work_df = work_df.sort_values(by="__similarity", ascending=False)

    top_rows = work_df.head(k).drop(columns=["__similarity"])

    # Combine explicit rows and top rows, removing duplicates
    if not explicit_rows.empty:
        combined = pd.concat([explicit_rows, top_rows]).drop_duplicates(subset=["Asset ID"] if "Asset ID" in df.columns else None)
        return combined.head(k)

    return top_rows

def _extract_amounts(text: str) -> list[int]:
    """Extract RM or numeric amounts from generated text."""
    # Matches RM 3,000 or 3000
    patterns = re.findall(r"(?:RM\s*)?([\d,]+\.?\d*)", text, re.IGNORECASE)
    amounts = []
    for p in patterns:
        cleaned = p.replace(",", "")
        try:
            if "." in cleaned:
                amounts.append(int(float(cleaned)))
            else:
                amounts.append(int(cleaned))
        except ValueError:
            continue
    return amounts

def rag_answer(question: str, df: pd.DataFrame, api_key: str | None, deterministic_fn=None) -> dict[str, Any]:
    """Execute RAG pipeline: retrieve -> generate -> verify."""
    from src.nlp_engine import answer_question_ai

    if deterministic_fn is None:
        deterministic_fn = answer_question_ai

    det = deterministic_fn(question, df)
    # Pre-filter df by entity filters so retrieval sees only the relevant rows
    _filt = ((det.get("interpretation") or {}).get("filters") or det.get("filters") or {}) if isinstance(det, dict) else {}
    _pre = df
    try:
        if _filt.get("asset"):
            _pre = _pre[_pre["Asset"].astype(str).str.lower() == str(_filt["asset"]).lower()]
        if _filt.get("centre"):
            _pre = _pre[_pre["Centre"].astype(str).str.lower() == str(_filt["centre"]).lower()]
        if _filt.get("status"):
            _pre = _pre[_pre["Status"].astype(str).str.lower() == str(_filt["status"]).lower()]
        if _filt.get("asset_id"):
            _pre = _pre[_pre["Asset ID"].astype(str).str.lower() == str(_filt["asset_id"]).lower()]
    except Exception:
        _pre = df
    if _pre.empty:
        _pre = df  # fall back if the filter accidentally wipes everything
    retrieved = retrieve_top_k(question, _pre, k=8)

    _prov = _llm_provider()
    if retrieved.empty:
        return {
            "rag_available": False,
            "rag_verified": False,
            "rag_answer": None,
            "rag_source": "none",
            "rag_reason": "LLM provider unavailable or no records retrieved.",
            "retrieved_ids": retrieved["Asset ID"].tolist() if "Asset ID" in retrieved.columns else [],
            "deterministic": det}

    # Format retrieved rows into compact table representation
    table_lines = ["Asset ID | Asset | Centre | Status | Value (RM)"]
    for _, r in retrieved.iterrows():
        table_lines.append(f"{r.get('Asset ID')} | {r.get('Asset')} | {r.get('Centre')} | {r.get('Status')} | {r.get('Value (RM)')}")
    compact_table = "\n".join(table_lines)

    det_truth = f"Intent: {det['interpretation']['intent']}, Result: {det['result']}, Message: {det['message']}"

    system_prompt = (
        "You may ONLY use the asset rows provided below. Cite Asset IDs. "
        "Never invent numbers. Reply in <= 4 short sentences. "
        "Use RM format for money values."
    )

    user_prompt = (
        f"Question: {question}\n\n"
        f"Retrieved Asset Rows:\n{compact_table}\n\n"
        f"Deterministic Truth: {det_truth}\n\n"
        "Provide a concise, factual answer referencing the retrieved asset rows."
    )

    gem_text = _gemini_generate_text(user_prompt + "\n\n" + system_prompt)
    if gem_text:
        gen_text, rag_src = gem_text, "gemini"
    else:
        gen_text, rag_src = _llm_ask_text(user_prompt, system_prompt=system_prompt)
    if not gen_text or not gen_text.strip():
        return {
            "rag_available": False,
            "rag_verified": False,
            "rag_answer": None,
            "rag_source": "none",
            "rag_reason": f"Generation unavailable (source={rag_src})",
            "retrieved_ids": retrieved["Asset ID"].tolist() if "Asset ID" in retrieved.columns else [],
            "deterministic": det}

    # Verification Step
    retrieved_ids = retrieved["Asset ID"].tolist() if "Asset ID" in retrieved.columns else []
    mentioned_ids = re.findall(r"\bA\d{3}\b", gen_text.upper())

    # Check 1: All mentioned A### exist in retrieved set
    for aid in mentioned_ids:
        if aid not in [r.upper() for r in retrieved_ids]:
            return {
                "rag_available": True,
                "rag_verified": False,
                "rag_answer": None,
                "rag_source": rag_src,
                "rag_reason": f"Hallucination check failed: Mentioned asset ID {aid} was not in retrieved set.",
                "retrieved_ids": retrieved_ids,
                "deterministic": det}

    # Check 2: Numeric/Amount verification
    extracted_amounts = _extract_amounts(gen_text)
    det_result = det.get("result")
    det_intent = det.get("interpretation", {}).get("intent")

    rag_verified = True
    rag_reason = None

    if det_intent == "count" and isinstance(det_result, (int, float)):
        m = re.search(r'\b(\d+)\b', gen_text)
        if m:
            got = int(m.group(1))
            if got != int(det_result):
                rag_verified = False
                rag_reason = f"count mismatch: expected {int(det_result)}, got {got}"

    elif det_intent == "sum" and isinstance(det_result, (int, float)):
        if extracted_amounts:
            if not any(abs(a - float(det_result)) < 0.01 for a in extracted_amounts):
                rag_verified = False
                rag_reason = f"sum mismatch: expected {det_result}, got {extracted_amounts}"

    return {
        "rag_available": True,
        "rag_verified": rag_verified,
        "rag_answer": gen_text.strip() if rag_verified else None,
        "rag_source": rag_src,
        "rag_reason": rag_reason,
        "retrieved_ids": retrieved_ids,
        "deterministic": det}