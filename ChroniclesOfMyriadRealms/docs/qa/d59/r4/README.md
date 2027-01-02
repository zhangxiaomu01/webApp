# R4 · 挂件、试搭与全动作独立验收

**需要复测。** 面板、六套试搭、原型恢复、剑与斗笠避让通过。行脚医走路时药袋穿掌最明显。长发背箭、渡川换装误改手形、极端眼型仍须修复，宽袖收剑有短暂遮腕风险。已交美术和主程序。下一轮候选尚未计入结果。

2027 年 1 月 2 日 10:07–10:17，北京时间。Windows，Blender 5.3.0 后台，限制每进程 2–3 线程，禁用自动执行。保存工程副本 SHA-256 为 43B3705066DD3AC96737ED313E766AF2284D9D1DA65BA75F9F4005ABF47B02DB。

## 复现场景

| 事项 | 画面和判定 |
| --- | --- |
| R4-01 药袋穿掌 | 试搭行脚医，Walk [10 帧](views/trial-10--62.png)、[42 帧](views/trial-42--82.png)金扣穿过右掌，翻盖切断腕部。[16 帧](views/trial-16--105.png)手已离开。换[青玉](views/jade-10--105.png)、听雨、镇关也有。期望袋盖处于手后，手指不穿过金扣。交美术 |
| R4-02 长发背箭 | 关剑和鞘、开箭袋。W08 宽壮男 H02 [Walk 13](views/wide-8-Walk-156.png)、W10 矮女 H02 [Walk 10](views/short-10-Walk-180.png)箭筒上沿从发片中间穿出。另有无剑出招时 H02 [Cut 13](views/2-q-Cut-13.png)、H03 [Sweep 26](views/3-q-Sweep-26.png)、H19 [Cut 19](views/19-q-Cut-19.png)箭羽从发中露出。对照 [H02 待机](views/2-q-Idle-0.png)、[H19 待机](views/19-q-Idle-0.png)。交美术和主程序 |
| R4-03 渡川改变手形 | 主程序提出后独立[复测](r4-hands.json)。身体网格按最高权重筛选 1,986 个前臂、手掌和指节顶点。六体型各九个动作点，W01 切 W10 的 54 组各有 1,906 点移动超过 0.00001，最大位移 0.02916。W02–09 共 432 组为零。应只改变腰腹余量。交主程序 |
| R4-04 收剑遮腕 | W01 男 92、体格 5、六局部 +1，Return 24，从右侧俯 25°，[同侧袖面遮住手腕](views/wide-1-Return-25.png)，[同姿 W03](views/wide-3-Return-25.png)掌部更清楚。-60° 方位[22](views/wide-return-22.png)、[24](views/wide-return-24.png)、[26](views/wide-return-26.png)帧对照。此项是短暂的局部投影风险，未确认常规视距可见。交美术 |
| R3-01 眼睑未完全闭合 | 正面 F02 E08 H08，[默认](views/control.png)与[眼眉 11 项全 -1](views/low.png)对照。下眼睑边缘仍有小三角，[混合极值](views/closed.png)仍能复现。较前轮明显减轻，交主程序 |

[上轮](../r3/README.md)另三项原复现点通过。R3-02 [H08 耳根](views/ear.png)连续，R3-03 [极瘦 W03 横劈 39](views/thin-3-Sweep39.png)针点消失，R3-04 [宽壮男 W10 挥砍 19](views/wide-19.png)后围腰不再切断剑鞘。

## 原型、面板和试搭

- [R9 六姿](r4-people.json)与原工程 910D36C8041525435B9EBCA180B1A0BE3BB8E34A49E7BEEDCC18F49D56284239 比对，双向最近顶点距离及 74 骨矩阵差为零。保持各自工程灯光和材质设置，使用相同正交相机俯 38°，R9Gaze 关闭，Cycles CPU 5 采样，六人各 458 × 458，逐像素[比较](r4-compare.json)均 0 差。[女月白](views/F1.png)、[男墨梅](views/M3.png)。本项仅比较两份 Blender 工程，未重制 Godot 光照。
- [结构](r4.json)48 网格、74 骨、192 次切换、477 个动作姿势、13 处衔接和另存重开通过。[染色](r4-tints.json)883 次、[眼部](r4-eyes.json)816 组、[面板](r4-panel.json)脚本与内嵌核对、种子短测及循环通过。
- [试搭操作器](r4-trials.json)六套顺逆调用保留出招、视角与种子，各自实际网格一致。五挂件和剑、鞘七开关 × 男女共 256 组。箭袋仅在剑与鞘都卸下时显示。戴斗笠时除无发外临时换 H08，25 种原发选择解除后均还原，背兜帽可并存。切回原六人后五挂件均关闭。
- [六人试搭取景](r4trials.json)含正面 38° 和近景。[剑修](views/p1-far.png)、[夜探客](views/p2-far.png)、[猎户](views/p3-far.png)、[行脚医](views/p4-far.png)、[游侠](views/p5-far.png)、[书院散修](views/p6-far.png)。本轮六试搭均不带剑鞘，猎户未默认装备箭袋。未测试实际 GUI 点按、撤销和引擎导出。

## 分批覆盖与限制

| 批次 | 结果 |
| --- | --- |
| [六体格 × 十衣 × 478](r4-full-summary.json) | 同 R3 六组，含九动作整数帧及 Fit，共 28,680 个唯一姿势，约 7 分半。指定刃面与身体交集为 0。躯干候选 55、上臂 87，含被其他部分遮住的顶点。复看[矮女上挑 41](views/short-1-Rise-25.png)及[宽壮男](views/wide-1-Rise-25.png)未见大片漏肤 |
| [战斗挂件](r4-combat-summary.json) | W08，H08，六体格 × 两档 R9Gaze × 477 共 5,724。面巾、斗笠、背兜帽和药袋与剑全部零交集。斗笠与手臂零交集。药袋与手 458、与臂 312。低马尾与剑 78，其中刃面 12，未确认画面断发。[挥砍 9](views/cut-1-9-front.png)、[14](views/cut-1-14-front.png)、[23](views/cut-1-23-front.png)、[26](views/cut-1-26-front.png)可见挑檐。背兜帽与鞘有 1,908 例接触，另查[宽壮待机](views/hood-wide-Idle-153.png)和[奔跑](views/hood-wide-Run-195.png)未见明显断鞘 |
| [面巾与斗笠](r4-faces-summary.json) | 男女 × 原脸与六可调脸 × 七项颊颌同取 -1、0、+1 × 0° 和 38° × 两件各自佩戴及同戴共 252。无挂件挡住虹膜射线。[宽颊](views/F1_4_1_10_0.png)耳侧边缘略外翘，[侧面](views/F1_4_1_10_62.png)无大面积穿脸 |
| [发型与背挂](r4-hair-summary.json) | W06，男女 × 无发和 24 发 × 两种背负 × 16 帧共 1,600。箭袋与发 144、剑与发 40、鞘与发 52。此组剑、箭分别可见。箭袋组的出招帧为无剑动作压力测试 |
| [混合体格和十衣](r4-mixed-summary.json) | 六体格 × 十衣 × 两种背负 × 18 帧共 2,160，逐组轮换十个发型。箭袋与手、臂零交集，箭袋与发 367。另看[镇关肩甲](views/wide-pack-9-3-13-240.png)、[双垂辫松岭](views/male-pack-6-20-19--36.png)、[卷发握剑](views/male-loose-9-24-19--36.png)。未穷举全部发型和身材组合 |

表中次数为各批次内检测到多边形交集的行数。不同姿势和视线分开计数。佩戴连接处、套内和镜头遮挡均可能使几何交集在画面中不可见。缺陷按复拍判断。没有把隐藏部件列作已测零相交。

## 复查

沿用[上轮](../r3/README.md)命令。新增 [trials.py](../../../../tests/e2e/d59/trials.py)、[hands.py](../../../../tests/e2e/d59/hands.py) 和 [gear.py](../../../../tests/e2e/d59/gear.py)。复拍 JSON 参数单列 [R3 回归](r4repro.json)、[眼睑](r4lid.json)、[右手](r4handview.json)、[袖](r4sleeve.json)、[药袋](r4bag.json)、[头饰](r4mask.json)、[持剑](r4hat.json)、[发辫](r4hair.json)、[箭袋](r4quiver.json)、[混搭](r4mixed.json)、[旧](people-old.json)和[新原型](r4match.json)。按 views.py 参数输入，旧原型使用 assets/HumanRealtime/Human.blend。

~~~powershell
& $exe @base "$out/model.blend" --python-exit-code 1 -P assets/HumanWardrobe/appearance/panel.py -P "$test/trials.py" -- "$out/trials.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/hands.py" -- "$out/hands.json"
foreach ($suite in @('combat','hair','faces','mixed')) {
    & $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/gear.py" -- "$out/$suite.csv" --suite $suite
}
~~~
