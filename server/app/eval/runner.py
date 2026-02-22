"""Evaluation runner – batch Stage A over a gold set and compute metrics."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from ..core.pipeline.stage_a import run_stage_a
from .metrics import recall_at_k


def run_evaluation(
    gold_path: Path,
    data_path: Path,
    config_overrides: dict[str, Any] | None = None,
    eval_id: str = "",
) -> dict:
    """Run Stage A for every query in gold_path, compute aggregate metrics."""
    gold_entries: list[dict] = []
    with open(gold_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    gold_entries.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    if not gold_entries:
        return {
            "eval_id": eval_id,
            "status": "error",
            "detail": "Gold file is empty or invalid",
        }

    per_query_results: list[dict] = []
    total_latency = 0.0
    total_candidates = 0
    recall_5_sum = 0.0
    recall_10_sum = 0.0
    recall_20_sum = 0.0

    for entry in gold_entries:
        query = entry.get("query", "")
        gold_evidence = entry.get("gold_evidence", [])

        result = run_stage_a(
            query=query,
            data_path=data_path,
            config_overrides=config_overrides,
        )

        r5 = recall_at_k(result.candidates, gold_evidence, k=5)
        r10 = recall_at_k(result.candidates, gold_evidence, k=10)
        r20 = recall_at_k(result.candidates, gold_evidence, k=20)

        recall_5_sum += r5
        recall_10_sum += r10
        recall_20_sum += r20
        total_latency += result.elapsed_ms
        total_candidates += len(result.candidates)

        gold_found = 0
        for g in gold_evidence:
            g_cid = g.get("conversation_id", "")
            g_mid = g.get("message_id", -1)
            for c in result.candidates:
                if c.conversation_id == g_cid and c.start_message_id <= g_mid <= c.end_message_id:
                    gold_found += 1
                    break

        per_query_results.append({
            "query": query,
            "recall_at_5": round(r5, 4),
            "recall_at_10": round(r10, 4),
            "recall_at_20": round(r20, 4),
            "gold_found": gold_found,
            "gold_total": len(gold_evidence),
            "latency_ms": round(result.elapsed_ms, 2),
            "candidates_count": len(result.candidates),
        })

    n = len(gold_entries)
    return {
        "eval_id": eval_id,
        "status": "completed",
        "created_at": datetime.now().isoformat(),
        "metrics": {
            "recall_at_5": round(recall_5_sum / n, 4),
            "recall_at_10": round(recall_10_sum / n, 4),
            "recall_at_20": round(recall_20_sum / n, 4),
            "avg_latency_ms": round(total_latency / n, 2),
            "avg_candidates": round(total_candidates / n, 1),
        },
        "per_query": per_query_results,
    }
