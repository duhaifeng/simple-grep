"""Heuristic scoring for candidates (post-windowing)."""

from __future__ import annotations

from ..types import Candidate


def rescore_candidates(
    candidates: list[Candidate],
    anchors: list[str],
) -> list[Candidate]:
    """Re-score candidates with anchor-aware heuristics, sort descending."""
    for c in candidates:
        bonus = 0.0

        anchor_hits = sum(1 for t in c.matched_terms if t in anchors)
        bonus += anchor_hits * 10.0

        unique_terms = len(set(c.matched_terms))
        bonus += unique_terms * 1.0

        span = c.end_message_id - c.start_message_id + 1
        if span > 0:
            density = len(c.meta.get("hit_message_ids", [])) / span
            bonus += density * 5.0

        c.score = c.score + bonus

    candidates.sort(key=lambda c: c.score, reverse=True)
    return candidates
