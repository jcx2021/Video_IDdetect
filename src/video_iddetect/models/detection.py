from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Detection:
    """单帧内一个检测目标。"""

    class_id: int
    class_name: str
    confidence: float
    # 可选：跟踪 ID，有则用于跨帧去重统计不同个体
    track_id: int | None = None
    bbox: tuple[float, float, float, float] | None = None  # x1,y1,x2,y2 归一化或像素坐标由实现约定
