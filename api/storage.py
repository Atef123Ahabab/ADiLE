"""Storage layer for ADiLE: atomic CSV read/write with validation.

The data file path and upload limit are read from environment variables on every
call (never cached at module import time) so test-time monkeypatches take effect
immediately.
"""

import os
import tempfile
from pathlib import Path
from typing import Optional
import pandas as pd
import threading

# Global lock for atomic writes
_WRITE_LOCK = threading.Lock()

REQUIRED_COLUMNS = ["Asset ID", "Asset", "Centre", "Status", "Value (RM)"]
ASSET_ID_PATTERN = r"^A\d{3}$"


def get_data_file() -> Path:
    """Return the active data file. Prefer uploaded.csv, else assets.csv."""
    env_path = os.environ.get("ADILE_DATA_FILE")
    if env_path:
        return Path(env_path)
    root = Path(__file__).resolve().parent.parent
    uploaded = root / "data" / "uploaded.csv"
    if uploaded.exists() and uploaded.stat().st_size > 0:
        return uploaded
    return None  # no default: dataset is empty until a CSV is uploaded


def reset_cache() -> None:
    """For test use: invalidate the DataFrame cache so a fresh load happens."""
    # The DataFrame is never cached globally; just a no-op marker.
    # Kept so external code can call it without raising.
    return None


def validate_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Validate DataFrame structure and content."""
        # Free-form mode: accept ANY CSV. Only strip string columns and drop fully-empty rows.
    df = df.copy()
    df = df.dropna(how="all")
    # Trim whitespace on all string/object columns
    for col in df.columns:
        if df[col].dtype == "object" or str(df[col].dtype).startswith("string"):
            df[col] = df[col].astype("string").str.strip()
    return df


def load_data() -> pd.DataFrame:
    from .storage import get_data_file
    _p = get_data_file()
    if _p is None:
        import pandas as pd
        return pd.DataFrame(columns=['Asset ID','Asset','Centre','Status','Value (RM)'])
    """Load and validate the asset CSV. Always reads path from env on each call."""
    data_file = get_data_file()
    if not data_file.exists():
        raise FileNotFoundError(f"Dataset not found: {data_file}")
    df = pd.read_csv(data_file)
    return validate_dataframe(df)


def save_data(df: pd.DataFrame) -> None:
    """Atomically save validated DataFrame to CSV."""
    validated = validate_dataframe(df)
    data_file = get_data_file()

    with _WRITE_LOCK:
        # Write to temp file then atomic replace
        temp_file = data_file.with_suffix(".tmp")
        validated.to_csv(temp_file, index=False)
        temp_file.replace(data_file)


def filter_assets(
    df: pd.DataFrame,
    q: Optional[str] = None,
    centre: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple[pd.DataFrame, int]:
    """Apply filters and pagination, return (filtered_df, total_count)."""
    filtered = df.copy()

    if q:
        q_lower = q.lower()
        mask = (
            filtered["Asset ID"].str.lower().str.contains(q_lower)
            | filtered["Asset"].str.lower().str.contains(q_lower)
        )
        filtered = filtered[mask]

    if centre:
        filtered = filtered[filtered["Centre"].str.lower() == centre.lower()]

    if status:
        filtered = filtered[filtered["Status"].str.lower() == status.lower()]

    total = len(filtered)
    start = (page - 1) * page_size
    end = start + page_size

    return filtered.iloc[start:end], total


def compute_summary(df: pd.DataFrame) -> dict:
    """Compute summary statistics."""
    return {
        "total": len(df),
        "available": int((df["Status"].str.lower() == "available").sum()),
        "maintenance": int((df["Status"].str.lower() == "maintenance").sum()),
        "total_value_rm": float(df["Value (RM)"].sum()),
    }


def validate_upload_csv(file_obj, max_mb: int) -> pd.DataFrame:
    """Validate uploaded CSV file.

    max_mb is read from the env each request; caller passes the current value.
    """
    # Check file size
    file_obj.seek(0, os.SEEK_END)
    size_mb = file_obj.tell() / (1024 * 1024)
    file_obj.seek(0)

    if size_mb > max_mb:
        raise ValueError(f"File size {size_mb:.1f}MB exceeds limit of {max_mb}MB")

    # Read and validate
    df = pd.read_csv(file_obj)

    if list(df.columns) != REQUIRED_COLUMNS:
        raise ValueError(f"CSV header must be exactly: {','.join(REQUIRED_COLUMNS)}")

    return validate_dataframe(df)


def replace_data(new_df: pd.DataFrame) -> None:
    """Replace entire dataset with new validated DataFrame."""
    save_data(new_df)
