# D57 · 白芦津实时人物验收

[长时间运行的独立测试方案与工具短测记录](soak.md)

按[项目规则](../../../AGENTS.md)、[D12 场景与人物对照](../../contract.md#美术基准)、[D55 角色方案](../../pm/week-01/character-plan/README.md)和[版本记录](../../pm/week-01/realtime/iterations.md)逐版复查。脚本保存检测结果，人工观察单独写入版本记录。没有场景或截图时，相应项保留待测。

| 版本 | 资产和技术 | 画面与动作 | 证据 |
| --- | --- | --- | --- |
| [R1](r1/README.md) | GLB、场景输入、镜头、八向四招和存档隔离通过 | 颜色转换已修，分束、衣料和独立跑停待改 | [骨架](r1/glb.txt) · [导入](r1/import.txt) · [实键](r1/scene-r1b.txt) · [画面](r1/frames.txt) |
| [R2](r2/README.md) | 双镜头 64 次四招、16 种外观、侧头回正、存档隔离通过 | 近景发色、肤色、脚圈改善，手型、衣纹和独立跑停待改 | [骨架](r2/glb.txt) · [导入](r2/import.txt) · [实键](r2/scene-expanded.txt) · [画面](r2/frames.txt) |
| [R3](r3/README.md) | 73 骨、独立跑步与双镜头通过，起停时剑鞘错位复现 | 跑动、衣摆和马尾可辨，正面急停露剑须修复 | [足底](r3/footing.txt) · [实键](r3/scene.txt) · [轨迹](r3/trace.txt) · [序列](r3/run-frames.txt) |
| [R4](r4/README.md) | 拔收剑、单招、连招、动作边界、锁鞘通过 | 复查急停，R3-01 关闭。右侧开槽可见剑身 | [模型](r4/sword.txt) · [实键](r4/scene.txt) · [轨迹](r4/trace.txt) · [样图](r4/samples.txt) |
| [R5](r5/README.md) | 36 组外观和外观存取通过，暂停期间更换佩饰产生回归 | 鞘盖已覆盖银刃，墨梅、玉佩与香囊可辨 | [外观](r5/outfit.txt) · [暂停复现](r5/freeze.txt) · [序列](r5/wardrobe-frames.txt) |
| [R5.1](r51/README.md) | 暂停往返及恢复 12 帧与未操作对照一致，R5-01 关闭 | 沿用同一模型，未重复采集画面 | [复验](r51/freeze.txt) · [原入口](r51/region.txt) · [短测](r51/short.txt) |
| [R6](r6/README.md) | 自然昼夜、手动预览、场景点位、界面和原入口通过 | 桥灯、檐影及前景遮挡生效，竹叶短时覆盖眼部 | [时辰](r6/light-ui.txt) · [边缘](r6/edges.txt) · [实机](r6/travel.txt) |
| [R7](r7/README.md) | 36 组外观、光照和双镜头通过，双场景退出异常一次，后 11 次未复现 | 双肩和衣袖检查通过，桥面截腰待修 | [退出](r7/outfit.txt) · [对照](r7/trials.csv) · [遮挡](r7/bridge.txt) |
| [R7.1](r71/README.md) | 8 次卸载无监听残留，24 次退出未复现异常 | 桥面截腰关闭，栏柱局部遮挡符合轮廓 | [卸载](r71/unload.txt) · [对照](r71/trials.csv) · [遮挡](r71/bridge.txt) · [30 分钟图形长稳](r71/render.txt) |
| [R8](r8/README.md) | 12 进程、137129 帧间隔及 6826 条进程采样复算通过 | 结论限于此机器单名主角和原场景 | [复算](r8/recompute.txt) · [原始记录](r8/raw.zip) · [工具短测](r8/paced.txt) |
| [R9](r9/README.md) | 暂停相机漂移已修，27 组随动与双版本外观存取通过 | 转身改为 2–5 帧，青衣袖口实机抽查通过 | [转身](r9/Turning.txt) · [档位](r9/levels-strict.txt) · [青衣](r9/jade/engine.log) · [固定步长长稳](r9/paced.txt) · [图形长稳](r9/render.txt) |

## 复测方法

在相同版本的项目根目录运行，Windows、Godot 4.8 .NET、Python 3.14、NumPy 和 Pillow。使用当轮对应构建，避免正在导出资产或重新编译时混用版本。测试代码位于 [tests/e2e/d57](../../../tests/e2e/d57)。每轮对照当时的 GLB、DLL 和截图摘要。

```powershell
python -B tests/e2e/d57/glb.py
./tests/e2e/d57/scene.ps1 -ImportOnly
./tests/e2e/d57/scene.ps1
python -B tests/e2e/d57/frames.py .godot/testing/d57
```

- 第一项独立检查导出文件结构、索引、权重、挂件和动作。第二项通过 Godot 直接加载 GLB，核对导入后的骨骼与关键帧。
- 第三项在新建的 `.godot/testing/d57qa` 子目录中隔离 APPDATA，载入已构建的 Main 场景，向根视口推送按键。拒绝写入日常用户目录。检测骨架投影不依赖录屏。
- 最后一项读取对应版本的原始实机截图。逐张保存摘要，比较同一位置的像素变化，再按原尺寸观察。近景、全景、白天、黄昏、夜晚与室内阴影分开判断。两套发型、衣装、面容与玉佩开关不能改变背景和人物位置。
- 全程保留动作时间、朝向、镜头倍率和输入步骤，优先复查上一轮未解决项。带时间轴的捕获可能跳过玩家输入和过渡，截图不能代替实键。无头逻辑也不能代替真实渲染。
