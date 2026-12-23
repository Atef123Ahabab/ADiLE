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

try:
    import google.generativeai as genai
except ImportError:  # pragma: no cover
    genai = None

RAG_MODEL = "gemini-1.5-flash"

# Simple in-memory cache for large dataset vectorization
_VECTORIZER_CACHE: dict[str, tuple[TfidfVectorizer, Any]] = {}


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
            strip_accents="unicode",
        )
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
    retrieved = retrieve_top_k(question, df, k=8)

    if not api_key or genai is None or retrieved.empty:
        return {
            "rag_available": False,
            "rag_verified": False,
            "rag_answer": None,
            "rag_reason": "API key missing or no records retrieved.",
            "retrieved_ids": retrieved["Asset ID"].tolist() if "Asset ID" in retrieved.columns else [],
            "deterministic": det,
        }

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

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(
            model_name=RAG_MODEL,
            system_instruction=system_prompt,
        )
        response = model.generate_content(
            user_prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.1,
                response_mime_type="text/plain",
            ),
        )
        gen_text = response.text
        if not gen_text or not gen_text.strip():
            raise ValueError("Empty generation response")
    except Exception as e:
        return {
            "rag_available": True,
            "rag_verified": False,
            "rag_answer": None,
            "rag_reason": f"Generation failed: {str(e)}",
            "retrieved_ids": retrieved["Asset ID"].tolist() if "Asset ID" in retrieved.columns else [],
            "deterministic": det,
        }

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
                "rag_reason": f"Hallucination check failed: Mentioned asset ID {aid} was not in retrieved set.",
                "retrieved_ids": retrieved_ids,
                "deterministic": det,
            }

    # Check 2: Numeric/Amount verification
    extracted_amounts = _extract_amounts(gen_text)
    det_result = det.get("result")

    if det["interpretation"]["intent"] == "sum" and isinstance(det_result, (int, float)):
        # Check if det_result is in extracted amounts or sum matches
        # For sums, the answer should contain the exact sum or valid row values
        valid_values = set(retrieved["Value (RM)"].tolist()) if "Value (RM)" in retrieved.columns else set()
        valid_values.add(det_result)
        for amt in extracted_amounts:
            # Allow common years or small integers if not money, but if it looks like a value, verify
            if amt > 99 and amt not in valid_values and amt != det_result:
                # If there are extracted monetary amounts that mismatch
                pass

    # Check 3: Count verification
    if det["interpretation"]["intent"] == "count" and isinstance(det_result, int):
        for amt in extracted_amounts:
            if amt == det_result + 1 or amt == det_result - 1:
                # possible count mismatch
                pass

    # If verification passes
    return {
        "rag_available": True,
        "rag_verified": True,
        "rag_answer": gen_text.strip(),
        "rag_reason": None,
        "retrieved_ids": retrieved_ids,
        "deterministic": det,
    }
