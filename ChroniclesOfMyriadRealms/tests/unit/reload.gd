# Headless lifecycle regression for both the normal scene and --realtime.
extends SceneTree

func _initialize() -> void:
    check_scenes.call_deferred()

func check_scenes() -> void:
    var packed := load("res://Main.tscn") as PackedScene
    var first_loaded := 0
    var first_freed := 0
    for i in range(5):
        var scene := packed.instantiate()
        root.add_child(scene)
        for frame in range(32):
            await process_frame
        if OS.get_cmdline_user_args().has("--realtime") and scene.get_node_or_null("RigViewport") == null:
            push_error("Missing realtime viewport")
            quit(1)
            return
        var active := int(Performance.get_monitor(Performance.OBJECT_COUNT))
        scene.queue_free()
        for frame in range(6):
            await process_frame
        var freed := int(Performance.get_monitor(Performance.OBJECT_COUNT))
        var orphan := int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
        if i == 0:
            first_loaded = active
            first_freed = freed
        # Permit small runtime bookkeeping changes. A whole scene would leave
        # over a hundred additional objects and a growing high-water mark.
        print("Scene ", i+1, " active=", active, " released=", freed, " orphan=", orphan)
        if active > first_loaded+8 or freed > first_freed+8 or orphan > 0:
            push_error("Scene objects survived reload")
            quit(1)
            return
    print("PASS scene reload")
    quit()

