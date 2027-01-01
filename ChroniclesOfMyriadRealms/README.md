# 大千录 · Chronicles of Myriad Realms

高自由度 2D 单人修仙 RPG。制作人定方向，PM 协调策划、美术、主程序与 QA。[任务板](docs/tasks.md)记录当前版本。

另附[白衣行者动作视频](docs/pm/week-01/white-sword/White-Sword.mp4)和[独立播放器](docs/pm/week-01/white-sword/README.md)，可慢放查看站立、行走、拔剑、挥剑与收剑。

## 白芦津 · 区域试玩版 02

依据 [D36](docs/pm/week-01/minutes.md#d36)，默认启动已恢复第二版，直接进入白芦津。第三版人族方案退回归档，原有第三版存档保留，当前版本只读写第二版存档。[人物画面对照](docs/pm/week-01/character-study.html) · [后续制作建议](docs/pm/week-01/character-direction.md)

双击 [Play.cmd](Play.cmd) 启动本地游戏。也可以完整解压[区域试玩工程包](docs/pm/week-01/output/play/Daqianlu-Bailu-02.zip)后双击包内同名文件。首次运行会编译 C#。本机已有 Godot 4.8 .NET 和 .NET 10 SDK。默认引擎目录为 `D:\Software\Godot_v4.8-stable_mono_win64`，也可以设置 `GODOT_HOME` 指向另一台电脑上的引擎目录。

[实机画面与试玩记录](docs/pm/week-01/region-review.md) · [居民日程](docs/design/region.md) · [会议决定](docs/pm/week-01/minutes.md#d29)

### 先跟一个人走一天

从种子 1701 的春日清晨开始，按 **F** 跟随运粮人许照若。早饭后他会从醉春楼出发，过桥去东滩粮仓。点右侧“日程”，选中任一时段就能查看目的地，再按 F 回到他身边。按 **G** 加速，再按一次到 12 倍。游戏内一天约用一分钟。沿途看他何时抵达、何时领钱，以及当晚睡在哪里。

**想看断桥的影响**　开局立刻按空格，确认运粮人还在西岸，按 F5 保存。右击镇桥，等行者走近并出手。再攻击两次，毁桥后按 P 输入 1 回车，按 F 跟随。用 T 逐小时看他上午能不能开工，按 2 看季末存粮。按 F9 读回开局，保桥再过一季，对照同一个人的经历和仓粮。

| 想做的事 | 操作 |
| --- | --- |
| 在白芦津走动 | WASD 或左击地面，滚轮缩放，中键拖看。Home 返回主角 |
| 找场所 | B 开区域图，点地名俯看。V 显示标记，F2 隐藏界面，H 打开指引 |
| 找人 | 左击居民看起居与生平。P 输入编号，Tab 切换，F 跟随或返回 |
| 看时间变化 | 空格暂停或继续。G 切换 1、4、12 倍。T 前进一小时，1、2、3 各推进一天、一季、一年 |
| 改变水路 | 用 B 定位分水堤，右击薄岩两次、石堤三次。每次等行者走近并出手，再看 2 号守仓人的去向 |
| 交手 | 右击山贼普攻一次。山贼存活会反击。日历暂停时也能走动和攻击 |
| 看现世 | M 打开现世图，点城查人。R 可重设种子，确认后未保存进度会丢失 |
| 留下进度 | F5 覆盖区域版唯一存档，F9 读档并暂停。文件为 `%APPDATA%\DaqianluDemo\bailu-v2.json`，首版的 `bailu-v1.json` 独立保留 |

**当前范围**　白芦津和周边山水在一张 132 × 100 格地图里。世界同时有 10,000 名在世居民，其中本地 64 人分十种职业，逐分钟模拟出行和作息，远方按季推演。种子会影响山水、人物与世界地图。镇中主要街区和关键破坏点固定，便于复现。改道按堤岩缺口判定。尚未开放任意挖河、全城拆建、逐户经营或完整修行战斗。

## v0.6 三册与首版归档

[旧试玩包 01](docs/pm/week-01/output/play/Daqianlu-Bailu-01.zip) 独立保留。初步验证册中的场景尺寸和操作对应首版。

| 分册 | 审阅 | 来源 |
| --- | --- | --- |
| 1 · 世界观与核心规则 | [PDF](docs/pm/week-01/output/pdf/Daqianlu-06-world.pdf) | [可编辑稿](docs/pm/week-01/world-v06.md) |
| 2 · 门派与功法 | [PDF](docs/pm/week-01/output/pdf/Daqianlu-06-schools.pdf) | [可编辑稿](docs/pm/week-01/schools-v06.md) |
| 3 · 白芦津初步验证方案 | [PDF](docs/pm/week-01/output/pdf/Daqianlu-06-demo.pdf) | [可编辑稿](docs/pm/week-01/demo-v06.md) |

主案第 3 页为[三海通路图](docs/pm/week-01/figures/sea-routes.png)。门派册第 2–3 页对照[三纵六门](docs/pm/week-01/figures/veins.png)与[两纵五门](docs/pm/week-01/figures/veins-two.png)。验证册第 2 页提供[白芦津目标位置图](docs/pm/week-01/figures/bailu-grid.png)。

[实机画面与技术说明](docs/tech/demo.md) · [首轮模拟规则](docs/design/demo.md) · [独立验收](docs/qa/demo.md) · [周会纪要与会后决策](docs/pm/week-01/minutes.md) · [技术栈评估](docs/pm/week-01/technology.md)

## 视觉基准与历史底稿

[白芦津全景与丹房近景](docs/pm/week-01/bailu-art.html)是 D12 锁定的画风，见[视觉验收要点](docs/contract.md#美术基准)。首版游戏资源用于验证场景和交互。

[旧版合订稿 v0.5](docs/pm/week-01/output/pdf/Daqianlu-05.pdf) · [可编辑稿](docs/pm/week-01/proposal-v05.md) · [v0.4 批注底稿](docs/pm/week-01/output/pdf/Daqianlu-04.pdf) · [种子与高度测试](docs/pm/week-01/ferry-study.html) · [v0.3](docs/pm/week-01/output/pdf/Daqianlu-03.pdf) · [v0.2 批注底稿](docs/pm/week-01/output/pdf/Daqianlu-02.pdf) · [初稿](docs/pm/week-01/output/pdf/Daqianlu-01.pdf)

## 项目资料

- [协作规则](AGENTS.md)与[岗位配置](.codex/agents/)规定职责、调度和文件分工。
- [制作人决策记录](docs/decisions.md)区分已定方向与开放问题。
- [交接规范](docs/contract.md)用于统一策划规则、美术反馈、程序实现和 QA 验收。
