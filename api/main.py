import re
import pandas as pd
"""FastAPI application for ADiLE."""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .schemas import (
    AssetsResponse,
    AssetsPutRequest,
    AskRequest,
    AskResponse,
    RagAskRequest,
    RagAskResponse,
    HealthResponse,
    UploadResponse,
    ErrorResponse,
)
from .services import asset_service


# Environment configuration
def max_upload_mb() -> int:
    return int(os.environ.get("ADILE_MAX_UPLOAD_MB", "25"))
_raw_origin = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")
FRONTEND_ORIGIN = [o.strip() for o in _raw_origin.split(",") if o.strip()]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - initialize on startup."""
    # No pre-load: dataset is empty until a CSV is uploaded
    pass
    yield
    # Cleanup on shutdown (if needed)
    pass


app = FastAPI(
    title="ADiLE API",
    description="AI-Powered Asset Query & Reporting API",
    version="1.0.0",
    lifespan=lifespan,
)

# ---- Strip /api prefix so frontend's /api/* reaches /* routes ----
@app.middleware("http")
async def strip_api_prefix(request, call_next):
    if request.scope["path"].startswith("/api/"):
        request.scope["path"] = request.scope["path"][4:]
    return await call_next(request)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(dict.fromkeys(FRONTEND_ORIGIN + ["http://localhost:5173"])),
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler - return JSON errors only."""
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"},
    )


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return asset_service.get_health(max_upload_mb())


@app.get("/assets", response_model=AssetsResponse)
async def get_assets(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    q: str | None = Query(None, description="Search query on Asset ID or Asset"),
    centre: str | None = Query(None),
    status: str | None = Query(None),
):
    """Get paginated assets with optional filters."""
    result = asset_service.get_assets_paginated(
        page=page,
        page_size=page_size,
        q=q,
        centre=centre,
        status=status,
    )
    return result


@app.put("/assets", response_model=AssetsResponse)
async def put_assets(request: AssetsPutRequest):
    """Replace or update assets."""
    try:
        result = asset_service.replace_assets(request.rows, replace=request.replace)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update assets: {str(e)}")


@app.post("/ask", response_model=AskResponse)
async def ask_question(request: AskRequest):
    if asset_service._get_df().empty:
        return AskResponse(success=False, intent='unknown', confidence=0.0,
                           source='none', message='No CSV uploaded yet. Please upload a CSV first.',
                           result=None, records=[], records_truncated=False,
                           total_matched=0, calculation=None, filters={})
    """Process a natural language question."""
    result = asset_service.ask(request.question)
    return result


@app.post("/rag-ask", response_model=RagAskResponse)
async def rag_ask_question(request: RagAskRequest):
    """RAG ask. Smart routing:
    - If question mentions extra columns (supplier, purchase date, warranty, etc.) → freeform Gemini (sees all columns)
    - Otherwise → deterministic path (exact arithmetic on asset-schema columns)
    - Non-asset schemas → freeform
    """
    from fastapi.responses import JSONResponse

    if asset_service._has_freeform():
        df = asset_service._raw_df
        asset_cols = {"Asset ID", "Asset", "Centre", "Status", "Value (RM)"}
        has_asset_schema = asset_cols.issubset(set(df.columns))

        if has_asset_schema:
            # Only take the freeform branch if:
            #  (a) the CSV genuinely has columns beyond the canonical 5, OR
            #  (b) the question explicitly names an extra-column concept
            #      using whole-word matching (never substring, to avoid
            #      "top " matching "laptop ", "sn" matching random words, etc.).
            canonical = {"Asset ID", "Asset", "Centre", "Status", "Value (RM)"}
            has_extra_columns = bool(set(df.columns) - canonical)

            extra_col_patterns = [
                r"\bsupplier\b", r"\bvendor\b", r"\bpurchase\b", r"\bbought\b",
                r"\bwarranty\b", r"\bserial\b", r"\bdepreciat\w*\b",
                r"\bnotes?\b", r"\bremarks?\b",
            ]
            q_lower = request.question.lower()
            mentions_extra = any(re.search(pat, q_lower) for pat in extra_col_patterns)

            use_freeform = has_extra_columns or mentions_extra

            if use_freeform:
                fb = asset_service._freeform_answer(request.question)
                payload = {
                    "deterministic": {
                        "success": True,
                        "intent": "freeform",
                        "confidence": 1.0,
                        "source": "csv",
                        "message": f"Answered from {getattr(asset_service, '_raw_source', 'uploaded CSV')} ({len(df)} rows) — extra columns",
                        "result": None,
                        "records": df.head(10).to_dict("records"),
                        "records_truncated": len(df) > 10,
                        "total_matched": len(df),
                        "calculation": "",
                        "filters": {},
                    },
                    "rag_available": fb["rag_available"],
                    "rag_verified": fb["rag_verified"],
                    "rag_source": fb["rag_source"],
                    "rag_answer": fb["rag_answer"],
                    "rag_reason": fb["rag_reason"],
                    "retrieved": df.head(20).to_dict("records"),
                }
                return JSONResponse(content=payload)

            # Otherwise deterministic path
            result = asset_service.rag_ask(request.question, k=request.k)
            return result

        # Non-asset schema → freeform Gemini
        fb = asset_service._freeform_answer(request.question)
        payload = {
            "deterministic": {
                "success": True,
                "intent": "freeform",
                "confidence": 1.0,
                "source": "csv",
                "message": f"Answered from {getattr(asset_service, '_raw_source', 'uploaded CSV')} ({len(df)} rows)",
                "result": None,
                "records": df.head(10).to_dict("records"),
                "records_truncated": len(df) > 10,
                "total_matched": len(df),
                "calculation": "",
                "filters": {},
            },
            "rag_available": fb["rag_available"],
            "rag_verified": fb["rag_verified"],
            "rag_source": fb["rag_source"],
            "rag_answer": fb["rag_answer"],
            "rag_reason": fb["rag_reason"],
            "retrieved": df.head(20).to_dict("records"),
        }
        return JSONResponse(content=payload)

    # No upload — deterministic path on disk
    result = asset_service.rag_ask(request.question, k=request.k)
    return result


@app.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    import io, pandas as pd
    raw = await file.read()

    max_mb = max_upload_mb()
    if max_mb <= 0 or len(raw) > max_mb * 1024 * 1024:
        raise HTTPException(status_code=400, detail="CSV exceeds the upload size limit")

    try:
        df = pd.read_csv(io.BytesIO(raw))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {e}")

    required = {"Asset ID", "Asset", "Centre", "Status", "Value (RM)"}
    if not required.issubset(set(df.columns)):
        raise HTTPException(
            status_code=400,
            detail=f"CSV missing required columns: {sorted(required - set(df.columns))}",
        )

    if df.empty:
        raise HTTPException(status_code=400, detail="CSV has no data rows")

    # Store in memory (freeform path)
    asset_service._set_freeform(df, file.filename or "")

    # ALSO persist to data/big_assets.csv so /api/assets + the frontend table refresh
        # Persist to data/big_assets.csv with absolute path + force cache refresh
    try:
        from pathlib import Path as _Path
        _root = _Path(__file__).resolve().parent.parent
        _data = _root / "data" / "uploaded.csv"
        _data.parent.mkdir(exist_ok=True)
        df.to_csv(_data, index=False)
        # Force asset_service to drop any cached DataFrame
        if hasattr(asset_service, "_df"):
            asset_service._df = None
        if hasattr(asset_service, "refresh_cache"):
            try:
                asset_service.refresh_cache()
            except Exception:
                pass
        # Verify the write
        _check = pd.read_csv(_data)
        print(f"✅ persisted {len(_check)} rows to {_data}")
    except Exception as e:
        import traceback
        print(f"❌ persist failed: {e}")
        traceback.print_exc()



    return {"ok": True, "rows": int(len(df)), "columns": list(df.columns), "source": file.filename or ""}


@app.delete("/upload-csv")
async def delete_uploaded_csv():
    """Remove the uploaded CSV and revert to canonical data/big_assets.csv."""
    from pathlib import Path as _Path
    _root = _Path(__file__).resolve().parent.parent
    _uploaded = _root / "data" / "uploaded.csv"

    removed = False
    if _uploaded.exists():
        _uploaded.unlink()
        removed = True

    try:
        asset_service._raw_df = None
        if hasattr(asset_service, "_raw_columns"):
            asset_service._raw_columns = []
    except Exception:
        pass

    if hasattr(asset_service, "refresh_cache"):
        try:
            asset_service.refresh_cache()
        except Exception:
            pass

    try:
        df = asset_service._get_df()
        row_count = int(len(df)) if df is not None else 0
    except Exception:
        row_count = 0

    return {"ok": True, "removed": removed, "rows": 0, "source": "empty"}



@app.get("/assets.csv")
def download_assets_csv():
    import os
    from fastapi.responses import FileResponse
    path = os.environ.get("ADILE_DATA_FILE", "data/big_assets.csv")
    return FileResponse(path, media_type="text/csv", filename="big_assets.csv")


# ---- Serve built React frontend (frontend/dist) ----
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse as _FR
from pathlib import Path as _Path

_frontend_dist = _Path(__file__).resolve().parent.parent / "frontend" / "dist"
if _frontend_dist.exists():
    app.mount("/static", StaticFiles(directory=_frontend_dist / "assets"), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_index():
        return _FR(_frontend_dist / "index.html")


# ============================================================
# Serve the built React frontend from frontend/dist
# (The /api/* -> /* middleware above already handles API routing,
#  so we only need static files + SPA fallback here.)
# ============================================================
from pathlib import Path as _Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

_FRONTEND_DIST = _Path(__file__).resolve().parent.parent / "frontend" / "dist"

if (_FRONTEND_DIST / "assets").exists():
    app.mount(
        "/assets",
        StaticFiles(directory=str(_FRONTEND_DIST / "assets")),
        name="frontend_assets",
    )

@app.get("/", include_in_schema=False)
async def _serve_index():
    idx = _FRONTEND_DIST / "index.html"
    if idx.exists():
        return FileResponse(idx)
    return {"detail": "Frontend not built. Run: cd frontend && npm run build"}

@app.get("/{full_path:path}", include_in_schema=False)
async def _spa_fallback(full_path: str):
    # Never swallow real API / docs / data paths (they are routed above;
    # the middleware strips /api/ before this handler runs, so paths here
    # are already stripped.)
    protected = (
        "health", "ask", "rag-ask", "upload-csv",
        "assets", "assets.csv",
        "docs", "openapi", "redoc",
    )
    if full_path == "" or any(full_path == x or full_path.startswith(x + "/") or full_path.startswith(x + ".") for x in protected):
        from fastapi import HTTPException
        raise HTTPException(status_code=404)
    cand = _FRONTEND_DIST / full_path
    if cand.is_file():
        return FileResponse(cand)
    idx = _FRONTEND_DIST / "index.html"
    if idx.exists():
        return FileResponse(idx)
    from fastapi import HTTPException
    raise HTTPException(status_code=404)

