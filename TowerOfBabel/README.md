# 巴别塔 · Tower of Babel

一款在浏览器运行的原创 2D 探险 RPG，采用克苏鲁式宇宙恐怖风格。最新进度见[项目任务板](docs/tasks.md)。

## 第一部《灰汀庄园》· 完整流程验收

桌面 Chrome 打开 [play.html](play.html)，或完整解压[离线包 v2](releases/Grey-Manor-Story-v2.zip)后打开其中的 play.html。无须联网。保留[上一版离线包](releases/Grey-Manor-Story-v1.zip)和各独立试玩入口。

从三份履历中选一份，可先减点再加点。签名后基础值固定。抵达庄园，走进石泉北面的主宅，按 Q 调查钥匙板。画面上方显示下一步。四声钟只随剧情选择推进。重新建卡到签名确认时才会覆盖当前调查。

| 操作 | 用途 |
| --- | --- |
| WASD 或方向键，Shift | 走路、跑步，按住跨过门槛或路口。向上进屋，向下进入水边近景，近景向左走出。门厅沿红毯往下回前庭 |
| Q，E 或空格 | Q 调查当前地点，E 或空格与附近人物、物件互动。也可点击调查标记。数字键可选编号行动 |
| J 或 N，B | 查看调查手记、查看人物和行囊。基础能力固定，长钩和球棒切换手持。绷带和家书用后消耗 |
| M，G，R | 当地地图、全部地点、人物行踪。G 可快速到访，剧情仍需现场调查 |
| Esc，H | Esc 关闭面板或打开选项，交锋时跳过当前演出。H 显隐界面。序章与战斗用面板内选项操作 |

在场景中按 Esc 可切换音效、减弱动态。战斗行动一经选择立即存档，跳过演出不会重掷。沿用同一浏览器、用户配置和文件路径可读取 v1 进度。换目录后浏览器可能将本地文件视为新游戏，请保留原目录。

[无剧透验收说明](docs/pm/09-story.md) · [逐项验收表](docs/pm/10-acceptance.md) · [QA 报告，含结局](docs/qa/p10.md)

## 三镇漫游 · 自由体验

桌面 Chrome 打开 [explore.html](explore.html)。也可以将[独立离线包 v2](releases/Grey-Manor-Explore-v2.zip)完整解压后打开同名文件。无需服务或联网。之前的巡游、剧情和战斗试玩仍各自保留。

从庄园石泉出发，向西走到桦镇、向南过敞开的庄园大门到苇镇、向东到石堤镇。三镇各自有一条路回庄园。地图按区域切换，区内随人物移动而滚动。共开放 18 个室内及地点近景。未标记的房屋暂作布景。

按 G 可直达[门厅](docs/qa/p08-hall.png)或[仆役楼](docs/qa/p08-attic.png)。门厅从左到右依次是厨房、餐厅、钟楼楼梯、书房和东翼，点击门洞或走近按 E。去[桦镇湖岸](docs/qa/qa-v2-birch.png)从井边向南走，在栈桥前往左上沙滩。苇场入口在苇镇栈道东侧的苇丛边，西浮桥入口在石堤镇桥头。

| 操作 | 用途 |
| --- | --- |
| WASD、方向键、Shift | 行走，按住 Shift 跑步。走到路口自动换区 |
| 鼠标、滚轮 | 点击地面自动寻路，点人或门牌会走近互动，滚轮或加减键改变户外视野 |
| E 或空格 | 在附近交谈、调查、进门或返回 |
| M、小地图、底部路标 | 在户外打开[路线地图](docs/qa/walk-road.png)，点目的地自动步行。方向键或 Esc 可中止 |
| G、R | [快速前往](docs/qa/walk-list.png)地点、查找人物 |
| T、N、H | 切时段、写笔记、显隐界面 |

漫游保留三时段、16 人和八位居民的选择记忆。刷新恢复所在地点与时段，角色从该地点默认位置出发。此轮重点为户外通行，采用固定视角的室内近景，部分居民沿短路线移动，暂无完整工作动作。未接入剧情战斗。

[修订图稿与比例](docs/art/prompts-fixes.md) · [入口实测](docs/qa/explore-v2.md) · [初版记录](docs/qa/explore.md)

## 水库巡游 · 场景和人物评审

用桌面 Chrome 打开 [tour.html](tour.html)，或将[离线包](releases/Grey-Manor-Tour.zip)完整解压后打开同名文件。无需联网。庄园 9 处、桦村 4 处、苇村和石堤村各 3 处，均可自由到访。与下方的剧情、战斗试玩分开保存。

| 操作 | 用途 |
| --- | --- |
| G 或地图中的「全部地点」 | [19 处缩略图](docs/qa/tour-gallery.png)，点击任一处直达 |
| Q / E、左右两侧箭头 | 循环切换上一处或下一处 |
| M、1 到 4 | [地图](docs/qa/tour-map.png)与区域快跳 |
| R、T | [人物行踪](docs/qa/tour-roster.png)与时段切换。点击人物直达对话 |
| 点击地面或 WASD、方向键 | 走动。点人物交谈，或靠近后按空格 |
| H、N | 隐藏界面、按地点和时段记下意见。笔记自动保存在当前浏览器，支持导出 Markdown |
| Esc | 关闭面板或打开选项。重置巡游保留笔记 |

推荐在东翼按两次 T，再到学校和诊所核对变化。周六暮色按皮普回家、诊所预先疏散、空病房接入东翼的路线预览。巡游采用三个可切换的时段，人物按排班换地点，工作状态用立绘与短句呈现。八位新增居民各能记住一项选择，切换时段也保留。人物间的连续走动、完整事件与故事分支留待后续。

[居民资料](docs/design/residents.md) · [巡游原图与提示词](docs/art/prompts-tour.md) · [QA 验收](docs/qa/tour.md) · [战斗优化待办](docs/tasks.md#战斗反馈待办)

## 石堤村 · 第四双靴子 · 独立遭遇试玩

用桌面 Chrome 打开 [pier.html](pier.html)，或完整解压[离线包](releases/Grey-Manor-Pier.zip)后打开其中的同名文件。点击行动或按数字键，J 查看记录，M 切换音效。可在右上角重置本次遭遇。独立存档，不影响《第二声钟》。

试一次先问老陶，再试一次直接上桥。此版只验证居民互动、事件检定和战斗，使用固定角色卡。暂时将长钩交给老陶出借，其他两名当班者仅在对白中出现。尚未接入四地地图或庄园主线。

[八位居民提案](docs/design/residents.md) · [独立验收](docs/qa/pier.md) · [美术原图与提示词](docs/art/prompts-pier.md)

## 第二次方案会

[跑团式 RPG 方案](docs/pm/08-rpg.md)讨论开局角色卡、四地探索、装备成长与 D100。下方 0.1 仍为原版试玩。

## 灰汀庄园 · 第二声钟 · 试玩版 0.1

用桌面 Chrome 打开 [index.html](index.html)，点击菱形靠近调查，按 J 查看手记。使用[离线包](releases/Grey-Manor-0.1.zip)时先完整解压。无需联网或启动服务器。

[操作与集中评审](docs/pm/07-demo.md) · [实测记录](docs/qa/play.md) · [本轮美术](docs/art/prompts-demo.md)

## 灰汀庄园 · 像素美术评审

打开[第二轮评审页](docs/art/pixel-review.html)，切换三张游戏画面和模拟对白，查看伊莱四向站姿及八位 NPC，拖动高度滑块与所给参考同高比较。原图和比例说明见[图稿记录](docs/art/prompts-v02.md)。

## 灰汀庄园 · 概念设计第一轮

打开[离线画册](docs/art/grey-manor.html)查看六幅人物与场景提案。点击画面放大，左右键翻页，Esc 关闭。末幅含剧情透露。

- [美术方向与待修细节](docs/art/direction.md) · [原始提示词与原图](docs/art/prompts-v01.md)
- [三村生活与水库背景](docs/design/grey-manor-world.md) · [前期准备清单](docs/pm/06-preproduction.md)

## 独立剧本系列 · 审阅稿

- [系列方向、幸存者回归与第三部构想](docs/pm/03-series.md)
- [第一部《灰汀庄园》](docs/pm/04-grey-manor.md)
- [第二部《请到原处等候》](docs/pm/05-station.md)
- [巴别塔组织秘档](docs/pm/01-babel.md)

每部可独立通关，流程尽量控制在 5 小时内。前三部让巴别塔留在背景里。

历史资料包括[第一次会议纪要](docs/pm/00-meeting.md)和[连续长篇旧稿](docs/pm/02-story.md)。

在 Codex 中以 `TowerOfBabel` 为工作目录，可直接指定希望讨论的人物、章节或组织设定。

如果沿用上层 `webApp` 的对话，可在指令前加上“请先读取并遵循 TowerOfBabel/AGENTS.md”。只想查看现状时，可以说“PM，汇报任务板和已经确认的决定”。

## 团队与记录

你担任制作人，拥有最终决策权。主对话按 [PM 岗位说明](.codex/agents/pm.toml) 组织 [策划](.codex/agents/designer.toml)、[美术](.codex/agents/artist.toml)、[主程序](.codex/agents/engineer.toml) 和 [QA](.codex/agents/qa.toml) 协作。

- [团队工作规则](AGENTS.md)规定分工、评审、制作和验收流程。
- [决策记录](docs/decisions.md)保存制作人确认的事项。
- [交接规范](docs/contract.md)让各岗位按相同的玩法状态和资源规格交付。
