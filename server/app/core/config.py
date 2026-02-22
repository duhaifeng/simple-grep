"""Configuration loading and merging."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG_PATH = _PROJECT_ROOT / "configs" / "default.yaml"
DATA_DIR = _PROJECT_ROOT / "data"


class NormalizeConfig(BaseModel):
    lowercase: bool = True
    fullwidth_to_halfwidth: bool = True
    punctuation_map: bool = True


class QueryConfig(BaseModel):
    anchors_enabled: bool = True
    keywords_strategy: str = "en_tokens+zh_ngrams"
    zh_ngram_min: int = 2
    zh_ngram_max: int = 6


class RetrieveConfig(BaseModel):
    backend: str = "scan"
    per_subquery_topn: int = 500


class WindowConfig(BaseModel):
    message_k: int = 5
    merge_overlaps: bool = True


class DedupeConfig(BaseModel):
    enabled: bool = True
    jaccard_threshold: float = 0.85


class BudgetConfig(BaseModel):
    max_candidates: int = 40
    per_conversation_max: int = 5
    prefer_anchor_hits: bool = True


class StageAConfig(BaseModel):
    normalize: NormalizeConfig = Field(default_factory=NormalizeConfig)
    query: QueryConfig = Field(default_factory=QueryConfig)
    retrieve: RetrieveConfig = Field(default_factory=RetrieveConfig)
    window: WindowConfig = Field(default_factory=WindowConfig)
    dedupe: DedupeConfig = Field(default_factory=DedupeConfig)
    budget: BudgetConfig = Field(default_factory=BudgetConfig)


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge *override* into *base* (mutates base)."""
    for k, v in override.items():
        if k in base and isinstance(base[k], dict) and isinstance(v, dict):
            _deep_merge(base[k], v)
        else:
            base[k] = v
    return base


def load_config(
    path: str | Path | None = None,
    overrides: dict[str, Any] | None = None,
) -> StageAConfig:
    """Load YAML config, optionally merge runtime overrides."""
    cfg_path = Path(path) if path else DEFAULT_CONFIG_PATH
    raw: dict = {}
    if cfg_path.exists():
        raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
    if overrides:
        _deep_merge(raw, overrides)
    return StageAConfig(**raw)
