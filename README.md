# Video IDdetect — 多主体视频片段智能筛选

长视频 → 检测不同主体 → 导出「多主体并存」的 15–30 秒片段。当前为**可运行外壳**，检测器使用 `mock` 占位，预留 YOLO 接入接口。

## 环境

- Python 3.10+
- [FFmpeg](https://ffmpeg.org/) 已加入系统 PATH（用于切片导出）

```bash
pip install -r requirements.txt
```

## 测试目录

```
test/
├── input/    ← 把测试用的长视频放这里
└── output/   ← 导出的片段和 report.json
```

## 运行

```bash
python main.py test/input/你的视频.mp4 --detector mock --min-subjects 5
python main.py test/input/你的视频.mp4 --min-subjects 10 -o test/output
python main.py test/input/你的视频.mp4 -c config/default.yaml --detector mock
```

## 配置

编辑 `config/default.yaml`：

| 项 | 含义 |
|----|------|
| `min_subjects` | 滑动窗口内至少多少个不同主体 |
| `clip_duration_min/max` | 导出片段时长（秒） |
| `sample_fps` | 分析采样率，越高越慢越准 |
| `detector` | `mock` 或 `yolo` |

## 接入自己的模型

1. 实现 `src/video_iddetect/detectors/base.py` 中的 `BaseDetector`
2. 或在 `yolo_placeholder.py` 中补全 `YOLODetector`
3. 将 `config/default.yaml` 中 `detector` 改为 `yolo`，并设置 `model_weights`

`Detection` 建议填写 `track_id`（有跟踪时）以便跨帧统计「不同个体」；仅类别时则用 `class_id` 去重。

## 架构

```
CLI → Orchestrator
        ├─ VideoReader（采样帧）
        ├─ Detector（接口 / Mock / YOLO）
        ├─ Analyzer（滑动窗口统计主体数）
        ├─ ClipPlanner（合并区间 → 15–30s）
        └─ ClipExtractor（ffmpeg 切片）
```

后续可加：PyQt/Gradio 界面、多进程批处理、GPU 队列服务化，核心 `pipeline` 无需改动。
