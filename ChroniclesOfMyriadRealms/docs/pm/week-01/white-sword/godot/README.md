# 大千录 · 白衣行者

这是独立的 Godot 4.8 动作演示。双击 `Play.cmd` 即可运行，无需先启动编辑器，不读取或写入白芦津存档。请保留同级目录 `frames`，文件夹关系应为 `white-sword/godot/Play.cmd` 和 `white-sword/frames/clip.json`。

启动器优先使用环境变量 `GODOT_HOME` 指定的引擎目录，默认为 `D:\Software\Godot_v4.8-stable_mono_win64`，也可以在 `PATH` 中放置 `godot.exe`。只用到 GDScript。

| 操作 | 效果 |
| --- | --- |
| 空格或点画面 | 播放、暂停 |
| 0、1、2、3、4、5 | 整段连播、站立、行走、拔剑、挥剑、收剑 |
| ←、→ | 暂停并前后逐帧，停在所选片段内 |
| Home、End | 定位片段首帧或末帧 |
| 拖动时间线 | 解除选段并定位全片任意帧 |
| S、L | 切换原速、四分之一速、半速，或切换循环与单次 |
| 滚轮或 Z | 切换远、常、近景 |
| B、Esc | 切换山水与素底，或退出 |

时间线按 0 至 263 编号，32 帧每秒，共 8.25 秒。根位置与脚步同帧采样。循环时地面延续上一轮的位移，向后拖动时镜头按对应帧重算。近景在出剑时会拉开，保持剑尖可见。

开发检查可用 `Play.cmd --selftest` 验证播放控制，`Play.cmd --verify` 验证图集和根轨迹，`Play.cmd --capture` 在本子工程的 `.godot/testing/` 生成六张实机图后退出。

## 导出无界面画面

`Movie.cmd` 把整段演示渲染为 264 张 1440 × 810 的 PNG 序列，输出位置为本子项目的 `.godot/testing/movie/frame-000.png` 至 `frame-263.png`。按 32 帧每秒合成。再次运行会更新同名帧，图集保持原样。该模式固定构图，脚底投影根据 `clip.json` 中的 `sockets[].feet` 随每只脚的抬落变化。
