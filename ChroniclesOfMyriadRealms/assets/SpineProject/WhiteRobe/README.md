# 白衣行者 · Spine 试作

用 Spine 4.3.26 打开 [WhiteRobe.spine](WhiteRobe.spine)，进入动画模式，选择下列动作后按播放。请保留同级 [images](images/) 目录。[WhiteRobe.json](WhiteRobe.json) 是本轮从原生工程导出的快照，后续以 .spine 为准。

| 01-breath · 调息 | 02-salute · 拱手行礼 | 03-thrust · 持剑前刺 |
| --- | --- | --- |
| ![调息](preview/01-breath.gif) | ![行礼](preview/02-salute.gif) | ![前刺](preview/03-thrust.gif) |
| 3.2 秒，留意肩颈和红绶带 | 3 秒，留意两袖和衣领 | 2.4 秒，留意重心和剑尖 |

正面与右侧持剑姿态取自游戏第二版的 hero_hd.png。原贴图完整保留。20 根骨骼含根骨，两个加权网格共用一个插槽。正面可调 head、hands、sleeve-L、sleeve-R、ribbon 和 silk-end。侧面可调 sword-arm、sword-elbow 和 blade。两个姿态在动画开始时切换，前刺从持剑姿势起手。此样片没有独立的换装层、正侧转身或拔收剑过渡。

原生工程回读通过。以每秒 30 帧检查各动作，首尾姿态相同，未发现三角形翻面。GIF 使用 Spine 导出的原生画面，去掉重复末帧，预览加米色底。贴图仍为透明背景。此为本地试验，正式使用前核实 Spine 授权。
