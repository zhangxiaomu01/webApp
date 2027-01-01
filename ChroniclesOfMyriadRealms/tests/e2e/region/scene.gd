extends SceneTree

const SAVE = "user://bailu-v2.json"
const V1 = "user://bailu-v1.json"
var game: Node
var failed := false

func _initialize() -> void:
    run.call_deferred()

func check(value: bool, what: String) -> void:
    if value:
        print("PASS ", what)
    else:
        failed = true
        push_error("FAIL " + what)

func key(code: Key, digit := false) -> void:
    for down in [true, false]:
        var event := InputEventKey.new()
        event.keycode = code
        event.pressed = down
        if digit:
            event.unicode = int(code)
        root.push_input(event, true)

func frames(n: int) -> void:
    for i in n:
        await process_frame

func mouse(position: Vector2, button: MouseButton) -> void:
    for down in [true, false]:
        var event := InputEventMouseButton.new()
        event.position = position
        event.button_index = button
        event.pressed = down
        root.push_input(event, true)

func screen(cell: Vector2) -> Vector2:
    var camera: Vector2 = game.get("camera")
    var zoom: float = game.get("zoom")
    return (cell * 36 + Vector2(18,18) - camera) * zoom + Vector2(720,420)

func point(cell: int) -> Vector2:
    return Vector2(cell%132, floori(cell/132.0))

func hit(tile: Vector2, n: int, wait: int) -> void:
    for i in n:
        mouse(screen(tile), MOUSE_BUTTON_RIGHT)
        await frames(wait if i == 0 else 15)

func snapshot() -> Dictionary:
    key(KEY_F5)
    return JSON.parse_string(FileAccess.get_file_as_string(SAVE))

func run() -> void:
    var actual := ProjectSettings.globalize_path(SAVE).replace("\\", "/").simplify_path()
    var sandbox := ProjectSettings.globalize_path("res://tests/e2e/obj").replace("\\", "/").simplify_path()
    if not actual.begins_with(sandbox + "/scene-") or FileAccess.file_exists(SAVE) or FileAccess.file_exists(V1):
        push_error("Refusing to use existing data. Use tests/e2e/scene.ps1 -Region")
        quit(1)
        return
    print("QA save ", actual)
    var sentinel := FileAccess.open(V1, FileAccess.WRITE)
    sentinel.store_string("v1-isolation")
    sentinel.close()
    game = load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(40)
    check(game.get("paused")==false,"S1 calendar runs on launch")
    key(KEY_SPACE)
    var base := snapshot()
    check(base.Seed == 1701 and base.Minute>453 and base.Minute<460 and base.Locals.size()==64 and base.People.size()==10000, "S1 advancing world and residents")
    await frames(32)
    check(snapshot()==base, "S1 pause freezes clock and motion")
    key(KEY_F)
    await frames(40)
    check(game.get("follow")==0 and game.get("life")==true and screen(point(base.Villagers[0])).distance_to(Vector2(558,420))<75, "S2 camera follows carrier")
    key(KEY_TAB)
    check(game.get("follow")==1 and game.get("selected")==1, "S2 Tab tracks next resident")
    key(KEY_P)
    key(KEY_1,true)
    key(KEY_ENTER)
    check(game.get("follow")==0 and game.get("selected")==0, "S2 P finds first resident")
    key(KEY_G)
    await frames(90)
    key(KEY_SPACE)
    var midway := snapshot()
    check(midway.Villagers[0]!=base.Villagers[0] and midway.Villagers[0]!=midway.Locals[0].Work and
        midway.Locals[0].Coins==0, "S2 carrier moving without remote pay")
    key(KEY_T)
    key(KEY_F9)
    check(snapshot()==midway, "S2 restore during walk")
    key(KEY_F)
    key(KEY_T)
    await frames(30)
    var work := snapshot()
    check(work.Minute==midway.Minute+60 and work.Villagers[0]==work.Locals[0].Work and work.Locals[0].Coins==0, "S3 carrier reaches work before wages")
    check(screen(point(work.Locals[0].Work)).distance_to(Vector2(558,420))<40, "S3 following camera crosses bridge")
    mouse(Vector2(1208,188),MOUSE_BUTTON_LEFT)
    await frames(4)
    check(game.get("agenda")==true and game.get("details")==false, "S8 opens agenda tab")
    var d: Dictionary = work.Locals[0]
    var destinations := [d.Meal,d.Work,d.Meal,d.Rest,d.Work,d.Meal,d.Rest,d.Bed]
    for phase in destinations.size():
        mouse(Vector2(1300,275+42*phase),MOUSE_BUTTON_LEFT)
        await frames(25)
        var goal := point(destinations[phase])
        # The carrier's bed is close to the map boundary. Check the requested focus
        # and actual clamped camera rather than assuming every tile can be centered.
        var half := Vector2(720,420)/float(game.get("zoom"))
        var focus := goal*36+Vector2(18,18)
        var expected := focus.clamp(half,Vector2(132,100)*36-half)
        var camera: Vector2 = game.get("camera")
        check(game.get("freeCam")==true and game.get("follow")==-1 and game.get("focus")==focus and
            camera.distance_to(expected)<5 and Rect2(0,56,1080,725).has_point(screen(goal)), "S8 agenda row %d goes to %s"%[phase+1,goal])
    mouse(Vector2(1358,188),MOUSE_BUTTON_LEFT)
    await frames(32)
    check(game.get("follow")==0 and game.get("freeCam")==false and
        screen(point(work.Villagers[0])).distance_to(Vector2(558,420))<40, "S8 follow button returns to resident")
    mouse(Vector2(1278,188),MOUSE_BUTTON_LEFT)
    await frames(4)
    check(game.get("agenda")==false and game.get("details")==true, "S8 biography tab")
    mouse(Vector2(1140,188),MOUSE_BUTTON_LEFT)
    await frames(4)
    check(game.get("details")==false and game.get("agenda")==false and snapshot()==work, "S8 daily tab, no world changes")
    key(KEY_HOME)
    await frames(30)
    check(game.get("follow")==-1 and screen(Vector2(62,49)).distance_to(Vector2(720,420))<160, "S3 Home returns to hero")
    key(KEY_B)
    check(game.get("bird")==true, "S4 region map opens")
    await frames(3)
    mouse(Vector2(80,77)+Vector2(38.5,13.5)*6.8,MOUSE_BUTTON_LEFT)
    await frames(30)
    check(game.get("bird")==false and game.get("freeCam")==true and screen(Vector2(38,13)).distance_to(Vector2(720,420))<80, "S4 region map pans to northern temple")
    check(screen(point(work.Locals[0].Work)).x>1440, "S4 carrier outside camera")
    key(KEY_T)
    key(KEY_M)
    check(game.get("map")==true and game.get("bird")==false, "S4 atlas replaces region map")
    key(KEY_1)
    key(KEY_M)
    var distant := snapshot()
    check(distant.Day==1 and distant.Locals[0].Coins==9 and distant.Locals[0].Meals==4 and distant.Locals[0].Sleeps==1, "S4 work and sleep while region hidden")
    key(KEY_G)
    await frames(45)
    key(KEY_SPACE)
    var faster := snapshot()
    check(faster.Minute>distant.Minute+6, "S4 accelerated clock")
    key(KEY_2)
    key(KEY_F9)
    check(game.get("paused")==true and snapshot()==faster, "S4 F9 undoes seasonal advance and pauses")
    var move := InputEventKey.new()
    move.keycode = KEY_A
    move.pressed = true
    Input.parse_input_event(move)
    await frames(3)
    move.pressed = false
    Input.parse_input_event(move)
    await frames(10)
    check(snapshot().Hero==base.Hero-1, "S4 keyboard control after following and restore")
    key(KEY_R)
    key(KEY_ENTER)
    await frames(24)
    check(snapshot().Seed==1702 and game.get("paused")==true, "S5 new seed and paused")
    await hit(Vector2(66,49),3,45)
    key(KEY_T)
    key(KEY_T)
    var broken := snapshot()
    check(broken.Durability[0]==0 and broken.Locals[0].Blocked and broken.Locals[0].Coins==0 and broken.Locals[1].Coins==3, "S5 west bank bridge damage blocks carrier only")
    key(KEY_R)
    key(KEY_ENTER)
    await frames(20)
    for n in 6:
        mouse(Vector2(720,420),MOUSE_BUTTON_WHEEL_DOWN)
    await frames(40)
    check(game.get("zoom")<0.55, "S6 zoom out to northern works")
    await hit(Vector2(69,31),3,260)
    var first := snapshot()
    check(first.Durability[1]==0 and first.Lost==0, "S6 route from bridge to dam and breach")
    await hit(Vector2(71,31),2,65)
    var flood := snapshot()
    check(flood.Durability[2]==0 and flood.Lost==4 and flood.Locals[1].Phase==8, "S6 diversion sends keeper uphill")
    key(KEY_T)
    var refuge := snapshot()
    check(refuge.Locals[1].Phase==8 and refuge.Villagers[1]==88+132*37, "S6 keeper reaches high ground")
    key(KEY_T)
    key(KEY_F9)
    check(snapshot()==refuge, "S6 reload mid-evacuation")
    key(KEY_T)
    var after := snapshot()
    check(after.Locals[1].Phase!=8 and after.Grain==4 and after.Lost==4, "S6 evacuation finishes once")
    check(FileAccess.get_file_as_string(V1)=="v1-isolation", "S7 legacy save untouched")
    if not failed:
        print("PASS scene complete")
    quit(1 if failed else 0)
