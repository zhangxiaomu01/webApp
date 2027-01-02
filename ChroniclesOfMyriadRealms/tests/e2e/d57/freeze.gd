extends "res://tests/e2e/d57/scene.gd"

const SWITCHES:=[KEY_V,KEY_B,KEY_U,KEY_J,KEY_K,KEY_I,KEY_X,KEY_H,KEY_R,KEY_Y]

func snapshot()->Array:
    var pose:=[]
    for j in rig.get_bone_count():
        pose.append(rig.get_bone_pose(j))
    return pose

func delta(reference:Array)->Array:
    var diff:=[]
    for j in rig.get_bone_count():
        if not rig.get_bone_pose(j).is_equal_approx(reference[j]):
            diff.append(str(rig.get_bone_name(j)))
    return diff

func experiment(test:bool)->Array:
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(16)
    rig=game.find_children("*","Skeleton3D",true,false)[0]
    player=game.find_children("*","AnimationPlayer",true,false)[0]
    key(KEY_3)
    key(KEY_SPACE)
    await frames(41)
    key(KEY_P)
    await frames(2)
    var start:=snapshot()
    var at_time:=player.current_animation_position
    print("Treatment ",test," ",player.current_animation," f=",at_time*60," count=",start.size())
    expect(game.get("paused") and game.get("motionClip")==4 and absf(at_time*60-20)<.01,"thrust phase")
    for k in SWITCHES:
        if test:key(k)
        await frames(3)
        var during:=delta(start)
        if test:key(k)
        await frames(3)
        var after:=delta(start)
        if test: print(OS.get_keycode_string(k)," changed during ",during," after reversal ",after)
        expect(after.is_empty() and player.current_animation_position==at_time,"pose changed after "+OS.get_keycode_string(k))
    key(KEY_P)
    var trajectory:=[]
    for i in 12:
        await frames(1)
        trajectory.append(snapshot())
    game.queue_free()
    await frames(6)
    return trajectory

func run():
    var baseline:=await experiment(false)
    var switched:=await experiment(true)
    var mismatches:=0
    for i in 12:
        for j in baseline[i].size():
            if not baseline[i][j].is_equal_approx(switched[i][j]):mismatches+=1
    print("Different poses across first 12 resumed frames vs untouched control ",mismatches)
    expect(mismatches==0,"resumed pose differs from control")
    if errors==0:print("PASS D57 freeze complete")
    quit(1 if errors else 0)
