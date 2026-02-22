"""Config API – read / update Stage A parameters at runtime."""

from __future__ import annotations

from typing import Any

import yaml
from fastapi import APIRouter, Query

from ..core.config import DEFAULT_CONFIG_PATH, StageAConfig, load_config, _deep_merge

router = APIRouter(prefix="/api/config", tags=["config"])

_runtime_overrides: dict[str, Any] = {}


def get_effective_config() -> StageAConfig:
    return load_config(overrides=_runtime_overrides if _runtime_overrides else None)


@router.get("", response_model=StageAConfig)
async def read_config():
    """Return current effective config (file + runtime overrides)."""
    return get_effective_config()


@router.put("", response_model=StageAConfig)
async def update_config(body: dict[str, Any], persist: bool = Query(False)):
    """Update config parameters. Deep-merges into runtime overrides."""
    global _runtime_overrides
    _deep_merge(_runtime_overrides, body)

    if persist and DEFAULT_CONFIG_PATH.exists():
        raw = yaml.safe_load(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8")) or {}
        _deep_merge(raw, body)
        DEFAULT_CONFIG_PATH.write_text(
            yaml.dump(raw, allow_unicode=True, default_flow_style=False),
            encoding="utf-8",
        )

    return get_effective_config()
