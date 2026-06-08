from __future__ import annotations

from dataclasses import dataclass

from video_iddetect.models.detection import Detection


@dataclass
class FrameResult:
    """某一时刻的检测结果。"""

    timestamp_sec: float
    frame_index: int
    detections: list[Detection]

    def subject_keys(self) -> set[str]:
        """用于统计「不同主体」的键：优先 track_id，否则 class_name。"""
        keys: set[str] = set()
        for d in self.detections:
            if d.track_id is not None:
                keys.add(f"track:{d.track_id}")
            else:
                keys.add(f"class:{d.class_id}:{d.class_name}")
        return keys
