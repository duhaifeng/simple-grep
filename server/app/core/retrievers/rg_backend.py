"""Ripgrep-based retriever – shells out to rg for fast grep on files."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from ..types import Hit, Message, ParsedQuery
from .base import BaseRetriever


class RgRetriever(BaseRetriever):
    """Use system ripgrep (rg) to scan a jsonl file on disk."""

    def name(self) -> str:
        return "rg"

    def retrieve(
        self,
        parsed: ParsedQuery,
        messages: list[Message],
        topn: int = 500,
        *,
        data_path: Path | None = None,
    ) -> list[Hit]:
        terms = parsed.anchors + parsed.keywords
        if not terms or data_path is None:
            return []

        pattern = "|".join(re.escape(t) for t in terms)

        try:
            result = subprocess.run(
                ["rg", "--no-filename", "--line-number", "-i", "-e", pattern, str(data_path)],
                capture_output=True,
                text=True,
                timeout=30,
            )
        except FileNotFoundError:
            return []

        if result.returncode not in (0, 1):
            return []

        hits: list[Hit] = []
        for line in result.stdout.splitlines():
            sep = line.find(":")
            if sep < 0:
                continue
            content = line[sep + 1 :]
            try:
                obj = json.loads(content)
            except (json.JSONDecodeError, ValueError):
                continue

            cid = obj.get("conversation_id", "")
            mid = obj.get("message_id", 0)
            text = obj.get("text", "")

            matched: list[str] = []
            score = 0.0
            for t in parsed.anchors:
                if t.lower() in text.lower():
                    matched.append(t)
                    score += 10.0
            for t in parsed.keywords:
                if t.lower() in text.lower():
                    matched.append(t)
                    score += 1.0

            if matched:
                hits.append(Hit(
                    conversation_id=str(cid),
                    message_id=int(mid),
                    matched_terms=matched,
                    score=score,
                ))

        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:topn]
