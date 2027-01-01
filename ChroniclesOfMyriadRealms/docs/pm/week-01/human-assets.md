# 人族捏人 · 预览台和配件

2027-01-01，PM 协助制作，使用内置 imagegen。角色五官、发型、衣装和四肢另见[美术交接](../../art/human/)。配件参照本项目的[丹房原图](figures/bailu-alchemy.png)。各 PNG 原图直接进入工程，JSON 起点在左上角，每项顺序为横坐标、纵坐标、宽度、高度。预览背景独立使用。

| 图 | 用途 |
| --- | --- |
| [预览台](../../../assets/human/mirror.png) | 仅用于左侧人物试装。角色由游戏单独绘制 |
| [头饰](../../../assets/human/headwear.png) | [八件](../../../assets/human/headwear.json)，在头发的冠饰挂点绘制 |
| [胡须](../../../assets/human/beard.png) | [四种](../../../assets/human/beard.json)，随五官和发色变化 |
| [兵器器具](../../../assets/human/implements.png) | [十六件](../../../assets/human/implements.json)，前四件为剑、刀、枪、杖。工具和餐具随手部动作绑定 |
| [佩带](../../../assets/human/trimmings.png) | [两套](../../../assets/human/trimmings.json)，腰带与垂饰分开 |

## 生成提示词

### mirror.png

Create a premium original Chinese xianxia RPG character creation backdrop, near square aspect 1:1, environment only, no characters, no interface or text. High-end painterly ink and fine pixel illustration with wonderfully detailed outlined props, soft patina, cool deep teal and warm aged gold, subtle warm light at dawn. Orthographic front-on camera, slight view from above. Center of the frame is very quiet luminous pale ivory and grey green mist, neutral from y 20% to y 70%, open so that a dark-haired figure will later be composited. Broken layers of traditional Chinese landscape mountains in the mist in the distance, distant tiny Chinese mountain temple soaring above clouds only at upper right edge, ascending cranes at left near top. Frame the left edge with sculptural knotted old pine with small branches and clusters of blue green needles reaching into the top left corner, few golden ginkgo leaves falling softly. At y=74% centered horizontally place one beautiful circular grey jade and weathered flagstone ritual platform, seen as shallow ellipse with fine concentric inlaid gold lines, subtle fading auspicious cloud carvings. The ellipse is exactly half as wide as the scene. Top center surface sits at y=74%, a place to stand. Stone lanterns with warm glowing cores, grasses and fine ferns amongst boulders framing lower edges far left and right. Bottom quarter descends into very dark deep green black, leave the lowest 12% almost uniform dark. Atmospheric, restrained, crisp and detailed, cinematic martial arts mood, no people, no creatures except the few little cranes, no live action, no writing, no words, no banners, no borders, no GUI.

### headwear.png

Create a transparent game sprite atlas of 8 Chinese headwear items, front view. Style reference is the attached image, elegant Chinese Xianxia historical high-detail outlined pixel RPG game items, dark fine ink outlines and subtle painterly cel shading. EXACTLY four columns and two rows, on a 2:1 wide landscape canvas, one sprite per equal cell. Large separate transparent margins around every item. These are just the hats or ornaments to layer on an existing character's head, do not depict any people, heads, ears, faces, necks or hair. Symmetrical, straight-on views from very slightly above. Centered within each cell. No words, letters, labels or grid.
First row from left to right: one small elegant white jade topknot crown with horizontal jade hairpin, one small ancient gilded hair crown with a vermilion gem and horizontal gold hairpin, one dainty hairpin with pale pink peach blossoms and two tiny hanging gold chains, one tied teal silk headband with a central round silver ornament and short tasseled ends.
Second row from left to right: a golden straw conical traveller douli hat with visibly woven wicker, a formal black tall Chinese scholar hat with a gold band and no wings, a simple rounded dark navy cloth merchant cap with a green jade button, a dark metal Chinese warrior helmet with a short red plume and golden trim and no cheek guards.
No shading outside objects. Complete silhouettes clearly separated with transparent background.

### beard.png

Draw an original modular facial hair accessory sprite sheet on fully transparent alpha. 2 rows and 2 columns, exactly four isolated individual Chinese facial-hair styles. Fine elegant ink outlined cel shaded pixel game inventory style matching the reference's elder. Square image. No heads, faces, eyes, noses, mouths, chins, ears, people, necks, backgrounds or letters. Each detachable hair piece in front view centered at same scale in its own quadrant, with empty space around it, never touching the edge. Cool medium silver-grey hair with darker ink lines detailing the shaped locks, to be dyed by the game engine.
Top left a thin wispy dark grey horizontal Chinese scholar moustache with tapered slightly drooping tips. Top right a neat short pointed little goatee under the chin. Bottom left a close-cropped medium short full warrior's chin-beard with low curved sideburns, open above. Bottom right a long flowing tapering grey beard of a wise Daoist elder, locks finely engraved and slightly wind-swept. Each piece is isolated on transparent. No faces. Just hair.

### implements.png

An original production game sprite sheet with alpha transparency. Follow attached illustration only as a stylistic reference: elegant Chinese cultivation world, hand painted fine pixel-art inventory graphics, warm earthy colours, dark fine ink outlines, restrained crisp detail. Square canvas. EXACTLY 16 individual objects, laid out in exactly four evenly spaced rows and four evenly spaced columns, each prop isolated at the center of its invisible square cell. No labels, letters, hands, people, interface, grid, shadows or background. All seen in frontal view for a hand socket in a rig. Show every prop in full with free margins.
TOP ROW, four separate Chinese weapons vertically oriented, tip straight up, grip centered below. 1 thin straight silver double-edged jian with gold guard turquoise grip and small red tassel on pommel, 2 slightly broader curved dao sabre with dark red handle, 3 slender red-tasseled spear with silver tip pointing straight up on dark wooden shaft, 4 golden monk's ring staff with wood handle pointing down.
SECOND ROW: 1 a large plump tan sack of grain tied with string, 2 an open dark-indigo thread-bound ledger book, 3 a wooden farmer's hoe with iron head, shaft BELOW the hoe blade, 4 a small round basket of mixed fresh herbs.
THIRD ROW: 1 blacksmith's heavy hammer with wooden grip down, 2 woodcutter's axe with handle pointing down, 3 corked pale green gourd-shaped medicine bottle, 4 ancient carpenter's hand plane made of wood.
BOTTOM ROW: 1 open traditional folding fan white with ink mountains, 2 blue and white china bowl of rice, 3 tied bundle of chopped wood, 4 woven yellow round fish creel with lid.
Every cell occupied by exactly one prop and all cells with free margins.

### trimmings.png

Draw four separate 2D cutout doll sprites for a very detailed overhead game of ancient Chinese cultivators, inspired by the delicate linework of the reference. Transparent background, four props arranged in 2 rows, 2 columns on a square atlas, centered in each quadrant in its own space, no grid visible. This sheet consists only of belts and pendant tassels for attaching to an existing character, no other items visible. Highly detailed hand-painted fine pixel art and dark thin ink outline. Match the supplied reference. 
Top left: Front view straight on, a very wide and fairly narrow HORIZONTAL silk waist band in pale grey satin with two gold trim edges and gold cloud embroidery. A single golden lozenge buckle in the middle, sides straight, ends cut straight, no hangs, no knot. Width 6 times height. Isolated FRONT panel only, as if a person was wearing it. 
Top right: one isolated long and narrow hanging VERTICAL ivory silk tassel tied to a carved round pale green jade pendant mounted in gold at the top. The tassel hangs straight down and fans out softly, length about 5 times width.
Bottom left: Front view straight on, a very wide narrow HORIZONTAL warrior sash made of pale grey leather with dark leather piping and gold studs at the sides, a brass tiger buckle in center. Sides straight, ends cut straight, no hanging objects. Width 6 times height. Only the front visible.
Bottom right: one isolated narrow VERTICAL pale ivory brocade silk streamer hanging straight down loosely, a gold cord knot around a gold coin charm at the top, two silk tails. Height 5 times width. 
No clothing outside the requested 4 objects, no people. Avoid white outline or shadows, the backdrop is fully transparent.
