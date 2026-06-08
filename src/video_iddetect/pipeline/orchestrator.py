from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from video_iddetect.config import RunConfig
from video_iddetect.detectors.factory import create_detector
from video_iddetect.pipeline.analyzer import (
    find_candidate_intervals,
    run_detection_pass,
    sliding_window_subject_counts,
)
from video_iddetect.pipeline.clip_extractor import extract_all_clips
from video_iddetect.pipeline.clip_planner import merge_intervals, plan_clips
from video_iddetect.pipeline.video_reader import probe_video


@dataclass
class PipelineReport:
    input_video: str
    duration_sec: float
    candidate_intervals: list[tuple[float, float]]
    planned_clips: list[tuple[float, float]]
    output_files: list[str]


def run_pipeline(run: RunConfig) -> PipelineReport:
    cfg = run.config
    video_path = run.input_video.resolve()
    out_dir = (run.output_dir or Path(cfg.output_dir)).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = probe_video(video_path)
    detector = create_detector(cfg)

    try:
        frame_results = run_detection_pass(video_path, detector, cfg)
        window_counts = sliding_window_subject_counts(
            frame_results, cfg.analysis_window_sec
        )
        raw_intervals = find_candidate_intervals(
            window_counts, cfg.min_subjects, meta.duration_sec
        )
        merged = merge_intervals(raw_intervals, cfg.merge_gap_sec)
        clips = plan_clips(
            merged,
            cfg.clip_duration_min,
            cfg.clip_duration_max,
            meta.duration_sec,
        )
        stem = video_path.stem
        outputs = extract_all_clips(video_path, clips, out_dir, stem=stem)
    finally:
        detector.close()

    report = PipelineReport(
        input_video=str(video_path),
        duration_sec=meta.duration_sec,
        candidate_intervals=merged,
        planned_clips=clips,
        output_files=[str(p) for p in outputs],
    )

    report_path = out_dir / f"{stem}_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "input_video": report.input_video,
                "duration_sec": report.duration_sec,
                "candidate_intervals": report.candidate_intervals,
                "planned_clips": report.planned_clips,
                "output_files": report.output_files,
                "config": asdict(cfg),
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    return report
