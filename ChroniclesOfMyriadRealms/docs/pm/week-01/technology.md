# 大千录 · 引擎与美术工具评估

第一次周会补充材料，2027-01-01。[回到会议纪要](minutes.md)。以下为 PM 的桌面优先假设与验证建议，尚未批准选型，也没有实测跑分。

## 选型看两个问题

第一，是否必须在浏览器直接打开正式版。第二，角色换装后，是否要在运行时连续改变姿势、瞄准方向和衣袖形变。前者影响引擎与语言，后者影响美术工具成本。建筑数量与 NPC 总人口本身都不能决定这两项。

| 候选 | 最适合的情况 | 在《大千录》里要付出的代价 |
| --- | --- | --- |
| Godot 4.8 .NET + C# | Windows 单机优先。世界模拟可拆成普通 .NET 库，无画面也能回归十年历史 | 多一套 SDK，当前无法直接导出 Web。跨引擎边界要批量传数据，避免每人每帧逐项查询 |
| Godot 标准版 + GDScript | 想保留 Godot 的场景和动画编辑体验，同时要求网页试玩 | 要在浏览器实测闭关长任务、存档与内存。Web 多线程涉及站点响应头和跨源隔离 |
| TypeScript + 2D 渲染库 + Worker | 浏览器是主要交付渠道，已有 Web 工程经验 | 需自行衔接地图、动作预览、碰撞、资源热更新与存档工具。已有网页项目可提供经验，独立立项仍需重新组织内容 |
| Unity + C# + 2D Animation | 团队熟悉 Unity，或很依赖它的骨骼权重编辑与换装流程 | 需验证换装资源的骨骼一致性，引入另一套包、编辑器与构建流程。建议以实际绑定工时决定是否切换 |

依据来自 [Godot .NET 配置](https://docs.godotengine.org/en/stable/tutorials/scripting/c_sharp/c_sharp_basics.html)、[Web 导出限制](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html)、[Unity 蒙皮编辑器](https://docs.unity3d.com/Packages/com.unity.2d.animation@10.0/manual/SkinningEditor.html)和[换装要求](https://docs.unity3d.com/Packages/com.unity.2d.animation@10.0/manual/SpriteSwapIntro.html)。选型前按锁定版本再核对。

## 桌面路线如何拆分

- **世界模拟**由独立 C# 库维护日期、人物、家庭、宗门、物资、战争、地形差量和未决事件。按世界种子、规则版本与玩家操作重演。远方 NPC 逐人保留身份，按事件更新。无画面模式独立测十年推演。
- **可见世界**由 Godot 处理输入、镜头、邻近角色、音效、特效与 UI。模拟端传入变化清单，主线程再更新场景。不要让后台线程直接修改活动场景树。[Godot 线程安全说明](https://docs.godotengine.org/en/stable/tutorials/performance/thread_safe_apis.html)
- **地图**按界域、区块、Z 高度和格坐标保存。用多层 [TileMapLayer](https://docs.godotengine.org/en/stable/classes/class_tilemaplayer.html) 显示当前区域的地表、道路和屋顶。高度、通行、水流、承重与毁损由世界数据判定。桥毁后先改可通行性，再刷新画面与路径。

## 大规模美术的四条生产路径

### 建筑与城镇

先做一套江南建筑构件。每件记录占地、贴合边、门朝向、遮挡、碰撞、材质、耐久和破坏替换件。规则先定水系和路网，再分地块、拼房屋、检查门能否走到街上。用同一套墙、瓦、门窗和装饰组合民居、仓库、药铺。保存组合编号与后来损伤，避免重载后换房。Blender 可批量输出统一角度的结构底稿，像素层再校正接缝与轮廓。

### 万人立绘

用独立外观种子选兼容的脸型、眉眼、发式、肤色、年龄层和衣饰。地图人偶与对话立绘共用这份外观描述。首次见面才合成并缓存，换装、衰老时只更新相关层。固定眉眼锚点和发冠遮挡顺序，制作幼年到暮年的同人对照。独有剧情人物可补画专属立绘。用 [Krita 图层与蒙版](https://docs.krita.org/en/user_manual/layers_and_masks.html) 或已有绘图软件整理源件，Python 检查尺寸、命名和组合冲突。

### 带绑定的 2D 角色

先在 [Godot Skeleton2D / Bone2D](https://docs.godotengine.org/en/stable/classes/class_skeleton2d.html) 上绑定拆件，头、躯干、前后臂、腿、发束和衣摆分层，手腕设武器挂点。按体型共用骨架，背面补画，左右手持剑避免简单镜像。验证收剑、蓄力、受击和换装时的穿插。

另一条路线是在 Blender 给简模绑定动作，从固定相机批量渲染八向帧，再手修剑尖和衣摆。能复用动作和相机，但换装组合会放大图集体积。优先分层输出身体、衣物与装备，控制组合数。[Blender 批处理参数](https://docs.blender.org/manual/en/3.6/advanced/command_line/arguments.html)

### 实时与烘焙混用

近景主角和重点对手可保留实时骨骼。普通居民复用烘焙帧，远处居民只走模拟。两种显示方式共用动作名、落脚点、命中时刻和装备挂点。小尺寸骨骼旋转容易产生像素抖动，烘焙帧则占用图集。两者以实际游戏缩放下的录像和内存对比取舍。

[Aseprite 命令行](https://www.aseprite.org/docs/cli/)适合集中修帧后批量输出图集和元数据。只有频繁遇到复杂衣袖变形、换装或混合动画的返工，才建议试用 Spine。先核对 [spine-godot 的运行时版本与 C# 支持](https://esotericsoftware.com/spine-godot)，用一套样本跑通编辑、导出和打包，再决定是否采购。

## 当前电脑与准备清单

2027-01-01 制作人确认已安装两项工具。PM 核对了本机文件版本及项目目录所选 SDK。

| 用途 | 本机路径 |
| --- | --- |
| Godot 4.8 .NET 编辑器 | `D:\Software\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64.exe` |
| Godot 4.8 .NET 控制台 | `D:\Software\Godot_v4.8-stable_mono_win64\Godot_v4.8-stable_mono_win64_console.exe` |
| .NET 命令行 | `C:\Program Files\dotnet\dotnet.exe` |

两个 Godot 文件的产品版本均为 `4.8.stable.mono.official`。项目目录执行 `dotnet --version` 返回 `10.0.405`，另保留 SDK 9.0.307。尚未启动编辑器、编译项目或验证导出模板。

本机另有 Blender 5.3、Python、Node.js 和 Visual Studio 2022。常用路径和安装记录未发现 Krita、Aseprite 或 Spine，仍可能有便携版。

## 正式投入前的小样

| 验证 | 同条件比较 | 记录 |
| --- | --- | --- |
| 建筑 | 同种生成一条街，断桥、拆一间仓库、存读档 | 门路连通、瓦片接缝、废墟与库存是否一致 |
| 立绘 | 100 名居民，四个年龄阶段，重载和换装 | 同人辨识、重复脸、穿帮、生成时间与缓存 |
| 动作 | 同一剑修、两套服装、八方向，原生骨骼对烘焙帧 | 实际尺寸看脚滑、剑尖、遮挡和命中，比较新增一件衣服的工时及图集大小 |
| 规模 | 一万人无画面推演十年，另测百人近景交战 | 同机记录快进耗时、内存峰值、帧耗时第 95 百分位、读档后一致性 |

优先保留能让新增衣服、建筑和年龄阶段复用既有成果的方案。若模拟达标而百人同屏掉帧，先查动画和绘制。若无画面快进也慢，先查事件数量、路径更新和存档写入。
