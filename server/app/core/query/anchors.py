"""Anchor extraction – high-precision patterns like IDs, URLs, error codes."""

from __future__ import annotations

import re

_ANCHOR_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("url", re.compile(r"https?://\S+", re.IGNORECASE)),
    ("email", re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")),
    ("ip", re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")),
    ("phone", re.compile(r"\b1[3-9]\d{9}\b")),
    ("error_code", re.compile(r"\b[A-Z]{1,5}[-_]?\d{3,6}\b")),
    # Generic numeric identifiers (e.g. order id "12345"). Keep length >= 4 to avoid
    # matching trivial numbers too aggressively.
    ("numeric_id", re.compile(r"\b\d{4,}\b")),
    ("order_id", re.compile(r"(?:订单|工单|单号|order)[号#:\s]*([A-Za-z0-9-]{4,})", re.IGNORECASE)),
    ("version", re.compile(r"\bv?\d+\.\d+(?:\.\d+)*\b", re.IGNORECASE)),
    ("file_path", re.compile(r"(?:[A-Za-z]:\\|/)[\w./\\-]+")),
    ("camel_snake", re.compile(r"\b[a-z]+(?:[A-Z][a-z]+)+\b|\b[a-z]+(?:_[a-z]+)+\b")),
]


def extract_anchors(text: str) -> list[str]:
    """Return deduplicated anchor strings found in *text*, ordered by position."""
    seen: set[str] = set()
    anchors: list[str] = []
    for _label, pattern in _ANCHOR_PATTERNS:
        for m in pattern.finditer(text):
            val = m.group(0)
            if val not in seen:
                seen.add(val)
                anchors.append(val)
    return anchors
