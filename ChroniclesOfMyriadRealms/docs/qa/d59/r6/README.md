# R6 · 肩甲、侧脸与背挂全帧复核

**R5 四个原场景均通过。** 六个标准造型在 Blender 的对照画面没有变化。下一轮优先关注双环髻 H15、偏髻 H17 的挥砍穿剑。长辫 H19 横劈碰鞘及 H22 耳尖可列次要问题，已交主程序和 PM。

2027 年 1 月 2 日 10:43–10:54，北京时间。Windows，Blender 5.3.0，后台每进程 2–3 线程，禁用自动执行。只读母版副本，SHA-256 为 6E487869500BE31F9913795E7DE7A5794A804A53AE78867877F8CAE782385911。[复拍清单](repro.json)给出各例视角、动作、帧号、装扮和尺寸。

## R5 回归

| 事项 | 本次结果 |
| --- | --- |
| R5-01 镇关下肩甲 | 标准女 [Idle 0](views/f0h0-Idle0-45.png)、[Cut 19](views/f0h0-Cut19-92.png)和[男 Run 26](views/f1h22-Run26-45.png)均恢复完整灰色甲面。[分层检测](r6-guard.json)六体型 2,868 个姿势中有交集的从 2,868 降至 1 |
| R5-02 侧披发 H03 | [Walk 13](views/h3w1-Walk13-215.png)和 [Sweep 26](views/h3w1-Sweep26-215.png)鞘口已清空。W06 全帧还有 7 个发束与鞘接触的姿势，峰值为 Rise 19。原场景通过，无全组合净空承诺 |
| R5-03 卷发 H24 | [Cut 13](views/h24w4-Cut13--131.png)和[14](views/h24w4-Cut14--179.png)未见剑刃内残留碎点。W06 全帧 H23、H24 的发与刃、鞘相交均为零 |
| R5-04 药袋碰剑格 | [矮女 Cut 49](views/short-cut49--130.png)瓶口和剑格分开。W08 [5,724 组战斗挂件](r6-combat-summary.json)中袋与剑相交由 14 减为 0，手和前臂仍为 0。[2,160 组混搭](r6-mixed-summary.json)同样通过 |

**W09 微小接触是否外露**　宽壮男 92、体格 5、六局部 +1，Sweep 22 右下甲与红袖有 2 对相交三角形。[侧后低角度](views/wide-Sweep22-225-9.png)及 [38°](views/wide-Sweep22-225-38.png)没有发现红色破斑。为分清袖口和上臂外露，按[96 个取景](r6armor.json)对六个姿势的 8 方向与 2 俯角逐像素投射。[45,522 个落在上臂权重区域的探针](r6-exposure.json)中，38° 全被遮住。9° 时 Sweep 22 有 9 个、Sweep 39 有 2 个落点直接可见。定点放大[第 22 帧](views/s22-225.png)和[第 39 帧](views/s39-90.png)确认是从护臂开口内侧看见胳膊。另查[极瘦刺击 27](views/thin-Thrust27-270-38.png)和[上挑 39](views/thin-Rise39-225-38.png)也未见破甲。该射线只对三个顶点最高权重均属上臂的身体面有效。

## 全帧新增观察

[22,896 组全帧](r6-long-summary.json)历时 291.09 秒。标准女、W06，24 发 × 两种背负 × 九动作的全部 477 个整数姿势。每种背负 11,448 组。佩剑与鞘同时启用，或关闭两者改背箭袋。R9Gaze 关闭。另按 38° 抬眸观察 8 个方向，比较 [H03 步行](views/h3-Walk13-225-38.png)、[H06 肩毛](views/h6-Cut19-45-38.png)、[H23](views/h23-Cut13-225-38.png)与 [H24](views/h24-Cut13-225-38.png) 挥砍等关键点。近景取景框围绕头肩，不用于评判剑尖或脚底裁切。

- **R6-01**　低俯 20°、方位 -121°，H15 [Cut 15](views/h15-Cut15--121.png)和 [Cut 25](views/h15-Cut25--121.png)右侧环髻插进剑身。H17 的[偏髻](views/h17-Cut25--121.png)也出现同类问题。两者各有 5 个刃面与发相交的姿势。切换 38° 抬眸后，[H15](views/h15-Cut25-225-38.png)、[H17](views/h17-Cut25-225-38.png)不明显。建议仅在持剑时收束相关发髻，复测挥砍 14–17、24–26 帧。上一轮 16 点抽样未涵盖这两段。
- **R6-02**　H19 [Sweep 22](views/h19-Sweep22-183.png)鞘口从长辫中露出，[38°](views/h19-Sweep22-180-38.png)可辨。H02 [同帧](views/h2-Sweep22-183.png)仅余一个蓝点。优先级低于环髻穿刃。
- **运行中的背挂**　箭袋与发接触 23 组，待机、行走、跑步为零。按箭杆与箭羽材质筛查为零，未单列箭尾搭弦处。箭袋对臂 240、鞘对臂 120 组，集中于奔跑回环，重复计入 24 发。[箭袋 Run 31](views/quiver-210-0.png)、[佩剑 Run 32](views/sword-210-0.png)袖肘贴近背挂，未见明显破洞。发对剑 339、发对鞘 758，含在鞘状态，几何交集不能直接折算为画面缺陷。

## 面容、面板与参考造型

- 每版 [3,456 组虹膜方向检查](r6-profile.json)覆盖男女 × 6 脸 × 12 眼 × 2 侧 × 6 方位 × 2 俯角。近侧虹膜全有可见采样。平视 85° 远侧仍有可见虹膜顶点的组数从 [R5 的 288](r5-profile.json) 降到 0。俯 38°、侧 90° 同样 288 → 0。可见采样只核对形体，实际投影取决于像素尺寸。侧 75° 同机位比较 E02 [旧](views/r5-f1e2-75.png)和[新](views/f1e2-75.png)、E11 [旧](views/r5-f1e11-75.png)和[新](views/f1e11-75.png)，远侧眉眼不再明显浮出轮廓。[最大远眼可见顶点样本](views/s1f6e6-85-38.png)未见突出的远眼。
- **R6-03**　F05 E08 男修 H22，[45°](views/f5e8-45.png)及[90°](views/f5e8-90.png)耳尖透过短发形成两个小肤色点。旧版也存在，建议作为可选优化。[藏夜](views/wide-w5-Idle0-30.png)、[松岭](views/wide-w6-Idle0-30.png)、[听雨](views/thin-w8-Idle0-30.png)的领口抽样未发现明显露肤。
- [结构](r6.json)48 网格、74 骨、九动作、13 个接口、192 次切换及副本重开通过。[面板](r6-panel.json)、[试搭](r6-trials.json)六套顺逆、256 种挂件状态、25 发恢复、[手形](r6-hands.json)486 组、[眼发](r6-eyes.json)与[染色](r6-tints.json)通过。原六人[骨矩阵和顶点](r6-people.json)对 R9 零差，[同镜头 Blender 像素](r6-compare.json)零差。未覆盖 GUI 撤销、实时引擎、物理模拟或全部连续滑杆。

**全帧补查**　[六体型 × 十衣 × 478](r6-full-summary.json)共 28,680 个唯一姿势，剑刃与身体零交集。八向候选躯干 55、上臂 89。上臂较 R5 多出的六个姿势均属镇关，依[十二个局部机位](r6checkarm.json)补做[21,660 个像素中心射线](r6-checkarm.json)。另 11 个落点能看到上臂权重的表面。**R6-04** 男修 108、体格 1、原马尾，Thrust 20、背 225°，[俯 38°](views/tall-Thrust20-38.png)左肩缝有细小肤色线，放大局部为 7 个点。[25° 对照](views/tall-Thrust20-25.png)。已交美术，列为次要，不影响 R5 下甲红袖问题的关闭。

## 复测命令

沿用[上轮](../r5/README.md)结构与外观命令及[全帧](../r3/README.md)设置，在新目录中运行。完整样本记录留在本地 .godot/testing/d59qa，只归档统计摘要、哈希与复拍案例。额外使用 [exposure.py](../../../../tests/e2e/d59/exposure.py) 查上臂表面和 [profile.py](../../../../tests/e2e/d59/profile.py) 查虹膜遮挡。姿态相交不等于像素可见，未覆盖所有滑杆、子帧和游戏引擎导入。

~~~powershell
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/gear.py" -- "$out/long.csv" --suite long
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/guard.py" -- "$out/guard.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/exposure.py" -- docs/qa/d59/r6/r6armor.json "$out/exposure.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/profile.py" -- "$out/profile.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/views.py" -- "$out/views" docs/qa/d59/r6/repro.json
~~~
