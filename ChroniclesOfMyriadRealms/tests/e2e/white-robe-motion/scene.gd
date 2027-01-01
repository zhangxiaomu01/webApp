extends SceneTree

var game: Node
var failed:=false
const SAVE = "user://bailu-v2.json"

func _initialize() -> void:
    var path:=ProjectSettings.globalize_path(SAVE).replace("\\","/").simplify_path()
    var home:=ProjectSettings.globalize_path("res://.godot/testing/d42-qa").replace("\\","/").simplify_path()
    if not path.begins_with(home+"/") or FileAccess.file_exists(SAVE):
        push_error("Need a fresh, isolated APPDATA. Use scene.ps1")
        quit(1)
        return
    run.call_deferred()

func check(test: bool, label: String) -> void:
    if test:
        print("PASS ",label)
    else:
        failed=true
        push_error("FAIL "+label)

func frames(count: int) -> void:
    for i in count:
        await process_frame

func send(code: Key, down: bool) -> void:
    var event:=InputEventKey.new()
    event.keycode=code
    event.pressed=down
    root.push_input(event,true)

func key(code: Key) -> void:
    send(code,true)
    send(code,false)

func right_click() -> void:
    for down in [true,false]:
        var event:=InputEventMouseButton.new()
        event.position=Vector2(800,430)
        event.button_index=MOUSE_BUTTON_RIGHT
        event.pressed=down
        root.push_input(event,true)

func walk_x() -> float:
    var pos: Vector2=game.get("visual")
    return pos.x

func steps(n: int) -> void:
    for i in n: key(KEY_N)

func run() -> void:
    var save:=FileAccess.open(SAVE,FileAccess.WRITE)
    save.store_string("D42-test-only")
    save.close()
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(12)
    check(game.get("studyError")=="" and game.get("paused")==true,"weapon study opens paused")
    var start:=walk_x()
    var origin:Vector2=game.get("camera")
    key(KEY_TAB)
    await frames(26)
    var mirror:Vector2=game.get("camera")
    check(walk_x()==start and mirror.x<origin.x-35,"Tab mirrors the viewing direction without walking")
    key(KEY_TAB)
    key(KEY_Z)
    var zoom:float=game.get("zoom")
    await frames(24)
    check(game.get("zoom")>zoom+.2,"Z changes magnification")
    key(KEY_G)
    key(KEY_G)
    check(game.get("studyRate")==2,"G selects quarter rate")
    key(KEY_G)
    key(KEY_F2)
    check(game.get("hideUi")==true,"F2 hides overlay")
    key(KEY_F2)
    # Measure actual travel. The actor is drawn at 64 px per 256 px source height.
    # A 96 px atlas stride thus travels 24 world px over 28 manual steps.
    for i in 3:
        key(KEY_HOME)
        key([KEY_1,KEY_2,KEY_3][i])
        send(KEY_D,true)
        steps(28)
        send(KEY_D,false)
        check(abs(walk_x()-start-24)<.02,"weapon %d moves one right-facing stride"%(i+1))
        send(KEY_A,true)
        steps(28)
        send(KEY_A,false)
        check(abs(walk_x()-start)<.02,"weapon %d retraces stride left"%(i+1))
        key(KEY_HOME)
        if i==1: right_click()
        else: key(KEY_J)
        var duration:int=[48,64,52][i]
        send(KEY_D,true)
        steps(5)
        key(KEY_J)
        steps(duration-5)
        check(abs(walk_x()-start)<.02 and game.get("paused")==true,"weapon %d attack holds ground for %d frames"%[i+1,duration])
        steps(1)
        send(KEY_D,false)
        check(walk_x()>start+.8,"weapon %d repeated J did not restart attack"%(i+1))
    key(KEY_HOME)
    key(KEY_1)
    send(KEY_D,true)
    steps(7)
    key(KEY_J)
    steps(7)
    var planted:=walk_x()
    check(abs(planted-start)<.02 or abs(planted-start-12)<.02,"mid-walk attack lands on double support")
    steps(39)
    check(walk_x()==planted,"held walk input cannot move during attack")
    steps(12)
    send(KEY_D,false)
    check(walk_x()>planted,"held walk resumes after recovery")
    key(KEY_HOME)
    send(KEY_D,true)
    key(KEY_SPACE)
    await frames(18)
    key(KEY_SPACE)
    var stopped:=walk_x()
    await frames(8)
    send(KEY_D,false)
    check(stopped>start+10 and walk_x()==stopped,"continuous playback and pause respect D")
    key(KEY_HOME)
    key(KEY_F5)
    key(KEY_F9)
    check(FileAccess.get_file_as_string(SAVE)=="D42-test-only" and walk_x()==start,"Home resets position, F5/F9 leave V2 save intact")
    if not failed: print("PASS scene complete")
    quit(1 if failed else 0)
