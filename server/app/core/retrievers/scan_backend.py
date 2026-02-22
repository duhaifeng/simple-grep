"""Pure-Python regex scan retriever (no external dependencies)."""

from __future__ import annotations

import re
from collections import defaultdict

from ..normalize.text import normalize_text
from ..types import Hit, Message, ParsedQuery
from .base import BaseRetriever


class ScanRetriever(BaseRetriever):
    """Scan all messages with regex patterns derived from the parsed query."""

    def name(self) -> str:
        return "scan"

    def retrieve(
        self,
        parsed: ParsedQuery,
        messages: list[Message],
        topn: int = 500,
    ) -> list[Hit]:
        terms = parsed.anchors + parsed.keywords
        if not terms:
            return []

        patterns: list[tuple[str, re.Pattern[str], float]] = []
        for t in parsed.anchors:
            patterns.append((t, re.compile(re.escape(t), re.IGNORECASE), 10.0))
        for t in parsed.keywords:
            patterns.append((t, re.compile(re.escape(t), re.IGNORECASE), 1.0))

        scored: dict[tuple[str, int], Hit] = {}

        for msg in messages:
            norm = normalize_text(msg.text)
            matched: list[str] = []
            total_score = 0.0

            for term, pat, weight in patterns:
                count = len(pat.findall(norm))
                if count > 0:
                    matched.append(term)
                    total_score += weight * count

            if matched:
                key = (msg.conversation_id, msg.message_id)
                scored[key] = Hit(
                    conversation_id=msg.conversation_id,
                    message_id=msg.message_id,
                    matched_terms=matched,
                    score=total_score,
                )

        ranked = sorted(scored.values(), key=lambda h: h.score, reverse=True)
        return ranked[:topn]
