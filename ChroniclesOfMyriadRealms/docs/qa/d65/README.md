# D65 · 独立验收记录

[第一轮独立验收](r1/README.md)已完成。模型与面板通过，侧面鼻背和长脸贴领问题交美术修订。白芦津两档视距的固定取样框和判断方法见轮次报告。

[第二轮独立验收](r2/README.md)复测通过上述两项。新增鼻部三角面、抬眸投影、挥砍时右袖对五官的检查。白芦津近景中 M03 和 M06 较近，建议进一步区分。

[第二轮同步回放](r2/dynamic/README.md)验证 15 路视频与 4,500 张原片，含对照页模拟事件检查。

[第三轮独立验收](r3/README.md)复测四款轮廓。M03 与 M06、F01 与 F04 的实景差异增大，F04 与 F06 在常规街景和灯下仍接近。

[第三轮同步回放](r3/dynamic/README.md)核验动态同位切换和帧号，定位颊下及侧颏局部转折。

[第四轮独立验收](r4/README.md)复查六处局部修订，补测俯 20°、每 2° 转动的 91 个机位。

[第四轮九动作](r4/actions/README.md)覆盖 477 原生帧与 3,240 张白芦津原图，建议保留现有动作。

[第四轮绕视成片](r4/orbit/README.md)及[第四轮转头行走与风险](r4/dynamic/README.md)已核对，建议保留 R4 造型。常规街景的近似款仍需结合发型和服饰辨认。

[第五轮头像检查窗](r5/README.md)通过无头开关对照、可见部件和源框投影复核。另比对主程序三张实机图中的头像与中央角色。

## 输入与方法

以 D12 的[河镇](../../pm/week-01/figures/bailu-settlement.png)和[丹房](../../pm/week-01/figures/bailu-alchemy.png)检查人物实际大小。以 [D52 右侧 C](../../pm/week-01/hair-study/Compare.png)和 [D63 下颌对照](../../art/d63/Compare.png)检查圆润方向。D65Face 的 0 档还原 D61 清和脸供对照。背景进程使用 Blender 5.3.0，关闭自动执行，不保存工程。

- [几何](../../../tests/e2e/d65/model.py)以女七男六、清和、H13 露额、月白、普通体格、无挂件和剑鞘为前提。跳选、重复、返回、旧版逐点核对和男 7 回退。分开比较眉眼、耳与饰件、拓扑、调色、其他可见部件。用面部网格水平截面及鼻唇表面距离定位疑点。截面从下往上每隔 5% 取一处，范围 5%–55%。
- [面板](../../../tests/e2e/d65/panel.py)检查女 7 → 男、手动选男 7、手动恢复 D61、随机选脸、性别与脸型锁分别生效、重复种子、换衣和攻击中复位。记录操作符返回值、属性、渲染与视口显隐。
- [画面](../../../tests/e2e/d65/plates.py)比较同一性别的 21 对女脸和 15 对男脸。按像素差筛出相似对，另看原图判断下巴曲线、颊部转折、口鼻贴合、额发和眉眼轮廓。[实景检查](../../../tests/e2e/d65/game.py)覆盖游戏视距、八向站立和步行。色差不能代替人物辨识判断。

## 后台复现

从工程根目录运行，在独立目录保留原始结果。版本目录与美术交付编号相同。

~~~powershell
$b='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
$base=@('-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','1')
$q=Join-Path '.godot/testing/d65qa' (Get-Date -Format 'yyyyMMdd-HHmmss')
New-Item -ItemType Directory -Path $q | Out-Null
& $b @base -P tests/e2e/d65/model.py -- "$q/model.json"
& $b @base -P tests/e2e/d65/panel.py -- "$q/panel.json"
python -B tests/e2e/d65/plates.py r2 "$q/plates.json"
& $b @base -P tests/e2e/d65/contact.py -- assets/HumanWardrobe/Human-D65.blend "$q/contact512.json"
& $b @base -P tests/e2e/d65/collar.py -- assets/HumanWardrobe/Human-D65.blend "$q/collar.json"
$prev='.godot/testing/d65pm/rounds/r1/Human-D65.blend'
$cur='.godot/testing/d65pm/rounds/r2'
& $b @base -P tests/e2e/d65/collar.py -- "$cur/Human-D65.blend" "$q/extra.json" --extra
& $b @base -P tests/e2e/d65/sleeve.py -- "$cur/Human-D65.blend" "$q/sleeve.json"
& $b @base -P tests/e2e/d65/nose.py -- $prev "$cur/Human-D65.blend" "$q/nose.json"
python -B tests/e2e/d65/game.py $cur "$q/game.json"
~~~

实测前匹配轮次与模型哈希。模型检查和面板检查均接受 --model 参数，可指向相应版本的独立副本。面板另需对应版本的脚本。侧面 [contact.py](../../../tests/e2e/d65/contact.py) 的三项距离依次为最小、中位、最大，正值表示间隙。[collar.py](../../../tests/e2e/d65/collar.py) 仅列出月白投影遮住下颌的机位，数组分别为点数、最远遮挡距下颌底的像素数。
