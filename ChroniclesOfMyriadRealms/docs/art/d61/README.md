# D61 原版脸眉眼对照

[原版六人](../../pm/week-01/realtime/people.png) · [白芦津全景](../../pm/week-01/figures/bailu-settlement.png) · [丹房](../../pm/week-01/figures/bailu-alchemy.png)

在 [独立母版](../../../assets/HumanWardrobe/Human-D61.blend) 中选中 Human，设 FaceType 为 0。Face 为 0 时用 FaceF，为 1 时用 FaceM。D61Look 默认 1，男女共用。可在物体自定义属性里切换。如果面板切到其他脸型，先恢复 FaceType 为 0。

| D61Look | 气质 | 眉与上眼睑 | 女修 | 男修 |
| --- | --- | --- | --- | --- |
| 0 | 原版 | 直接使用原网格基形 | [女](F0.png) | [男](M0.png) |
| 1 | 清和 | 浅弧眉，眼尾接近平齐 | [女](F1.png) | [男](M1.png) |
| 2 | 英气 | 眉峰向外抬，内眼角稍低 | [女](F2.png) | [男](M2.png) |
| 3 | 温柔 | 眉头稍高，眉梢与眼尾向下 | [女](F3.png) | [男](M3.png) |
| 4 | 沉静 | 平直眉，眼睑弧度小 | [女](F4.png) | [男](M4.png) |

正面图使用 H13 露额、无簪，月白，Idle 第 0 帧。镜头为 Blender 正交正视，便于看清眉眼。四种新款基于同一性别的同一双眼，深色小椭圆沿着原面部起伏，保留一条暖色虹膜月牙和一个小高光，没有新加眼白和下眼线。沿用原网格的材质、染色分区、脸型、头身和动作。FaceF 保留 4,274 顶点，FaceM 保留 3,478 顶点。相对于 0 档，新款眼底均变窄，男修眼底略增高。

[60° 男修原版](angles/M0-60.png)与[英气](angles/M2-60.png)可比较眉头和高光位置。[85° 女修原版](angles/F0-85.png)与[清和](angles/F1-85.png)可核对光斑是否悬空。接近纯侧面时，原鼻尖与唇部仍离面颊略有间距，本次只调整眉眼。另有俯角 38°、方位 25° 的[清和](angles/F1-25.png)和[英气](angles/M2-25.png)。

## 重建与复核

使用 Blender 5.3，在项目根目录依次执行下列命令。第一行会覆盖同名的 D61 副本，后两条渲染命令会刷新本目录的对照图。若自行修改了副本，请先另存。

```powershell
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python assets/HumanWardrobe/D61.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python docs/art/d61/verify.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python docs/art/d61/render.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python docs/art/d61/angles.py
```

[构建脚本](../../../assets/HumanWardrobe/D61.py)从同目录 Human.blend 读取网格，只向 FaceF 和 FaceM 添加形态键及其驱动，并给骨架添加选择属性。制作时的原母版 SHA-256 前八位为 `79B8EEB5`，本轮评审副本为 `2AB68AB9`。Blender 重新保存后文件哈希可能不同。可在核验命令末尾附加 `-- 新副本路径`，检查十种选择的求值后顶点坐标是否与本轮副本一致。
