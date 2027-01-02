# D61 · 原作脸和四种眉眼独立验收

**第二版通过。** 原作档可以完整恢复。清和、英气、温柔、沉静保留同一性别的脸型和小瞳，仅眉毛和上眼睑随档位改变。第一版眼底的独立橙色块已收成细弧。近景和侧面未见眉毛悬空、瞳孔脱离或额外眼线。普通街景仍须依靠发型和服饰区分人物。

## 版本与依据

- 2027 年 1 月 2 日北京时间 16:24，Windows，Blender 5.3.0 后台，禁用自动脚本，显式载入[D61 面板](../../tech/d61/panel_d61.py)。[受测母版](../../../assets/HumanWardrobe/Human-D61.blend) SHA-256 为 2AB68AB9291DFCCD6A89E925EA4D806C71A76AD5E9CD52C4647CC107037EEB52。[旧母版](../../../assets/HumanWardrobe/Human.blend) 为 79B8EEB5。
- 对照 D12 [白芦津](../../pm/week-01/figures/bailu-settlement.png)、[丹房](../../pm/week-01/figures/bailu-alchemy.png)和 D60 [六人原型](../../pm/week-01/realtime/people.png)。[第一轮报告](r1.md)保留 1C742AE5 的原始判断。
- [模型与操作结果](r2.json)、[70 张实机预拍与 10 张美术近照](r2-plates.json)、[两版差异](r2-delta.json)和[第二版留存帧](r2-views/)。实机图由 PM 采集，QA 单独计算像素差并看图，未另启 Godot。

## 通过项

| 预期 | 实测 |
| --- | --- |
| 原作男女可恢复 | 先切第 4 档，再恢复男女各三衣装。抱手待机第 0 帧可见部件及世界坐标逐字节相同。脸部拓扑、材质分配与 Palette 颜色不变。首版与第二版的 14 张原作档实机图文件哈希逐一相同 |
| 只改眉眼，四档共用小瞳 | 按 0、4、2、1、3、1、3、0 跳选。女脸 2,718 点、男脸 2,014 点在眉眼之外最大位移均为 0。新四档每种性别内，女 1,100、男 880 个眼底、虹膜、瞳和高光顶点分别恒定，眉毛和上睑各有四种不同几何 |
| 换性别保留眉眼，恢复眉眼保留衣发 | 15 次性别选择，始终显示正确脸，FaceType 为 0。H13、W09 单独切回原作眉眼后两件均保留 |
| 个别锁、双锁、解锁和重复种子 | 138 次随机搭配均按预期，原作 0 也能锁定。六个旧部件与越界值被拒绝，旧面板与旧试搭未注册 |

## 画面复测

近照对照 [女修首版](r1-views/F1.png) → [第二版](r2-views/F1.png)、[男修首版](r1-views/M1.png) → [第二版](r2-views/M1.png)。虹膜下色块的几何包围高度从 0.020 降至约 0.01065，黑瞳更连贯。男女原始部件数量不同，四档内共用眼形的结论分别按性别验证。

以下数字是两张 206 × 212 实机图中，任一 RGB 通道差值至少为 16 的像素数。只用来定位改动，未作玩家辨识率推断。

| 比较 | 女修首版 → 第二版 | 男修首版 → 第二版 |
| --- | ---: | ---: |
| 正面清和与温柔 | 31 → 35 | 41 → 38 |
| 斜面清和与温柔 | 19 → 23 | 26 → 34 |
| 侧面清和与温柔 | 6 → 9 | 15 → 19 |

- 正面见女修[清和](r2-views/front-0-1.png)、[英气](r2-views/front-0-2.png)、[温柔](r2-views/front-0-3.png)、[沉静](r2-views/front-0-4.png)。眉头倾斜的英气最直观，清和与温柔仍接近。男修[清和](r2-views/front-1-1.png)和[温柔](r2-views/front-1-3.png)在正面这项统计略降。
- 侧面见女修[清和](r2-views/side-0-1.png)、[温柔](r2-views/side-0-3.png)，男修[清和](r2-views/side-1-1.png)、[温柔](r2-views/side-1-3.png)。近侧眼睛保持贴面，远侧眉眼没有穿出脸部外沿。女修额发遮住部分眉尾。
- 街景中最接近的两档为温柔与沉静。[女修温柔](r2-views/street-0-3.png)与[沉静](r2-views/street-0-4.png)仅 2 像素达到该阈值，[男修温柔](r2-views/street-1-3.png)与[沉静](r2-views/street-1-4.png)仅 1 像素。普通视距不宜单凭表情认人。

## 未执行项和复现

本轮无阻塞。未操作桌面鼠标，未验证另存后重开、引擎实时换脸或全部发型与表情组合。测量[检查器](check.py)与[图像脚本](plate_metrics.py)从项目根运行，使用新的输出文件名。图像脚本需保留对应版的 PM 临时截图和美术近照。

~~~powershell
$exe='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
& $exe -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P docs/qa/d61/check.py -- --output docs/qa/d61/repeat-r2.json
python -B docs/qa/d61/plate_metrics.py repeat-r2-plates.json
~~~
