# R8.1 · 一万组种子混搭与换装复核

**角色控制、互斥和换装回退通过。** 在 10,000 条面板种子中发现一对原始选项相同。加入各自的手调参数后，10,000 份配置各不相同。这一结果只衡量参数组合。相邻色号、远景轮廓和被斗笠盖住的发型都可能看起来相近。

Windows，Blender 5.3.0，冻结母版为 79B8EEB52E89F2DBDF571640AFAA1894FE13E804808F9B6E45AB6DA56AF53F96。后台隔离，禁用自动执行，再明确加载配套面板。2027 年 1 月 2 日北京时间 12:34:49–12:44:31 主测试完成。[执行记录](timeline.json)、[原始统计](r81-mixedpeople.json)和[逐种子记录复算](r81-mixedtally.json)各自保留。此前 120001–120100 的 100 人试跑只用于估时，未合入。

## 通过项

1. 清空部件锁，依次把面板种子设为 110001–120000，调用面板按种子搭配。再按同一数字加独立随机序列，调整身高、体格、六处身体局部、31 个五官滑杆、发饰、肤色、发色、眉色、瞳色与挂件。六处身体局部的正负组合 64 种齐全，各滑杆处于端点的次数为 6,540–6,744。女 4,996 人，男 5,004 人，覆盖 24 发、十衣、六脸型、12 眼、八眉、五档体格、17 种整数身高。
2. 每人依次取跑步姿势、Idle 0、攻击时刻、同帧换另一件衣服、再换回原衣。每个阶段均核对动作和帧、视口可见网格、渲染显隐及开关值，50,000 个状态无错位。十衣 90 个有方向的换装组合全部覆盖，每组 87–136 次。换装时前臂到手指的 1,986 个顶点最大位移 0，换回后可见网格的世界坐标逐字节复原。
3. 抽中 18 个跑步帧、43 个攻击时刻。挥砍 2,496 人、上挑 2,478 人、刺击 2,451 人、横劈 2,575 人。箭袋应显示 2,480 次，另有 3,705 次被剑或鞘互斥隐藏。2,533 顶斗笠均收拢头发。闲态由正面或俯视 38° 做双眼射线抽查，面巾、斗笠、额发等没遮去原本可见的虹膜顶点。最小样本 [119292 正面](views/u119292-idle-0.png)和[侧面](views/u119292-idle-45.png)仍可读出眼神，另见 [110582](views/u110582-idle-0.png)、[115637](views/u115637-idle-0.png)的窄眼。

[110295 待机](views/u110295-idle-0.png)的男修同时勾选斗笠、面巾、兜帽、药袋、箭袋、剑、鞘。箭袋按规则收起，H02 收为帽下发型。固定 Run 5 的 [0°](views/u110295-run-0.png)、[45°](views/u110295-run-45.png)、[90°](views/u110295-run-90.png)、[135°](views/u110295-run-135.png)、[180°](views/u110295-run-180.png)、[225°](views/u110295-run-225.png)、[270°](views/u110295-run-270.png)、[315°](views/u110295-run-315.png)后，Thrust 26 从[青玉](views/u110295-strike-45.png)换到[松岭](views/u110295-alt-45.png)，手和剑姿未漂。110099 的[玉簪斜绺](views/u110099-idle-45.png)在 Rise 48 从[听雨](views/u110099-strike-45.png)换到[渡川](views/u110099-alt-45.png)后保持。

## 差异、限制与判定

- **原生搭配重复。** [119105 和 119605 正逆序复播](r81-pair.json)均生成男修、F02、H21、镇关、体格 5、玉佩。未叠加手调值时，11 项基础选项及可见网格坐标相同。面板允许不同种子偶然得到相同组合，不能将种子直接当作保证外观唯一的机制。
- **几何接触。** 1,700 份配置至少触发一项接触，以下按项重复计数。跑动中 992 份箭袋碰臂、568 份鞘碰臂，见月白 [117424 侧后](views/u117424-run-240.png)、[侧面](views/u117424-run-270.png)、[侧前](views/u117424-run-315.png)和听雨 [111811](views/u111811-run-270.png)。袖肘处会挤在一起，未见箭羽刺出前臂。攻击时 68 份发与刃相交，全部落在挥砍 24–26，见 [110512](views/u110512-strike-225.png)。56 份背箭时头发碰筒，见 [114815](views/u114815-strike-90.png)和 [113627](views/u113627-strike-135.png)。这组是卸剑后的压力姿势，均未触及箭杆箭羽。
- **面巾。** 单次攻击抽样中 37 份面巾与整剑接触，其中 [111146](views/u111146-strike-270.png)和 [113621](views/u113621-strike-270.png)也与刃材质面片接触。近看剑格压在面巾外侧，[111146 斜前](views/u111146-strike-315.png)与[正面](views/u111146-strike-0.png)看不到整段刃穿过脸。[补做近脸挥砍](r81-nearface.json)时，5,086 位原本选择佩剑的混搭各测 Cut 12–16、23–26 共 45,774 姿态。2,549 位同时佩戴面巾。补测中 1,003 人整剑接触面巾，其中 65 人接触刃面，集中在第 13、14 帧，案例 [111919](views/u111919-Cut-14-0.png)、[116097](views/u116097-Cut-14-270.png)。1,322 位佩剑又戴斗笠，剑与斗笠未相交。

## 原生面板和手调对照

**手调压力姿势中存在刃根贴耳。** 上述挥砍补测 952 人整剑碰到 Portrait 网格，含剑格、剑柄。其中 52 人的 54 副姿态涉及刃面。第 14 帧 31 次，第 15 帧 23 次。用四个耳部形态键选出 1,144 个耳部顶点，[分区复查](r81-earzone.json)显示 54 次全在右耳，其他区域零次。按最初每人抽一式一帧，只有两份配置恰好落在这些姿态。该问题在最初的双眼射线、刃对躯干及面巾筛检中没有直接检查，因而单列追加结果。保留为极端设置风险。

| 操作 | 姿态数 | 整剑触及 Portrait | 其中刃面触及 |
| --- | ---: | ---: | ---: |
| [原生面板](r81-earcontrol.json)恢复默认值，重放 5,086 个相同种子，抬眸关，第 14、15、24、25 帧 | 20,344 | 0 | 0 |
| [原生面板](r81-earraised.json)同样种子和帧，抬眸开 | 20,344 | 509 | 0 |
| 只取出现刃根贴耳的 52 人，原生搭配，按各人原抬眸状态，第 14、15 帧 | 104 | 3 | 0 |
| 同 52 人，保留全部手调值 | 104 | 83 | 54 |
| 同 52 人，仅复原耳大小、耳位、外张、耳垂 | 104 | 49 | 7 |
| 同 52 人，仅复原双颊、下颌、下巴共七个滑杆 | 104 | 25 | 1 |

**复现 117246。** 先按原作恢复，再解锁全部部件，按此种子搭配。男修 F02，第三种耳型，H19，渡川。原生身高 100、体格 1，耳和脸部手调均为 0。Cut 14、15 在抬眸开关两种状态下均无整剑触及 Portrait。见[原生正面](views/ear-matched-0.png)、[侧面](views/ear-matched-270.png)、[斜前](views/ear-matched-315.png)、[抬眸](views/ear-gaze_clear-0.png)。

使用[混调参数](repro.json)中 ear-manual-0 对应设置，身高 108、体格 4，耳大小与外张均 +1，耳位 +0.601，耳垂 -1，颊宽和颊部饱满度、下颌宽及下颌角均 +1。第 14 帧出现 66 对刃耳三角面交集，第 15 帧 4 对。见[压力正面](views/ear-manual-0.png)、[侧面](views/ear-manual-270.png)、[斜前](views/ear-manual-315.png)。[仅复原耳部](views/ear-ear_reset-0.png)第 14 帧仍有 18 对，[仅复原颊、颌、下巴](views/ear-chin_reset-0.png)两帧都归零。原生按种子未复现此例。

## 未测和阻塞

本轮无执行阻塞。 这是在单个骨架上依次换装的验证，未同时加载一万人。所测均为指定帧，八向为相机方位，不验证引擎中转身、实际跑停过渡或帧率。每人只在原衣的跑姿和攻击时刻筛查挂件交集，换衣与换回时验证控制和复位。几何交集未逐人拍摄，也没有穷尽所有连续滑杆值。

## 复现

按[公共环境](../../README.md)准备全新输出目录和 model.blend，先显式注册面板。只按种子按钮可复现基础选项，额外混调须用[测试脚本](../../../../../tests/e2e/d59/mixed_people.py)或[代表机位的完整配置](repro.json)。逐人轨迹仅保存在本地，汇总保留文件校验值。

~~~powershell
$panel='assets/HumanWardrobe/appearance/panel.py'
& $exe @base "$out/model.blend" --python-exit-code 1 -P $panel -P "$test/mixed_people.py" -- "$out/people.json" --first 110001 --count 10000
python -B "$test/recount_people.py" "$out/people.json" "$out/tally.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/near_face.py" -- "$out/people.json" "$out/nearface.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/ear_zone.py" -- "$out/people.jsonl" "$out/nearface.json" "$out/earzone.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P $panel -P "$test/ear_control.py" -- "$out/people.jsonl" "$out/earzone.json" "$out/earcontrol.json" "$out/earphotos.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P $panel -P "$test/ear_control.py" -- "$out/people.jsonl" "$out/earzone.json" "$out/earraised.json" "$out/raisedphotos.json" --gaze
& $exe @base "$out/model.blend" --python-exit-code 1 -P $panel -P "$test/replay_pair.py" -- "$out/pair.json" 119105 119605
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/views.py" -- "$out/views" docs/qa/d59/r8.1/mixed/repro.json
~~~
