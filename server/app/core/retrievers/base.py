"""Abstract retriever interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from ..types import Hit, Message, ParsedQuery


class BaseRetriever(ABC):
    """All retrieval backends implement this interface."""

    @abstractmethod
    def retrieve(
        self,
        parsed: ParsedQuery,
        messages: list[Message],
        topn: int = 500,
    ) -> list[Hit]:
        """Return up to *topn* hits from *messages* for the given parsed query."""

    @abstractmethod
    def name(self) -> str:
        """Human-readable backend name."""
