"""Query parser – combines anchors + keywords into sub-queries."""

from __future__ import annotations

from ..config import QueryConfig
from ..types import ParsedQuery
from .anchors import extract_anchors
from .keywords import extract_keywords


def parse_query(query: str, cfg: QueryConfig | None = None) -> ParsedQuery:
    """Parse a natural-language query into anchors, keywords, and sub-queries."""
    cfg = cfg or QueryConfig()

    anchors = extract_anchors(query) if cfg.anchors_enabled else []
    keywords = extract_keywords(
        query,
        zh_ngram_min=cfg.zh_ngram_min,
        zh_ngram_max=cfg.zh_ngram_max,
    )

    subqueries: list[str] = []

    for a in anchors:
        subqueries.append(f"({a})")

    if len(keywords) >= 2:
        subqueries.append("(" + " AND ".join(keywords[:5]) + ")")

    if keywords:
        subqueries.append("(" + " OR ".join(keywords) + ")")

    return ParsedQuery(
        raw_query=query,
        anchors=anchors,
        keywords=keywords,
        subqueries=subqueries,
    )
