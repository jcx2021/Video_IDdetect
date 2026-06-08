from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class AppConfig:
    min_subjects: int = 10
    clip_duration_min: float = 15.0
    clip_duration_max: float = 30.0
    sample_fps: float = 2.0
    analysis_window_sec: float = 5.0
    merge_gap_sec: float = 3.0
    detector: str = "mock"
    model_weights: str = "models/best.pt"
    output_dir: str = "output/clips"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AppConfig:
        known = {f.name for f in cls.__dataclass_fields__.values()}
        return cls(**{k: v for k, v in data.items() if k in known})

    @classmethod
    def load(cls, path: str | Path | None = None) -> AppConfig:
        if path is None:
            return cls()
        with open(path, encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}
        return cls.from_dict(raw)


@dataclass
class RunConfig:
    """单次运行参数，可覆盖配置文件。"""

    input_video: Path
    config: AppConfig
    output_dir: Path | None = None
