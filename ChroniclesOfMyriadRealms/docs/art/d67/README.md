# D67 白芦津居民换装

[正面](r1/front.png) · [斜侧](r1/angle.png) · [背面](r1/back.png) · [原始取景与锁定项](r1/shots.json)

## R1 对照方法

同为 F01 圆润女修，清和眉眼、月白衣、标准体格、抱手待机第 0 帧。保持人物和光照不动，将正交相机移至正面俯 20°、右侧 55° 俯 16°、背面俯 15°。每组 20 张 400 × 544 原始图，位于相应图名的同名子目录，例如 [H20 斜侧](r1/angle/H20.png)。三张编号卡片分别缩排成 1492 × 1890。以上为 Blender 离线造型检查，游戏灯光、目光补偿和运动中的发梢由主程序实机检查。

| 轮次 | 造型与用途 |
| --- | --- |
| [base](base/front.png) | D65 继承 D59 的 20 款，确认旧版已有全套基础造型。 |
| [preview](preview/front.png) | 手工修改额发分区、发尾、头饰、随动权重的试装。 |
| [r1](r1/front.png) | 加大双高束发梢分距，增高螺髻，前移双垂辫，调整侧花与金扣位置。保留 H01、H07，所有款式共用 D65 骨架。 |

| 编号 | 发型 | 正面和转身识别要点 |
| --- | --- | --- |
| H01–03 | 玉簪披发、中分直披、侧分披肩 | 保留原玉簪女修。中分提高额际、长发齐腰，侧分止于肩下，三分区承接发梢。 |
| H04–06 | 半束高髻、低束散发、云鬓侧披 | 顶髻侧花与吊坠、鬓花与颈后横簪、落在单侧肩头的发束。 |
| H07–09 | 高马尾、低马尾、短束冲天 | 原红绦金冠、青额带玉扣、金红束环与上挑五绺。 |
| H10–12 | 双高束、双低束、节束长尾 | 双高束分绺长短错落，双低束耳后起，节束从后颈沿中线分段。 |
| H13–15 | 道髻、低盘髻、双环髻 | 延用 D65 的露额无簪方向。低盘髻以斜分长额发与侧饰相认，双环髻配短珠坠。 |
| H16–18 | 飞天髻、偏云髻、螺髻 | 高环镂空、偏盘与一侧垂鬓、逐级上收的螺纹髻与簪花。 |
| H19–20 | 单长辫、双垂辫 | 单辫斜额、鬓边金扣、辫身在背，双辫分垂到交领两侧。 |

## 运行时装配

[可编辑母版](../../../assets/HumanWardrobe/Human-D67.blend)由[造型脚本](../../../assets/HumanWardrobe/D67.py)读取本项目 D65，并复用本项目 D59 的发型构件生成。D65 不回写。导出使用[独立脚本](../../../assets/HumanCrowd/export.py)，结果为 [Human.glb](../../../assets/HumanCrowd/Human.glb) 和[机器可读清单](../../../assets/HumanCrowd/receipt.json)。目录含 `.gdignore`，供项目运行时直接读文件。

- 使用一副 Human 骨架，74 关节，沿用原模型单位和脚底中心。每件一个材质面，颜色来自 Palette 对应的 COLOR_0。各件 UV、关节名、三角形数、静置顶点校验值见清单的 `parts`。
- 共 89 个网格，先隐藏全部，再按下表选件。库存总计 1,015,178 个三角形。每名居民只需实例化或显示选定组合。基础脸、发、衣可组成 10,400 种外观，未计颜色与挂件。
- Blender 保留 FaceType=0、D65Face=1…7（男款上限 6）、D61Look=1…4 的可编辑选择。所有 52 个导出头都取各自的 D65 面形加 D61 新眉眼，不使用两项的第 0 档。
- 本母版将额发与簪饰并入每款发型，Fringe 和 Hairpin 保持为 0。旧版面板文字和多余的定制选项未作为 NPC 接口。H21–24、斗笠、兜帽、面巾、箭袋、药袋以及 Blender 的体型、调色与碰撞修形驱动不随本次 GLB 导出。发梢蒙皮保留，运行时惯性由 HumanRig 负责。
- 原动作烘焙为 60 Hz。Idle、Walk 各 52 帧间隔，Run 36，Draw 21，Cut 72，Rise 69，Thrust 60，Sweep 76，Return 30。首帧均为 0，保留结束关键帧。

| 类别 | 清单名称 | 选择规则 |
| --- | --- | --- |
| 脸与眉眼 | F01L1…F07L4、M01L1…M06L4 | 选 1，L1 清和、L2 英气、L3 温柔、L4 沉静 |
| 发 | Hair01…Hair20 | 选 1，数字与 H 编号相同 |
| 衣 | RobeWhite、RobeJade、RobePlum、RobeWind、RobeNight、RobePine、RobeHerb、RobeRain、RobeGuard、RobeFerry | 按 W01–W10 顺序选 1 |
| 身 | Body、BodyFerry | 仅 W10 换用 BodyFerry，含渡川围腰下方的局部让位 |
| 男修领肩 | MaleBinding | 仅男修且身着 W01、W02 或 W03 |
| 腰饰 | Pendant、Sachet | 二选一或无 |
| 剑鞘 | Sword、Scabbard | 按角色装配 |

## 自检与复建

R1 对照初始 D65 导出的 88 件样本，52 个头、十衣、原身体与五件附件的静置顶点校验值一致，H01 与 H07 仍为原版。九动作共 1,998 条通道的时间与变换数据逐项一致。W10 的 BodyFerry 与普通 Body 坐标不同。原图中双垂辫的发尾贴近袖面，侧披贴近交领，动作极值与俯视遮挡另看 QA 证据。已查看程序组 1440 × 840 白芦津街景及居民合影，H05 鬓花、H08 额带、H10 分束、H14 与 H18 簪饰、H19 斜扣和 H20 垂辫在原尺寸可辨。H02、H03、H11 在纯正面小图接近，转身后主要依靠长度和束数辨认。H14 与 H19 从正面看也接近，背面分别是盘髻与长辫。

另用 QA 的骨骼采样器检查 H20 搭 W01。俯角 38°、正面与左右各 45° 下，抱手第 0 帧存在辫尾与袖面的局部重叠。对位于身前、低于肩部的发束顶点向相机发射射线，左右两束分别有 93%–97% 的采样点未被衣网格挡住。Walk 第 13 帧、Run 第 8 帧及第 26 帧在以上三个朝向没有检测到这两件网格相交。该抽查没有覆盖所有动作帧或运行时附加的惯性。

| R1 文件 | SHA-256 |
| --- | --- |
| 输入 Human-D65.blend | `4F29097208ABF1B1D2F388082ED82A9AB296BCC49E0013950D5E979BC9D96298` |
| 母版 Human-D67.blend | `3C56894F5AC3BB8D20F3285843E4700F5FC6A9C3D500E75E3C3F3C6995BD198D` |
| 导出 Human.glb，35,586,504 字节 | `36C6D0F676D34E8DB12EAB7EB551D9F2F5EC56FFB9445B499EBE884E8B4F2228` |

在工程根目录的工作副本使用 Blender 5.3，前两步会更新工作副本中的 D67 母版和 GLB。仅重拍对照时执行后两步，并选用未占用的目录名。拼图脚本使用 Pillow 及 Windows 微软雅黑。

```powershell
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python assets/HumanWardrobe/D67.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python assets/HumanCrowd/export.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python docs/art/d67/shots.py -- review
python docs/art/d67/sheets.py review
```
