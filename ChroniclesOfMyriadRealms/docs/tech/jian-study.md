# 白芦津 · 白衣女修剑术四式

双击 `Play-JianStudy.cmd`，进入白芦津镇桥西侧的剑术近景。需要 .NET SDK 10 和 Godot 4.8 .NET。默认在 `D:\Software\Godot_v4.8-stable_mono_win64` 查找引擎。若安装在别处，将环境变量 `GODOT_HOME` 指向包含 mono console 可执行文件的目录。

## 试玩

按 **1、2、3、4** 选择剑式，再按 **J** 或右键出招。招式播完自动回到待机。**A / D** 或左右方向键沿镇桥行走，途中出招会先收步。**Tab** 镜像转身，**G** 切换原速、半速、四分之一速。**空格** 暂停或恢复，**N** 暂停并前进一帧。用滚轮或 **Z** 调整远近，**Home** 回到桥头，**F2** 显隐界面，**Esc** 退出。

| 键 | 剑式 | 片段 | 攻击帧数 | 无界面录制中的攻击帧号 |
|---|---|---|---:|---|
| 1 | 挥砍 | cut | 72 | 0018–0089 |
| 2 | 上挑 | rise | 69 | 0126–0194 |
| 3 | 刺击 | thrust | 60 | 0231–0290 |
| 4 | 横劈 | sweep | 76 | 0327–0402 |

## 工程接入与边界

- `--jian-study` 只启动剑术四式。原 `Play-WeaponStudy.cmd` 继续运行三种武器，`Play.cmd` 运行第二卷。演练使用临时世界，禁用伤害结算与存档读写。
- `src/WeaponStudy.cs` 读取 `assets/SpineProject/WhiteRobeJian/game/clip.json`。六张 PNG 对应四招共享的待机、行走以及各自独立的攻击。运行时直接按元数据采样，不需要安装 Spine。
- 60 fps，身高 64 世界单位。每周期 56 帧行走对应 24 世界单位，按实际位移推进。移动中出招先收步到第 0 或第 28 帧的双脚支撑相位。攻击以浮点脚点为锚，按动作画面表现身体重心转移。
- 近景倍率受所有片段边界约束。每个图集格的上、下边缘均预留上下操作栏，左右按最远剑尖和镜像视野留出空间。

## 主程序复测

在工程根目录执行。最后两条需要图形桌面。

```powershell
.\run.ps1 -SelfTest
.\Play-WeaponStudy.cmd --weapon-verify
.\Play-JianStudy.cmd --jian-verify
.\Play-JianStudy.cmd --jian-capture
.\Play-JianStudy.cmd --jian-movie
```

前三条分别运行第二卷、三武器和剑术四式自测。四式测试检查六张图集复用、帧数、近景安全范围、四个数字键选择、行走中共 224 个中断时机、攻击后自动回待机、慢放逐帧、过桥和边界停步。

截图输出至 `docs/tech/jian-*.png`。无界面录制按 60 fps 固定步长推进，每式前后各 18 帧待机。总共 421 帧，序号从 `.godot/testing/jian-movie/frame-0000.png` 到 `frame-0420.png`。
