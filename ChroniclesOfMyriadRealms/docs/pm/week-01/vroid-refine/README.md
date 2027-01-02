# D51 · 眉眼与袖手

[离线对照](Review.html)　[本轮 Blender 工程](Daqianlu-Rest.blend)　[上一版](../vroid-study/Review.html)　[早期纯 Blender 试装](../human-kit/Review.html)

## 原因与修订

D50 展示副本按拢袖造型裁掉了女修的两只手，男修则把一只手移到胸前，手掌和袖缘各用一套坐标。D51 改为自然垂手。手指先在两副原始 VRM 骨架上分别弯曲，保留腕上皮肤，再取样成静态网格。衣袖和手共享前臂末端的中心与方向。两腕各有独立朝向，女修宽袖加内衬，男修用窄袖和腕边。

面部在 Blender 里取样两份 VRM 的面部轮廓，结合不同的下颌曲线重新生成卡通头面，五官为独立几何体。女修弧眉、圆颊，男修较宽的下颌和较平的眉。头发主体和手部取自 VRM，衣装沿用 D48 的连肩袖结构。原始模型仍在隐藏的 Original VRM 集合。

## 五轮试制

1. [恢复四只手](rounds/01.png)，检查小眼与唇线。拇指外张过大。
2. [调整拇指、指节、掌背](rounds/02.png)。美术指出男修下颌太平、腕根处有深色空隙。
3. [收窄下颌、加衣褶与袖缘](rounds/03.png)，复核面部与手臂的侧面轮廓。
4. [调整内衬、眼线和发色](rounds/04.png)。QA 复核确认双手外露，指出斜侧手与红带靠近、男修眉眼偏严。
5. [调整红带位置并放平男修眉尾](Pair.png)。复查[袖手](Wrists.png)、[脸部](Eyes.png)、[斜向](Angle.png)、[侧面](Side.png)与[后侧](Back.png)。

## 验证边界

[D12 背景对照](Bailu.png)中间是原画，左右为本轮模型。图为 Blender 静帧。侧面手指与腰饰在投影上接近。原 VRM 的表情、手指与身体动作不能直接驱动当前试装副本。手腕位置检查只覆盖当前静态姿势，未验证拔剑、行走、换装、表情或游戏内遮挡。

打开工程按 F12 渲染。复现时使用 Blender 5.3、[本项目 VRM 扩展](../../../../thirdPartyTool/VRM-Addon-for-Blender/README.md)、D48 脚本与 D50 两份源 VRM。先运行原导入脚本，再在当前目录执行构建和验证。构建会覆盖同名输出，前四轮留作历史对照。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --python-exit-code 2 -P ../vroid-study/capture.py
& $blender -b --python-exit-code 2 -P build.py
& $blender -b --python-exit-code 2 -P verify.py
```

验证脚本在新进程中检查两份原始骨架、贴图、手部顶点相对腕根的分布，并复渲正面至项目的 `.godot/testing/d51/Reopen.png`。渲染日志偶有重复边自动修正及外部缩略图缓存写入警告，工程和图像均已另行回读。
