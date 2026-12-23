"""Pydantic v2 schemas for ADiLE FastAPI endpoints."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator, ConfigDict


class AssetRow(BaseModel):
    """Single asset record."""
    asset_id: str = Field(..., alias="Asset ID")
    asset: str = Field(..., alias="Asset")
    centre: str = Field(..., alias="Centre")
    status: str = Field(..., alias="Status")
    value_rm: float = Field(..., alias="Value (RM)")

    model_config = ConfigDict(populate_by_name=True)


class AssetSummary(BaseModel):
    """Summary statistics for asset dataset."""
    total: int
    available: int
    maintenance: int
    total_value_rm: float


class AssetsFilters(BaseModel):
    """Filters applied to assets query."""
    q: Optional[str] = None
    centre: Optional[str] = None
    status: Optional[str] = None


class AssetsResponse(BaseModel):
    """Paginated assets response."""
    rows: List[AssetRow]
    page: int
    page_size: int
    total_rows: int
    summary: AssetSummary
    filters: AssetsFilters


class AssetsPutRequest(BaseModel):
    """Request body for PUT /assets."""
    replace: bool
    rows: List[Dict[str, Any]]

    @field_validator("rows")
    @classmethod
    def validate_rows(cls, v):
        for i, row in enumerate(v):
            required = ["Asset ID", "Asset", "Centre", "Status", "Value (RM)"]
            for field in required:
                if field not in row:
                    raise ValueError(f"Row {i}: missing required field '{field}'")
            aid = row["Asset ID"]
            if not isinstance(aid, str) or not re.match(r"^A\d{3}$", aid):
                raise ValueError(f"Row {i}: Asset ID must match A### format")
            val = row["Value (RM)"]
            if not isinstance(val, (int, float)) or val < 0:
                raise ValueError(f"Row {i}: Value (RM) must be non-negative number")
        return v


class AskRequest(BaseModel):
    """Request body for POST /ask."""
    question: str


class AskResponse(BaseModel):
    """Response for POST /ask."""
    success: bool
    intent: str
    confidence: float
    source: str
    message: str
    result: Optional[float] = None
    records: List[AssetRow] = []
    records_truncated: bool = False
    total_matched: int
    calculation: Optional[str] = None
    filters: Dict[str, Optional[str]] = {}


class RagAskRequest(BaseModel):
    """Request body for POST /rag-ask."""
    question: str
    k: int = 8

    @field_validator("k")
    @classmethod
    def validate_k(cls, v):
        if v < 1 or v > 25:
            raise ValueError("k must be between 1 and 25")
        return v


class RagAskResponse(BaseModel):
    """Response for POST /rag-ask."""
    deterministic: AskResponse
    rag_available: bool
    rag_verified: bool
    rag_source: str | None = None
    rag_answer: Optional[str] = None
    rag_reason: Optional[str] = None
    retrieved: List[AssetRow] = []


class HealthResponse(BaseModel):
    """Response for GET /health."""
    status: str
    rows: int
    max_upload_mb: int
    rag_enabled: bool


class UploadResponse(BaseModel):
    """Response for POST /upload-csv."""
    ok: bool
    rows: int
    summary: AssetSummary


class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str


import re