# D69 白芦津发色与肤色试色复核

R2 通过。Godot 4.8 .NET 程序 9E45BFDD、D67 模型 36C6D0F6、分色表 A4B5467D。检查采用独立副本，无头运行两次。视觉对照使用 PM 提供的原始渲染，未另开窗口或操控现有试玩。

## 实测

- [母版与模型](mask-final.json)　89 个网格、1,015,178 个三角面。对照 Blender 母版 3C56894F 的材质和两档实际变发色结果，分区无误。实际导入 Godot 后逐网格复算全部 545,657 个顶点，保留区 255,202，皮肤 109,796，发 148,963，虹膜 18,304，眉 13,392。眉毛随发色调整，浅发眉色有单独的增益，虹膜保持。包括采药、渡川的露肤区域。
- [实机逻辑](audit1.json)　两轮各 54,826 项断言，含 7,219 次可见部件材质读取。试色盘全 30 搭配、H/K 回绕、C/Esc、单人原色、U、街上与合影 O 来回、跟随与离屏重用、R/B 返种均通过。暂停下骨骼姿态不变。1701、1702 各 64 人身份与造型逐一匹配 D67。手调 19 号后重访全部居民，只有目标改变。主角选择跨种子保留。隔离用户目录无 JSON 存档。两次结果 SHA‑256 同为 EE2359672FC2AF0701D3A3F1C87DB1B197EFB16CE5AB5C60D0CC75E820A79137，见[首次日志](audit1.log)、[重开日志](audit2.log)与[程序清单](manifest.json)。
- [三人正背面 180 图](photos.json)　各人的透明度轮廓始终一致。同时改发肤时，在单项改色都不影响的像素上，通道误差不超过 1。两名居民恢复原色后对照 D67 四图，仅 19 号背面 10 像素 RGB 差 1。白衣女修的背部皮肤大多受衣发遮蔽，背面仅 26 张逐字节不同，选肤色建议看正面。三人正面各 30 张均可区分文件内容，感知差距随色对和光照变化。
- [种子 1702 背影](../../pm/week-01/tints/Backs.png)　顾棠松与白如风同 H12、W10，原色时外观一致。采用绛褐原肤与烟灰赭铜后，发髻、长辫及小腿明暗可分。按 280×462 原图任一通道差值大于 12 统计，原色 0 像素，仅换发 11,907，仅换肤 1,378，合计 13,285。结论限于本组日光待机参考，无法据此保证远视距及夜间所有搭配都能认人。

## 复跑

在工程目录执行，要求已有 R2 独立构建。运行名和掩码输出路径须为未用过的新路径。

```powershell
.\tests\e2e\d69\run.ps1 -Run check02 -Repeats 2
python tests/e2e/d69/observations.py .godot/testing/d69qa/check02
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P tests/e2e/d69/masks.py -- assets/HumanWardrobe/Human-D67.blend assets/HumanCrowd/Human.glb docs/art/d69/masks.json .godot/testing/d69qa/mask-check02.json
```

