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
        return str(Path(__file__).resolve().parent.parent / "data" / "assets.csv")

    def _get_df(self) -> pd.DataFrame:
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

        rag_result = rag_answer(question, df, api_key, deterministic_fn=answer_question_ai)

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

        retrieved_df = retrieve_top_k(question, df, k=k)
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
            "rows": len(df),
            "max_upload_mb": max_upload_mb,
            "rag_enabled": rag_enabled,
        }


# Global service instance
asset_service = AssetService()