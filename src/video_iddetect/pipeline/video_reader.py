from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Generator

import cv2
import numpy as np


@dataclass
class VideoMeta:
    path: Path
    duration_sec: float
    fps: float
    width: int
    height: int
    frame_count: int


def probe_video(path: Path) -> VideoMeta:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise FileNotFoundError(f"无法打开视频: {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration_sec = frame_count / fps if fps > 0 else 0.0
    cap.release()
    return VideoMeta(
        path=path,
        duration_sec=duration_sec,
        fps=fps,
        width=width,
        height=height,
        frame_count=frame_count,
    )


def iter_sampled_frames(
    path: Path,
    sample_fps: float,
) -> Generator[tuple[int, float, np.ndarray], None, None]:
    """按固定采样率遍历视频，yield (frame_index, timestamp_sec, bgr_frame)。"""
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise FileNotFoundError(f"无法打开视频: {path}")

    native_fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    step = max(1, int(round(native_fps / sample_fps))) if sample_fps > 0 else 1

    index = 0
    sampled = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if index % step == 0:
            ts = index / native_fps
            yield index, ts, frame
            sampled += 1
        index += 1

    cap.release()
