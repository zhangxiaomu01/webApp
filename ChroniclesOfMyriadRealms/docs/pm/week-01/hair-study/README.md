# 白衣女修 · 发型和衣缘对照

[三版正面](Compare.png) · [斜侧](Angle.png) · [后侧](Back.png) · [丹房近景](Bailu.png) · [小尺寸](Small.png) · [Blender 对照工程](Three-Studies.blend)

从左往右为 A、B、C。丹房最右为 D12 原画，场景仅作尺度对照。

| 版本 | 固定项 | 变化 |
| --- | --- | --- |
| A | D51 女修的脸、手、动作、背剑、镜头 | 现用 VRoid 刘海、披发和 Blender 发髻、横簪 |
| B | 与 A 相同 | 用 D48 建模函数制作发顶、分束额发、鬓角和后发，按现有头围调整 |
| C | 与 B 相同 | 加宽交领，增加袖缘细线、腰结、衣襟搭片及下摆枝叶 |

[《无径之林》Steam 选角与桃林战斗截图](https://store.steampowered.com/app/1726130/Pathless_Woods/)用于比较远近镜头下能保留哪些信息。参考交领、束腰、袖缘的分区，继续以白芦津定稿为画风基准。没有引入外部游戏模型，也无法仅凭截图确定其骨骼或制作工具。

**PM 建议，待制作人审阅**　优先试 B 的头发与衣装。近景可保留 C 的双层领口和袖缘。下摆小纹样与腰结在约 64 像素下贡献很小。发型和服装在 Blender 维护，VRoid 作为已有模型与手部姿势参考来源。是否完全替换底模，等共用骨架与换装动作验证再定。

## 验证范围

[Bai.blend](Bai.blend) 是 B 的独立静态网格。手部来自 D51 摆过指骨姿势的 VRoid 网格，脸部沿用按源脸取样后重建的 D51 卡通头面，未测试独立制作人体骨架或复用动画。此文件不包含可摆动的骨架。D50 和 D51 文件保留不动。

Blender 5.3 下可用以下命令。第一步从 D48 脚本、D51 试装工程、D12 背景重新生成同名对照文件。第二步只需 Bai.blend 和 verify.py。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python-exit-code 2 -P compare.py
& $blender -b --factory-startup --python-exit-code 2 -P verify.py
```

复核结果　独立进程使用 Blender 5.3 出厂配置，未加载 VRM 扩展。B 版检查通过，外部关联库、使用中的文件贴图与骨架均为零。保留左右腕部，已[重新渲染](Bai.png)。对照工程保存时外部缩略图缓存写入失败，工程本身可重开。
