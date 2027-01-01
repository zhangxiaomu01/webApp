# 《大千录》人族美术调研　|　带骨骼角色与批量制作

> [D36](minutes.md#d36) 已退回第三版。本文保留作历史记录。后续以[人物画面复核](character-direction.md)为准。

2027-01-01 · PM 调研建议 · [会议记录](minutes.md#d35) · [试样与询价清单](human-rig-sample.md) · [第三版骨架](../../tech/humans.md)

## 给制作人的建议

**先定一名原创人族的分层母版，再让不同体型、衣装和职业复用它。** 优先花钱解决正、侧、背三个视图的一致性。工具先试免费方案，确实需要专业动画外包或复杂换装时再评估 Spine Pro。先保留白芦津的城镇表现和现有存档。

在本次检索范围内，尚未核实到同时满足 **仙侠画风、俯视四向、可编辑骨骼、独立换装、适合本作商用、Godot 4.8 .NET 已实测** 的成套商品。商店页能确认文件清单或功能声明，无法替代实际看动画。下列软件均未新装，付费包未购买或解包。价格是查询时页面展示的美元数，可能变动。许可判断以实际购买渠道、版本和书面条款为准。

| 现在要解决的问题 | 优先看哪一项 | 决定是否继续的依据 |
|---|---|---|
| 看成熟的换装逻辑 | [Spine Mix and Match](https://esotericsoftware.com/spine-examples-mix-and-match) 和 [Spine 官方 Godot 示例说明](https://esotericsoftware.com/spine-godot)中的 `03-mix-and-match` | 看怎样组合多个外观部件，裙装独有的骨骼怎样随换装启用。示例美术只用于理解机制 |
| 批量给分层原画绑骨、复用动作 | [Rigby2D AutoRig](https://rigby2d.com/docs/autorig.html) | 先测第二套衣服和第二种体型，看是否能保留第一套的动作与握点 |
| 尽可能少改 Godot 工程 | [pinkcel 导出原生场景](https://pinkcel.com/godot-2d-animation.html) 或直接用 [Godot 原生蒙皮](https://docs.godotengine.org/en/stable/tutorials/animation/2d_skeletons.html) | 能否保持 29 个关节的语义和现有职业、预览、存档行为 |
| 找可以付费评估的带绑骨成品 | [LAYERLAB Fantasy Character](https://layerlab.io/products/2d-art-maker-fantasy-character) | 先确认背面、战斗内容授权与实际清晰度。只推荐列入比选 |

## 为什么付费部件也可能变形

[第三版分片说明](../../art/human/README.md)中的 14 张主图集共有 64 款部件。游戏使用正面、右侧和背面三套图，向左镜像。主角与本地 64 名居民已有骨架。远方万人只需保存或推导外观参数，无需一万份独立工程。

我复查了[下袖取图矩形](../../../assets/human/forearm.json)和`实际绘制代码`。正面束袖取图 114 × 236，广袖 217 × 245，两者都画成 14 × 身宽系数、纵高 19。将身宽系数归一到 1，绘制宽高比除以原矩形宽高比分别为 **1.53 和 0.83**。前者相对变宽，后者相对变窄。这里测的是取图矩形，含透明边距，不能直接等同于肉眼看到的变形量。

因此，首件试样要保留部件原始画布坐标、裁切偏移、关节锚点和部件独立尺寸。袖口用肘与腕对齐，广袖下垂部分另外绘制或蒙皮。身材调整驱动关节位置，衣料按裁片保留轮廓。这个绘制问题可以独立于采购解决。

## 现成资产能买到什么

| 资产与入口 | 页面能确认 | 对白芦津的限制 |
|---|---|---|
| [LAYERLAB · 2D Art Maker – Fantasy Character](https://layerlab.io/products/2d-art-maker-fantasy-character) | 页面显示 $30，划线价 $49.99。470 多个部件，含预设、换装界面、待机、跑走、三种攻击、受击和死亡。列出 Spine 源文件、Godot ZIP 和 Unity 包。网格编辑需要 Pro。Godot 包要求另装 spine-godot 4.3 GDExtension | 默认整人 106 × 108。拉近捏人时要先看原图，未确认完整四向和生活动作。4.3 是 Spine 运行库版本，不能据此推断支持本机引擎 |
| [Mini Fantasy Characters (+Spine)](https://sts073311.itch.io/mini) | $39.99 起。页面明确列出 Spine_Source.zip，六种职业、60 套服装、32 个动画 | 面向 Spine-Unity 4.2+。未确认四向、Godot 包、商用及改作范围，需单独问作者 |
| [AssetMontag · Customizable 2D Spine Character](https://assetmontag.itch.io/spine-animation-customassets) | 自定价，带骨架、七种动作，可换头发、护甲、披风和表情 | 下载页只列 ZIP。没查实可编辑 .spine、方向数和商用许可。仅供比较 |
| [LAYERLAB · Top View](https://layerlab.io/products/2d-characters-top-view-character) | 8 个角色各 4 款皮肤，列明可编辑 Spine 文件 | 4 款皮肤与 4 个方向含义不同。只列待机和发球，缺走路及劳作，排除 |
| [古风武侠 Spine 示例条目](https://rpg.142132.com/?id=6851) | 列出 .spine、.skel、atlas | 页面明确限制为学习参考并禁止商用，排除 |

**授权先查两层。** LAYERLAB [自营商店条款](https://layerlab.io/pages/licences)允许商业项目与修改，限制素材单独分发、可提取复用、暴力内容等，超过五位使用者须另核许可。[定制部件说明](https://help.layerlab.io/faq/custom-parts-ingame/)允许游戏内换装。本作有战斗、死亡和血煞题材，需先取得针对本作的书面范围确认。当前供内部试玩的工程 ZIP 含裸 PNG 和 JSON，采购后绝不能照搬这种方式向无授权人员分发。另需分别核对动画软件和运行库许可。

## 三条制作路线

### 甲　免费优先试验批量生产　Rigby2D

- [开源仓库](https://github.com/jaisurya-dev-art/rigby2d)标示 MIT 或 Apache-2.0。仓库及[发布记录](https://github.com/jaisurya-dev-art/rigby2d/releases)显示仍在 1.0 之前。实际使用需固定版本，保存原画和可重建的导出配置。示例角色另查许可。
- [自动绑定](https://rigby2d.com/docs/autorig.html)从分层 PSD、SVG 或同画布大小的分件 PNG 识别身体部位，生成可修改的骨骼、网格权重和四肢 IK。不能把平面整图直接拆好。第三版已裁切的图集要先恢复相对位置。宽袖、发冠、腰佩、剑鞘需人工校正。
- [命令行](https://rigby2d.com/docs/cli.html)有 `autorig`、`run`、`validate`、`export` 和 `render`，结合 [Python](https://rigby2d.com/docs/scripting.html) 可做目录批处理、校验和抽帧。[动作重定向](https://rigby2d.com/docs/retargeting.html)用于不同身材间迁移动作。[皮肤](https://rigby2d.com/docs/skins-and-events.html)适合同骨架换衣。母版校正一次，后续同体型服装沿用插槽，每人只存部件编号。
- [Godot 插件文档](https://github.com/jaisurya-dev-art/rigby2d/blob/develop/runtimes/godot/addons/rigby2d/README.md)列出 Godot 4.3+、Windows x64、GDExtension、自有 RigbySkeleton2D 节点和 C# 包装。文档给出整套 skin 属性和查询骨骼位置的方法，尚未核实可在运行时独立组合 5 个以上部位。若换发导致整套服装被替换，就停止这条运行时路线。不要穷举生成所有搭配。

### 乙　保留原生骨骼　Godot 或 pinkcel

[Godot 官方教程](https://docs.godotengine.org/en/stable/tutorials/animation/2d_skeletons.html)支持 Polygon2D 按骨骼绘制权重。建议保留硬质冠、剑、手等分片，只给衣袖、下摆、发束等柔性部件加网格。第三版用 C# 逐个矩形绘制，需要给柔性部件增加新的渲染方式，并复核人物与建筑的遮挡顺序。

[pinkcel](https://pinkcel.com/psd-to-animation.html) 能导入分层 PSD。[Godot 导出说明](https://pinkcel.com/godot-2d-animation.html)列出 .tscn、图集、Skeleton2D、Bone2D、Polygon2D 和 AnimationPlayer，无需第三方运行库。[条款](https://pinkcel.com/terms.html)写明测试期免费，允许作品商用，禁止单独转售内置素材。点动画、动画子组的网格导出有局限，未确认命令行批量能力。适合做对照样本。导出的节点名字、骨骼方向和第三版绘制方式仍须适配。

### 丙　专业动画与外包　Spine Professional

[分层 PSD 导入](https://esotericsoftware.com/spine-import-psd)能按命名自动创建插槽、附件、皮肤和占位符。[换装样例](https://esotericsoftware.com/spine-examples-mix-and-match)展示了共用骨架、网格、约束和只随裙装启用的骨骼。[命令行](https://esotericsoftware.com/spine-command-line-interface)可以复用导出配置。画师仍需要制作三个视图，绑定师要处理遮挡、配重和关键姿势。

[官网报价](https://esotericsoftware.com/spine-purchase)为 Pro 每名使用者 $379，页面划线价 $449。若一名符合条件的作者加上述 $30 比选包，合计 $409，未计税费、美术、绑定或接入工时。[试用版](https://esotericsoftware.com/spine-download)不能保存、打包纹理或导出，适合先看示例。按[编辑器协议](https://esotericsoftware.com/spine-editor-license)核对过去 12 个月收入、融资等合计低于 50 万美元的适用条件，集成和发行还要核对第 2 节及[运行库协议](https://esotericsoftware.com/spine-runtimes-license)，保留要求的许可文本。购买素材不会代替运行库授权。

**接入前有两项待测。** [官方 Godot 文档](https://esotericsoftware.com/spine-godot)列明标准 GDExtension 没有专属 C# 绑定，可先用薄的 GDScript 适配层。带专属绑定的模块需定制引擎和导出模板。[4.3 分支公开构建矩阵](https://github.com/EsotericSoftware/spine-runtimes/blob/4.3/.github/workflows/spine-godot-extension-v4-all.yml)本次查见 Godot 4.6.3 与 4.7.2，未见 4.8。必须用本机 4.8 .NET 跑编辑器和 Windows 导出包再判断。[Spine 导出与运行库](https://esotericsoftware.com/spine-versioning)的主、次版本也需匹配。

## 何时扩大投入

第一件样品按[同一张验收表](human-rig-sample.md)比较。若原生方案已能保住画面和产能，就沿用现有架构。若 Rigby2D 的换装和导出都通过，再考虑让它承担批量生产。若团队要长期向 Spine 动画师采购可编辑动作，先通过运行库和授权验证，再购买符合条件的席位。现阶段没有工具或外包采购决定。
