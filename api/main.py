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
FRONTEND_ORIGIN = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - initialize on startup."""
    # Pre-load data on startup
    asset_service._get_df()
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
    allow_origins=[FRONTEND_ORIGIN, "http://localhost:5173"],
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
    """Process a natural language question."""
    result = asset_service.ask(request.question)
    return result


@app.post("/rag-ask", response_model=RagAskResponse)
async def rag_ask_question(request: RagAskRequest):
    """Process a question with RAG pipeline."""
    result = asset_service.rag_ask(request.question, k=request.k)
    return result


@app.post("/upload-csv", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    """Upload and validate a CSV file."""
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a CSV")

    try:
        from .storage import validate_upload_csv, replace_data

        # Validate and load
        df = validate_upload_csv(file.file, max_upload_mb())

        # Atomic replace
        replace_data(df)
        asset_service.refresh_cache()

        summary = asset_service.get_assets_paginated(page=1, page_size=1)["summary"]

        return {
            "ok": True,
            "rows": len(df),
            "summary": summary,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

@app.get("/assets.csv")
def download_assets_csv():
    import os
    from fastapi.responses import FileResponse
    path = os.environ.get("ADILE_DATA_FILE", "data/assets.csv")
    return FileResponse(path, media_type="text/csv", filename="assets.csv")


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
