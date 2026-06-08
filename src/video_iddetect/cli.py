from __future__ import annotations

import argparse
from pathlib import Path

from video_iddetect.config import AppConfig, RunConfig
from video_iddetect.pipeline.orchestrator import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="智能视频多主体片段筛选：识别多主体时段并导出 15–30s 片段",
    )
    p.add_argument("video", type=Path, help="输入长视频路径")
    p.add_argument(
        "-c",
        "--config",
        type=Path,
        default=Path("config/default.yaml"),
        help="YAML 配置文件",
    )
    p.add_argument("-o", "--output", type=Path, default=None, help="输出目录")
    p.add_argument(
        "--min-subjects",
        type=int,
        default=None,
        help="覆盖配置：最少主体数",
    )
    p.add_argument(
        "--detector",
        choices=["mock", "yolo"],
        default=None,
        help="覆盖配置：检测器类型",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.video.is_file():
        print(f"错误：视频不存在 {args.video}")
        return 1

    config_path = args.config
    cfg = AppConfig.load(config_path) if config_path.is_file() else AppConfig()

    if args.min_subjects is not None:
        cfg.min_subjects = args.min_subjects
    if args.detector is not None:
        cfg.detector = args.detector

    run = RunConfig(
        input_video=args.video,
        config=cfg,
        output_dir=args.output,
    )

    from video_iddetect.pipeline.clip_extractor import ffmpeg_available

    print(f"输入: {run.input_video}")
    print(f"检测器: {cfg.detector} | 最少主体: {cfg.min_subjects}")
    print(f"片段时长: {cfg.clip_duration_min}–{cfg.clip_duration_max}s")
    if not ffmpeg_available():
        print("提示: 未检测到 FFmpeg，将使用 OpenCV 导出（建议安装 FFmpeg）")

    report = run_pipeline(run)

    print(f"\n完成。视频时长 {report.duration_sec:.1f}s")
    print(f"候选区间 {len(report.candidate_intervals)} 段 → 导出 {len(report.output_files)} 个片段")
    for path in report.output_files:
        print(f"  - {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
