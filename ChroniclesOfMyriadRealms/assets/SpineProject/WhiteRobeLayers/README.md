# 大千录 · 白衣行者分层试作

[同步回放](Review.html)默认半速，打开后用方向键逐帧，空格播放或暂停。下方可展开手模、日常动作和换装对照。请一并保留 preview 文件夹。

## 在 Spine 中查看

用 Spine 4.3.26 打开 [WhiteRobe-Rig.spine](WhiteRobe-Rig.spine)，保留同级 images 目录。先在皮肤树激活 **ivory** 或 **indigo** 中的一套。若未选衣装皮肤，上衣与下摆可能不显示。切到动画模式，按下表选动作。衣装颜色可以与武器任意搭配，试作中袖子共用。

| 动作 | 观察位置 | 预览 |
| --- | --- | --- |
| 01-breath | 肩颈、眨眼、发尾、玉坠与绶带 | [调息](preview/01-breath.gif) |
| 02-bow | 俯身、闭眼和回正 | [行礼](preview/02-bow.gif) |
| 03-jian | 右手握剑，左手空置。第 19、31、51 帧 | [白衣](preview/03-jian.gif) · [靛青](preview/07-blue.gif) · [手部](preview/03-jian-zoom.gif) |
| 04-greatsword | 左手在护手附近，右手在后。第 32、47、64 帧 | [靛青](preview/04-greatsword.gif) · [白衣](preview/08-white.gif) · [手部](preview/04-greatsword-zoom.gif) |
| 05-spear | 左手前托、右手后握。第 21、32、52 帧 | [全身](preview/05-spear.gif) · [手部](preview/05-spear-zoom.gif) |
| 06-walk | 原地步态，未接地图移动 | [行走](preview/06-walk.gif) |

## 如何调整

1. [人物原件](Character.psd)有 14 层，[装备原件](Equipment.psd)有 5 层。两份 PSD 以分件排布保留原始精度。旧握拳图层 grip 未参与最终持械动作。若要直接修持剑站姿，用[组装稿](WhiteRobe-Pose.psd)，它按 Spine 单手剑起势逐插槽渲染，有 17 个可见层。修改 PSD 后需要同步导出 PNG。
2. [Blender 握柄模型](HandStudy/GripStudy.blend)可从不同方向检查拇指和指节。近侧为右手，远侧为左手。[正交侧视](HandStudy/GripSide.png)与[上方观察](HandStudy/GripTop.png)共用测试杆。手型按固定视角输出掌层 Palm 和前景 Wrap。远侧掌层、武器 held、前景手指 finger-lock、近侧手和袖口按深度分别绘制。手指没有单独的实时关节。
3. 主握点 main-grip 带动 weapon，副握点 support-grip 位于武器局部坐标系。双手剑握距 68，长枪 105，单位为工程像素。单手剑主握点接近侧右手，双手武器主握点接远侧左手。更换武器类别时应连同手型、握距和对应动作一起切换。背鞘、佩剑、玉佩、绶带使用独立插槽。衣装通过皮肤切换上衣与下摆。
4. [JSON 快照](WhiteRobeLayers.json)来自最终 .spine 回读。骨架有 36 根骨骼、23 个插槽，手臂关节解算已写成可编辑关键帧，未设置实时 IK 约束。新增动作时要检查袖口、手腕和握柄的交叠。

## 验证范围

原生渲染六段动作，每秒 30 帧，含重复末帧共 450 张。检查每半帧的权重和三角形方向，未检出翻面。手腕骨端至预定握点偏移位置的距离最高约 0.76 工程像素，此值不能衡量透视和遮挡是否自然。逐段预览移除重复末帧，动图加纸色底，手部动图为半速，离线播放器使用同帧的全身及裁切近景。前后姿势为各段自己的循环，未验证战斗动作之间的连续过渡、多朝向和游戏内换装。
