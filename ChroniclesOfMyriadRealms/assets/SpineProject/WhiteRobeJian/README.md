# 白芦津 · 白衣女修长剑四式

[D45 肩袖修订](../../../docs/pm/week-01/minutes.md#d45) · [修正前后](preview/Shoulder.png) · [抽样复核](../../../docs/qa/jian-transfer/sleeve-d45.md)。横劈使用 shoulder-near 的 fitted 网格，seam-near 控制肩头，肘端跟随上臂。普通侧身和镜像可在演武查看。[八方向人偶预演](../../../docs/pm/week-01/jian-study/directions/Review.html)为独立研究。

[启动演武](../../../Play-JianStudy.cmd) · [同步审阅](Review.html) · [原速实景录像](preview/Bailu-Jian.mp4) · [技术说明](../../../docs/tech/jian-study.md) · [测量报告](../../../docs/qa/jian-transfer/README.md) · [D44](../../../docs/pm/week-01/minutes.md#d44)

## 看动作

用 1、2、3、4 选招，按 J 或右键出招。A / D 移动，Tab 镜像，G 调速，空格暂停，N 步进，Z 切换镜头。白芦津演练使用临时世界，不读写存档，不结算伤害。录制每招前后各留 18 帧待机。对照页左侧为[动作参考 02](../../../docs/pm/week-01/jian-study/Review.html)，右侧为同一帧的实景录制裁切，使用同一个 60 fps 时钟。请保留相对路径。

## 在 Spine 中修改

用 Spine 4.3.26 打开 [WhiteRobeJian.spine](WhiteRobeJian.spine)，选 ivory 皮肤进入动画模式。保留同级 images。该分支沿用[D42 人物](../WhiteRobeMotion/README.md)的分层原画与 23 个插槽，新增 1 根肩袖控制骨，共 38 根骨骼，单独编排以下六段动作。其他武器与旧版刺击仍在原工程。

| 按键 | 动画 | 时间 | 关键姿势，零基帧 |
| --- | --- | ---: | --- |
| 1 | jian-cut | 1.20 秒 | 22 举剑、25 踏稳、30 下劈、37 低位停剑 |
| 2 | jian-rise | 1.15 秒 | 19 沉身、25 起挑、30 向上过中线、37 高位停剑 |
| 3 | jian-thrust | 1.00 秒 | 17 对正、25 伸臂、28 定势、38 收剑 |
| 4 | jian-sweep | 1.27 秒 | 21 引剑、25 踏稳、32 横扫、41 止剑 |
| 共用 | jian-idle / jian-walk | 2.40 / 0.93 秒 | 持剑呼吸和两步一周，步态随移动距离推进 |

肩、肘和腕方向取自参考人偶，按白衣角色肩宽和臂长重新定位。前臂、腕口、握柄和剑身保持同轴。剑格前的网格保持刚性，握点前方 57.5 工程像素之后的剑刃沿 shaft 轴表现透视，剑尖由 tip 标记。为给宽袖和地面留出空间，抬剑和低位引剑分别调整了肘部轨迹。上挑的剑尖峰速比参考晚约 33 毫秒，向上过中线仍在第 30 帧。挥砍时袖子经过眼前，举剑停顿能看到眼睛。验收范围为标准体型、侧面与镜像。

## 复现与变更

[动作节点](source/moves.cjs)和[参考姿势求解](source/reference.cjs)取自 D43 修订版。[绑定和曲线](source/rig.cjs)生成可编辑轨道，[图集导出](source/atlas.cjs)只供演武。演武播放导出图集，Spine 编辑器内的手工变更需重新导出才能反映在游戏里。

在 PowerShell 7 中运行 `./source/Bake.ps1 -SpineCli $env:SPINE_CLI`，使用 Node.js 22、sharp 和 Spine 4.3.26 命令行。本机启动器需要附加 `-PortableLauncher`。脚本从参数生成新目录、原生工程、回读 JSON 和图集。临时 bake 项目含脚点标记，不用于编辑。脚本不会合并编辑器的手工改动，改动请另存。实景录像和同步审阅页另行生成。
