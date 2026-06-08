from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from video_iddetect.models.detection import Detection


class BaseDetector(ABC):
    """深度学习检测器抽象接口。接入 YOLO 等模型时实现此类。"""

    @abstractmethod
    def load(self) -> None:
        """加载权重与运行时（GPU/CPU）。"""

    @abstractmethod
    def detect(self, frame: np.ndarray, timestamp_sec: float) -> list[Detection]:
        """
        对单帧 BGR 图像做推理。

        Args:
            frame: OpenCV 读取的 BGR uint8 数组
            timestamp_sec: 该帧在源视频中的时间戳
        """

    @abstractmethod
    def reset(self) -> None:
        """新视频开始前重置跟踪器等状态（可选）。"""

    def close(self) -> None:
        """释放资源。"""
