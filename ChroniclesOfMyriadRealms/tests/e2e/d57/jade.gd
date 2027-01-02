extends "res://tests/e2e/d57/scene.gd"

# Original full viewport plus the unscaled 3D render target, directly from Godot.
const DIRECTIONS=[6,2,5,3,1,0,6,1]
const ATTACK_IDS=[0,1,2,3,2,0,3,1]
const STRIKES=["Cut","Rise","Thrust","Sweep"]
const TARGETS={"Draw":[16,17],"Cut":[15,17,19,27],"Rise":[37,48],"Thrust":[5,31,55,57],"Sweep":[25,39],"Return":[6,7]}
var folder:=OS.get_environment("D57QA_DIR")
var page:SubViewport
var count:=0

func capture(tag:String):
    var screen:=root.get_texture().get_image()
    var person:=page.get_texture().get_image()
    expect(screen.get_size()==Vector2i(1440,840) and person.get_size()==Vector2i(470,470),"unexpected target dimensions")
    expect(screen.save_png(folder+"/"+tag+".png")==OK,"cannot store "+tag)
    expect(person.save_png(folder+"/"+tag+"-actor.png")==OK,"cannot store actor "+tag)
    count+=1
    print(tag," ",game.get("motionDir")," ",player.current_animation," ",player.current_animation_position)

func run():
    if DisplayServer.get_name()=="headless" or folder.is_empty() or not DirAccess.dir_exists_absolute(folder):
        push_error("Use capture.ps1 with a real graphics device and isolated APPDATA")
        quit(1)
        return
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(12)
    player=game.find_children("*","AnimationPlayer",true,false)[0]
    rig=game.find_children("*","Skeleton3D",true,false)[0]
    page=game.get_node("RigViewport")
    var actor:=page.get_node("Actor") as Node3D
    var hand:=rig.find_bone("hand_R")
    var blade:=rig.find_bone("Sword_R")
    key(KEY_P)
    key(KEY_F2)
    key(KEY_R)
    key(KEY_Z)
    await frames(70)
    expect(game.get("jadeRobe") and not game.get("male") and game.get("hideUi"),"jade robe and UI state")
    expect(absf(game.get("zoom")-2.45)<.001,"near camera required")
    var grip:=Transform3D.IDENTITY
    var ready:=false
    var peak:=0.0
    var peak_basis:=0.0
    var total:=0
    for trial in DIRECTIONS.size():
        var d:int=DIRECTIONS[trial]
        for _step in (d-game.get("motionDir")+8)%8:key(KEY_E)
        await frames(7)
        expect(game.get("motionDir")==d,"heading")
        key(KEY_1+ATTACK_IDS[trial])
        key(KEY_SPACE)
        var saved:={}
        for _tick in 150:
            await RenderingServer.frame_post_draw
            var clip:=str(player.current_animation)
            var f:=roundi(player.current_animation_position*60)
            if clip=="Idle":
                if _tick>10:break
                continue
            expect(game.get("motionDir")==d and absf(angle_difference(actor.rotation.y,-d*PI/4))<.001,"wrong strike orientation")
            if (clip=="Draw" and f>=7) or (clip=="Return" and f<=19) or clip in STRIKES:
                var m:=rig.get_bone_global_pose(hand).affine_inverse()*rig.get_bone_global_pose(blade)
                if not ready:
                    grip=m
                    ready=true
                peak=maxf(peak,m.origin.distance_to(grip.origin))
                for a in 3:peak_basis=maxf(peak_basis,m.basis[a].distance_to(grip.basis[a]))
                total+=1
            var name_tag:="%d-%d-%s-%02d"%[trial,d,clip,f]
            if clip in TARGETS and f in TARGETS[clip] and not saved.has(name_tag):
                capture(name_tag)
                saved[name_tag]=true
        expect(game.get("motionClip")==0,"sword did not finish")
        expect(saved.size()==TARGETS.Draw.size()+TARGETS.Return.size()+TARGETS[STRIKES[ATTACK_IDS[trial]]].size(),"targets missing "+str(saved.keys()))
        await frames(16)
    print("Captured pairs ",count," grip samples ",total," max local position ",peak," basis ",peak_basis)
    expect(total>=720 and peak<.001 and peak_basis<.001,"grip drift")
    expect(not FileAccess.file_exists(SAVE) and not FileAccess.file_exists("user://d57-look.json") and not FileAccess.file_exists("user://d57-look-v2.json"),"save isolation")
    if errors==0:print("PASS D57 jade capture complete")
    quit(1 if errors else 0)
