# R8.1 · 480 组发丝和刃面交集的实物复核

**在开启白芦津抬眸、俯角 38° 的 448 个接触投影中，未发现头发使外露刃面从中间断开的情况。** 关闭抬眸后，挥砍第 26 帧侧后方有两种发型会短暂盖住刃面，最大约为街景 0.40 像素、近景 1.125 像素。最清楚的 H09 局部放大可见一缕发丝压过剑身。街景整体读作一把完整的剑。该结果不消除已测到的三维网格交集。

复测基于[主报告](../README.md)同一隔离母版，SHA-256 为 79B8EEB52E89F2DBDF571640AFAA1894FE13E804808F9B6E45AB6DA56AF53F96。2027 年 1 月 2 日北京时间 12:46:11–12:51:02，Blender 5.3.0 后台。[运行记录](timeline.json)、[细采样统计及 11 处候选明细](r81-blade8.json)、[保留取景](repro.json)。

## 接触按发型与动作分组

[W06 全帧矩阵](../r81-expanded-summary.json)内有 480 条发与刃材质三角面相交。逐条恢复原体型、动作、帧和抬眸状态，确认相交对数与原记录一致。每组再固定俯角、每 45° 取一向，得到 3,840 个投影。未把不同方向当成多次动作。

| 动作与位置 | 发型、帧 | 接触姿态 | 八向 | 中段遮断候选 |
| --- | --- | ---: | ---: | ---: |
| 待机，剑在鞘内 | H02，0–4、17–29、47–52 | 96 | 768 | 0 |
| 步行，剑在鞘内 | H02，0–27、45–52 | 144 | 1,152 | 3 |
| 步行，剑在鞘内 | H11，0–10、42–52 | 88 | 704 | 0 |
| 拔剑前段、归鞘末段 | H02，Draw 0–3、Return 25–30 | 16 + 24 | 128 + 192 | 0 |
| 挥砍 | H05、H11 各 16 组，抬眸开第 24、26 帧，关第 25、26 帧 | 32 | 256 | 0 |
| 挥砍 | H04、H09 各八组，第 26 帧 | 16 | 128 | 8 |
| 挥砍 | H02、08、12、13、14、16、18、20 各八组，第 26 帧 | 64 | 512 | 0 |

368 组发生在带鞘姿态，全部为关闭抬眸。其余 112 组均为挥砍，抬眸开、关各 56 组。奔跑、上挑、刺击、横劈没有进入这份剩余清单。

## 画面判定

- **H09 极瘦女，方位 135°。** 抬眸关时街景 [25](views/h09-Cut25-thin-g0-y135-street-full.png) → [26](views/h09-Cut26-thin-g0-y135-street-full.png) → [27](views/h09-Cut27-thin-g0-y135-street-full.png)外轮廓连续。[第 26 帧近景](views/h09-Cut26-thin-g0-y135-close-full.png)对照[隐发](views/h09-Cut26-thin-g0-y135-close-bare.png)，[局部](views/h09-Cut26-thin-g0-y135-detail-full.png)可见髻尖一缕横在剑根上方。近景估计全宽遮挡 1.125 像素，另外三体各 0.875 像素。[恢复抬眸](views/h09-Cut26-thin-g1-y135-detail-full.png)后发梢与剑身分开。[普通距离](views/h09-Cut26-thin-g1-y135-street-full.png)和[近景](views/h09-Cut26-thin-g1-y135-close-full.png)均未见断刃。另核对 [0°](views/h09-Cut26-thin-g1-y0-street-full.png)、[45°](views/h09-Cut26-thin-g1-y45-street-full.png)、[90°](views/h09-Cut26-thin-g1-y90-street-full.png)、[180°](views/h09-Cut26-thin-g1-y180-street-full.png)、[225°](views/h09-Cut26-thin-g1-y225-street-full.png)、[270°](views/h09-Cut26-thin-g1-y270-street-full.png)、[315°](views/h09-Cut26-thin-g1-y315-street-full.png)。
- **H04 同角度同帧。** 抬眸关时 [标准女街景](views/h04-Cut26-standard-g0-y135-street-full.png)、[近景](views/h04-Cut26-standard-g0-y135-close-full.png)未见明显断口。[局部放大](views/h04-Cut26-standard-g0-y135-detail-full.png)显示发簪处于刃面前方。四体对应近景 0.25–0.375 像素。
- **H13 抬眸开。** 极瘦女第 26 帧，[街景](views/h13-Cut26-thin-g1-y135-street-full.png)、[近景](views/h13-Cut26-thin-g1-y135-close-full.png)、[局部](views/h13-Cut26-thin-g1-y135-detail-full.png)可见剑根在发髻后，被遮住约 9.625 个近景像素，剑身自髻后连续伸出。首端被挡与剑身中段被分成两段分开计数。另见 [H05 第 24 帧](views/h05-Cut24-standard-g1-y135-close-full.png)。
- **鞘口。** H02 极瘦女步行第 10、24、45 帧共三次，仅在鞘口细银边上出现约 0.125 个近景像素的遮断候选。[第 10 帧近景](views/h02-Walk10-thin-g0-y180-close-full.png)、[放大](views/h02-Walk10-thin-g0-y180-detail-full.png)对照[隐发](views/h02-Walk10-thin-g0-y180-detail-bare.png)，披发遮住了鞘口。另见 [H11 步行](views/h11-Walk47-wide-g0-y180-close-full.png)、H02 [待机](views/h02-Idle26-wide-g0-y180-close-full.png)、[拔剑早段](views/h02-Draw2-wide-g0-y180-close-full.png)、[归鞘末段](views/h02-Return28-wide-g0-y180-close-full.png)。未见鞘外多出一截剑刃。

## 方法与边界

按 [HumanRig](../../../../../src/HumanRig.cs) 的 18.75 像素每单位、[默认缩放](../../../../../src/Main.cs) 0.87 与近景 2.45，将正交投影设为每单位 16.3125 和 45.9375 像素。按[片场机位](../../../../pm/week-01/wardrobe/prepare_capture.py)取 38°，动态避剑和抬眸使用 Blender 求值网格。头发单独作遮挡层，剑鞘、手、衣、头和其余可见物保留。比较有发和隐发时剑材质 silver、shade、edge 的可见范围。

沿投影剑轴以近景像素的八分之一为步长作垂直截线，逐点查询最前可见物。只有刃面先可见、继而整条截线被发覆盖、再度可见的区间算作中段遮断。与鞘口、剑根或头部连续的遮挡不计入。另渲染 332 张配对或相邻帧图，按风险保留 44 张。画面是 Blender 复拍，局部放大只用于辨认纹理和遮挡关系。没有复现 Godot 材质、运动过渡、灯光及额外的横向头部转动，未覆盖所有中间角度、连续子帧与混搭。

## 复现

沿用[公共环境](../../README.md)的独立目录，先完成 R8.1 expanded 矩阵。以下按名为 model.blend 的副本执行。[投影筛查](../../../../../tests/e2e/d59/blade_view.py)与[统计脚本](../../../../../tests/e2e/d59/blade_report.py)按原 CSV 文件名及校验值取数。

~~~powershell
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/blade_view.py" -- "$out/model" "$out/blade.csv" --substeps 8
python -B "$test/blade_report.py" "$out/blade.csv" "$out/blade.json" "$out/cameras.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/views.py" -- "$out/selected" docs/qa/d59/r8.1/blade/repro.json
~~~
