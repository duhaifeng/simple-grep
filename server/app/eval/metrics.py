"""Evaluation metrics: recall@K, recall under budget, latency."""

from __future__ import annotations

from ..core.types import Candidate


def recall_at_k(
    candidates: list[Candidate],
    gold_evidence: list[dict],
    k: int = 10,
) -> float:
    """Fraction of gold evidence pieces found in the top-k candidates."""
    if not gold_evidence:
        return 1.0

    top_k = candidates[:k]
    found = 0
    for g in gold_evidence:
        g_cid = g.get("conversation_id", "")
        g_mid = g.get("message_id", -1)
        for c in top_k:
            if c.conversation_id == g_cid and c.start_message_id <= g_mid <= c.end_message_id:
                found += 1
                break

    return found / len(gold_evidence)
