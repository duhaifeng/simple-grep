"""Stage A pipeline – end-to-end: parse → retrieve → window → score → dedupe → budget."""

from __future__ import annotations

import json
import time
from pathlib import Path

from ..config import StageAConfig, load_config
from ..post.budget import select_under_budget
from ..post.dedupe import dedupe_candidates
from ..post.scoring import rescore_candidates
from ..post.windowing import expand_windows
from ..query.parse import parse_query
from ..retrievers.scan_backend import ScanRetriever
from ..types import Message, SearchResult


def _load_messages(data_path: Path) -> list[Message]:
    """Stream-read a jsonl file into Message objects."""
    messages: list[Message] = []
    with open(data_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                messages.append(Message(**obj))
            except Exception:
                continue
    return messages


def run_stage_a(
    query: str,
    data_path: str | Path,
    config: StageAConfig | None = None,
    config_path: str | Path | None = None,
    config_overrides: dict | None = None,
) -> SearchResult:
    """Execute the full Stage A pipeline and return a SearchResult."""
    t0 = time.perf_counter()

    if config is None:
        config = load_config(path=config_path, overrides=config_overrides)

    data_path = Path(data_path)
    messages = _load_messages(data_path)

    parsed = parse_query(query, config.query)

    retriever = ScanRetriever()
    hits = retriever.retrieve(parsed, messages, topn=config.retrieve.per_subquery_topn)
    total_hits = len(hits)

    candidates = expand_windows(
        hits,
        messages,
        k=config.window.message_k,
        merge_overlaps=config.window.merge_overlaps,
    )

    candidates = rescore_candidates(candidates, anchors=parsed.anchors)

    if config.dedupe.enabled:
        candidates = dedupe_candidates(
            candidates,
            threshold=config.dedupe.jaccard_threshold,
        )

    candidates = select_under_budget(
        candidates,
        max_candidates=config.budget.max_candidates,
        per_conversation_max=config.budget.per_conversation_max,
        prefer_anchor_hits=config.budget.prefer_anchor_hits,
        anchor_terms=parsed.anchors,
    )

    elapsed = (time.perf_counter() - t0) * 1000

    return SearchResult(
        query=query,
        config_id="default",
        elapsed_ms=round(elapsed, 2),
        total_hits=total_hits,
        candidates=candidates,
        debug={
            "parsed_anchors": parsed.anchors,
            "parsed_keywords": parsed.keywords,
            "subqueries": parsed.subqueries,
        },
    )
