const chapters = [
  {
    "title": "近景与定稿",
    "note": "桥西同一脚点。女修和旧主角均取自 Godot，定稿用作美术参照。",
    "items": [
      [
        "女修 · 近景",
        "close.png"
      ],
      [
        "女修 · 全景",
        "day.png",
        "白芦津默认镜头，主角位于桥西的金圈内。"
      ],
      [
        "丹房 · 女修",
        "herb-pair.png",
        "与白芦津原居民同框，比较袖缘、头发和面部光影。"
      ],
      [
        "丹房 · 男修",
        "herb-male.png",
        "金缘肩饰随男修一起切换，保持身体动作。"
      ],
      [
        "旧图集",
        "../character-plan/Current.png"
      ],
      [
        "原主角",
        "../character-plan/Original.png"
      ],
      [
        "丹房定稿",
        "../figures/bailu-alchemy.png",
        "D12 丹房原画。构图与游戏不同，主要看发束、领口与袖缘。"
      ]
    ]
  },
  {
    "title": "走跑与急停",
    "note": "桥西近景，按游戏输入路径录制。放大人物后，点“上一帧”和“下一帧”看鞋底、发尾和玉佩的收势。",
    "src": "run.mp4",
    "fps": 30,
    "items": [
      [
        "起步",
        0
      ],
      [
        "上桥",
        67
      ],
      [
        "急停",
        121
      ],
      [
        "折返",
        151
      ],
      [
        "转身",
        223
      ],
      [
        "玉佩回摆",
        264
      ],
      [
        "换装",
        314
      ],
      [
        "束发跑停",
        330
      ]
    ]
  },
  {
    "title": "动中换装",
    "src": "wardrobe.mp4",
    "fps": 30,
    "note": "面板里可以分别调整发梢、衣摆、腰饰的惯性。比较两次跑停和出剑中途更换腰饰。",
    "items": [
      [
        "衣冠面板",
        0
      ],
      [
        "换衣",
        45
      ],
      [
        "腰饰",
        68
      ],
      [
        "随动分档",
        106
      ],
      [
        "玉佩急停",
        138
      ],
      [
        "香囊急停",
        190
      ],
      [
        "男修换装",
        240
      ],
      [
        "出剑换佩",
        320
      ],
      [
        "转身",
        400
      ]
    ]
  },
  {
    "title": "灯下与竹影",
    "src": "travel.mp4",
    "fps": 30,
    "note": "桥西切换光景并走到灯边。再用试玩定位键前往檐下和竹影，检查进屋时的明暗与穿过竹丛时的遮挡。",
    "items": [
      [
        "自然光",
        0
      ],
      [
        "夕景",
        30
      ],
      [
        "夜景",
        60
      ],
      [
        "走向桥灯",
        84
      ],
      [
        "灯下转身",
        206
      ],
      [
        "进入丹房",
        238
      ],
      [
        "室内白昼",
        372
      ],
      [
        "穿过竹影",
        402
      ]
    ]
  },
  {
    "title": "同框对照",
    "compare": true,
    "note": "点击人物看原图。每格取自原画或实机画面，裁取 240 × 230 像素。点“原始像素”查看实际大小。",
    "items": [
      [
        "画风与迭代",
        [
          [
            "丹房定稿",
            "../figures/bailu-alchemy.png",
            "画风参照",
            815,
            582
          ],
          [
            "原版主角",
            "../character-plan/Original.png",
            "白芦津 2D"
          ],
          [
            "图集版",
            "../character-plan/Current.png",
            "D54"
          ],
          [
            "首次接入",
            "r1.png",
            "实时 3D"
          ],
          [
            "发束与领襟",
            "r2.png",
            "第二轮"
          ],
          [
            "本轮交验",
            "close.png",
            "实时 3D"
          ]
        ]
      ],
      [
        "人物与衣冠",
        [
          [
            "月白",
            "close.png",
            "正面"
          ],
          [
            "披发",
            "side.png",
            "侧面"
          ],
          [
            "背剑",
            "back.png",
            "背面"
          ],
          [
            "青玉",
            "jade.png",
            "长发"
          ],
          [
            "高马尾",
            "pony.png",
            "月白"
          ],
          [
            "男修",
            "male.png",
            "青玉"
          ]
        ]
      ],
      [
        "三套衣装",
        [
          [
            "月白",
            "close.png",
            "披发 · 玉佩"
          ],
          [
            "青玉",
            "jade.png",
            "披发 · 玉佩"
          ],
          [
            "墨梅",
            "plum.png",
            "披发 · 玉佩"
          ],
          [
            "月白",
            "male-white.png",
            "男修 · 马尾"
          ],
          [
            "青玉",
            "male.png",
            "男修 · 马尾"
          ],
          [
            "墨梅",
            "plum-male.png",
            "男修 · 马尾"
          ]
        ]
      ],
      [
        "白天与夜晚",
        [
          [
            "桥西",
            "close.png",
            "白天"
          ],
          [
            "桥灯",
            "bridge-day.png",
            "白天"
          ],
          [
            "丹房",
            "clinic-day.png",
            "白天"
          ],
          [
            "桥西",
            "night.png",
            "夜晚"
          ],
          [
            "桥灯",
            "bridge-night.png",
            "夜晚"
          ],
          [
            "丹房",
            "clinic-night.png",
            "夜晚"
          ]
        ]
      ],
      [
        "丹房同框",
        [
          [
            "女修",
            "herb-pair.png",
            "丹房 · 侧面"
          ],
          [
            "男修",
            "herb-male.png",
            "丹房 · 侧面"
          ],
          [
            "白衣",
            "clinic-day.png",
            "丹房 · 正面"
          ],
          [
            "玉佩",
            "close.png",
            "桥西 · 月白"
          ],
          [
            "香囊",
            "sachet.png",
            "桥西 · 月白"
          ],
          [
            "无饰",
            "plain.png",
            "桥西 · 月白"
          ]
        ]
      ],
      [
        "墨梅细节",
        [
          [
            "正面",
            "plum.png",
            "女修"
          ],
          [
            "侧面",
            "plum-side.png",
            "女修"
          ],
          [
            "背面",
            "plum-back.png",
            "女修"
          ],
          [
            "男修",
            "plum-male.png",
            "墨梅"
          ],
          [
            "香囊",
            "sachet-male.png",
            "月白"
          ],
          [
            "肩饰",
            "male-white.png",
            "月白"
          ]
        ]
      ]
    ]
  },
  {
    "title": "八面转身",
    "note": "桥西近景。左右方向键顺序转身，点“放大人物”细看侧脸和背剑。",
    "items": [
      [
        "正面",
        "close.png"
      ],
      [
        "右前",
        "diagonal.png"
      ],
      [
        "右侧",
        "side.png"
      ],
      [
        "右后",
        "rear-angle.png"
      ],
      [
        "背面",
        "back.png"
      ],
      [
        "左后",
        "rear-left.png"
      ],
      [
        "左侧",
        "left.png"
      ],
      [
        "左前",
        "diagonal-left.png"
      ]
    ]
  },
  {
    "title": "八向剑式",
    "note": "八个方向各走一步，再拔剑、出招和归鞘。按左右方向键逐帧检查。",
    "src": "movie.mp4",
    "fps": 30,
    "items": [
      [
        "东 · 挥砍",
        0
      ],
      [
        "西 · 上挑",
        106
      ],
      [
        "南 · 刺击",
        211
      ],
      [
        "北 · 横劈",
        311
      ],
      [
        "东南 · 挥砍",
        419
      ],
      [
        "西北 · 上挑",
        525
      ],
      [
        "西南 · 刺击",
        630
      ],
      [
        "东北 · 横劈",
        730
      ]
    ]
  },
  {
    "title": "衣冠与配饰",
    "note": "同一人物骨架，分别查看不同外观。游戏中按 F 打开衣冠面板。",
    "items": [
      [
        "月白",
        "close.png"
      ],
      [
        "青玉",
        "jade.png"
      ],
      [
        "墨梅",
        "plum.png"
      ],
      [
        "马尾",
        "pony.png"
      ],
      [
        "收起玉佩",
        "plain.png"
      ],
      [
        "香囊",
        "sachet.png"
      ],
      [
        "男修",
        "male.png"
      ],
      [
        "男修墨梅",
        "plum-male.png"
      ],
      [
        "衣冠面板",
        "wardrobe.png"
      ],
      [
        "随动控制",
        "controls.png"
      ],
      [
        "男修披发",
        "male-long.png"
      ],
      [
        "男修侧面",
        "male-profile.png"
      ],
      [
        "男修背面",
        "male-back.png"
      ]
    ]
  },
  {
    "title": "昼夜明暗",
    "note": "站在桥西、桥灯旁和丹房里，比较衣料和周围建筑、居民的受光。",
    "items": [
      [
        "白昼",
        "close.png"
      ],
      [
        "落日",
        "sunset.png"
      ],
      [
        "夜晚",
        "night.png"
      ],
      [
        "桥灯 · 昼",
        "bridge-day.png"
      ],
      [
        "桥灯 · 夕",
        "bridge-dusk.png"
      ],
      [
        "桥灯 · 夜",
        "bridge-night.png"
      ],
      [
        "檐下",
        "eaves.png"
      ],
      [
        "丹房 · 昼",
        "clinic-day.png"
      ],
      [
        "丹房 · 夜",
        "clinic-night.png"
      ],
      [
        "竹影",
        "bamboo.png"
      ]
    ]
  },
  {
    "title": "动作定格",
    "note": "原分辨率实机捕捉。查看肩袖连接、剑柄握持、后摆与足部的遮挡。",
    "items": [
      [
        "行进",
        "run.png"
      ],
      [
        "挥砍",
        "cut.png"
      ],
      [
        "上挑",
        "rise.png"
      ],
      [
        "刺击",
        "thrust.png"
      ],
      [
        "横劈",
        "sweep.png"
      ]
    ]
  }
];
