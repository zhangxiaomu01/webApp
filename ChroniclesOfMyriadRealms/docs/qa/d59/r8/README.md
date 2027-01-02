# R8 · 七款可拆发饰与四组体型全帧复核

**R7 的 H10 和 H22 挥砍穿刃已修复。** 这轮另发现 H11、H19 在极宽男修背箭袋做横劈时局部穿筒，H21 在挥砍时发辫贴剑。已交付主程序，下一版独立复查。极瘦体型奔跑中的箭筒贴臂建议保留。

冻结母版 SHA-256 为 0DB3AEE84B9109D84DAF7B62D860CE88AF02E271EDB6D95EDB933A0860ADD762。2027 年 1 月 2 日北京时间 11:21:09 至 11:57:17。Windows，Blender 5.3.0，禁用自动执行，两个后台进程错峰，每进程 2–3 线程。测试基于冻结副本，未操作制作人前台。[执行时间与退出状态](timeline.json)及[35 个取景参数](repro.json)。

## 样本范围

| 检查 | 起止时间 | 唯一记录 | 判定 |
| --- | --- | ---: | --- |
| [W06 双背挂](r8-expanded.json) | 标准女 11:21:09–11:31:08，极宽男 11:31:09–11:39:54，极瘦女 11:39:54–11:48:48，标准男 11:48:48–11:56:40 | 183,168 | 每组 24 发 × 两种抬眸 × 佩剑与背箭 × 477 整数帧。剑刃对手、前臂和上臂零交集 |
| [七款斜绺玉簪](r8-details.json) | 标准女 11:24:13–11:27:38，极宽男 11:38:22–11:40:55，极瘦女 11:40:56–11:43:31，标准男 11:43:32–11:46:31 | 53,424 | 与上行相同，发型改为七款，斜绺与玉簪同时启用。新增部件对剑、鞘、箭袋、身体、衣装零交集 |
| [十衣风险姿势](r8-risk40.json) | 11:46:32–11:54:02 | 38,400 | 标准男女 × 24 发 × 十衣 × 两种背负 × 40 时刻。抬眸关闭。无刃碰手臂、箭杆或羽片撞发 |
| [六体型换装](r8-full.json) | 11:27:39–11:36:59 | 28,680 | 六体型 × 十衣 × 477 帧及 Fit。与 R7 比较，除文件哈希外所有 CSV 列逐行相同，刃对身体零交集 |

四批共 303,672 条记录，每批单独核验时间、退出状态、哈希、参数域、样本唯一性和数量。不同批次会复用姿势，不能当作同等数量的不同人物。循环首尾均计入帧数。标准体型身高 100、体格 2，极宽男 92、体格 5、六部位 +1，极瘦女 108、体格 1、六部位 -1。近战动作关剑换箭属于附加压力姿势。

## 画面与缺陷

- **R7-01、02 通过。** H10 [Cut 15](views/h10-15--121.png)、[25](views/h10-25--121.png)及[俯视](views/h10-25-228.png)，H22 [低角](views/h22-25--121.png)和[抬眸](views/h22-25-228.png)剑刃均完整。[9,708 次四分之一帧及端点采样](r8-clearance.json)以分组列明动作。H10、H22、H15、H17 挥砍和 H19 四式未碰剑鞘两件。H10 [28](views/h10-28-228.png)→[29](views/h10-29-228.png)→[30](views/h10-30-228.png)仍有快速甩发，画面连续。H15、H17 挥砍时头骨局部最大单帧位移由 0.157、0.150 降至 [0.099](views/h15-29--121.png)、[0.090](views/h17-29--121.png)。[H19 束发带](views/h19-22-183.png)露出完整。H10 在抬眸 [Draw 9](views/h10-draw-9-225.png)发尖掠过护手，未见刃面破损。
- **R8-01 极宽背箭横劈。** W06 极宽男，卸下剑和鞘、背箭袋。H11 [Sweep 17](views/w-h11-s17-90-0.png)和 [19](views/w-h11-s19-135-1.png)右侧发束没入箭筒并在下沿露出，平视第 14–20 帧、抬眸 15–21 帧共 14 次还碰到箭杆或羽片。H19 [Sweep 18](views/w-h19-s18-168-0.png)辫身边缘被筒口截住，[正侧](views/w-h19-s18-90-0.png)较明显，[抬眸](views/w-h19-s18-168-1.png)较轻。主矩阵中箭袋与发有 382 组接触，待机、步行和奔跑均为零。
- **R8-02 H21 细辫。** 抬眸 Cut 25 [方位 225°](views/h21-Cut25-225-g1.png)及 [-121°](views/h21-Cut25--121-g1.png)靠近剑格可见小段暗色重叠，建议收紧右侧发辫。主矩阵发对刃共 540 次，其中 328 次为站走跑中的收剑状态。发与整剑、整鞘分别 2,080 和 4,984 次，按几何接触筛查，未作可见缺陷数。[H02](views/h2-Walk0-185-g0.png)与 [H11](views/h11-Walk47-185-g0.png)在行走时遮住部分鞘身。
- **极瘦 W06 贴臂。** H22 背箭，Run 29–33 六个方向 × 两种俯角共 60 个机位。第 30 帧箭筒贴近右肘，复查 [225°](views/tn-h22-run30-225-1.png)、[270°](views/tn-h22-run30-270-1.png)和[第 33 帧低角](views/tn-h22-run33-210-0.png)未见明显破面。极瘦组 576 次接触来自 12 个奔跑帧，重复计入 24 发和两个抬眸状态。未据此要求改动 R9 位置。

## 可调部件与造型回归

[H04](views/hatless-h4-d2-22.png)、[H09](views/hatless-h9-d2-22.png)、[H13](views/hatless-h13-d2-22.png)、[H14 后髻](views/hatless-h14-d2-158.png)、[H15](views/hatless-h15-d2-22.png)、[H16](views/hatless-h16-d2-22.png)及[H18](views/hatless-h18-d2-22.png)的额发与簪饰各有九种不同结果。[450 组合与 92 次面板操作](r8-controls.json)通过含斗笠收发、调色、临时查看耳位及另存重开。另检查[392 个姿势的连接](r8-socket.json)，每个斜绺及玉簪均与主发网接触。H15、H14、H09 在 Blender 后台视区进入查看耳位，改耳型、退出、调用真实[撤销和重做](r8-history.json)，三次均恢复应有发式。未测试桌面鼠标操作。

- [54 网格、74 骨与九动作](r8.json)，13 个接缝、192 次换装、重开和驱动检查通过。[原六人的骨矩阵与顶点](r8-people.json)及[同机位 Blender 六图](r8-compare.json)对 R9 零差。
- [面板](r8-panel.json)、[试搭与互斥](r8-trials.json)、[手部](r8-hands.json)、[眼发](r8-eyes.json)、[侧眼](r8-profile.json)、[颜色](r8-tints.json)通过。[W09](r8-guard.json)仍仅极宽 Sweep 22 两对微触。[已修肩缝](r8-r6checkarm.json)21,660 个探针无外露，[其余 96 机位](r8-r6armor.json)保留 11 个低角开口可见点。
- [战斗挂件](r8-combat-summary.json)5,724、[混搭](r8-mixed-summary.json)2,160、[面巾斗笠](r8-faces-summary.json)252 组完成。袋与手、臂及武器保持零交叉。未覆盖全部连续滑杆、实时游戏运行或物理约束。

## 独立复现

沿用[公共环境](../README.md)和[R7 命令](../r7/README.md)，在新的独立目录放置名为 model.blend 的副本。[矩阵运行器](../../../../tests/e2e/d59/run_matrix.ps1)为重复测试提供同样参数，[数据核验](../../../../tests/e2e/d59/matrix.py)直接读取 CSV 与计时文件，运行器默认顺序执行。本轮按两路错峰调度，未计作性能基准。

~~~powershell
foreach ($suite in @('expanded','details','risk40','full')) {
    & "$test/run_matrix.ps1" -Snapshot "$out/model.blend" -Suite $suite -Blender $exe
}
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/clearance.py" -- "$out/clearance.json" --extended
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/socket.py" -- "$out/socket.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P assets/HumanWardrobe/appearance/panel.py -P "$test/history.py" -- "$out/history.json"
& $exe @base "$out/model.blend" --python-exit-code 1 -P "$test/views.py" -- "$out/views" docs/qa/d59/r8/repro.json
~~~
