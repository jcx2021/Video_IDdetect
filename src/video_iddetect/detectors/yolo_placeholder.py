from __future__ import annotations

from pathlib import Path

import numpy as np

from video_iddetect.detectors.base import BaseDetector
from video_iddetect.models.detection import Detection


class YOLODetector(BaseDetector):
    """
    YOLO 接入模板。安装 ultralytics 后在此类中实现 detect/load。

    示例实现思路：
        from ultralytics import YOLO
        self._model = YOLO(self._weights)
        results = self._model.track(frame, persist=True)
        将 boxes / cls / id 转为 Detection 列表
    """

    def __init__(self, weights_path: str | Path) -> None:
        self._weights = Path(weights_path)
        self._model = None

    def load(self) -> None:
        if not self._weights.exists():
            raise FileNotFoundError(
                f"未找到权重文件: {self._weights}。"
                "请将训练好的 .pt 放到该路径，或修改 config 中 model_weights。"
            )
        try:
            from ultralytics import YOLO  # noqa: F401
        except ImportError as e:
            raise ImportError(
                "请安装 ultralytics: pip install ultralytics"
            ) from e
        # TODO: self._model = YOLO(str(self._weights))
        raise NotImplementedError(
            "YOLODetector 尚未实现，请在此文件中完成 load/detect，"
            "或暂时使用 config 中 detector: mock"
        )

    def detect(self, frame: np.ndarray, timestamp_sec: float) -> list[Detection]:
        raise NotImplementedError

    def reset(self) -> None:
        pass
