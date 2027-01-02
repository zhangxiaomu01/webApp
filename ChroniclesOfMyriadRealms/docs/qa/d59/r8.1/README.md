# R8.1 · 发辫避剑和箭袋复验

**H11、H19 的背箭横劈和 H21 的挥砍通过定向复验。** 四组矩阵 303,672 条记录逐行对照 [R8](../r8/README.md)，只在三款发型发生变化，接触项均减少。仍有收剑时头发贴鞘、极瘦跑步贴肘、部分卸剑横劈时发梢触筒的情况。已分开记录[一万组随机混搭及其测试边界](mixed/README.md)。

母版 SHA-256 为 79B8EEB52E89F2DBDF571640AFAA1894FE13E804808F9B6E45AB6DA56AF53F96。Windows，Blender 5.3.0，2027 年 1 月 2 日北京时间 11:58:20–12:35:34。两个后台进程错峰，每个进程 2–3 线程，禁用自动执行，所有测试使用隔离副本。[32 次运行的时间和退出状态](timeline.json)均正常。运行时长仅供安排复测。

## 三款发型

在 W06 松岭上取标准男女、极瘦女、极宽男各两个抬眸状态。标准身高 100、体格 2。极瘦女为 108、体格 1、六部位 -1，极宽男为 92、体格 5、六部位 +1。H11 和 H19 背箭且关剑、鞘，H21 佩剑入鞘并关箭袋。每个版本各采样四剑式 26,688 次，步长为四分之一帧。以下计数为有三角面交集的采样次数，子项已计在整件内。

| 原例 | R8 | R8.1 | 画面复拍 |
| --- | ---: | ---: | --- |
| R8-01 H11 对箭袋 | 373，其中 55 涉及箭杆或箭羽 | 0 | [原横劈 17](../r8/views/w-h11-s17-90-0.png) → [右侧 17](views/w-h11-s17-90-0.png)、[斜后 19](views/w-h11-s19-135-1.png)，发束绕开筒沿 |
| R8-01 H19 对箭袋 | 104 | 0 | [原横劈 18](../r8/views/w-h19-s18-168-0.png) → [背面 18](views/w-h19-s18-168-0.png)、[右侧 18](views/w-h19-s18-90-0.png)，辫尾连续 |
| R8-02 H21 对剑 | 324，其中 212 涉及剑刃 | 0 | [原挥砍 25](../r8/views/h21-Cut25-225-g1.png) → [225°](views/h21-Cut25-225-g1.png)、[-121°](views/h21-Cut25--121-g1.png)，剑格与辫梢分开 |

- [发网顶点序列对照](clearance-delta.json)另含 Fit、Idle、Walk、Run、Draw、Return 共 4,728 整帧，144 组原始顶点序列哈希全部一致。四式 96 组中 72 组变化，三个发型的最大相邻采样位移均未增大。仅验证这些发型、体型和挂件配置。
- [R8](r8-gearstate.json)和 [R8.1](r81-gearstate.json)各查 6,048 个切换状态，每版 2,688 项遮藏及还原检查通过。三发 × 四体 × 两抬眸 × 28 姿态 × 八种箭袋、剑、鞘开关，再切回起始组合。箭袋被禁用时未继续改变发网，恢复原状态后发网逐字节相同。
- [136 个原机位](frame-delta.json)比较中 H11 变化 48/48、H19 变化 12/12、H21 变化 53/54，H10 和 H22 对照 22/22 完全相同。另拍 192 个取景检查剩余接触，报告保留[25 个代表机位](repro.json)。

## 整帧复核

| 批次 | 北京时间 | 记录 | 对照 R8 |
| --- | --- | ---: | --- |
| [W06 双背挂](r81-expanded-summary.json) | 12:00:17–12:34:08 | 183,168 | 四体 × 24 发 × 两抬眸 × 两背挂 × 477 帧。207 行变化。发与剑相交 2,080 → 1,996，发与刃相交 540 → 480，发与箭袋相交 382 → 259，其中箭杆或羽片 14 → 0 |
| [七款额发和玉簪](r81-details-summary.json) | 12:01:35–12:14:32 | 53,424 | 同上，发型为 H04、09、13、14、15、16、18，斜绺与玉簪同时启用。逐行一致 |
| [十衣风险时刻](r81-risk40-summary.json) | 12:14:33–12:21:40 | 38,400 | 标准男女 × 24 发 × 十衣 × 两背挂 × 40 时刻。202 行变化。发与剑相交 1,380 → 1,240，发与刃相交 480 → 380，发与箭袋相交 180 → 120 |
| [六体型十衣](r81-full-summary.json) | 12:21:41–12:29:40 | 28,680 | 六体型 × 十衣 × 478 帧，含 Fit。逐行一致。躯干 55、臂 83 条外露候选保留，剑刃对身体零交集 |

[逐项比较](matrix-delta.json)按记录顺序、参数与 SHA-256 验证同一姿势，再比较每项数值。表中一致指去除版本哈希后的内容一致。跨批会重复姿势，几何相交并不直接等同于镜头可见破面。

**保留的风险**

- [剩余 480 条发与刃接触的投影复核](blade/README.md)涵盖八向，实际开启白芦津抬眸的 448 个投影未见刃面中段被发丝截断。关闭抬眸时 H04、H09 挥砍第 26 帧有细微遮挡。
- 四体 W06 剩余的 259 条发与箭袋接触均在卸剑后做攻击的压力姿势，站走跑零交集。见 [H02](views/h2-Sweep17-135-1.png)、[H04](views/h4-Sweep19-135-1.png)、[H05](views/h5-Sweep18-135-1.png)。[H11 步行](views/h11-Walk47-180-0.png)发束仍会遮鞘。
- 跑步时箭袋和剑鞘对手臂分别有 1,680 和 528 条接触记录，计数与 R8 一致。[极瘦 H22 Run 30](views/tn-h22-run30-270-1.png)箭筒贴肘，[H10 Draw 9](views/h10-draw-9-225.png)发梢擦过护手，均未见明显穿出。两项不调整原挂点。
- 月白 H21 Cut 26 的发与衣领三角面对由 34 降至 32，[女](views/h21-0-26-225-1.png)、[男](views/h21-1-26-270-1.png)近景未见新增明显破面。

## 其他回归

- [原始六人顶点与骨矩阵](r81-people.json)、[同机位 Blender 六图](r81-compare.json)与 R9 一致。[工程](r81.json)有 54 网格、74 骨、九动作与验衣姿。192 次换装、13 个动作衔接通过。
- [450 组发饰和面板](r81-details.json)、[392 个挂点姿态](r81-socket.json)、[耳位查看撤销与重做](r81-history.json)、[试搭](r81-trials.json)、[控制](r81-panel.json)、[手](r81-hands.json)、[眼](r81-eyes.json)、[侧脸](r81-profile.json)、[调色](r81-tints.json)通过。[9,708 次原避剑子帧采样](r81-clearance.json)未发现旧例复发。
- [W09 肩甲](r81-guard.json)2,868 姿态仅极宽 Sweep 22 有两对微触。[原缝隙](r81-r6checkarm.json)21,660 探针无外露，[其他角度](r81-r6armor.json)保留 11 个低角可见点。
- [战斗挂件](r81-combat-summary.json)5,724 和[面巾斗笠](r81-faces-summary.json)252 组与 R8 无变化。[固定搭配](r81-mixed-summary.json)2,160 组中两条 H11 记录接触减少。覆盖以采样条件为限，未穷举连续滑杆，未测试游戏引擎。

## 复测

沿用[公共环境](../README.md)和 [R8 的矩阵运行器](../r8/README.md)。将两份隔离母版依次命名为 r8.blend 和 r81.blend，按原矩阵命令分别生成带相应前缀的文件。下列命令另行生成定向证据。[发辫采样](../../../../tests/e2e/d59/hair_motion.py)、[开关复测](../../../../tests/e2e/d59/visibility.py)、[对照脚本](../../../../tests/e2e/d59/changes.py)使用同一工作目录。原始逐帧表留在本地。

~~~powershell
foreach ($v in @('r8','r81')) {
    & $exe @base "$out/$v.blend" --python-exit-code 1 -P "$test/hair_motion.py" -- "$out/$v-hairmotion.json" --profiles standard wide male thin
}
& $exe @base "$out/r8.blend" --python-exit-code 1 -P "$test/visibility.py" -- "$out/r8-gearstate.json"
& $exe @base "$out/r81.blend" --python-exit-code 1 -P "$test/visibility.py" -- "$out/r81-gearstate.json" --compare "$out/r8-gearstate.json"
python -B "$test/changes.py" "$out/r8" "$out/r81" "$out/clearance-delta.json" hairmotion
python -B "$test/changes.py" "$out/r8" "$out/r81" "$out/matrix-delta.json" full pins-standard pins-male pins-thin pins-wide exp-standard exp-male exp-thin exp-wide risk40
& $exe @base "$out/r81.blend" --python-exit-code 1 -P "$test/views.py" -- "$out/views" docs/qa/d59/r8.1/repro.json
~~~
