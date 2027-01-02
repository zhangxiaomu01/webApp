# 白芦津 · 眉眼与衣冠

双击 [Open-D61.cmd](Open-D61.cmd) 打开 [Human-D61.blend](../../../assets/HumanWardrobe/Human-D61.blend)。启动器使用 Windows 默认位置的 Blender 5.3。若安装在其他位置，把环境变量 `BLENDER_EXE` 设为 `blender.exe` 的完整路径。

在三维视图按 **N** 可以开关右侧面板，选择 **大千录**。启动器只为本次会话加载 [D61 面板](panel_d61.py)，关闭文件自动执行，不安装插件。原母版内嵌的“衣冠面板”属于旧版，请用此处的入口打开新版。

## 如何比较

1. 点 **正脸**，依次选择 **清和、英气、温柔、沉静**。点 **原作眉眼** 只还原眉眼，其余搭配保持不变。
2. 在 **性别** 切换女修或男修。点 **斜面** 或 **白芦津 · 38°** 观察侧影和俯视效果。**原作女修** 和 **原作男修** 会连同衣服、发型、身材与挂件一起还原。另有六套原作组合在 **衣装与挂件** 中。
3. 在 **随机搭配** 输入种子，点 **按种子搭配** 可重复同一组，点 **换一组** 递增种子。未锁定的眉眼只从四款新样式中抽取。性别锁与眉眼锁各自生效，也能锁住原作眉眼。手选和一键还原不受锁影响。
4. 展开 **检视动作**，可边播动作边换装。切回 **抱手待机** 可回到首帧。需要保留自己的搭配时请用 **另存为**。

面板沿用[衣装、配件、发型和体型操作](../wardrobe.md)，使用原作男女脸。面板不提供旧的六种可调脸、十二种眼型、五官滑杆和旧试搭人物。工程中仍然保留旧数据，直接修改骨架底层自定义属性会绕过面板约束。

## 复核

从项目根目录运行。脚本在独立后台进程内操作，不保存工程。它检查面板按钮、两种性别各五种眉眼的求值网格、六套原作还原、24 组种子、12 次锁定随机和十个动作。成功时显示 `D61 PASS evaluated mesh`。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 assets/HumanWardrobe/Human-D61.blend --python docs/tech/d61/panel_d61.py --python docs/tech/d61/verify_d61.py
```

`Human["FaceType"]` 在面板中固定为 0，`Human["D61Look"]` 按 0 原作、1 清和、2 英气、3 温柔、4 沉静排列。面板从 [共享脚本](../../../assets/HumanWardrobe/appearance/panel.py) 读取原操作，仅在本次进程内替换部件目录与主面板。移动工程时请保留目录结构。
