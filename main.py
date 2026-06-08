"""入口：python main.py <视频路径> [选项]

PyCharm 直接 Run（不带参数）时，会自动使用 test/input/ 下第一个视频。
"""

import sys
from pathlib import Path

# 将 src 加入路径，便于无需安装包即可运行
_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(_ROOT / "src"))

from video_iddetect.cli import main  # noqa: E402

_VIDEO_EXTS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}


def _default_test_argv() -> list[str] | None:
    """无命令行参数时，用 test/input 里的第一个视频方便 PyCharm 一键运行。"""
    input_dir = _ROOT / "test" / "input"
    if not input_dir.is_dir():
        return None
    for path in sorted(input_dir.iterdir()):
        if path.suffix.lower() in _VIDEO_EXTS and path.is_file():
            return [
                str(path.relative_to(_ROOT)),
                "--detector",
                "mock",
                "--min-subjects",
                "5",
            ]
    return None


if __name__ == "__main__":
    if len(sys.argv) <= 1:
        default = _default_test_argv()
        if default:
            print(f"[默认测试] {' '.join(default)}")
            sys.argv.extend(default)
    raise SystemExit(main())
