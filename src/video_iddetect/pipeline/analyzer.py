from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from tqdm import tqdm

from video_iddetect.config import AppConfig
from video_iddetect.detectors.base import BaseDetector
from video_iddetect.models.frame_result import FrameResult
from video_iddetect.pipeline.video_reader import iter_sampled_frames, probe_video


@dataclass
class TimeWindowCount:
    center_sec: float
    subject_count: int


def run_detection_pass(
    video_path: Path,
    detector: BaseDetector,
    config: AppConfig,
) -> list[FrameResult]:
    meta = probe_video(video_path)
    detector.load()
    detector.reset()

    results: list[FrameResult] = []
    total_est = max(1, int(meta.duration_sec * config.sample_fps))

    for frame_index, ts, frame in tqdm(
        iter_sampled_frames(video_path, config.sample_fps),
        total=total_est,
        desc="检测采样",
        unit="帧",
    ):
        dets = detector.detect(frame, ts)
        results.append(
            FrameResult(timestamp_sec=ts, frame_index=frame_index, detections=dets)
        )
    return results


def sliding_window_subject_counts(
    frame_results: list[FrameResult],
    window_sec: float,
) -> list[TimeWindowCount]:
    """滑动时间窗内统计不同主体数量。"""
    if not frame_results:
        return []

    counts: list[TimeWindowCount] = []
    n = len(frame_results)

    for i, fr in enumerate(frame_results):
        t0 = fr.timestamp_sec - window_sec / 2
        t1 = fr.timestamp_sec + window_sec / 2
        keys: set[str] = set()
        for other in frame_results:
            if t0 <= other.timestamp_sec <= t1:
                keys.update(other.subject_keys())
        counts.append(TimeWindowCount(center_sec=fr.timestamp_sec, subject_count=len(keys)))

    return counts


def find_candidate_intervals(
    window_counts: list[TimeWindowCount],
    min_subjects: int,
    meta_duration: float,
) -> list[tuple[float, float]]:
    """找出主体数 >= 阈值的连续时间区间（秒）。"""
    if not window_counts:
        return []

    intervals: list[tuple[float, float]] = []
    in_segment = False
    start = 0.0
    last_t = 0.0

    for wc in window_counts:
        ok = wc.subject_count >= min_subjects
        if ok and not in_segment:
            in_segment = True
            start = wc.center_sec
        elif ok and in_segment:
            last_t = wc.center_sec
        elif not ok and in_segment:
            intervals.append((start, last_t))
            in_segment = False

    if in_segment:
        intervals.append((start, last_t if last_t > start else meta_duration))

    return intervals
