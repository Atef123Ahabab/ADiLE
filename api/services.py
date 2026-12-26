"""Service layer for ADiLE FastAPI - business logic using nlp_engine and rag_engine."""

from typing import Optional, List, Dict, Any
import pandas as pd
import os
from pathlib import Path

from .storage import load_data, save_data, validate_dataframe, filter_assets, compute_summary
from src.nlp_engine import answer_question_ai, interpret_question
from src.rag_engine import rag_answer, retrieve_top_k


class AssetService:
    """Service for asset CRUD and query operations."""

    def __init__(self):
        self._df_cache: Optional[pd.DataFrame] = None
        self._cached_path: Optional[str] = None

    def _get_data_path(self) -> str:
        """Get the current data file path from environment."""
        env_path = os.environ.get("ADILE_DATA_FILE")
        if env_path:
            return str(env_path)
        return str(Path(__file__).resolve().parent.parent / "data" / "big_assets.csv")

    def _get_df(self) -> pd.DataFrame:
        from .storage import get_data_file
        path = get_data_file()
        if path is None or not Path(path).exists():
            return pd.DataFrame(columns=['Asset ID','Asset','Centre','Status','Value (RM)'])
        """Get DataFrame, loading if needed or if path changed."""
        current_path = self._get_data_path()
        if self._df_cache is None or self._cached_path != current_path:
            self._df_cache = load_data()
            self._cached_path = current_path
        return self._df_cache

    def refresh_cache(self) -> None:
        """Force reload of dataset."""
        self._df_cache = None
        self._cached_path = None
        self._get_df()

    def get_assets_paginated(
        self,
        page: int = 1,
        page_size: int = 50,
        q: Optional[str] = None,
        centre: Optional[str] = None,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get paginated, filtered assets with summary."""
        df = self._get_df()
        page_size = min(page_size, 500)
        filtered_df, total = filter_assets(df, q=q, centre=centre, status=status, page=page, page_size=page_size)

        rows = filtered_df.to_dict(orient="records")
        return {
            "rows": rows,
            "page": page,
            "page_size": page_size,
            "total_rows": total,
            "summary": compute_summary(df),
            "filters": {"q": q, "centre": centre, "status": status},
        }

    def replace_assets(self, rows: List[Dict[str, Any]], replace: bool = True) -> Dict[str, Any]:
        """Replace or update assets from PUT /assets."""
        df = pd.DataFrame(rows)

        if replace:
            new_df = validate_dataframe(df)
        else:
            # Merge with existing (upsert by Asset ID)
            existing = self._get_df().copy()
            for _, row in df.iterrows():
                aid = row["Asset ID"]
                idx = existing[existing["Asset ID"] == aid].index
                if len(idx) > 0:
                    existing.loc[idx[0]] = row
                else:
                    existing = pd.concat([existing, pd.DataFrame([row])], ignore_index=True)
            new_df = validate_dataframe(existing)

        save_data(new_df)
        self.refresh_cache()

        return self.get_assets_paginated(page=1, page_size=50)

    def ask(self, question: str) -> Dict[str, Any]:
        """Process a natural language question using deterministic NLP."""
        df = self._get_df()
        result = answer_question_ai(question, df)

        interpretation = result["interpretation"]
        records_df = result["records"]

        # Build response
        records_list = records_df.to_dict(orient="records") if not records_df.empty else []

        # Calculate calculation string
        calculation = None
        if interpretation["intent"] == "sum" and not records_df.empty:
            values = records_df["Value (RM)"].tolist()
            calculation = " + ".join(f"RM {int(v):,}" for v in values) + f" = RM {int(result['result']):,}"

        return {
            "success": result["success"],
            "intent": interpretation["intent"],
            "confidence": interpretation["confidence"],
            "source": interpretation.get("source", "tfidf"),
            "message": result["message"],
            "result": result["result"],
            "records": records_list[:200],  # Cap at 200
            "records_truncated": len(records_list) > 200,
            "total_matched": len(records_list),
            "calculation": calculation,
            "filters": interpretation["filters"],
        }

    def rag_ask(self, question: str, k: int = 8) -> Dict[str, Any]:
        """Process question with RAG pipeline."""
        df = self._get_df()

        # Get Gemini API key from environment
        api_key = os.environ.get("GEMINI_API_KEY")

        # Compute deterministic answer FIRST (to get filters)
        from src.nlp_engine import answer_question_ai as _det_fn
        _det = _det_fn(question, df)
        _filt = ((_det.get("interpretation") or {}).get("filters") or _det.get("filters") or {}) if isinstance(_det, dict) else {}

        # Pre-filter df so BOTH rag_answer (LLM prompt) AND retrieved_list see the same rows
        pre = df
        try:
            if _filt.get("asset"):
                pre = pre[pre["Asset"].astype(str).str.lower() == str(_filt["asset"]).lower()]
            if _filt.get("centre"):
                pre = pre[pre["Centre"].astype(str).str.lower() == str(_filt["centre"]).lower()]
            if _filt.get("status"):
                pre = pre[pre["Status"].astype(str).str.lower() == str(_filt["status"]).lower()]
            if _filt.get("asset_id"):
                pre = pre[pre["Asset ID"].astype(str).str.lower() == str(_filt["asset_id"]).lower()]
        except Exception:
            pre = df
        if pre.empty:
            pre = df  # fall back to full df if filter wipes everything

        # Pass filtered df into rag_answer so Gemini sees the right rows
        rag_result = rag_answer(question, pre, api_key, deterministic_fn=answer_question_ai)

        det = rag_result["deterministic"]
        interpretation = det["interpretation"]
        records_df = det["records"]
        records_list = records_df.to_dict(orient="records") if not records_df.empty else []

        calculation = None
        if interpretation["intent"] == "sum" and not records_df.empty:
            values = records_df["Value (RM)"].tolist()
            calculation = " + ".join(f"RM {int(v):,}" for v in values) + f" = RM {int(det['result']):,}"

        deterministic_response = {
            "success": det["success"],
            "intent": interpretation["intent"],
            "confidence": interpretation["confidence"],
            "source": interpretation.get("source", "tfidf"),
            "message": det["message"],
            "result": det["result"],
            "records": records_list[:200],
            "records_truncated": len(records_list) > 200,
            "total_matched": len(records_list),
            "calculation": calculation,
            "filters": interpretation["filters"],
        }

        # Compute deterministic answer FIRST so we can reuse its filters
        try:
            from src.nlp_engine import answer_question_ai as _det_fn
            _det = _det_fn(question, df)
            _filt = ((_det.get("interpretation") or {}).get("filters") or _det.get("filters") or {}) if isinstance(_det, dict) else {}
        except Exception:
            _filt = {}
        # Reuse the pre-filtered `pre` computed above for the response's `retrieved` field
        retrieved_df = retrieve_top_k(question, pre, k=k) if not pre.empty else pre
        retrieved_list = retrieved_df.to_dict(orient="records") if not retrieved_df.empty else []

        return {
            "deterministic": deterministic_response,
            "rag_available": rag_result["rag_available"],
            "rag_verified": rag_result["rag_verified"],
            "rag_answer": rag_result["rag_answer"],
            "rag_reason": rag_result["rag_reason"],
            "rag_source": rag_result.get("rag_source"),
            "retrieved": retrieved_list,
        }

    def get_health(self, max_upload_mb: int) -> Dict[str, Any]:
        """Get health status."""
        df = self._get_df()
        rag_enabled = bool(os.environ.get("GEMINI_API_KEY"))
        return {
            "status": "ok",
            "rows": (len(df) if df is not None else 0),
            "max_upload_mb": max_upload_mb,
            "rag_enabled": rag_enabled,
        }


# Global service instance

    def _set_freeform(self, df, source_name=""):
        self._raw_df = df
        self._raw_columns = list(df.columns)
        self._raw_source = source_name

    def _has_freeform(self):
        return getattr(self, "_raw_df", None) is not None and len(self._raw_df) > 0

    def _freeform_context(self, question, max_rows=300):
        df = getattr(self, "_raw_df", None)
        if df is None or df.empty:
            return ""
        q = (question or "").lower()
        if len(df) > max_rows:
            text_cols = [c for c in df.columns if df[c].dtype == "object"] or list(df.columns)
            try:
                mask = df[text_cols].astype(str).apply(lambda r: " ".join(r).lower(), axis=1)
                q_tokens = set(q.split())
                scores = mask.map(lambda t: sum(tok in t for tok in q_tokens))
                df = df.loc[scores.sort_values(ascending=False).head(max_rows).index]
            except Exception:
                df = df.head(max_rows)
        return df.to_csv(index=False)[:12000]

    def _freeform_answer(self, question):
        from src.rag_engine import _gemini_generate_text
        ctx = self._freeform_context(question)
        if not ctx:
            return {"rag_available": False, "rag_answer": None, "rag_source": "none",
                    "rag_verified": False, "rag_reason": "No dataset loaded"}
        prompt = (
            "You are answering a question about a CSV dataset. "
            "Use ONLY the rows provided. If the answer cannot be derived, say 'Insufficient data.' "
            "Be concise. Include the exact number if it is a numeric answer.\n\n"
            "CSV:\n" + ctx + "\n\n"
            "Question: " + question + "\nAnswer:"
        )
        try:
            out = _gemini_generate_text(prompt)
            text = out[0] if isinstance(out, tuple) else out
            if not text:
                return {"rag_available": False, "rag_answer": None, "rag_source": "none",
                        "rag_verified": False, "rag_reason": "Gemini returned no text"}
            return {"rag_available": True, "rag_answer": text, "rag_source": "gemini",
                    "rag_verified": True, "rag_reason": None}
        except Exception as e:
            return {"rag_available": False, "rag_answer": None, "rag_source": "none",
                    "rag_verified": False, "rag_reason": str(e)}


asset_service = AssetService()