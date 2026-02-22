"""Text normalization: case folding, fullwidth/halfwidth, punctuation, whitespace."""

from __future__ import annotations

import re
import unicodedata

_PUNCTUATION_MAP = str.maketrans({
    "，": ",",
    "。": ".",
    "！": "!",
    "？": "?",
    "；": ";",
    "：": ":",
    "（": "(",
    "）": ")",
    "【": "[",
    "】": "]",
    "\u201c": '"',
    "\u201d": '"',
    "\u2018": "'",
    "\u2019": "'",
})


def _fullwidth_to_halfwidth(text: str) -> str:
    """Convert fullwidth ASCII variants (U+FF01..U+FF5E) to halfwidth."""
    out: list[str] = []
    for ch in text:
        cp = ord(ch)
        if 0xFF01 <= cp <= 0xFF5E:
            out.append(chr(cp - 0xFEE0))
        elif cp == 0x3000:  # fullwidth space
            out.append(" ")
        else:
            out.append(ch)
    return "".join(out)


def normalize_text(
    raw: str,
    *,
    lowercase: bool = True,
    fullwidth_to_halfwidth: bool = True,
    punctuation_map: bool = True,
) -> str:
    """Return a normalized copy of *raw* for matching purposes."""
    text = raw
    if fullwidth_to_halfwidth:
        text = _fullwidth_to_halfwidth(text)
    if punctuation_map:
        text = text.translate(_PUNCTUATION_MAP)
    if lowercase:
        text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    return text
