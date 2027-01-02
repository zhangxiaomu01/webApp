extends "res://tests/e2e/d57/scene.gd"

var actor:Node3D

func yaw()->float:
    return wrapf(rad_to_deg(actor.rotation.y),-180,180)

func gap(d:int)->float:
    return absf(rad_to_deg(angle_difference(actor.rotation.y,-d*PI/4)))

func hold_dir(d:int,down:bool):
    for k in DIRS[d]:send(k,down)

func reset_south():
    key(KEY_HOME)
    await frames(3)
    for i in (8-game.get("motionDir"))%8:key(KEY_E)
    await frames(2)
    expect(gap(0)<.05,"initial south")

func run():
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(20)
    actor=game.get_node("RigViewport/Actor")
    key(KEY_P)
    for k in [KEY_Q,KEY_E]:
        for i in 8:
            key(k)
            await frames(1)
            expect(gap(game.get("motionDir"))<.05,"review rotation should land immediately")
    for d in range(1,8):
        await reset_south()
        var origin:Vector2=game.get("visual")
        hold_dir(d,true)
        var head:=[yaw()]
        var intervals:=mini(d,8-d)+1
        var remaining:=gap(d)
        for i in intervals:
            await frames(1)
            var delta:Vector2=game.get("visual")-origin
            expect(game.get("motionDir")==d and delta.dot(OFFSETS[d])>0,"logical direction must be immediate")
            expect(gap(d)<remaining and (i!=0 or gap(d)>.05),"non-smooth turn")
            remaining=gap(d)
            head.append(snappedf(yaw(),.01))
        hold_dir(d,false)
        print("south to ",d," displayed yaw degrees ",head)
        expect(remaining<.05,"turn did not settle")
    await reset_south()
    hold_dir(6,true)
    await frames(5)
    hold_dir(6,false)
    await frames(10)
    hold_dir(2,true)
    await frames(1)
    var pose:=[yaw()]
    var turn_before:=gap(2)
    expect(turn_before>0 and turn_before<180,"reversal should be in progress")
    key(KEY_P)
    var fields:=["clock","visual","camera","zoom","motionPhase","motionDir"]
    var snapshots:=[]
    for name in fields:snapshots.append(game.get(name))
    await frames(50)
    expect(absf(yaw()-pose[0])<.01,"turn advanced during pause")
    print("Paused camera start ",snapshots[2]," end ",game.get("camera")," world drift ",snapshots[2].distance_to(game.get("camera")))
    for i in fields.size():expect(snapshots[i]==game.get(fields[i]),"changed during pause "+fields[i])
    key(KEY_P)
    for t in 4:
        await frames(1)
        pose.append(snappedf(yaw(),.01))
    print("East to west with 50 paused frames after tick 1 ",pose)
    expect(gap(2)<.05,"failed to finish reversal")
    hold_dir(2,false)
    hold_dir(6,true)
    await frames(1)
    var before:=yaw()
    hold_dir(6,false)
    hold_dir(1,true)
    await frames(1)
    var step:=absf(rad_to_deg(angle_difference(deg_to_rad(before),actor.rotation.y)))
    expect(step>0 and step<90 and game.get("motionDir")==1,"retarget jump")
    hold_dir(1,false)
    hold_dir(5,true)
    key(KEY_3)
    key(KEY_SPACE)
    await frames(1)
    hold_dir(5,false)
    expect(gap(5)<.05 and game.get("motionClip")==7,"draw must face direction at press")
    hold_dir(3,true)
    for _tick in 50:
        await frames(1)
        expect(gap(5)<.05 and game.get("motionDir")==5,"orientation changed while attacking")
    hold_dir(3,false)
    await frames(15)
    expect(game.get("motionClip")==0,"return phase failed")
    hold_dir(0,true)
    await frames(1)
    hold_dir(0,false)
    key(KEY_HOME)
    await frames(1)
    expect(gap(game.get("motionDir"))<.05,"home did not snap")
    print("Retarget step ",step," degrees, held aim through thrust")
    key(KEY_Z)
    await frames(36)
    hold_dir(6,true)
    send(KEY_SHIFT,true)
    await frames(26)
    key(KEY_P)
    var origin_2:Vector2=game.get("camera")
    var position_2:Vector2=game.get("visual")
    var scale:float=game.get("zoom")
    await frames(50)
    var drift:=origin_2.distance_to(game.get("camera"))
    print("Near running pause after 26 frames distance from hero ",origin_2.distance_to(position_2)," camera drift world ",drift," screen ",drift*scale)
    expect(drift<.0001 and position_2==game.get("visual"),"following while paused")
    hold_dir(6,false)
    send(KEY_SHIFT,false)
    key(KEY_Z)
    await frames(36)
    expect(game.get("zoom")<1.0 and game.get("paused"),"manual zoom frozen")
    if errors==0:print("PASS D57 turning complete")
    quit(1 if errors else 0)
