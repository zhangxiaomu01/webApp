extends SceneTree

const SAVE = "user://bailu-v1.json"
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

func hit(tile: Vector2i, wait: int) -> void:
    mouse(Vector2(34, 90) + Vector2(tile) * 36, MOUSE_BUTTON_RIGHT)
    await frames(wait)

func snapshot() -> Dictionary:
    key(KEY_F5)
    return JSON.parse_string(FileAccess.get_file_as_string(SAVE))

func run() -> void:
    var actual := ProjectSettings.globalize_path(SAVE).replace("\\", "/").simplify_path()
    var sandbox := ProjectSettings.globalize_path("res://tests/e2e/obj").replace("\\", "/").simplify_path()
    if not actual.begins_with(sandbox + "/scene-") or FileAccess.file_exists(SAVE):
        push_error("Refusing to write outside an unused QA save directory. Use scene.ps1.")
        quit(1)
        return
    print("QA save ", actual)
    game = load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(110)
    var initial := snapshot()
    check(initial.Seed == 1701 and initial.People.size() >= 10000, "Q9 default seed and population")
    check(initial.Day == 0 and game.get("paused") == true, "Q9 calendar paused on launch")
    key(KEY_SPACE)
    await frames(110)
    key(KEY_SPACE)
    check(snapshot().Day == 1, "Q9 resume and pause after one calendar day")
    key(KEY_2)
    key(KEY_3)
    key(KEY_1)
    var prior := snapshot()
    check(prior.Day == 452, "Q9 day season year hotkeys")
    key(KEY_SPACE)
    key(KEY_3)
    key(KEY_F9)
    await frames(116)
    check(snapshot() == prior, "Q9 restore returns to saved state and pauses time")
    var move := InputEventKey.new()
    move.keycode = KEY_A
    move.pressed = true
    Input.parse_input_event(move)
    await frames(3)
    move.pressed = false
    Input.parse_input_event(move)
    await frames(5)
    check(snapshot().Hero == prior.Hero - 1, "Q9 A walks west one tile")
    key(KEY_M)
    check(game.get("map") == true, "Q9 M opens atlas")
    await frames(3)
    # Seed 1701, second settlement (259,82) in the 540 x 324 atlas.
    mouse(Vector2(16,72) + Vector2(259,82) * 2, MOUSE_BUTTON_LEFT)
    check(game.get("town") == 1, "Q9 town selection on atlas")
    key(KEY_P)
    key(KEY_4, true)
    key(KEY_2, true)
    key(KEY_ENTER)
    check(game.get("selected") == 41 and game.get("map") == false, "Q9 lookup #42 returns from atlas")
    key(KEY_TAB)
    check(game.get("selected") == 42, "Q9 Tab selects #43")
    key(KEY_P)
    key(KEY_1, true)
    key(KEY_ENTER)
    for i in 5:
        key(KEY_3)
    for i in 8:
        var scroll := InputEventMouseButton.new()
        scroll.pressed = true
        scroll.button_index = MOUSE_BUTTON_WHEEL_UP
        scroll.position = Vector2(1200, 555)
        root.push_input(scroll, true)
    check(game.get("idBase") > 0, "Q9 history scrolled")
    key(KEY_F9)
    check(game.get("idBase") == 0, "Q9 restored history starts at latest entry")
    key(KEY_SPACE)
    key(KEY_R)
    key(KEY_ENTER)
    check(snapshot().Seed == 1702 and game.get("paused") == true, "Q9 seed reset and paused")
    await hit(Vector2i(4,8),110)
    var fight := snapshot()
    check(fight.Hp == 8 and fight.Durability[4] == 2 and fight.Hero != initial.Hero, "Q10 right click walks and hits once")
    await hit(Vector2i(4,8),20)
    await hit(Vector2i(4,8),20)
    check(snapshot().Hp == 6, "Q10 finish bandit with two more clicks")
    await hit(Vector2i(18,4),200)
    await hit(Vector2i(18,4),20)
    check(snapshot().Durability[2] == 0 and snapshot().Lost == 0, "Q10 single breach")
    await hit(Vector2i(16,4),90)
    await hit(Vector2i(16,4),20)
    await hit(Vector2i(16,4),20)
    var flood := snapshot()
    check(flood.Lost == 4 and flood.Grain == 4 and flood.Durability[1] == 0, "Q10 dual breach")
    key(KEY_R)
    key(KEY_ENTER)
    key(KEY_F9)
    check(snapshot() == flood, "Q10 F9 restores entire diverted world after switching seeds")
    if not failed:
        print("PASS scene complete")
    quit(1 if failed else 0)
