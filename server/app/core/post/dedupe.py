"""Deduplication of candidates using Jaccard similarity on token sets."""

from __future__ import annotations

from ..types import Candidate


def _tokenize(text: str) -> set[str]:
    return set(text.lower().split())


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def dedupe_candidates(
    candidates: list[Candidate],
    *,
    threshold: float = 0.85,
) -> list[Candidate]:
    """Remove near-duplicate candidates (keep the higher-scored one)."""
    if not candidates:
        return []

    kept: list[Candidate] = []
    kept_tokens: list[set[str]] = []

    for c in candidates:
        tokens = _tokenize(c.raw_text_block)
        is_dup = False
        for kt in kept_tokens:
            if _jaccard(tokens, kt) >= threshold:
                is_dup = True
                break
        if not is_dup:
            kept.append(c)
            kept_tokens.append(tokens)

    return kept
