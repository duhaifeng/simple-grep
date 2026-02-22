"""Eval API – run evaluations and query results."""

from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..core.config import DATA_DIR
from ..eval.runner import run_evaluation

router = APIRouter(prefix="/api/eval", tags=["eval"])

EVAL_RESULTS_DIR = DATA_DIR / "eval_results"


class EvalRunRequest(BaseModel):
    gold_file: str
    data_file: str
    config_overrides: dict[str, Any] | None = None
    name: str | None = None


class MetricsSummary(BaseModel):
    recall_at_5: float = 0.0
    recall_at_10: float = 0.0
    recall_at_20: float = 0.0
    avg_latency_ms: float = 0.0
    avg_candidates: float = 0.0


class EvalResultSummary(BaseModel):
    eval_id: str
    name: str | None = None
    created_at: str = ""
    metrics_summary: MetricsSummary = Field(default_factory=MetricsSummary)


class EvalResultsListResponse(BaseModel):
    results: list[EvalResultSummary]


@router.post("/run")
async def run_eval(req: EvalRunRequest):
    """Run an offline evaluation."""
    project_root = DATA_DIR.parent

    gold_path = project_root / req.gold_file
    if not gold_path.exists():
        gold_path = DATA_DIR / req.gold_file
    if not gold_path.exists():
        raise HTTPException(status_code=404, detail=f"Gold file not found: {req.gold_file}")

    data_path = DATA_DIR / req.data_file
    if not data_path.exists():
        raise HTTPException(status_code=404, detail=f"Data file not found: {req.data_file}")

    tag = req.name or "eval"
    eval_id = f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{tag}"

    result = run_evaluation(
        gold_path=gold_path,
        data_path=data_path,
        config_overrides=req.config_overrides,
        eval_id=eval_id,
    )

    EVAL_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = EVAL_RESULTS_DIR / f"{eval_id}.json"
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    return result


@router.get("/results", response_model=EvalResultsListResponse)
async def list_results():
    """List historical evaluation results."""
    EVAL_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    summaries: list[EvalResultSummary] = []
    for p in sorted(EVAL_RESULTS_DIR.glob("*.json"), reverse=True):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            summaries.append(EvalResultSummary(
                eval_id=data.get("eval_id", p.stem),
                name=data.get("name"),
                created_at=data.get("created_at", ""),
                metrics_summary=MetricsSummary(**data.get("metrics", {})),
            ))
        except Exception:
            continue
    return EvalResultsListResponse(results=summaries)


@router.get("/results/{eval_id}")
async def get_result(eval_id: str):
    """Get detailed result of a specific evaluation."""
    EVAL_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = EVAL_RESULTS_DIR / f"{eval_id}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Eval result not found: {eval_id}")
    return json.loads(path.read_text(encoding="utf-8"))
