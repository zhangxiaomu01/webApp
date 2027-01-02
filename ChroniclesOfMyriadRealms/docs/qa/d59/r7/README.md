# R7 · 避剑、簪饰与肩甲接缝

**R6 四个复现案例均通过。** 新增 H10 双侧发束和 H22 短发在挥砍时碰剑刃，已交主程序复测。建议保留 R9 的剑鞘、握点和原六人造型。

2027 年 1 月 2 日 11:02–11:14 北京时间。Windows、Blender 5.3.0，禁用脚本自动执行，后台每进程 2–3 线程。使用冻结副本 787C3ED24C703D54BA6FB1D5A51C2C5D9A89E7FED3916B3B578F45C4610EC7B6。[复拍参数](repro.json)含 39 个典型机位。

## 原问题与新增观察

| 编号 | 独立复拍及判定 |
| --- | --- |
| R6-01 双环髻与偏髻 | H15 [Cut 15](views/h15-Cut15--121.png)、[25](views/h15-Cut25--121.png)和 [H17 Cut 25](views/h17-Cut25--121.png)的银刃均连续。两种眼位逐四分之一帧均未撞剑或鞘 |
| R6-02 长辫 | H19 Sweep 22 [低角](views/h19-Sweep22-183.png)、[俯 38°](views/h19-Sweep22-180-38.png)辫身与鞘口已分开。四剑式两种眼位的分帧结果相同 |
| R6-03 短发耳尖 | H22 男修 F05 E08，[45°](views/f5e8-45.png)及[90°](views/f5e8-90.png)可见连贯耳廓，原有小肤色点消失 |
| R6-04 镇关内衬 | 男修身高 108、体格 1、H07、Thrust 20、方位 225°，[俯 38°](views/tall-Thrust20-38.png)、[25°](views/tall-Thrust20-25.png)肩后缝闭合。[12 个原机位](../r6/r6checkarm.json)21,660 个上臂投影点中直接可见数从 11 降至 [0](r7-r6checkarm.json) |
| R7-01 双侧发束 H10 | W06 女修俯 20°、方位 -121°，[Cut 15](views/h10-15--121.png)和[25](views/h10-25--121.png)出现穿刃，开启抬眸后[俯 38°、方位 228°](views/h10-25-228.png)仍可见。建议优先修正 |
| R7-02 短发 H22 | [Cut 25 低角](views/h22-25--121.png)和[抬眸](views/h22-25-228.png)在剑格上方有一小段发尖穿刃。程度较轻 |

**回落速度。** [5,114 个分帧样本](r7-clearance.json)以头骨局部坐标比较发丝和装饰，测量单位沿用模型。检查 H15 原发与替换、H17、H04 和 H13 替换的挥砍，以及 H19 四招，全部包含平视与抬眸。H15 [Cut 28](views/h15-28--121.png)、[29](views/h15-29--121.png)、[30](views/h15-30--121.png)、[31](views/h15-31--121.png)及 H17 [29](views/h17-29-228.png)、[30](views/h17-30-228.png)能看见发髻快速回落，29→30 帧最大位移分别为 0.157、0.150。单个四分之一帧最大仅 0.0442 和 0.0423，未发现瞬移，回落末段可放缓。H19 [Sweep 37](views/h19-37-183.png)与[38](views/h19-38-183.png)辫尾向外甩，四招内最大单帧 0.2864 出现在刺击 27→28，四分之一帧峰值 0.0722。头骨局部结果包括原动作，不能将全部位移归给避剑。H04、H13 基础发网在挥砍仍有少量接触，未发现新增斜绺和玉坠撞剑。

**待机环髻。** W06 女修、H15、斜绺和玉簪，Idle 7 低角 -121° 的[无剑](views/h15-Idle7--121-0.png)、[有剑](views/h15-Idle7--121-1.png)右髻均叠在头部轮廓内，[正面](views/h15-Idle7-0-1.png)左右环均完整。分别对原发及替换发，待机、行走、奔跑各抽 6 帧比较开关剑和鞘，发与簪顶点坐标最大差均为 0。

**剑鞘与背部。** [三套衣装 1,431 姿势](r7-sheath.json)用三角形相交和长面重心网格取样估计间距。W06 Cut 15 的[正侧](views/h15-Cut15--90-1.png)能看见上端留缝，[正后](views/h15-Cut15-180-1.png)可见鞘身跨过背带，衣装与鞘有 232 对三角形相交。W06 另有 125 个姿势未触衣面，最近间距的采样上界最大 0.0314，为鞘长 1.74%。[Run 5](views/w6-Run5-135-38.png)、[Cut 26](views/w6-Cut26-225-38.png)和[Cut 15](views/w6-Cut15-90-38.png)在 38° 抬眸各复拍 8 向，均未见整鞘悬空。W05 与 W09 逐帧有接触。此测量包含衣装上的带和扣。

## 额发、玉簪与查看耳位

| 发式 | 原样 | 露额去簪 | 斜绺玉簪，发色 4 |
| --- | --- | --- | --- |
| H04 半束高髻 | [原](views/h4-f0p0-23.png) | [去](views/h4-f1p1-23.png) | [换](views/h4-f2p2-23.png) |
| H13 道髻 | [原](views/h13-f0p0-23.png) | [去](views/h13-f1p1-23.png) | [换](views/h13-f2p2-23.png) |
| H15 双环髻 | [原](views/h15-f0p0-23.png) | [去](views/h15-f1p1-23.png) | [换](views/h15-f2p2-23.png) |

[450 组装扮与 64 次面板操作](r7-detailverify.json)通过。25 个发式状态含无发，交叉斗笠开关与两项三档。三款适配发各有 9 种不同评估结果，其他发式、斗笠状态均只出现原有结果。六种染色同步修改主发及斜绺，玉簪颜色保持。临时查看耳位时仅隐藏视图内的头发、簪饰和斗笠。再点恢复观察角度、原选择与原来已隐藏的对象。切发、切额发、换簪、套用六试搭、原六人、在查看中另存与重开均恢复发式。[5,724 个替换造型姿势](r7-pins-summary.json)覆盖三发、两种抬眸、双背挂、477 帧。新增两类部件均未与剑、鞘、箭袋、衣装或身体相交。未操作桌面窗口的鼠标或撤销栈。

## 全动作与原造型

- [六体型 × 十衣 × 478](r7-full-summary.json)共 28,680 个唯一姿势，含 Fit。剑刃与身体零交集。躯干候选仍为 55，上臂候选 89 → 83，其中镇关 36 → 30。候选数来自八向射线，只供筛查。[甲片分层](r7-guard.json)2,868 姿势仍仅极宽 Sweep 22 右下甲两对微触。[另 96 个机位](r7-r6armor.json)45,522 个探针里 11 个低角落点能看到护臂开口内侧，和上轮一致。
- [双背挂全帧](r7-long-summary.json)标准女 W06、平视、24 发、背剑或箭袋、477 帧共 22,896 组，290.55 秒。发碰剑由 339 降至 320，其中碰刃 133 → 121，碰鞘 758 → 712。含在鞘状态，不代表全部能被看见。H15、17、19 与剑鞘两件的接触归零。箭袋碰发仍有 23 组，待机、走、跑均为零。
- [战斗挂饰](r7-combat-summary.json)5,724 组、[混搭](r7-mixed-summary.json)2,160 组、[面巾斗笠](r7-faces-summary.json)252 组。药袋未碰剑、手和前臂，斗笠未碰剑，面巾和斗笠未遮没虹膜。
- [结构](r7.json)52 网格、74 骨、9 动作和 13 个动作接口、192 次切换及重开通过。[面板](r7-panel.json)、[试搭](r7-trials.json)、[手形](r7-hands.json)、[眼发](r7-eyes.json)、[侧眼](r7-profile.json)、[染色](r7-tints.json)无回归。原六人对 R9 的[骨矩阵与顶点](r7-people.json)及[同机位 Blender 画面](r7-compare.json)零差。未验证实时引擎导入、所有连续滑杆和物理碰撞。

## 复测

沿用[原型流程](../README.md)、[六体型流程](../r3/README.md)及[R6](../r6/README.md)的脚本参数。新指令只在独立副本中执行。原始逐帧 CSV 不入库，报告归档哈希与统计摘要。

~~~powershell
& $exe @base "$out/model.blend" --python-exit-code 1 -P assets/HumanWardrobe/appearance/panel.py -P "$test/details.py" -- "$out/details.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/gear.py" -- "$out/pins.csv" --suite details --profiles standard
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/clearance.py" -- "$out/clearance.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/sheath.py" -- "$out/sheath.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/exposure.py" -- docs/qa/d59/r6/r6checkarm.json "$out/arm.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/views.py" -- "$out/views" docs/qa/d59/r7/repro.json
~~~
