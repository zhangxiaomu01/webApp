# D59 · 白芦津人族外观

## 打开和试穿

母版为 [Human.blend](../../assets/HumanWardrobe/Human.blend)。Blender 5.3 的普通对象属性、骨架动作和形态键可以在关闭自动执行的状态下使用。R9 原工程保持独立。本次提供的是 Blender 人物工程，白芦津运行版仍然使用它原有的角色。

选中 **Human** 骨架，在“对象属性 → 自定义属性”改数值，就能切换外观。中文快捷面板随母版附带，不注册为自动执行脚本。也可以在 Blender 的 Scripting 工作区中，从文本编辑器下拉选择 **大千录 · 衣冠面板.py**，将鼠标放到编辑区按 **Alt+P**。切回 Layout，在 3D 视图按 **N**，选择 **大千录**。面板只在本次进程内注册。

使用面板时，建议按这个顺序观察。

1. 点“原作女修”或“原作男修”，再试“衣装与挂件”中的六个原作组合。还原时会重置微调、颜色、月白或所选原衣、发式、武器和挂件，保持当前动作。点击“抱手待机”回到站立第一帧。
2. 点击“白芦津 · 38°”，按游戏正交俯视角观察。人物额外抬眸 13°，长发有反向 11.44° 补偿。换选全身、正脸、斜面、侧脸或后发时，关闭抬眸。各视角允许中键旋转、滚轮缩放。背景、光照、描线及抗锯齿由 Blender 提供，和游戏实景有差别。
3. 点击“脸型”下的任一种新轮廓，展开“五官与轮廓”调整。原作男女使用原始独立脸部网格，可调脸使用单独的 **Portrait** 网格。选“原作”临时切回来，不会丢掉新脸的五官参数。面板滑杆右侧的回转箭头复原单项。手动操作可按 **Ctrl+Z** 撤销。
4. 从“衣装与挂件”只换衣或饰物，或从“发式”单独换发。点击“拨开发丝 · 查看耳位”，当前视图会暂藏发型和斗笠。调好耳朵后点击“恢复发式与视角”。保存文件也会结束检视，保留新耳形和原来的发型选择。肤色、发色、眉色、瞳色从“肤色与发色”调节，关闭眉发联动才显示单独眉色。
5. 在“身高与体格”选一个体型，拉动局部滑杆继续微调。身高相对基准等比缩放整个人物。微调值与体型预设相加，达到上限的部位会停止扩大。
6. 按各部位标题右侧的小锁可以在随机搭配时保留这个部位。“按种子搭配”在相同部件目录和锁定状态下重复相同选择。“换一组”会递增种子。随机仅涉及部件类型，颜色、连续滑杆和身高保留。
7. “检视动作”可选试衣姿势、抱手、走跑、拔剑、四剑式和收剑。选择后回到起始帧，点播放或按空格。循环的待机与步行播放 0–51 帧，跑步播放 0–35 帧。循环尾键与首键相同，保留在动作中，播放时跳过。单次剑式保留末帧。

## 六人试搭和挂件

展开“白芦津六人试搭”，选一个名字，一次换好五官、体型和衣饰。试搭保留当前动作帧、视角、锁定列表和种子，重置外观的颜色和微调值。六人都不带剑和剑鞘。若在挥剑动作中切换，选择“佩剑”就能看见剑，也可点“抱手待机”检查全身。

| 角色 | 脸 / 眼 / 眉 / 发 | 身高和体格 | 衣装和饰物 |
| --- | --- | --- | --- |
| 白芦津剑修 | 女 F01 E01 B02 H01 | 100 匀称 | W01 月白，玉佩 |
| 城南夜探客 | 女 F06 E08 B07 H09 | 96 精练 | W05 藏夜，面巾 |
| 山中猎户 | 男 F04 E07 B05 H19 | 106 宽壮 | W06 松岭，皮护腕随衣 |
| 行脚医 | 女 F02 E09 B06 H14 | 94 丰厚 | W07 青囊，药袋 |
| 外门游侠 | 男 F05 E11 B03 H07 | 102 精练 | W04 逐风，香囊 |
| 书院散修 | 男 F03 E04 B01 H08 | 108 清瘦 | W08 听雨，玉佩 |

“衣装与挂件”中，戴上斗笠时有发人物暂收束为 H08 低马尾，取下时恢复此前选择。选无发则继续无发。背兜帽为放在肩后的兜帽，可与斗笠共用。箭袋与佩剑、剑鞘占用相同位置，剑或鞘打开时，箭袋会暂时隐藏。点“卸下剑鞘，背上箭袋”可同时关掉剑和鞘，保留箭袋选择。药袋和玉佩、香囊可以共用。

箭袋可见时，H01–05、H07–08、H10–12、H19 会用“背箭 · 拢发”形态键将发束让开，遮住或卸下箭袋时自动回到原发式。该调整只作用在发尾骨骼有权重的部分。其他发型保留原来的编束。渡川装的腰部内衬修正只作用于髋或脊柱权重的腰部，换衣不会改变手指轮廓。

## 接口

| Human 自定义属性 | 范围与约定 |
| --- | --- |
| Face | 0 女，1 男。控制原作脸和新脸的性别差异 |
| FaceType | 0 原作。1–6 鹅蛋、圆润、清长、方正、短方、菱形 |
| Eyes、Brows、Nose、Mouth、Ears | 从 1 编起，分别有 12、8、4、4、4 项，仅在新脸上生效 |
| Hair | 0 无发，1–24 对应 H01–H24。1 为原作披发，7 为原作马尾 |
| Fringe、Hairpin | 额发 0 原样、1 露额、2 斜绺。簪饰 0 原样、1 无簪、2 玉坠。适配发式见清单 adapted |
| Costume | 0–9 对应 W01–W10。只切换衣装，不调整人物职业与性别 |
| Trinket、Sword、Scabbard | 腰饰 0 无、1 玉佩、2 香囊。剑和鞘各有布尔开关 |
| Mask、Hood、Hat、Quiver、Bag | 面巾、背兜帽、斗笠、箭袋、药袋，各一个布尔开关 |
| SkinTint、HairTint、BrowTint、IrisTint、BrowLink | 0 为原色，依次可选 5、6、6、5 项。眉色联动默认启用 |
| Height、Build | 92–108，默认 100。体格 1–5 清瘦、匀称、精练、宽壮、丰厚，默认 2 |
| Shoulders、Chest、Waist、Hips、Arms、Legs | 肩宽、胸背厚度、腰围、胯宽、上臂和腿部，每项 -1 至 1 |
| LookSeed、PartLocks | 1–999999。锁列表仅用于随机搭配，互不阻止手动编辑 |
| R9Gaze | 可逆抬头。母版未启用时保留原动画，中文面板选“白芦津”时打开 |

面型另有 31 个连续属性，含下巴前后、上下眼睑、瞳孔大小、耳位和唇部曲线。完整字段名、中文对照、各项范围和部件表随工程存放在 **D59 · 人族清单.json** 文本数据中。自定义属性的工具提示也可查看大部分编号。

同一份清单中有六个 `presets`。每项含中文 `name` 和可以写入骨架的 `options` 键值。面板加载后，按顺序可调用 `bpy.ops.d59.trial(slot=0)` 到 `bpy.ops.d59.trial(slot=5)`。也可直接使用清单，在写入后执行 `rig.update_tag()` 和 `bpy.context.view_layer.update()`。手工调整脸型时，F04、F05 的男修已分别对下颌做补偿，仍然可以用“下颌宽”和“颌角”进一步调整。

R9 原作六套的发型是女披发、男马尾。男女均用第 2 种体格、100 身高、原色与原脸，剑鞘全开。女修三套均佩玉，男修月白佩玉、青玉不佩、墨梅用香囊。这里保留原始动作和网格基准，衣冠面板的选择不写入游戏存档。

## 发式分层

R8 中，H04 半束高髻、H09 短束冲天、H13 道髻、H14 低盘髻、H15 双环髻、H16 飞天髻和 H18 螺髻支持独立选择额发和簪饰。H14 的玉坠在后脑，请从“后发”查看。两组按钮在其他发式、无发或戴上斗笠时暂时禁用。临时改选再切回会恢复之前的选择。切回原作或使用六人试搭会将两项清零。面板指令为 `bpy.ops.d59.choose(prop="Fringe",value=2)` 和 `bpy.ops.d59.choose(prop="Hairpin",value=2)`，`bpy.ops.d59.ears()` 可切换耳部检视。

每个完整发型有唯一的 `HairID`。原额发和簪饰通过顶点标记分区，替换时只移去对应的完整发绺或挂件。替换件使用 `HairDetail` 标记，数值为 `Fringe` 或 `Hairpin`。导出定制造型要保留所有 `hide_render=False` 的网格，更新依赖图，保留蒙皮并应用当前几何节点效果。若直接按 `HairID` 过滤，替换件会缺失。

H10、H15、H17、H19、H21 和 H22 在剑刃靠近时调整持剑侧发束。H15 和 H17 保持发髻和饰物的尺寸。H10 奔跑时让开发尾旁的剑柄，H19 还随背鞘位置调整辫子。

R8.1 为 H11 双束和 H19 单辫增加了“避箭”。在箭袋可见时，`D59Quiver` 几何节点按照 `sheath` 骨头端的局部 Y 坐标估算转肩程度。该坐标超过 0.34 后，局部发尾逐渐抬离箭筒。剑和鞘任一开启都会停用这项补偿，箭袋与剑鞘本身都没有位移改动。H21 复用 H22 的近剑修正，挥砍时收拢剑侧鬓发。

这些姿态驱动的局部修正仅在 **Blender** 生效。GLB 可以保留导出时的网格和骨骼动画，无法直接携带这组几何节点的动态避让逻辑。运行时若需复用，应另行实现姿态修正或烘焙形变。

## 生成与检查

[入口](../../assets/HumanWardrobe/appearance.py)由母版 build.py 在服装蒙皮和上色后、保存前调用。驱动和形态键会保存在文件中。各发型在同一套骨架上切换，原装两款保留原网格。自定义脸形态在固定拓扑上生效，眉眼和唇鼻沿头部表面布置。编辑外观后可另存自己的副本。调色只修改几何节点评估后的 Palette，原始网格颜色保持不变。直接读取未评估网格的导出器需要改读依赖图结果。

从项目根运行以下 PowerShell 命令。脚本只读取指定工程。渲染输出放在 .godot/testing/d59eng 下。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$file = 'assets/HumanWardrobe/Human.blend'
$panel = 'assets/HumanWardrobe/appearance/panel.py'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 $file --python $panel --python tests/unit/appearance_controls.py
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 $file --python $panel --python tests/unit/appearance_layers.py -- --check-save
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 $file --python tests/unit/appearance_clearance.py
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 $file --python tests/unit/appearance_palette.py
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 $file --python tests/unit/appearance_eyelids.py
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 $file --python tests/unit/appearance_hands.py
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python tests/unit/appearance_review.py -- $file .godot/testing/d59eng/review first bailu faces hair body colors motions extreme trials eyelids gear angles weapons layers
```

检查覆盖 128 种配件开关组合、原作恢复、六人试搭、动作切换、锁定、种子复现、调色区域、眉发联动和原色回退。脚本 `appearance_review.py` 接受一个或多个渲染主题。可单独传 `trials` 看六人，`gear` 看挂件冲突和恢复，`eyelids` 看眼裂和耳根特写。头发靠骨骼蒙皮随动，没有布料和碰撞解算。身高等比缩放也会改变武器的画面长度，项目尚未把这些变化用于游戏碰撞、攻击范围或 NPC 模拟。

`appearance_layers.py` 覆盖 450 种发式、斗笠、额发和簪饰组合，检查发色、箭袋和耳位恢复。带 `--check-save` 时，在 `.godot/testing/d59eng/layers` 下另存戴斗笠与未戴斗笠的副本，逐一重开检查造型及动作帧。`layers` 拍摄原发、露额、换簪、H22 两耳和持剑侧发束。

`appearance_clearance.py` 以 W06 标准女修分别测试正常视角和抬眸，检查 H10、H15、H17、H19、H22 在待机时带剑和卸剑的顶点一致性。在 H15 和 H17 上，还逐帧比较走跑、拔收、上挑、刺击和横劈。脚本按四分之一帧采样五款挥砍、H10 跑步及 H19 的试衣、行走和其余三招，共 5,246 个姿态。检查对象是当下生效的发型、额发、簪饰与剑和剑鞘，范围不含全部服装搭配。新动作、极端体型或其他发式仍可能出现局部相交。

R8.1 另用独立副本检查 H11、H19、H21。复查时穿 W06，分别用身高 100、体格 2、局部默认的女修和身高 92、体格 5、六个局部全 +1 的男修。两人都试平视和抬眸，角度以正面为 0°。

| 发式与装备 | 检查位置 | 预期 |
| --- | --- | --- |
| H11 卸剑卸鞘，背箭 | 横劈 17、19 帧，90° 和 135° | 右发尾从箭筒外侧掠过 |
| H19 卸剑卸鞘，背箭 | 横劈 18 帧，168° | 辫尾在筒口外侧，束带完整 |
| H21 佩剑与剑鞘 | 挥砍 25 帧，−121° | 剑格旁不露出鬓发暗线 |

两种体型、两种眸向的候选对照共采样 15,708 个姿态。试衣、待机、走、跑、拔剑、收剑逐整帧比对，2,364 帧的发型顶点与 R8 一致。其余 13,344 个姿态按四分之一帧检查四式，H11、H19 对箭袋及 H21 对剑与鞘未检测到相交。另用常规九套与种子 2720–2743 的 24 人审阅导出分别和 R8 比对，每组 GLB 均逐字节一致。H10 在抬眸拔剑第 9 帧仍有发尖轻触护手。

桌面复核可先选择可调脸、H15 双环髻、斜绺和玉坠，改换衣服、眼睛和发色，依次用 Ctrl+Z 与 Ctrl+Shift+Z 检查部件状态。另在耳位检视中改变耳型、恢复原视角，再撤销和重做。应只还原耳部选择，完整发型仍可见。

以下桌面测试会单独启动一个 Blender 进程，调用面板和编辑器的撤销、重做命令，核对可见网格、顶点坐标与颜色并自动退出。请使用独立 PowerShell 窗口，在项目根运行。它会刷新 `.godot/testing/d59eng/desktop` 下的测试副本、截图与 `undo.json`，不读取或保存正在使用的 Blender 会话。最后一行应为 `["pass", true]`。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$d = New-Item -ItemType Directory -Force -Path '.godot/testing/d59eng/desktop'
Copy-Item -LiteralPath 'assets/HumanWardrobe/Human.blend' -Destination "$d/Human.blend"
$env:BLENDER_USER_RESOURCES = "$d/prefs"
$env:TEMP = $d.FullName
$env:TMP = $d.FullName
& $blender --factory-startup --disable-autoexec --window-geometry 40 40 1220 830 --python-exit-code 1 "$d/Human.blend" --python assets/HumanWardrobe/appearance/panel.py --python tests/unit/appearance_undo.py
(Get-Content "$d/undo.json" -Raw | ConvertFrom-Json)[-1] | ConvertTo-Json -Compress
```

眼睑回归对 2,256 组设置取形态键和“面容 · 眼睑”几何节点共同计算的顶点，检查虹膜是否留在眼白的边界上或其内侧。测试在休止姿态、对象局部坐标系中进行，容差为 0.0005。手部回归在四种体格、六个动作中用月白装与另外九套逐一比较，同时检查非腰部顶点。两项测试只读取一次载入的工程，各自在独立的 Blender 后台进程中运行。

`angles` 用相同镜头对照 43°、75°、80°、90° 时的左右眼线和短方脸。 `weapons` 复拍 W01 配 H03 的步行第 13 帧、横劈第 26 帧，以及 W04 配 H24 的挥砍第 13、14、24 帧。局部检查着重看发尖有没有穿出剑刃或鞘口。布料和发束仍会与护手、鞘身、箭筒局部接触。
