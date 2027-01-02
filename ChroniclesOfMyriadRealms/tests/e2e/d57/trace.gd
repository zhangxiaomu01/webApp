extends "res://tests/e2e/d57/scene.gd"

# Replay regular input at 30 Hz. Keep the sword tip in the moving scabbard
# frame, so neither camera lag nor torso movement is counted as slippage.
const WATCH=["hairTip_C","backHem_L","beltTip","pendant","tassel"]
const WINDOWS=[0,15,22,67,74,121,128,151,158,223,241,268,275,314,330,337,384,391]

func replay(f:int):
    match f:
        15: send(KEY_D,true)
        67: send(KEY_SHIFT,true)
        121:
            send(KEY_D,false)
            send(KEY_SHIFT,false)
        151:
            send(KEY_A,true)
            send(KEY_SHIFT,true)
        223: send(KEY_W,true)
        241:
            send(KEY_W,false)
            send(KEY_A,false)
            send(KEY_S,true)
        268:
            send(KEY_S,false)
            send(KEY_SHIFT,false)
        314:
            key(KEY_X)
            key(KEY_H)
            key(KEY_R)
        330:
            send(KEY_D,true)
            send(KEY_SHIFT,true)
        384:
            send(KEY_D,false)
            send(KEY_SHIFT,false)

func bone(n:String)->Transform3D:
    return rig.get_bone_global_pose(rig.find_bone(n))

func run():
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(24)
    rig=game.find_children("*","Skeleton3D",true,false)[0]
    player=game.find_children("*","AnimationPlayer",true,false)[0]
    lens=game.get_node("RigViewport").get_camera_3d()
    for part in game.find_children("*","MeshInstance3D",true,false):
        mesh[str(part.name)]=part
    blade_setup()
    var zero:Vector3=bone("sheath").affine_inverse()*bone("Sword_R")*tip
    var peaks:={}
    var base:={}
    key(KEY_Z)
    key(KEY_P)
    print("Neutral sword tip in sheath space ",zero," tracked radians per bone converted to degrees ",WATCH)
    print("frame dir clip visibleSword tipDrift_in_model_units restDeviation_deg")
    for f in 430:
        replay(f)
        await frames(1)
        if f>=149 and f<=157:
            var actor:=game.get_node("RigViewport/Actor") as Node3D
            print("turn ",f," logical ",game.get("motionDir")," yaw ",snappedf(wrapf(rad_to_deg(actor.rotation.y),-180,180),.01)," at ",game.get("visual"))
        var point:Vector3=bone("sheath").affine_inverse()*bone("Sword_R")*tip
        var error:=point.distance_to(zero)
        var marker:=0
        for w in WINDOWS:
            if w<=f: marker=w
        if not peaks.has(marker) or error>peaks[marker][0]:peaks[marker]=[snappedf(error,.00001),f]
        var angles:=[]
        for n in WATCH:
            var rot:=rig.get_bone_pose_rotation(rig.find_bone(n))
            if f==0:base[n]=rot
            angles.append(snappedf(rad_to_deg(rot.angle_to(base[n])),.01))
        if f in WINDOWS or f in [82,93,161,226,244,262,285,300,316,349,404,429] or (f>=266 and f<=278) or (f>=384 and f<=396):
            print(f," ",game.get("motionDir")," ",player.current_animation," ",mesh.Sword.is_visible_in_tree()," ",snappedf(error,.00001)," ",angles)
        presentation()
        expect(is_finite(error),"blade coordinates")
    print("Peak drift by segment [error, frame] ",peaks)
    if errors==0:print("PASS D57 trace complete. Review drift separately.")
    quit(1 if errors else 0)
