测试目录说明
============

input/   把用于测试的长视频放在这里（mp4、avi 等均可）
output/  运行后导出的片段和 report.json 会出现在这里

PyCharm 运行参数示例（Working directory 设为项目根目录）：

  test/input/你的视频.mp4 --detector mock --min-subjects 5 -o test/output

Terminal 示例：

  python main.py test/input/你的视频.mp4 --detector mock --min-subjects 5 -o test/output
