extends SceneTree

# Disposable project only. The supervisor and game write separate append-only
# records so a hung game cannot hide its last known state or process counters.
const SAVE := "user://bailu-v2.json"
const MARK := "D57 isolated test marker"
const KEYS := [[KEY_S],[KEY_A,KEY_S],[KEY_LEFT],[KEY_UP,KEY_LEFT],[KEY_W],[KEY_W,KEY_D],[KEY_RIGHT],[KEY_RIGHT,KEY_DOWN]]
const LOOKS := [[KEY_X,"male","FaceF","FaceM"],[KEY_H,"ponytail","HairLong","HairPony"],[KEY_R,"jadeRobe","RobeWhite","RobeJade"]]
var folder:=OS.get_environment("D57QA_DIR").replace("\\","/").simplify_path()
var mode:=OS.get_environment("D57QA_MODE")
var seconds:=int(OS.get_environment("D57QA_SECONDS"))
var interval:=int(OS.get_environment("D57QA_SAMPLE"))
var game:Node
var rig:Skeleton3D
var player:AnimationPlayer
var mesh:={}
var history:=[]
var stream:FileAccess
var start_ms:=0
var next_ms:=0
var tick:=0
var cycle:=0
var phase:="open"
var expected_clock:=0.0
var start_clock:=0.0
var failed:=false
var home:Vector2
var counters:={"press":0,"appearance":0,"pause":0,"release":0,"focus":0,"attack":0,"walk":0,"run":0,"save":0,"light":0,"zoom":0}
var attacks:={}
var looks:={}
var strengths:={}
var last_us:=0
var switch_until:=-1
var timing:Array[float]=[]
var switched:Array[float]=[]
var draws:=0
var covered_returns:=0
var covered_draws:=0

func stats(values:Array[float])->Dictionary:
    if values.is_empty():return {}
    var sorted:=values.duplicate()
    sorted.sort()
    var n:=sorted.size()
    return {"count":n,"p50":sorted[int(.5*(n-1))],"p95":sorted[int(.95*(n-1))],
        "p99":sorted[int(.99*(n-1))],"max":sorted[-1]}

func render_probe(label:String):
    var view:=root.get_texture().get_image()
    check(view!=null and not view.is_empty(),"no rendered viewport")
    if failed:return
    check(view.save_png(folder+"/"+label+".png")==OK,"cannot write rendered sample")

func _initialize():
    var path:=ProjectSettings.globalize_path(SAVE).replace("\\","/").simplify_path()
    if not folder.contains("/.godot/testing/d57qa/") or not path.begins_with(folder+"/profile/") or FileAccess.file_exists(path) or seconds<=0 or interval<=0:
        push_error("Refusing a non-isolated D57 run")
        quit(2)
        return
    stream=FileAccess.open(folder+"/events.jsonl",FileAccess.WRITE)
    start_ms=Time.get_ticks_msec()
    boot.call_deferred()

func elapsed()->int:
    return Time.get_ticks_msec()-start_ms

func log_event(kind:String):
    var sample:={"kind":kind,"mode":mode,"wall_ms":elapsed(),"frame":tick,"cycle":cycle,"phase":phase,
        "pid":OS.get_process_id(),"counts":counters,"combos":looks.size(),"pairs":attacks.size(),
        "objects":Performance.get_monitor(Performance.OBJECT_COUNT),"nodes":get_node_count(),
        "orphans":Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT),
        "native_bytes":OS.get_static_memory_usage(),"render_bytes":Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)}
    if is_instance_valid(game):
        for field in ["motionDir","motionClip","motionPhase","motionRate","visual","lighting","paused","zoom","male","ponytail","jadeRobe","pendant","clock","pass"]:
            sample[field]=game.get(field)
        sample["clock_delta"]=game.get("clock")-start_clock-expected_clock
        if game.get("hairLevel")!=null:
            sample["strength_sets"]=strengths.size()
            sample["levels"]=[game.get("hairLevel"),game.get("robeLevel"),game.get("charmLevel")]
        if mesh.has("RobePlum"):
            sample["look_count"]=36
            for field in ["plumRobe","sachet","hairSwing","robeSwing","charmSwing"]:
                sample[field]=game.get(field)
    if is_instance_valid(player):
        sample["animation"]=player.current_animation
        sample["position"]=player.current_animation_position
    sample["returns"]=covered_returns
    sample["draws"]=covered_draws
    if mode=="render":
        sample["adapter"]=RenderingServer.get_video_adapter_name()
        sample["display"]=DisplayServer.get_name()
        sample["drawn"]=Engine.get_frames_drawn()
        sample["calls"]=Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
        sample["triangles_and_primitives"]=Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
        sample["frame_ms"]=stats(timing)
        sample["switch_window_ms"]=stats(switched)
        timing.clear()
        switched.clear()
    sample["recent"]=history
    stream.store_line(JSON.stringify(sample))
    stream.flush()
    if kind=="first-error":
        var first:=FileAccess.open(folder+"/first-error.json",FileAccess.WRITE)
        first.store_string(JSON.stringify(sample,"  "))
        first.close()

func note(info:String):
    history.append([tick,info])
    if history.size()>48:history.pop_front()

func check(ok:bool,reason:String):
    if ok or failed:return
    failed=true
    note(reason)
    log_event("first-error")
    push_error("D57 QA "+reason)
    quit(1)

func boot():
    var f:=FileAccess.open(SAVE,FileAccess.WRITE)
    f.store_string(MARK)
    f.close()
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    for i in 36: await process_frame
    var skeletons:=game.find_children("*","Skeleton3D",true,false)
    var players:=game.find_children("*","AnimationPlayer",true,false)
    check(skeletons.size()==1 and players.size()==1,"live rig not found")
    if failed:return
    rig=skeletons[0]
    player=players[0]
    for item in game.find_children("*","MeshInstance3D",true,false):mesh[str(item.name)]=item
    home=game.get("visual")
    check(game.get("paused"),"expected paused start")
    if mode=="render":
        draws=Engine.get_frames_drawn()
        render_probe("start")
        if failed:return
    start_ms=Time.get_ticks_msec()
    next_ms=interval*1000
    start_clock=game.get("clock")
    log_event("start")
    last_us=Time.get_ticks_usec()
    key(KEY_P)
    while not failed:
        await exercise()
        if failed:return
        cycle+=1
        # Complete an in-flight exercise before closing the process.
        if (mode=="fast" and tick>=seconds*60) or (mode!="fast" and elapsed()>=seconds*1000):
            break
    if failed:return
    phase="finish"
    verify_save()
    if mode=="render":
        check(Engine.get_frames_drawn()>draws,"frame counter never advanced")
        render_probe("finish")
    if failed:return
    log_event("end")
    print("PASS D57 soak finished. Cycles ",cycle," inputs ",counters.press," motion seconds ",expected_clock)
    quit(0)

func event(k:Key,down:bool):
    if failed:return
    note(("+" if down else "-")+OS.get_keycode_string(k))
    if down:counters.press+=1
    if down and k in [KEY_X,KEY_H,KEY_R,KEY_V,KEY_B,KEY_Y]:switch_until=tick+3
    var e:=InputEventKey.new()
    e.keycode=k
    e.pressed=down
    root.push_input(e,true)

func key(k:Key):
    event(k,true)
    event(k,false)

func verify_save():
    counters.save+=1
    key(KEY_F5)
    key(KEY_F9)
    check(FileAccess.get_file_as_string(SAVE)==MARK and not FileAccess.file_exists(SAVE+".tmp"),"test save changed")
    check(not FileAccess.file_exists("user://d57-look.json") and not FileAccess.file_exists("user://d57-look-v2.json"),"unexpected auto-save of wardrobe")

func step(n:int):
    for _i in n:
        if failed:return
        var frozen:bool=game.get("paused")
        var speed:float=[1.0,.5,.25][game.get("motionRate")]
        var previous:float=game.get("clock")
        await process_frame
        tick+=1
        var dt:float=game.get("clock")-previous
        var expected:float=0.0 if frozen else speed/60.0
        if mode=="render":
            var now_us:=Time.get_ticks_usec()
            var cost:float=(now_us-last_us)/1000.0
            timing.append(cost)
            if tick<=switch_until:switched.append(cost)
            last_us=now_us
            check((frozen and absf(dt)<.000001) or (not frozen and dt>0 and dt<=.1*speed+.000001),"render clock outside bounds")
            expected=dt
        check(absf(dt-expected)<.00001,"clock step %s vs %s"%[dt,expected])
        expected_clock+=expected
        check(game.get("visual").is_finite() and is_finite(game.get("motionPhase")) and is_finite(game.get("zoom")),"nonfinite state")
        if tick%30==0:
            for j in rig.get_bone_count():
                check(rig.get_bone_pose(j).is_finite(),"invalid joint "+rig.get_bone_name(j))
        var current_ms:=roundi(tick*1000.0/60) if mode=="fast" else elapsed()
        if current_ms>=next_ms:
            next_ms=current_ms+interval*1000
            log_event("sample")
        if mode=="paced":
            var left:=roundi(tick*1000.0/60)-elapsed()
            if left>0:OS.delay_msec(mini(left,20))

func dress():
    if mesh.has("RobePlum"):
        await full_dress()
        return
    var entry:Array=LOOKS[[0,1,0,2,0,1,0,2][counters.appearance%8]]
    var before:bool=game.get(entry[1])
    key(entry[0])
    counters.appearance+=1
    check(game.get(entry[1])!=before,"appearance toggle "+entry[1])
    if counters.appearance%8==0:
        var previous:bool=game.get("pendant")
        key(KEY_V)
        check(previous!=game.get("pendant"),"pendant did not change")
    await step(1)
    var index:=int(game.get("pendant"))
    for look in LOOKS:
        var id:=int(game.get(look[1]))
        check(mesh[look[2+id]].is_visible_in_tree() and not mesh[look[3-id]].is_visible_in_tree(),"appearance visibility "+look[1])
        index=index*2+id
    check(mesh.Pendant.is_visible_in_tree()==game.get("pendant"),"pendant mismatch")
    looks[index]=true

func full_dress():
    # Alternate between the two faces at every step. Cycle the other three
    # slots only as their corresponding digit changes.
    var n:int=counters.appearance%36
    var m:=n%2
    var h:=int(n/2)%2
    var r:=int(n/4)%3
    var c:=int(n/12)%3
    if int(game.get("male"))!=m:key(KEY_X)
    if int(game.get("ponytail"))!=h:key(KEY_H)
    var robe:=int(game.get("jadeRobe"))+2*int(game.get("plumRobe"))
    var charm:=int(game.get("pendant"))+2*int(game.get("sachet"))
    if r!=robe:key(KEY_Y if r==2 or r==0 and robe==2 else KEY_R)
    if c!=charm:
        if c==0 and charm==2:key(KEY_V)
        key(KEY_B if c==2 else KEY_V)
    if n==1 or n==7 or n==13:key([KEY_U,KEY_J,KEY_K][int(n/6)])
    counters.appearance+=1
    await step(1)
    for entry in [["FaceF",m==0],["FaceM",m==1],["HairLong",h==0],["HairPony",h==1],
        ["RobeWhite",r==0],["RobeJade",r==1],["RobePlum",r==2],["Pendant",c==1],["Sachet",c==2]]:
        check(mesh[entry[0]].is_visible_in_tree()==entry[1],"wardrobe mismatch "+entry[0])
    looks[n]=true

func adjust_levels():
    var target:=cycle%27
    for group in 3:
        var setting:=int(target/[1,3,9][group])%3
        var spot:=Vector2(1005+group*134+42*setting,545)
        for pressed in [true,false]:
            var e:=InputEventMouseButton.new()
            e.button_index=MOUSE_BUTTON_LEFT
            e.pressed=pressed
            e.position=spot
            e.global_position=spot
            root.push_input(e,true)
    var code:int=game.get("hairLevel")+3*game.get("robeLevel")+9*game.get("charmLevel")
    check(code==target,"sway choices")
    strengths[code]=true

func exercise():
    phase="home"
    key(KEY_HOME)
    await step(2)
    check(game.get("visual")==home and game.get("motionClip")==0,"home failed")
    var d:=cycle%8
    var style:=(cycle+int(cycle/8))%4
    var sprint:=cycle%3==1
    if cycle%2==0:
        key(KEY_Z)
        counters.zoom+=1
    if cycle%3==0:
        var prior:int=game.get("lighting")
        key(KEY_T)
        counters.light+=1
        check(game.get("lighting")==(prior+1)%3,"lighting")
    if cycle%5==0:key(KEY_F2)
    if cycle%7==0:key(KEY_I)
    if cycle%4==0:verify_save()
    phase="locomotion"
    if sprint:event(KEY_SHIFT,true)
    for k in KEYS[d]:event(k,true)
    await step(7)
    await dress()
    check(game.get("motionDir")==d and game.get("visual").distance_to(home)>.01,"blocked bridge start")
    counters["run" if sprint else "walk"]+=1
    if cycle%4==1:
        root.focus_exited.emit()
        counters.focus+=1
        await step(4)
        var released:Vector2=game.get("visual")
        await step(4)
        check(game.get("visual")==released,"sticky motion after focus loss")
    for k in KEYS[d]:event(k,false)
    if sprint:event(KEY_SHIFT,false)
    await step(6)
    var stopped:Vector2=game.get("visual")
    await step(5)
    check(game.get("visual")==stopped and not game.get("running"),"sticky direction key")
    counters.release+=1
    phase="attack"
    key(KEY_Q)
    key(KEY_E)
    key(KEY_1+style)
    key(KEY_SPACE)
    if player.has_animation("Draw"):
        check(game.get("motionClip")==7,"missing draw")
        covered_draws+=1
        var draw_deadline:=tick+90
        while not failed and game.get("motionClip")==7 and tick<draw_deadline:
            await step(1)
    await step(6)
    check(game.get("motionClip")==style+2 and game.get("motionDir")==d,"wrong attack")
    if not player.has_animation("Draw"):key(KEY_SPACE)
    key(KEY_1+(style+1)%4)
    key(KEY_E)
    await dress()
    check(game.get("motionClip")==style+2 and game.get("motionDir")==d,"attack interrupted")
    phase="pause"
    key(KEY_P)
    counters.pause+=1
    await step(2)
    var t:=player.current_animation_position
    key(KEY_F)
    if game.get("hairLevel")!=null:
        await step(2)
        adjust_levels()
        await step(2)
    var pose:=[]
    for j in rig.get_bone_count():pose.append(rig.get_bone_pose(j))
    await dress()
    await step(5)
    key(KEY_F)
    check(game.get("paused") and player.current_animation_position==t,"pause drift")
    for j in rig.get_bone_count():check(rig.get_bone_pose(j).is_equal_approx(pose[j]),"paused joint "+rig.get_bone_name(j))
    key(KEY_P)
    phase="recover"
    var rate:=cycle%3
    for i in rate:key(KEY_G)
    check(game.get("motionRate")==rate,"slow motion")
    await step(8)
    for i in (3-rate)%3:key(KEY_G)
    check(game.get("motionRate")==0,"restore speed")
    var limit:=tick+180
    var returned:=false
    while not failed and game.get("motionClip")>=2 and tick<limit:
        if game.get("motionClip")==8:returned=true
        await step(1)
    if player.has_animation("Return"):
        check(returned,"missing return")
        if returned:covered_returns+=1
    check(tick<limit and game.get("visual")==stopped,"attack recovery blocked or moved")
    attacks[4*d+style]=true
    counters.attack+=1
    await step(6)
