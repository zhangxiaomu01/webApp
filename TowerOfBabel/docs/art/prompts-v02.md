# 灰汀庄园 · 像素美术评审 02

[打开评审页](pixel-review.html)　·　使用内置 image_gen 生成静态评审图。以制作人提供的 FrameRonin 都市现代免费包为比例参考，服装、人物及故事来自本项目第一轮概念稿。

## 比例与适用范围

参考图集为 6 列 × 13 行，单格 64 × 64。按透明度抽取 20 张图的第三行第一帧，站姿可见高度约 37～39 像素。以 351 号为例，含帽顶与下巴的头部约 13～14 像素，成人目标约 2.8～3 头身。头发、帽檐和下巴的边界会造成少量差异。

伊莱正面高约 625 像素，头部约 230 像素。新图是高分辨率像素风绘制，画布尺寸不等同于逐像素绘制的逻辑分辨率。继承人 C 介于 A 的大头、B 的长身之间，建议作为下一轮的起点。C 稿外缘存在少量极低透明度的残留像素，正式拆帧时需清理。人物图还需统一落脚点、左膝补丁和两侧背带。每个场景按独立构图生成，实际游戏需要单独整理人物、信件、遮挡和灯光。

## 人物图提示词

每张均为透明 PNG。初版输入顺序为角色包的指定编号、上轮同名概念图。完整提示词为下面的公共段落加换行与单张说明。

Generate an original high definition PIXEL ART sprite REVIEW sheet for the 1934 Grey Manor 2D mystery game. True transparent background. Landscape composition, single horizontal row, each figure head-to-sole totally visible, evenly spaced, separate islands with generous clear gaps and edge margins, feet on one invisible baseline. ZERO cast shadows, ground lines, text, samples, labels, grids, scenery or watermark.
INPUT 1, the tiny sprite atlas, is strictly the guide to proportions and visual grammar. Do NOT reproduce its sheet grid, costume, hats, characters or gestures. INPUT 2 is our approved concept painting: translate identity, hair, clothes, age and palette into the sprite style, IGNORE the tall realistic proportions of this painting. Every adult MUST be the same chunky small JRPG proportion as the first reference: ONLY 2.8 HEADS TALL from crown to soles! Hair top to chin takes 35% of entire figure; chin to crotch 35%, legs with boots only 30%. Oversized head the same width as shoulders, no apparent neck, short arms at sides, compact short legs, visible shoes. Mature faces, all ages readable through posture, brows, beard shadow. No giant anime eyes or baby faces. A visible hand-placed square pixel lattice with crisp stair-stepped silhouette and purposeful dark 1-2 logical pixel outline, chunky shaped clusters of colors, detailed old-school 32-bit RPG shading, muted rich autumn tones, warm upper-left highlights, deep midnight blue shadows. Aim for about 140 logical pixels tall per character drawn at large nearest-neighbor scale, much more clothing/face detail than input 1. Pixel art, NO painterly brushwork, gradients, airbrush, glossy vector edges, 3D, blur, photorealism or smoothed outlines. Camera very slightly elevated for a 2D top-down town game with visible face.

### [01-eli.png](../../assets/concepts/grey-manor/v02/01-eli.png)

输入为 351-1787787880896-frames64.png 和 02-eli.png。

Make ONLY FOUR full body idle sprites. Four matching directions of ONE man, consistently dressed. Exactly in this order: FRONT facing viewer, LEFT profile looking screen-left, BACK facing away, RIGHT profile looking screen-right. Same hair size, same foot level and same coat. Eli is a lean tired 34-year-old poor cobbler, dark expressive eyebrows, very slight dark stubble, distinctive thick side-swept tousled brown hair, small copper-rust scarf tucked into his patched deep navy thigh-length coat, ivory shirt, grey brown short legs with patch over his own left knee and brown work boots. ONE chestnut brown crossbody tool satchel always at his anatomical LEFT hip, strap over his RIGHT shoulder. Front view bag on picture right; back view bag on picture left. Wear no hat. Hands empty, no extra accessories, no floating portraits, no props outside the figures.

### [02-heirs.png](../../assets/concepts/grey-manor/v02/02-heirs.png)

输入为 001-1787614964512-frames64.png 和 03-heirs.png。

Wide panoramic lineup of exactly FIVE single front-facing idle sprites of the five different people in input 2, one of each, left-to-right in the same order. All with big heads and very short legs in same scale. (1) Nora, woman, short dark bob with bangs, brick red cardigan over ivory blouse, charcoal calf length skirt holding cream letters. (2) Finn, plump balding reddish moustached man in tan plaid suit carrying square sample case. (3) Lucy, brown-skinned woman with updo in muted blue grey dress and white collar carrying a round black bag. (4) Conrad, older elegant man silver temples in dark charcoal pinstripe 3-piece suit and tie HOLDING black fedora in hand. (5) Simon, worried round-glasses man with disheveled sandy hair in moss tweed and knit vest holding old brown book. Preserve age and prop distinctions, tightly controlled chunky silhouettes. No eye glasses except Simon. No headwear. No other people.

### [03-village.png](../../assets/concepts/grey-manor/v02/03-village.png)

输入为 151-1787766876049-frames64.png 和 04-locals.png。

Exactly THREE full-body FRONT-facing idle sprites from the painting, only once each. All standing, one row, clearly separated. Left: Marta, female head housekeeper age 58 in long charcoal house dress, tiny cream collar, tight low silver bun, stern face, brass key ring on belt; empty hands NO shoes in her arms. Middle: Deya, stocky strong auburn-haired laundress in mustard headkerchief, rolled-up sleeves, work apron over faded indigo dress carrying wicker laundry basket at her side. Right: Pip aged 8, a much SHORTER boy, only 65% of adult height, messy copper hair, freckles and ochre knitted sweater and dark brown shorts, high socks, scuffed boots. Holding a small chalk slate showing a simple white train. Child standing (no stool), feet at the same baseline as adults. Adult heads just as large as boy's. No scene, no additional subjects.

### [02-heirs-b.png](../../assets/concepts/grey-manor/v02/02-heirs-b.png)

输入为 02-heirs、01-eli。以下为完整编辑指令。

Use image 1 as an edit target. These five original 1934 characters are approved, but all their heads are about 12 percent too big in relation to their body. Redraw this 5-person transparent pixel art review lineup keeping the same exact order, ages, costumes, colors, body types and poses. SPECIFIC CHANGE: make their heads moderately SMALLER to exactly match the body-to-head ratio of the adult male front view in reference image 2, whose head height is about one-third of his height, with a little bit longer legs than currently. Image 2 is only to calibrate the exact pixel style and proportions. Do NOT add the man from image 2. All five different well separated full standing characters on one baseline from hair to boots, medium margin top and bottom. Keep clean hard pixelated edges, muted colors, transparent background, no shadows or writing. High definition, wide landscape frame.

### [02-heirs-c.png](../../assets/concepts/grey-manor/v02/02-heirs-c.png)

输入为 01-eli、02-heirs、02-heirs-b。以下为完整编辑指令。

Character proportion matching for an original pixel art game, on a fully transparent background. Deliver exactly FIVE existing front-facing adult NPC sprites in ONE horizontal lineup. Image 1 is an approved hero in four views: the first, front-facing man from Image 1 is a ruler ONLY and does NOT appear in output. Match his exact head/body scale. Image 2 and 3 show the same five NPCs to be re-proportioned, respectively a little too squat and a little too tall. Choose the midpoint proportions between the two versions, so they can stand together with the man in image 1 in ONE game. Keep the same roles, five costumes, expressions, accessories, hairstyles, same order, warmth and sharp controlled pixel shading. Head (INCLUDING hair) occupies 35 percent of total body height: e.g. 216px head, 400px from chin to shoe soles for 616px total. Shoulder width roughly head width. Medium-short legs. Left to right ONLY: woman with black bob red cardigan and papers, balding round pharmacist tan plaid carrying brown sample case, woman with dark updo muted blue-grey dress carrying black bag, silver haired tall broker with pinstripe suit holding hat, bespectacled curly-haired man green tweed jacket and book. All upright and fully visible, aligned feet, spaces between, balanced top and bottom padding. Wide horizontal sheet, no lines, no text, no extra figures, no shadows. Transparent.

## 游戏场景提示词

每张均为不透明 PNG。完整提示词为公共段落加换行与单张说明。

Make a genuinely convincing screenshot mockup of an original atmospheric 2D pixel-art exploration RPG set in a 1934 northern reservoir village. Single edge-to-edge WIDESCREEN 16:9 landscape game viewport with no borders. This is a playable-view mockup, NOT a painting, NOT a cutscene, NOT promotional art. Strict high 3/4 top-down ORTHOGRAPHIC RPG projection looking down ~45 degrees, parallel walls aligned horizontally and vertically to screen, no vanishing point, no visible sky, horizon or UI. Build a beautiful high-end 32-bit pixel art tileset, clear walkable spaces, readable dark outlines, clusters of crisp square pixels and fine pixel dithering, luminous colored bounce light and little contact shadows beneath shoes. Hand-placed crisp pixel details, strong silhouettes, rich yet restrained autumn palette, large quiet floor areas around the sprites to make navigation obvious. Unsettling and human, a lived-in place.
Input 1 is the actual character sprite sheet for Eli. Use ONLY ONE full-body tiny version of him in the entire game scene (NOT all four poses) with chunky 2.8-heads-tall body, wavy brown hair, navy worn coat, little rusty red scarf and tan leather crossbody satchel. Players see the entire playable space around the character. Character size should be SMALL, about one eighth of picture height, shoe to hair, not a giant hero. Nothing floating or pasted onto image. Match pixel size across environments and character. No UI, no letters, logos, speech balloons or quest markers; no illustration sheet, no montage. No modern props, magic runes or tentacles.

### [04-shore.png](../../assets/concepts/grey-manor/v02/04-shore.png)

输入为 v02/01-eli.png、v01/01-valley.png。

Input 2 is mood and local architectural reference only; convert the setting into detailed orthographic sprite-based game art. The playable area is a close section of this actual shore, NOT a vista. Left third: old stone slate-roofed school cottage with softly golden windows and a closed red-brown door on the side facing the player, two tall ochre-leaf white birches, split-rail fence, pumpkin-colored leaf litter, a pole carrying two copper phone wires. Main path begins below the camera centered, forks to cottage and a weathered wooden jetty with lit lantern and empty rowboat on upper right. Water takes up right third. The most interesting detail: straight old stone cobbled road across the shallow silvery teal reservoir recedes down underwater, with ghostly submerged ruins of an old village, a few cut tree stumps, reeds and pixel reflections. Eli as a single sprite center near the fork facing right towards water. Long directional shafts of pale honey dusk light filtered by autumn tree crowns, blue slate shadows. Beautiful mysterious but navigable place with depth and clarity. Do not show distant mountains or sky.

### [05-dinner.png](../../assets/concepts/grey-manor/v02/05-dinner.png)

输入为 v02/01-eli.png、v02/02-heirs.png。

Image 2 is the other five characters. Exactly SIX people total in an elegant but financially distressed COUNTRY MANOR DINING ROOM. A long antique table set horizontally in the upper middle of the room, early autumn night. A case of multiple identical cream inheritance letters. The characters have just risen to exchange notes and are positioned AROUND the table in a readable social arrangement, never in a row. ONE Eli standing center foreground on rug facing AWAY toward table. Other 5 guests clearly separated as identifiable small pixel sprites from image 2: woman black bob and red cardigan holding letters, portly moustache man in ochre checks with sample case, woman in bluegrey dress with white collar, silver haired businessman in charcoal pinstripes, schoolteacher with green jacket glasses and curly sandy hair. Warm candlelit dinnerware, scattered cream envelopes across tabletop are the clue. Pools of gold candle and fireplace light, dark petrol wallpaper, large windows with dark blue rain outside, worn wine-colored Persian rug on herringbone parquet, wall clock and portraits, sideboard with tarnished silver, shelf of books, shadows at corners. Show the floor route between two exits and leave space for the player to walk around guests. No perspective cutscene, no foreground close-up, no big faces, each tiny figure scaled for a JRPG overworld.

### [06-threshold.png](../../assets/concepts/grey-manor/v02/06-threshold.png)

输入为 v02/01-eli.png、v01/05-east-wing.png、v02/03-village.png。

Input 2 is the narrative and lighting reference only: recompose as a top down tiled 2D playable floor plan with two connected roofless zones, one above the other, NOT a perspective view. Bottom HALF is a long HORIZONTAL east wing hallway in a grand but distressed country estate at NIGHT: rich teal peeling floral wallpaper, walnut wainscot, amber wall sconces, a faded crimson runner rug on walnut floor, narrow antique console table, framed paintings, a brass clock, walls with black cutaway edges. In the center of its upper wall, a conspicuously open door reveals an impossible second game zone directly to the NORTH: upper HALF of screen is an interior rural children's classroom in cool pale DAYLIGHT that shouldn't be there. In the school a chalkboard without writing, tall sash windows with silver sideways light, old pairs of wooden desks arranged in short rows at left and right with a clearly navigable aisle between. A crisp WHITE CHALK RAILROAD with two lines and simple sleepers drawn on the school floor runs DOWN the aisle and stops at the brass doorway, with no track on the hall rug. Eli is standing in the dark hall just left of the door on the near side, his back to viewer looking up. Image 3 use ONLY THE LITTLE RED-HAIRED BOY in mustard sweater and shorts on right of that sheet as a tiny frightened single child sprite on the school side of the threshold. He is smaller than Eli. Only these two figures. Clear crisp juxtaposition of cold dusty blue and warm glowing amber at threshold. No eerie glowing portal effects, no sky, no black outer margins.
