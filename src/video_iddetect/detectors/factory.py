from __future__ import annotations

from video_iddetect.config import AppConfig
from video_iddetect.detectors.base import BaseDetector
from video_iddetect.detectors.mock_detector import MockDetector
from video_iddetect.detectors.yolo_placeholder import YOLODetector


def create_detector(config: AppConfig) -> BaseDetector:
    name = config.detector.lower().strip()
    if name == "mock":
        return MockDetector()
    if name in ("yolo", "ultralytics"):
        return YOLODetector(config.model_weights)
    raise ValueError(f"未知检测器类型: {config.detector}，可选 mock | yolo")
