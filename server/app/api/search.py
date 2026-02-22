"""Search API – POST /api/search."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..core.config import DATA_DIR
from ..core.pipeline.stage_a import run_stage_a
from ..core.types import SearchResult

router = APIRouter(prefix="/api/search", tags=["search"])


class SearchRequest(BaseModel):
    query: str
    data_file: str | None = None
    config_overrides: dict[str, Any] | None = None


@router.post("", response_model=SearchResult)
async def search(req: SearchRequest):
    """Execute Stage A retrieval."""
    if req.data_file:
        data_path = DATA_DIR / req.data_file
    else:
        candidates = list(DATA_DIR.rglob("*.jsonl"))
        if not candidates:
            raise HTTPException(status_code=404, detail="No jsonl files found in data/")
        data_path = candidates[0]

    if not data_path.exists():
        raise HTTPException(status_code=404, detail=f"Data file not found: {req.data_file}")

    result = run_stage_a(
        query=req.query,
        data_path=data_path,
        config_overrides=req.config_overrides,
    )
    return result
