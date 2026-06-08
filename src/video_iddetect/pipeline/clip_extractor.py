from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import cv2


def ffmpeg_available() -> bool:
    return shutil.which("ffmpeg") is not None


def _extract_clip_ffmpeg(
    input_video: Path,
    start_sec: float,
    duration: float,
    output_path: Path,
) -> None:
    ffmpeg = "ffmpeg"
    cmd = [
        ffmpeg,
        "-y",
        "-ss",
        f"{start_sec:.3f}",
        "-i",
        str(input_video),
        "-t",
        f"{duration:.3f}",
        "-c",
        "copy",
        str(output_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        cmd_reencode = [
            ffmpeg,
            "-y",
            "-ss",
            f"{start_sec:.3f}",
            "-i",
            str(input_video),
            "-t",
            f"{duration:.3f}",
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            str(output_path),
        ]
        proc2 = subprocess.run(cmd_reencode, capture_output=True, text=True)
        if proc2.returncode != 0:
            raise RuntimeError(
                f"ffmpeg 切片失败:\n{proc.stderr}\n{proc2.stderr}"
            )


def _extract_clip_opencv(
    input_video: Path,
    start_sec: float,
    duration: float,
    output_path: Path,
) -> None:
    """无 ffmpeg 时用 OpenCV 重编码导出（较慢，仅供开发调试）。"""
    cap = cv2.VideoCapture(str(input_video))
    if not cap.isOpened():
        raise FileNotFoundError(f"无法打开视频: {input_video}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    start_frame = int(start_sec * fps)
    end_frame = start_frame + int(duration * fps)

    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
    if not writer.isOpened():
        cap.release()
        raise RuntimeError(
            "OpenCV 无法创建输出文件，请安装 FFmpeg 并加入 PATH。"
        )

    idx = start_frame
    while idx < end_frame:
        ret, frame = cap.read()
        if not ret:
            break
        writer.write(frame)
        idx += 1

    writer.release()
    cap.release()


def extract_clip(
    input_video: Path,
    start_sec: float,
    end_sec: float,
    output_path: Path,
) -> None:
    duration = max(0.1, end_sec - start_sec)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if ffmpeg_available():
        _extract_clip_ffmpeg(input_video, start_sec, duration, output_path)
    else:
        _extract_clip_opencv(input_video, start_sec, duration, output_path)


def extract_all_clips(
    input_video: Path,
    clips: list[tuple[float, float]],
    output_dir: Path,
    stem: str = "clip",
) -> list[Path]:
    paths: list[Path] = []
    for i, (start, end) in enumerate(clips, start=1):
        out = output_dir / f"{stem}_{i:03d}_{start:.1f}s-{end:.1f}s.mp4"
        extract_clip(input_video, start, end, out)
        paths.append(out)
    return paths
