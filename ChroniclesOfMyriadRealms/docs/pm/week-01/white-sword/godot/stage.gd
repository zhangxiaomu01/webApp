extends Node2D

const FPS := 32.0
const TOTAL := 264
const PAGE_SIZE := 24
const TILE := Vector2(576, 448)
const FEET := Vector2(244, 396)
const CLIPS := ["连播", "站立", "行走", "拔剑", "挥剑", "收剑"]
const START := [0, 0, 40, 136, 176, 212]
const END := [264, 40, 136, 176, 212, 264]
const RATES := [0.25, 0.5, 1.0]
const SCALES := [1.0, 1.48, 1.85]
const RAIL := Rect2(56, 736, 1328, 36)
const FLOOR_Y := 598.0
const FOOT_X := 680.0
const INK := Color("101f20")
const PANEL := Color("162a2a")
const PAPER := Color("efe7d4")
const JADE := Color("98d4b9")
const BRASS := Color("e0bd80")
const DIM := Color("9ab5aa")
const RULE := Color("3d5751")

var font := SystemFont.new()
var title := SystemFont.new()
var pages: Array[Texture2D] = []
var roots := PackedFloat32Array()
var contacts: Array[Vector4] = []
var mode := 0
var frame := 0
var clock := 0.0
var phase := 0.0
var origin_offset := 0.0
var rate := 2
var lens := 1
var lens_scale := 1.48
var zoom := 1.48
var action_limit := 1.5
var playing := true
var looping := true
var dragging := false
var plain := false
var error := ""
var buttons: Array[Dictionary] = []
var args := OS.get_cmdline_user_args()
var movie := args.has("--movie")
var sky := GradientTexture2D.new()
var haze := GradientTexture2D.new()
var floor_ink := GradientTexture2D.new()
var peaks: Array[PackedVector2Array] = []
var camera_x := 0.0
var lead := 0.0
var verify_clock := 0.0
var verify_draws := 0

func _ready() -> void:
    font.font_names = PackedStringArray(["Microsoft YaHei UI", "Microsoft YaHei", "SimHei", "Noto Sans CJK SC"])
    title.font_names = PackedStringArray(["STKaiti", "KaiTi", "SimSun", "Noto Serif CJK SC"])
    title.font_weight = 700
    texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
    _prepare_terrain()
    if args.has("--selftest"):
        _test_transport()
        return
    if args.has("--stage-test"):
        roots.resize(TOTAL)
    else:
        error = _load_pages()
    if not error.is_empty():
        playing = false
        push_error(error)
        if args.has("--capture") or args.has("--verify") or movie:
            get_tree().quit(1)
        return
    if movie:
        playing = false
        var window := get_window()
        window.content_scale_size = Vector2i(1440,810)
        window.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
        window.size = Vector2i(1440,810)
        position = Vector2(0,90)
        _export_movie.call_deferred()
    elif args.has("--verify"):
        print("PASS 11 pages, 264 nonempty frames, 264 roots, 32 fps, action fit %.3f" % action_limit)
        get_tree().quit()
    elif args.has("--capture") or args.has("--stage-test"):
        _evidence.call_deferred()

func _load_pages() -> String:
    var source := ProjectSettings.globalize_path("res://").path_join("../frames").simplify_path()
    var file := source.path_join("clip.json")
    if not FileAccess.file_exists(file):
        return "找不到 ../frames/clip.json，请将动作图集与播放器放在同一目录下。"
    var data = JSON.parse_string(FileAccess.get_file_as_string(file).trim_prefix(String.chr(0xfeff)))
    if not data is Dictionary or not data.get("root") is Array or data.root.size() != TOTAL:
        return "clip.json 缺少 264 帧横向根位置。"
    for value in data.root:
        if not (value is int or value is float) or not is_finite(float(value)):
            return "clip.json 的根位置应当是有限数值。"
        roots.append(float(value))
    if data.get("sockets") is Array and data.sockets.size()==TOTAL:
        for socket in data.sockets:
            if not socket is Dictionary or not socket.get("feet") is Array or socket.feet.size()!=4:
                contacts.clear()
                break
            var pair: Array = socket.feet
            contacts.append(Vector4(pair[0],pair[1],pair[2],pair[3]))
    for number in range(11):
        var part := "atlas-%02d.png" % number
        var path := source.path_join(part)
        if not FileAccess.file_exists(path):
            return "缺少 " + part
        var image := Image.load_from_file(path)
        if image == null or image.is_empty() or image.get_size() != Vector2i(3456,1792):
            return "请核对 %s 图集尺寸，应为 3456 × 1792。" % part
        # A pale slash can extend farther up than the sword. Measure the pages
        # once to keep even its outer tip below the header in every lens.
        for slot in range(PAGE_SIZE):
            var id := number*24+slot
            var xy := Vector2i(slot%6,floori(slot/6.0))*Vector2i(TILE)
            var bounds := image.get_region(Rect2i(xy,Vector2i(TILE))).get_used_rect()
            if not bounds.has_area():
                return "第 %d 帧没有画面。" % id
            if id >= 145 and id <= 245:
                action_limit = minf(action_limit,(FLOOR_Y-96)/(FEET.y-bounds.position.y))
        pages.append(ImageTexture.create_from_image(image))
    return ""

func _segment() -> int:
    for index in range(1,6):
        if frame < END[index]:
            return index
    return 5

func _choose(index: int) -> void:
    mode = index
    phase = 0
    frame = START[index]
    origin_offset = 0
    playing = true

func _seek(num: int) -> void:
    frame = clampi(num, START[mode], END[mode]-1)
    phase = 0
    playing = false

func _drag(px: float) -> void:
    if mode != 0:
        mode = 0
    _seek(roundi(clampf((px-RAIL.position.x)/RAIL.size.x, 0, 1) * (TOTAL-1)))

func _toggle() -> void:
    if not playing and frame == END[mode]-1:
        _choose(mode)
    else:
        playing = not playing

func _advance(delta: float) -> void:
    if not playing:
        return
    phase += delta * FPS * RATES[rate]
    var elapsed := floori(phase)
    phase -= elapsed
    frame += elapsed
    if frame < END[mode]:
        return
    if not looping:
        _seek(END[mode]-1)
        return
    # Keep the paving where the final step left it. Only the pose index wraps.
    var first := int(START[mode])
    var last := int(END[mode])-1
    var length := last+1-first
    var rounds := floori(float(frame-first)/length)
    origin_offset += rounds * (roots[last]-roots[first])
    frame = first + (frame-first)%length

func _process(delta: float) -> void:
    if error.is_empty() and roots.size() == TOTAL:
        if playing:
            clock += delta * RATES[rate]
        _advance(delta)
        lens_scale = lerpf(lens_scale, SCALES[lens], 1.0-exp(-delta*13.0))
        var ease := smoothstep(144.0,170.0,frame) * (1.0-smoothstep(224.0,247.0,frame))
        zoom = 1.92 if movie else lerpf(lens_scale,minf(lens_scale,action_limit),ease)
        # Frame and root share the same sample. Interpolating only the floor
        # would slide it underneath a planted foot during half-speed playback.
        # The last few root samples provide a small follow lag. This is
        # deterministic even after seeking backward, without a free-running
        # camera spring. The same world offset goes into the floor and sprite.
        lead = .65*(roots[frame]-roots[maxi(START[mode],frame-6)])
        camera_x = origin_offset + roots[frame] - roots[0] - lead
        if args.has("--bench"):
            verify_clock += delta
            verify_draws += 1
            if verify_clock >= 8.25:
                print("One pass, %.1f redraws/s" % (verify_draws/verify_clock))
                get_tree().quit()
    queue_redraw()

func _input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
        get_tree().quit()
        return
    if not error.is_empty() or movie:
        return
    if event is InputEventKey and event.pressed:
        if event.echo and not event.keycode in [KEY_LEFT,KEY_RIGHT]:
            return
        match event.keycode:
            KEY_SPACE: _toggle()
            KEY_LEFT: _seek(frame-1)
            KEY_RIGHT: _seek(frame+1)
            KEY_HOME: _seek(START[mode])
            KEY_END: _seek(END[mode]-1)
            KEY_L: looping = not looping
            KEY_B: plain = not plain
            KEY_S: rate = (rate+1)%3
            KEY_Z: lens = (lens+1)%3
            KEY_0,KEY_1,KEY_2,KEY_3,KEY_4,KEY_5: _choose(event.keycode-KEY_0)
    if event is InputEventMouseMotion and dragging:
        if event.button_mask & MOUSE_BUTTON_MASK_LEFT:
            _drag(event.position.x)
        else:
            dragging = false
    if event is not InputEventMouseButton:
        return
    if not event.pressed:
        if event.button_index == MOUSE_BUTTON_LEFT:
            dragging = false
        return
    if event.button_index == MOUSE_BUTTON_WHEEL_UP:
        lens = mini(2,lens+1)
    elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
        lens = maxi(0,lens-1)
    elif event.button_index == MOUSE_BUTTON_LEFT:
        var mouse: Vector2 = event.position
        if RAIL.grow(7).has_point(mouse):
            dragging = true
            _drag(mouse.x)
            return
        for button in buttons:
            if button.box.has_point(mouse):
                button.fn.call()
                return
        if mouse.y > 76 and mouse.y < 653:
            _toggle()


func _gradient(sheet: GradientTexture2D, top: String, bottom: String) -> void:
    sheet.gradient = Gradient.new()
    sheet.gradient.colors = PackedColorArray([Color(top),Color(bottom)])
    sheet.fill_from = Vector2.ZERO
    sheet.fill_to = Vector2.DOWN
    sheet.width = 8
    sheet.height = 512

func _prepare_terrain() -> void:
    _gradient(sky, "2c5153", "aec3aa")
    _gradient(haze, "acc8b300", "a0bcaeab")
    _gradient(floor_ink, "385554", "172e32")
    var rng := RandomNumberGenerator.new()
    rng.seed = 6973
    for layer in range(4):
        var line := PackedVector2Array([Vector2(0,500)])
        for i in range(801):
            var x := i*4.0
            var theta := TAU*i/800.0
            var y := 256+layer*47 + sin(theta*4+layer*2.3)*26 + 12*sin(theta*15+layer*3.1)
            y -= pow(absf(cos(theta*7+layer)),5.0)*(26+sin(theta*11)*13)
            y += 4*sin(theta*55+layer*8)+rng.randf_range(-3,3)
            line.append(Vector2(x,y))
        line.append(Vector2(3200,500))
        peaks.append(line)

func _mountains() -> void:
    draw_texture_rect(sky,Rect2(0,-90,1440,520) if movie else Rect2(0,70,1440,360),false)
    for i in range(18):
        draw_circle(Vector2(338,186),120-i*4,Color("fceab103"),true,-1,true)
    draw_circle(Vector2(338,186),45,Color("efdfb8d5"),true,-1,true)
    var shades := [Color("66847b"),Color("496e69"),Color("365954"),Color("254744")]
    for i in range(4):
        var shift := fposmod(camera_x * (.025+i*.045),3200.0)
        for k in range(2):
            draw_set_transform(Vector2(-shift+k*3200,0))
            draw_colored_polygon(peaks[i],shades[i])
        draw_set_transform(Vector2.ZERO)
        draw_texture_rect(haze,Rect2(0,222+i*39,1440,150),false)
    for i in range(7):
        var x := fposmod(409*i+clock*4.5-camera_x*.045,1820.0)-170
        var y := 202+i*28.0
        draw_set_transform(Vector2(x,y),-.01,Vector2(20,1))
        for j in range(4):
            draw_circle(Vector2(j-1,-j*.5),7+i%3-j,Color("d4e1bf09"),true,-1,true)
    draw_set_transform(Vector2.ZERO)
    for i in range(5):
        var c := Vector2(fposmod(976+42*i-camera_x*.012+40,1520)-40,161+cos(i*1.3)*16)
        var flap := -4+sin(clock*3+i*2)*2
        draw_polyline(PackedVector2Array([c+Vector2(-8,flap),c,c+Vector2(9,flap-1)]),Color("314d45bf"),1.7,true)

    # Sparse silhouette clusters on the opposite bank.
    for n in range(5):
        var base := fposmod(n*385.0-camera_x*.32+130,1925)-130
        var side := 1 if n%2==0 else -1
        for j in range(5):
            var height := 40+31*absf(sin(n*3+j*5))+(23 if j==1 else 0)
            var x := base+j*14*side
            var y := 395.0-height*.10
            var crown := Vector2(x+side*height*.06,y-height)
            var shade := Color("344e47") if j%2 else Color("39594f")
            draw_line(Vector2(x,y),crown,shade,2.8,true)
            for m in range(6):
                var half := height*(.06+.025*m)
                var p := crown+Vector2(-side*height*m*.01,.105*height*m)
                draw_colored_polygon(PackedVector2Array([p,p+Vector2(-half,height*.19),p+Vector2(-half*.43,height*.16),p+Vector2(-half*.56,height*.20),p+Vector2(half,height*.18)]),shade)
    draw_texture_rect(haze,Rect2(0,324,1440,102),false,Color("ffffff4a"))

func _terrace() -> void:
    draw_texture_rect(floor_ink,Rect2(0,423,1440,300 if movie else 260),false)
    var shift := camera_x*zoom
    var tile := 158*zoom
    for row in range(-4,3):
        var y := FLOOR_Y+(row-.5)*64*zoom
        var h := 64*zoom
        if y+h < 423 or y > 720:
            continue
        y = maxf(423,y)
        var y2 := FLOOR_Y+(row+.5)*64*zoom
        for col in range(-7,9):
            var x := FOOT_X + (col + .5*(row&1))*tile-fposmod(shift,tile)
            if x+tile < 0 or x > 1440:
                continue
            var n := posmod(col+floori(shift/tile)+row*11,4)
            var r := Rect2(x,y,tile,y2-y)
            draw_rect(r,Color(.63,.73,.68,.016+n*.012))
            draw_rect(r,Color("192f3398"),false,1.5)
            draw_line(Vector2(x+1,y+1),Vector2(x+tile-1,y+1),Color("b9c4a329"),1)
            for j in range(4):
                var p := Vector2(x+tile*(.10+.185*j),y+(y2-y)*(.16+fposmod(n*7+j*5,10)*.07))
                draw_line(p,p+Vector2((j+2)*6,0),Color("b5cbb00f"),1,true)
    draw_rect(Rect2(0,419,1440,8),Color("162f30"))
    draw_rect(Rect2(0,419,1440,1.3),Color("c1bc95"))
    for y in [374,401]:
        draw_rect(Rect2(0,y,1440,9),Color("274442"))
        draw_rect(Rect2(0,y,1440,1.7),Color("98aa8c"))
        draw_rect(Rect2(0,y+8,1440,1.2),Color("122b2b"))
    for j in range(12):
        var x := j*161-fposmod(camera_x*.72,161.0)
        draw_rect(Rect2(x-11,360,22,63),Color("243e3e"))
        draw_rect(Rect2(x-10,362,5,58),Color("5a7164"))
        draw_rect(Rect2(x-4,374,10,29),Color("102d2d95"))
        draw_line(Vector2(x+1,378),Vector2(x+1,399),Color("9da77d55"),1.3,true)
        draw_rect(Rect2(x-13,410,26,4),Color("455f55"))
        draw_rect(Rect2(x-12,367,24,1.5),Color("ac9e6a"))
        draw_rect(Rect2(x-14,413,28,11),Color("2b4844"))
        draw_rect(Rect2(x-14,357,28,8),Color("213a39"))
        draw_rect(Rect2(x-14,356,28,2),Color("94a28a"))
        draw_colored_polygon(PackedVector2Array([Vector2(x-13,356),Vector2(x,346),Vector2(x+13,356)]),Color("547269"))
        draw_line(Vector2(x-13,356),Vector2(x,346),Color("bfc19a"),1.3,true)
        for dir in [-1,1]:
            var p := Vector2(x,376)
            draw_colored_polygon(PackedVector2Array([p,p+Vector2(26*dir,0),p+Vector2(19*dir,10),p+Vector2(16*dir,10),p+Vector2(10*dir,17)]),Color("243e3e"))
    for y in [435,441,636,642]:
        draw_line(Vector2(0,y),Vector2(1440,y),Color("c0aa704d"),1)
    for j in range(-9,10):
        var x := FOOT_X+j*114*zoom-fposmod(shift,114*zoom)
        draw_polyline(PackedVector2Array([Vector2(x-6,639),Vector2(x,633),Vector2(x+6,639),Vector2(x,645),Vector2(x-6,639)]),Color("baa36d79"),1.1,true)

func _scenery() -> void:
    if plain:
        draw_rect(Rect2(0,0,1440,669),Color("284342"))
        for i in range(-1,21):
            var x := i*80-fposmod(camera_x*zoom,80)
            draw_line(Vector2(x,546),Vector2(x,604),Color("abc7b228"),1)
        draw_line(Vector2(0,FLOOR_Y),Vector2(1440,FLOOR_Y),Color("bbd5b76f"),1)
    else:
        _mountains()
        _terrace()
    var feet := Vector2(FOOT_X+lead*zoom,FLOOR_Y)
    var pair := contacts[frame] if contacts.size()==TOTAL else Vector4(-13,0,13,0)
    var w := 30+absf(pair.z-pair.x)*.42
    var umbra := feet+Vector2((pair.x+pair.z)*.43,1.3)*zoom
    draw_set_transform(umbra,0,Vector2(zoom,zoom*.20))
    for i in range(5):
        draw_circle(Vector2.ZERO,w-i*4,Color("0719181e"),true,-1,true)
    for leg in range(2):
        var contact := feet+Vector2(pair[leg*2],1.5)*zoom
        var weight := clampf(1.0+pair[leg*2+1]/14.0,.08,1)
        draw_set_transform(contact,0,Vector2(zoom,zoom*.26))
        for ring in range(3):
            draw_circle(Vector2.ZERO,15-ring*3,Color(.018,.033,.046,.25*weight),true,-1,true)
    draw_set_transform(Vector2.ZERO)
    if pages.is_empty():
        return
    var tile_index := frame%PAGE_SIZE
    var source := Rect2(Vector2(tile_index%6,floori(tile_index/6.0))*TILE,TILE)
    var target := Rect2(feet-FEET*zoom, TILE*zoom)
    draw_texture_rect_region(pages[floori(frame/24.0)],target,source)


func _text(s: String,x: float,y: float,size: int,color: Color,width: float=-1,brush:=false) -> void:
    draw_string(title if brush else font,Vector2(x,y),s,HORIZONTAL_ALIGNMENT_CENTER if width>0 else HORIZONTAL_ALIGNMENT_LEFT,width,size,color)

func _button(r: Rect2,label: String,action: Callable,active:=false,primary:=false) -> void:
    var hot := r.has_point(get_local_mouse_position())
    var fill := Color("395654") if hot else (Color("284e47") if active else Color("1c3534"))
    draw_rect(r, BRASS.lightened(.1) if primary and hot else (BRASS if primary else fill))
    draw_rect(r,BRASS if active or primary else (JADE if hot else RULE),false)
    _text(label,r.position.x,r.get_center().y+6,18,INK if primary else (BRASS if active else PAPER),r.size.x)
    buttons.append({"box":r,"fn":action})

func _hud() -> void:
    draw_rect(Rect2(0,0,1440,78),INK)
    draw_rect(Rect2(0,77,1440,1),BRASS)
    _text("大 千 录",50,52,33,BRASS,-1,true)
    draw_rect(Rect2(198,23,2,33),Color("a96b4f"))
    _text("白衣行者",226,49,24,PAPER,-1,true)
    _text("剑式演示",347,48,17,DIM)
    _text(CLIPS[_segment()],669,51,27,JADE,102,true)
    _button(Rect2(951,18,104,42),"山水" if plain else "素底",func(): plain = not plain,plain)
    for i in range(3):
        var index := i
        _button(Rect2(1078+i*105,18,98,42),["远景","常景","近景"][i],func(): lens = index,lens == i)
    draw_rect(Rect2(0,656,1440,244),PANEL)
    draw_rect(Rect2(0,656,1440,1),RULE)
    for i in range(6):
        var index := i
        _button(Rect2(54+132*i,676,121,44),str(i)+"   "+CLIPS[i],func(): _choose(index),mode==i)
    _text("帧  %03d / 263" % frame,944,706,18,PAPER)
    _text("%05.2f  /  08.25 秒" % (frame/FPS),1114,706,18,JADE)
    _text("32 fps",1323,706,17,DIM)
    var left := RAIL.position.x
    var y := RAIL.get_center().y
    var unit := RAIL.size.x/(TOTAL-1)
    draw_rect(Rect2(left,y-2,RAIL.size.x,4),Color("415958"))
    draw_rect(Rect2(left,y-2,unit*frame,4),JADE)
    if mode:
        draw_rect(Rect2(left+START[mode]*unit,y-7,(END[mode]-1-START[mode])*unit,14),Color("d7bf8134"))
    for i in range(2,6):
        var pos: float = left+START[i]*unit
        draw_line(Vector2(pos,y-10),Vector2(pos,y+10),BRASS,1.4)
    var key := Vector2(left+frame*unit,y)
    draw_circle(key,10,INK,true,-1,true)
    draw_circle(key,7,BRASS,true,-1,true)
    _button(Rect2(54,789,130,53),"暂  停" if playing else "播  放",_toggle,false,true)
    _button(Rect2(197,789,104,53),"上帧",func(): _seek(frame-1))
    _button(Rect2(314,789,104,53),"下帧",func(): _seek(frame+1))
    _button(Rect2(431,789,104,53),"循环" if looping else "单次",func(): looping = not looping,looping)
    for i in range(3):
        var index := i
        _button(Rect2(572+i*93,789,86,53),["¼ 倍","½ 倍","原速"][i],func(): rate=index,rate==i)
    _text("空格  播放 / 暂停       ←  →  逐帧       滚轮  缩放",921,822,17,DIM)
    _text("拖动时间线查看全片      ·      0 连播      1 – 5 选段      L 循环      S 变速      B 背景      Esc 退出",0,880,15,DIM,1440)

func _draw() -> void:
    buttons.clear()
    draw_rect(Rect2(0,0,1440,900),INK)
    if not error.is_empty():
        _text("白衣行者",0,369,36,BRASS,1440,true)
        _text(error,0,442,21,PAPER,1440)
        _text("按 Esc 退出",0,510,17,DIM,1440)
        return
    _scenery()
    if not movie:
        _hud()

func _test_transport() -> void:
    for i in range(TOTAL):
        roots.append(clampi(i-40,0,96)*3.75)
    for i in range(6):
        _choose(i)
        var length: int = END[i]-START[i]
        for j in range(length):
            assert(frame == START[i]+j)
            _advance(1.0/FPS)
        assert(frame==START[i])
        assert(is_equal_approx(origin_offset+roots[frame],roots[END[i]-1]))
        looping=false
        _advance(9)
        assert(not playing and frame==END[i]-1)
        looping=true
    _drag(RAIL.end.x+3)
    assert(frame==263 and not playing)
    _drag(RAIL.position.x-5)
    assert(frame==0)
    _toggle()
    rate=0
    _advance(1)
    assert(frame==8)
    var key := InputEventKey.new()
    key.pressed = true
    key.keycode = KEY_4
    _input(key)
    assert(mode==4 and frame==176)
    key.keycode = KEY_RIGHT
    _input(key)
    assert(not playing and frame==177)
    key.keycode = KEY_END
    _input(key)
    assert(frame==211)
    key.keycode = KEY_L
    _input(key)
    assert(not looping)
    var mouse := InputEventMouseButton.new()
    mouse.position = RAIL.get_center()
    mouse.pressed = true
    mouse.button_index = MOUSE_BUTTON_LEFT
    _input(mouse)
    assert(mode==0 and dragging and frame==132)
    mouse.pressed = false
    _input(mouse)
    assert(not dragging)
    mouse.pressed = true
    mouse.button_index = MOUSE_BUTTON_WHEEL_UP
    _input(mouse)
    assert(lens==2)
    print("PASS segment bounds, 264 frames, loops, scrub and quarter-speed")
    get_tree().quit()

func _evidence() -> void:
    var out_dir := ProjectSettings.globalize_path("res://.godot/testing")
    DirAccess.make_dir_recursive_absolute(out_dir)
    for n in [10,83,158,186,194,227]:
        _seek(n)
        await get_tree().process_frame
        await RenderingServer.frame_post_draw
        var target := out_dir.path_join("sword-%03d.png"%n)
        var code := get_viewport().get_texture().get_image().save_png(target)
        if code != OK:
            get_tree().quit(1)
            return
        print("Saved ",target)
        if args.has("--stage-test"):
            break
    get_tree().quit()


func _export_movie() -> void:
    var out_dir := ProjectSettings.globalize_path("res://.godot/testing/movie")
    DirAccess.make_dir_recursive_absolute(out_dir)
    await get_tree().process_frame
    await RenderingServer.frame_post_draw
    for n in range(TOTAL):
        _seek(n)
        clock = n/FPS
        _process(0.0)
        await RenderingServer.frame_post_draw
        var image := get_viewport().get_texture().get_image()
        if image.get_size() != Vector2i(1440,810):
            push_error("Movie render size mismatch")
            get_tree().quit(1)
            return
        var file := out_dir.path_join("frame-%03d.png"%n)
        if image.save_png(file) != OK:
            push_error("Cannot write "+file)
            get_tree().quit(1)
            return
        if n%32==0:
            print("Frame ",n)
    print("PASS 264 frames, 1440 x 810, 32 fps")
    get_tree().quit()

