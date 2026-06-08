from __future__ import annotations


def merge_intervals(
    intervals: list[tuple[float, float]],
    gap_sec: float,
) -> list[tuple[float, float]]:
    if not intervals:
        return []
    sorted_iv = sorted(intervals, key=lambda x: x[0])
    merged: list[tuple[float, float]] = [sorted_iv[0]]
    for start, end in sorted_iv[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end + gap_sec:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def plan_clips(
    intervals: list[tuple[float, float]],
    duration_min: float,
    duration_max: float,
    video_duration: float,
) -> list[tuple[float, float]]:
    """
    将候选区间扩展为 15–30s 导出片段。
    以区间中心为锚点，尽量落在 [duration_min, duration_max]。
    """
    clips: list[tuple[float, float]] = []
    for start, end in intervals:
        center = (start + end) / 2
        length = min(duration_max, max(duration_min, end - start + duration_min))
        length = min(length, duration_max)
        clip_start = max(0.0, center - length / 2)
        clip_end = min(video_duration, clip_start + length)
        clip_start = max(0.0, clip_end - length)
        if clip_end - clip_start >= duration_min * 0.9:
            clips.append((clip_start, clip_end))
    return clips
