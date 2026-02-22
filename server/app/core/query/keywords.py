"""Keyword extraction – English tokens + Chinese n-grams."""

from __future__ import annotations

import re

_EN_TOKEN_RE = re.compile(r"[a-zA-Z]{2,}")
_ZH_CHAR_RE = re.compile(r"[\u4e00-\u9fff]+")
_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "shall",
    "should", "may", "might", "can", "could", "of", "in", "to", "for",
    "with", "on", "at", "by", "from", "as", "into", "about",
    "的", "了", "在", "是", "我", "有", "和", "就", "不", "人",
    "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去",
    "你", "会", "着", "没有", "看", "好", "自己", "这",
}


def extract_keywords(
    text: str,
    *,
    zh_ngram_min: int = 2,
    zh_ngram_max: int = 6,
) -> list[str]:
    """Return deduplicated keywords (English tokens + Chinese n-grams)."""
    seen: set[str] = set()
    keywords: list[str] = []

    for m in _EN_TOKEN_RE.finditer(text):
        tok = m.group(0).lower()
        if tok not in _STOPWORDS and tok not in seen:
            seen.add(tok)
            keywords.append(tok)

    for m in _ZH_CHAR_RE.finditer(text):
        segment = m.group(0)
        for n in range(zh_ngram_min, min(zh_ngram_max + 1, len(segment) + 1)):
            for i in range(len(segment) - n + 1):
                gram = segment[i : i + n]
                if gram not in _STOPWORDS and gram not in seen:
                    seen.add(gram)
                    keywords.append(gram)

    return keywords
