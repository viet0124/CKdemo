"""Utility helpers: deterministic seeding, YAML/JSON I/O, and timing."""

from __future__ import annotations

import json
import random
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


def set_seed(seed: int = 42) -> None:
    """Fix random seeds across stdlib (and numpy/torch if installed)."""
    random.seed(seed)
    try:
        import numpy as np  # type: ignore

        np.random.seed(seed)
    except ImportError:
        pass
    try:
        import torch  # type: ignore

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file (requires PyYAML)."""
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise ImportError("PyYAML is required to load YAML configs: pip install pyyaml") from exc
    with Path(path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data: dict[str, Any], path: str | Path) -> Path:
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return out_path


@contextmanager
def timer() -> Iterator[dict[str, float]]:
    """Measure elapsed wall-clock seconds."""
    info: dict[str, float] = {"elapsed_sec": 0.0}
    start = time.perf_counter()
    try:
        yield info
    finally:
        info["elapsed_sec"] = time.perf_counter() - start
