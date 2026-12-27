# 巴别塔 · Tower of Babel

一款在浏览器运行的原创 2D 探险 RPG，采用克苏鲁式宇宙恐怖风格。最新进度见[项目任务板](docs/tasks.md)。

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
