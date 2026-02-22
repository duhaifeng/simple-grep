"""Budget controller – select candidates within token / count limits."""

from __future__ import annotations

from collections import defaultdict

from ..types import Candidate


def select_under_budget(
    candidates: list[Candidate],
    *,
    max_candidates: int = 40,
    per_conversation_max: int = 5,
    prefer_anchor_hits: bool = True,
    anchor_terms: list[str] | None = None,
) -> list[Candidate]:
    """Layered selection: anchor hits first, then diversity-constrained."""
    if not candidates:
        return []

    anchors_set = set(anchor_terms or [])

    def has_anchor(c: Candidate) -> bool:
        return bool(anchors_set & set(c.matched_terms))

    if prefer_anchor_hits and anchors_set:
        anchor_cands = [c for c in candidates if has_anchor(c)]
        other_cands = [c for c in candidates if not has_anchor(c)]
        ordered = anchor_cands + other_cands
    else:
        ordered = list(candidates)

    selected: list[Candidate] = []
    conv_counts: dict[str, int] = defaultdict(int)

    for c in ordered:
        if len(selected) >= max_candidates:
            break
        if conv_counts[c.conversation_id] >= per_conversation_max:
            continue
        selected.append(c)
        conv_counts[c.conversation_id] += 1

    return selected
