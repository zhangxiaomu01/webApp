# D59 人族衣装独立质检

2027 年 1 月 2 日 · Windows · Blender 5.3.0 02f0899d78e3。以保存的工程副本为输入，禁用脚本自动执行。各轮单列源文件 SHA-256，临时构建与候选模型分别判定。

## 依据与结果

- [D59 图册](../../pm/week-01/costumes-01/Review.html)对照 [D58 衣装表](../../pm/week-01/character-options/README.md)和十张原图。[逐张记录](book.txt)给出文件长度、SHA-256 和缩略轮廓。十项顺序、标题、原图字节与模板均匹配。原图为 1254 × 1254，左正右背，在 71 像素画布中按纸面灰度阈值估算人高 55.7–56.0 像素。未自动操作浏览器的翻页和保存。
- [D60 六人三维基准](../../pm/week-01/realtime/people.png)优先决定 W01–03 的原脸发、男肩饰、头身、衣长和拢袖待机。新版图册 7D428BE1 已重验 11 个嵌入文件，底部基准与 191131 字节的原图完全一致。旧版 [A08CE062](r1/book59.txt)只含十套。D12 [白芦津](../../pm/week-01/figures/bailu-settlement.png)及[丹房](../../pm/week-01/figures/bailu-alchemy.png)用于核对日常与近景辨识。
- [R1 服装候选与独立外貌试版](r1/README.md)。
- [R2 十套衣装与动态穿插复核](r2/README.md)。
- [R2.1 五项复测与鞋底定位](r2.1/README.md)。
- [R3 十衣外观集成、六组体格逐帧筛查](r3/README.md)。
- [R4 六套试搭、五件挂饰与交叉复拍](r4/README.md)。
- [R5 背挂交叉、长发和衣甲分层](r5/README.md)。
- [R6 肩甲、侧脸与背挂全帧](r6/README.md)。
- [R7 避剑、簪饰及肩甲接缝](r7/README.md)。
- [R8 七款可拆发饰与 303,672 条矩阵记录](r8/README.md)。
- [R8.1 三款发型避剑与箭袋复验](r8.1/README.md)、[480 条发刃接触的八向画面核查](r8.1/blade/README.md)、[一万组混搭与极端手调对照](r8.1/mixed/README.md)。

逐帧 CSV 保留于本地 .godot/testing/d59qa，报告只附 SHA-256、唯一组合统计、峰值和可复拍证据。可用 [summary.py](../../../tests/e2e/d59/summary.py) 从原表重新统计。

## 逐款核对

| 款式 | 原图识别点 | 复核时的关键区别 |
| --- | --- | --- |
| [W01 月白](../../pm/week-01/costumes-01/W01.png) | 宽袖、及踝双层长摆、浅金叶纹 | 红绦在角色自身左腰，正面看位于右侧，玉佩独立 |
| [W02 青玉](../../pm/week-01/costumes-01/W02.png) | 窄袖、短袍、交叉绑腿 | 三维衣摆保留 R9 青袍下沿位置 |
| [W03 墨梅](../../pm/week-01/costumes-01/W03.png) | 云肩、四外襟、绛红内衬 | 检查长摆与深紫外襟层次，男肩饰不得与衣领相撞 |
| [W04 逐风](../../pm/week-01/costumes-01/W04.png) | 赭红宽带、皮护臂 | 正面短衣露裤腿，背面双长摆分开 |
| [W05 藏夜](../../pm/week-01/costumes-01/W05.png) | 靛灰肩披、放下的兜帽、面巾收颈 | 换短发查背面，斜襟下摆与双腿轮廓分离 |
| [W06 松岭](../../pm/week-01/costumes-01/W06.png) | 角色左肩毛皮、斜带到右腰 | 角色右肩留空，叠摆和厚皮护胫须区别于藏夜 |
| [W07 青囊](../../pm/week-01/costumes-01/W07.png) | 艾绿卷袖、米白长围裳 | 中分前襟，下方草药纹与补丁，背部系结 |
| [W08 听雨](../../pm/week-01/costumes-01/W08.png) | 雾蓝窄肩、长直袖、竹雨纹 | 肩腰与裙摆收直，膝下有侧衩 |
| [W09 镇关](../../pm/week-01/costumes-01/W09.png) | 叠肩甲、暗红内衬、分片甲裙 | 抬膝看甲片，换回男修看重复肩饰 |
| [W10 渡川](../../pm/week-01/costumes-01/W10.png) | 棕色草编边短围腰、挽裤 | 露踝草鞋和浅色卷边，与青囊的长围裳区别 |

箭袋、药袋、斗笠在定稿正背图中均未佩戴，未据此认定模型已实现挂件功能。

## 复测

从工程根目录执行 [book.py](../../../tests/e2e/d59/book.py)。Blender 使用以下命令，输出目录每轮单独建立，避免覆盖历史副本。核对单独的服装版时按该轮记录指定 --costumes，省略 --portrait。后者会要求完整面容、发型、身形开关。

~~~powershell
$exe='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
$test='tests/e2e/d59'
$out=Join-Path '.godot/testing/d59qa' (Get-Date -Format 'yyyyMMdd-HHmmss')
New-Item -ItemType Directory -Path $out | Out-Null
Copy-Item -LiteralPath 'assets/HumanWardrobe/Human.blend' -Destination "$out/model.blend"
$base=@('-b','-t','3','--factory-startup','--disable-autoexec')
python -X utf8 -B "$test/book.py"
& $exe @base assets/HumanRealtime/Human.blend --python-exit-code 1 -P "$test/people.py" -- "$out/r9"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/people.py" -- "$out/people" --reference "$out/r9.npz" --woman '{"Face":0,"Hair":1}' --man '{"Face":1,"Hair":7}'
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/verify.py" -- "$out/check.json" --portrait --reopen
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/intersections.py" -- "$out/probes.csv" --sizes standard,male,short,tall,wide,thin
& $exe @base "$out/model.blend" --python-exit-code 1 -P assets/HumanWardrobe/appearance/panel.py -P "$test/panel.py" -- "$out/panel.json"
~~~

[原型对比](../../../tests/e2e/d59/people.py)在世界空间做双向最近顶点比对，容许拆分肩饰后顶点重排。输出超出 0.00001 工程单位的点数、距离 P99、最大值及同名骨骼矩阵差。此项不等同于材质或 Godot 像素完全一致。

[模型验证](../../../tests/e2e/d59/verify.py)验证实际求值网格、蒙皮、驱动、互斥、跳选、逆序、重复、原路返回、切换中出招、整帧握剑与合鞘、九动作接口和副本重开。[相交筛查](../../../tests/e2e/d59/intersections.py)以 BVH 求相交对数，用八条方向射线筛选衣身附近暴露顶点。默认采样关键帧，--full 检查整帧。甲片内层、手掌握柄和封闭剑鞘内可能发生交叠，需以[独立复拍](../../../tests/e2e/d59/views.py)查看实际外露。复拍参数按编号、动作、帧、方位角、俯角、开关、可选取景框顺序写入 JSON。
