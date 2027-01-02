extends SceneTree

# Driven by render_bench.ps1. The real window runs at wall-clock speed.
# Capture intervals at the render server's post-draw boundary without readback.
var game: Node
var realtime := false
var smoke := false
var failed := false
var directory := ""
var name_now := ""
var profile := {}
var phases: Array[Dictionary] = []
var switches: Array[Dictionary] = []
var start_tick := 0
var last_tick := 0
var offset_ms := 0.0
var elapsed := PackedFloat64Array()
var frame_ms := PackedFloat64Array()
var markers := PackedInt32Array()
var current := {}
var next_probe := 0
var marker := -1
var processed := 0
var focus_misses := 0

func _initialize() -> void:
    directory = OS.get_environment("D57_RENDER_OUT").replace("\\","/").simplify_path()
    var safe := ProjectSettings.globalize_path("res://.godot/testing/d57/bench/").replace("\\","/").simplify_path().trim_suffix("/")
    var data := OS.get_environment("APPDATA").replace("\\","/").simplify_path()
    if not directory.begins_with(safe+"/") or not data.begins_with(directory+"/") or DisplayServer.get_name()=="headless":
        push_error("Use render_bench.ps1 with an isolated directory and a real display")
        quit(1)
        return
    var pid := FileAccess.open(directory+"/process.txt",FileAccess.WRITE)
    pid.store_line(str(OS.get_process_id()))
    pid.close()
    var options := OS.get_cmdline_user_args()
    realtime = options.has("--realtime")
    smoke = options.has("--bench-smoke")
    if options.has("--bench-free"):
        Engine.max_fps=0
        DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
    # Convert monotonic ticks to epoch time once for joining process samplers.
    offset_ms = Time.get_unix_time_from_system()*1000.0 - Time.get_ticks_usec()/1000.0
    run.call_deferred()

func check(ok:bool, reason:String) -> void:
    if not ok:
        push_error(reason)
        failed=true

func send(code:Key,down:bool) -> void:
    var e := InputEventKey.new()
    e.keycode=code
    e.pressed=down
    root.push_input(e,true)

func tap(code:Key) -> void:
    send(code,true)
    send(code,false)

func settle(seconds:float) -> void:
    var stop := Time.get_ticks_usec()+int(seconds*1e6)
    while Time.get_ticks_usec()<stop:
        await RenderingServer.frame_post_draw

func probe() -> void:
    var m := Performance
    current.draw_calls_peak=maxi(current.draw_calls_peak,int(m.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
    current.primitives_peak=maxi(current.primitives_peak,int(m.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
    current.texture_peak_bytes=maxi(current.texture_peak_bytes,int(m.get_monitor(Performance.RENDER_TEXTURE_MEM_USED)))
    current.buffer_peak_bytes=maxi(current.buffer_peak_bytes,int(m.get_monitor(Performance.RENDER_BUFFER_MEM_USED)))
    current.video_peak_bytes=maxi(current.video_peak_bytes,int(m.get_monitor(Performance.RENDER_VIDEO_MEM_USED)))
    current.engine_static_peak_bytes=maxi(current.engine_static_peak_bytes,int(m.get_monitor(Performance.MEMORY_STATIC)))
    current.objects_peak=maxi(current.objects_peak,int(m.get_monitor(Performance.OBJECT_COUNT)))
    current.resources_peak=maxi(current.resources_peak,int(m.get_monitor(Performance.OBJECT_RESOURCE_COUNT)))
    current.nodes_peak=maxi(current.nodes_peak,int(m.get_monitor(Performance.OBJECT_NODE_COUNT)))
    if not DisplayServer.window_is_focused(): focus_misses+=1
    current.samples+=1
    check(DisplayServer.window_can_draw() and DisplayServer.window_get_size()==Vector2i(1440,840),"Window minimized or resized")

func begin(name:String) -> void:
    # Exclude previous stage's statistics and controller setup from the interval.
    await RenderingServer.frame_post_draw
    name_now=name
    processed=frame_ms.size()
    marker=-1
    focus_misses=0
    current={"phase":name,"start_index":processed,"draw_calls_peak":0,"primitives_peak":0,
        "texture_peak_bytes":0,"buffer_peak_bytes":0,"video_peak_bytes":0,"engine_static_peak_bytes":0,
        "objects_peak":0,"resources_peak":0,"nodes_peak":0,"samples":0}
    start_tick=Time.get_ticks_usec()
    current.start_ms=offset_ms+start_tick/1000.0
    next_probe=start_tick
    last_tick=start_tick

func record() -> void:
    var tick:=Time.get_ticks_usec()
    frame_ms.append((tick-last_tick)/1000.0)
    elapsed.append(tick/1000.0)
    markers.append(marker)
    marker=-1
    last_tick=tick
    if tick>=next_probe:
        probe()
        next_probe=tick+50000

func measure(seconds:float) -> void:
    var until:=Time.get_ticks_usec()+int(seconds*1e6)
    while last_tick<until:
        await RenderingServer.frame_post_draw
        record()

func percentile(sorted:PackedFloat64Array, q:float) -> float:
    return sorted[maxi(0,ceili(q*sorted.size())-1)]

func finish() -> void:
    var times:=frame_ms.slice(processed)
    if times.is_empty():
        check(false,"Empty measurement "+name_now)
        return
    times.sort()
    current.end_ms=offset_ms+last_tick/1000.0
    current.frames=times.size()
    current.focus_misses=focus_misses
    current.duration_s=(last_tick-start_tick)/1e6
    current.fps=times.size()/current.duration_s
    current.p50_ms=percentile(times,.5)
    current.p95_ms=percentile(times,.95)
    current.p99_ms=percentile(times,.99)
    current.max_ms=times[-1]
    current.over_20ms=0
    current.over_33ms=0
    for t in times:
        if t>20:current.over_20ms+=1
        if t>1000.0/30:current.over_33ms+=1
    if not switches.is_empty() and name_now=="outfits_near":
        var latency:=PackedFloat64Array()
        for sample in switches:latency.append(sample.input_to_draw_ms)
        latency.sort()
        current.change_count=latency.size()
        current.change_p50_ms=percentile(latency,.5)
        current.change_p95_ms=percentile(latency,.95)
        current.change_max_ms=latency[-1]
    phases.append(current)
    print("%-21s %5d frames %7.1f fps  p50 %.2f ms  p95 %.2f ms  max %.2f ms"%
          [name_now,times.size(),current.fps,current.p50_ms,current.p95_ms,current.max_ms])

func hold(name:String, seconds:float) -> void:
    await begin(name)
    await measure(seconds)
    finish()

func locomotion(name:String,sprint:bool) -> void:
    tap(KEY_HOME)
    if realtime and sprint:
        tap(KEY_Z)
        await settle(.92)
    var count:=1 if smoke else 2
    var span:=.19 if smoke else .90
    await begin(name)
    for rep in count:
        for direction in [KEY_D,KEY_A]:
            var pos:Vector2=game.get("visual")
            if sprint:send(KEY_SHIFT,true)
            send(direction,true)
            await measure(span)
            send(direction,false)
            if sprint:send(KEY_SHIFT,false)
            check((game.get("visual") as Vector2).distance_to(pos)>3,"Movement blocked")
            if sprint:check(game.get("running"),"Expected Run")
            await measure(.10 if smoke else .23)
            check(game.get("motionClip")==0,"Did not stop")
    finish()

func sword(name:String) -> void:
    await begin(name)
    for index in 4:
        tap(KEY_1+index)
        tap(KEY_SPACE)
        var active:=false
        var deadline:=last_tick+4000000
        while last_tick<deadline:
            await RenderingServer.frame_post_draw
            record()
            var clip:int=game.get("motionClip")
            if clip==index+2:active=true
            if clip==0:break
        check(active and game.get("motionClip")==0,"Invalid sword cycle")
    finish()

func outfit() -> Array:
    return [int(game.get("male")),int(game.get("ponytail")),
            int(game.get("jadeRobe"))+2*int(game.get("plumRobe")),
            int(game.get("pendant"))+2*int(game.get("sachet"))]

func choose(m:int,h:int,r:int,c:int) -> void:
    var prior:=outfit()
    if prior[0]!=m:tap(KEY_X)
    if prior[1]!=h:tap(KEY_H)
    if prior[2]!=r:
        if r==0:tap(KEY_Y if prior[2]==2 else KEY_R)
        else:tap(KEY_R if r==1 else KEY_Y)
    if prior[3]!=c:
        if c==0 and prior[3]==2:tap(KEY_V)
        tap(KEY_B if c==2 else KEY_V)

func clothes() -> void:
    await begin("outfits_near")
    for m in 2:
        for h in 2:
            for r in 3:
                for c in 3:
                    marker=switches.size()
                    var before:=Time.get_ticks_usec()
                    choose(m,h,r,c)
                    await RenderingServer.frame_post_draw
                    record()
                    var delay:=(last_tick-before)/1000.0
                    check(outfit()==[m,h,r,c],"Incorrect outfit")
                    switches.append({"index":switches.size(),"look":[m,h,r,c],"input_to_draw_ms":delay})
                    if not smoke:await measure(.098)
    finish()
    choose(0,0,0,1)
    await settle(.12)

func zoom_cycles() -> void:
    await begin("zoom_roundtrips")
    var transitions:=PackedFloat64Array()
    var count:=2 if smoke else 6
    for i in count:
        var target:=.87 if i%2==0 else 2.45
        var before:=Time.get_ticks_usec()
        tap(KEY_Z)
        while last_tick<before+2000000:
            await RenderingServer.frame_post_draw
            record()
            if absf(float(game.get("zoom"))-target)<.001:break
        check(absf(float(game.get("zoom"))-target)<.001,"Zoom did not settle")
        transitions.append((last_tick-before)/1000.0)
    current.zoom_ms=transitions
    finish()

func record_files() -> void:
    var raw:=FileAccess.open(directory+"/frames.csv",FileAccess.WRITE)
    raw.store_line("phase,index,engine_tick_ms,interval_ms,look_change")
    for p in phases:
        for i in range(p.start_index,p.start_index+p.frames):
            raw.store_line("%s,%d,%.3f,%.3f,%d"%[p.phase,i,elapsed[i],frame_ms[i],markers[i]])
    raw.close()
    profile.phases=phases
    profile.changes=switches
    profile.ok=not failed
    var f:=FileAccess.open(directory+"/report.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(profile,"  ",false,true))
    f.close()

func run() -> void:
    var started:=Time.get_ticks_usec()
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    var ready:=Time.get_ticks_usec()
    await RenderingServer.frame_post_draw
    var first:=Time.get_ticks_usec()
    check(DisplayServer.get_name()!="headless" and DisplayServer.window_can_draw(),"Expected a real window")
    check(game.get("motionError")=="" and not game.get("paused"),"Startup error")
    check(game.get("realtime")==realtime and game.get("bailu"),"Wrong game mode")
    check(game.has_node("RigViewport")==realtime,"Unexpected SubViewport count")
    check(absf(float(game.get("zoom"))-.87)<.001,"Must start at wide zoom")
    profile={"mode":"realtime" if realtime else "bailu","smoke":smoke,
        "godot":Engine.get_version_info().string,"driver":RenderingServer.get_video_adapter_name(),
        "api":RenderingServer.get_video_adapter_api_version(),"display":DisplayServer.get_name(),
        "resolution":str(DisplayServer.window_get_size()),"fps_cap":Engine.max_fps,
        "vsync":DisplayServer.window_get_vsync_mode(),"engine_first_draw_ms":first/1000.0,
        "scene_ready_ms":(ready-started)/1000.0,"scene_first_draw_ms":(first-started)/1000.0,
        "first_epoch_ms":offset_ms+first/1000.0}
    if failed:
        quit(1)
        return
    await settle(.15 if smoke else 1.6)
    await hold("idle_wide",.15 if smoke else 3.)
    await locomotion("walk_wide",false)
    tap(KEY_HOME)
    await settle(.12)
    if not smoke:await sword("sword_wide")
    if realtime:
        tap(KEY_Z)
        await settle(.96)
        check(absf(float(game.get("zoom"))-2.45)<.001,"Near shot required")
        var rig_view:=game.get_node("RigViewport") as SubViewport
        profile.near_target=str(rig_view.size)
        profile.mesh_nodes=game.find_children("*","MeshInstance3D",true,false).size()
        await hold("idle_near",.15 if smoke else 3.)
        await locomotion("run_near",true)
        tap(KEY_I)
        check(not game.get("inertia"),"Swing switch")
        await locomotion("run_no_swing",true)
        tap(KEY_I)
        if not smoke:await sword("sword_near")
        await clothes()
        tap(KEY_6)
        await settle(.14)
        var light_index:=0
        for label in ["lamp_day","lamp_dusk","lamp_night"]:
            check(game.get("lighting")==light_index,"Lighting mode mismatch")
            await hold(label,.12 if smoke else 1.8)
            tap(KEY_T)
            await settle(.12)
            light_index+=1
        await zoom_cycles()
    check(not FileAccess.file_exists("user://bailu-v2.json") and not FileAccess.file_exists("user://d57-look.json"),"Unexpected save")
    record_files()
    game.queue_free()
    await process_frame
    await process_frame
    if not failed:print("PASS rendered benchmark")
    quit(1 if failed else 0)
