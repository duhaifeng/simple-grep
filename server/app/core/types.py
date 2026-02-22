"""Core data types shared across the entire pipeline."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Message(BaseModel):
    """Single chat message – the atomic retrieval unit."""

    conversation_id: str
    message_id: int
    ts: str | None = None
    speaker: str | None = None
    text: str = ""


class Hit(BaseModel):
    """Raw retrieval hit before window expansion."""

    conversation_id: str
    message_id: int
    matched_terms: list[str] = Field(default_factory=list)
    score: float = 0.0


class Candidate(BaseModel):
    """Evidence block produced after windowing / dedup / budget."""

    conversation_id: str
    start_message_id: int
    end_message_id: int
    score: float = 0.0
    matched_terms: list[str] = Field(default_factory=list)
    raw_text_block: str = ""
    meta: dict = Field(default_factory=dict)


class ParsedQuery(BaseModel):
    """Result of query parsing – anchors + keywords + sub-queries."""

    raw_query: str
    anchors: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    subqueries: list[str] = Field(default_factory=list)


class SearchResult(BaseModel):
    """Top-level response from Stage A."""

    query: str
    config_id: str = "default"
    elapsed_ms: float = 0.0
    total_hits: int = 0
    candidates: list[Candidate] = Field(default_factory=list)
    debug: dict = Field(default_factory=dict)
