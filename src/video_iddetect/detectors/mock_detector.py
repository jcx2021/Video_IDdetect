from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING

import numpy as np

from video_iddetect.detectors.base import BaseDetector
from video_iddetect.models.detection import Detection

if TYPE_CHECKING:
    pass


class MockDetector(BaseDetector):
    """
    占位检测器：按时间正弦变化模拟「主体数量」起伏，便于在无模型时跑通流水线。
    替换为 YOLODetector 即可接入真实模型。
    """

    def __init__(self, seed: int = 42, max_classes: int = 20) -> None:
        self._rng = random.Random(seed)
        self._max_classes = max_classes
        self._loaded = False

    def load(self) -> None:
        self._loaded = True

    def detect(self, frame: np.ndarray, timestamp_sec: float) -> list[Detection]:
        # 约每 60 秒出现一个「多主体高峰」，峰值附近主体数 > 10
        phase = timestamp_sec / 60.0 * math.pi * 2
        base_count = int(4 + 8 * (0.5 + 0.5 * math.sin(phase)))
        jitter = self._rng.randint(-1, 2)
        count = max(0, min(self._max_classes, base_count + jitter))

        detections: list[Detection] = []
        for i in range(count):
            class_id = i % self._max_classes
            detections.append(
                Detection(
                    class_id=class_id,
                    class_name=f"subject_{class_id}",
                    confidence=0.85 + self._rng.random() * 0.1,
                    track_id=1000 + class_id + int(timestamp_sec) % 3,
                )
            )
        return detections

    def reset(self) -> None:
        pass
