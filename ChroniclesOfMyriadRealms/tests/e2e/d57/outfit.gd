extends "res://tests/e2e/d57/scene.gd"

var STYLE:="user://d57-look.json"
const SWAY:=["hairSwing","robeSwing","charmSwing"]

func outfit()->Array:
    return [int(game.get("male")),int(game.get("ponytail")),
            int(game.get("jadeRobe"))+2*int(game.get("plumRobe")),
            int(game.get("pendant"))+2*int(game.get("sachet"))]

func options()->Array:
    return outfit()+[game.get("hairSwing"),game.get("robeSwing"),game.get("charmSwing")]

func click(x:int,y:int):
    for down in [true,false]:
        var e:=InputEventMouseButton.new()
        e.position=Vector2(x,y)
        e.global_position=e.position
        e.button_index=MOUSE_BUTTON_LEFT
        e.pressed=down
        root.push_input(e,true)
    await frames(3)

func choose(m:int,h:int,r:int,c:int):
    var prior:=outfit()
    if prior[0]!=m:key(KEY_X)
    if prior[1]!=h:key(KEY_H)
    if prior[2]!=r:
        if r==0:key(KEY_Y if prior[2]==2 else KEY_R)
        else:key(KEY_Y if r==2 else KEY_R)
    if prior[3]!=c:
        if c==0 and prior[3]==2:key(KEY_V)
        key(KEY_B if c==2 else KEY_V)
    await frames(1)
    presentation()
    expect(outfit()==[m,h,r,c],"wrong keyboard selection "+str(outfit())+" expected "+str([m,h,r,c]))

func all_looks():
    var count:=0
    for m in 2:
        for h in 2:
            for r in 3:
                for c in 3:
                    await choose(m,h,r,c)
                    count+=1
    print("Finished ",count," combinations while ",player.current_animation)

func check_sway():
    # With a frozen phase and a non-zero running impulse, each switch must
    # remove only its own correction. Compare local rotations, not ancestors.
    var names:=["hairTip_C","backHem_L","tassel"]
    for i in 3:
        var before:=[]
        for n in names:before.append(rig.get_bone_pose_rotation(rig.find_bone(n)))
        key([KEY_U,KEY_J,KEY_K][i])
        await frames(2)
        var diff:=[]
        for j in 3:
            var q:Quaternion=before[j]
            var delta:=rad_to_deg(q.angle_to(rig.get_bone_pose_rotation(rig.find_bone(names[j]))))
            diff.append(snappedf(delta,.001))
            expect(delta>.05 if i==j else delta<.05,"sway isolation "+SWAY[i]+" "+names[j])
        print("Disabled ",SWAY[i]," local deltas in degrees ",diff)
    for k in [KEY_U,KEY_J,KEY_K]:key(k)

func run():
    var f:=FileAccess.open(SAVE,FileAccess.WRITE)
    f.store_string(MARKER)
    f.close()
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(32)
    rig=game.find_children("*","Skeleton3D",true,false)[0]
    player=game.find_children("*","AnimationPlayer",true,false)[0]
    for part in game.find_children("*","MeshInstance3D",true,false):
        mesh[str(part.name)]=part
    expect(mesh.has("RobePlum") and mesh.has("Sachet"),"missing wardrobe parts")
    if game.get("hairLevel")!=null:STYLE="user://d57-look-v2.json"
    var defaults:=options()
    print("Initial outfit ",defaults)
    expect(defaults==[0,0,0,1,true,true,true],"initial appearance")
    expect(not FileAccess.file_exists(STYLE),"unexpected initial style file")
    await all_looks()
    expect(game.get("paused"),"wardrobe unpaused gameplay")
    key(KEY_P)
    send(KEY_D,true)
    send(KEY_SHIFT,true)
    await all_looks()
    expect(player.current_animation=="Run","changes interrupted motion")
    await frames(12)
    key(KEY_P)
    await frames(2)
    await check_sway()
    key(KEY_P)
    send(KEY_SHIFT,false)
    send(KEY_D,false)
    await frames(16)
    key(KEY_1)
    key(KEY_SPACE)
    await all_looks()
    expect(game.get("motionClip")==2,"changes interrupted attack")
    await frames(57)
    expect(game.get("motionClip")==8,"expected return phase")
    await choose(0,0,0,1)
    await frames(44)
    expect(game.get("motionClip")==0,"action did not finish")
    key(KEY_P)
    for i in 3:
        var k:int=[KEY_U,KEY_J,KEY_K][i]
        key(k)
        for j in 3:expect(game.get(SWAY[j])==(j!=i),"independent sway "+SWAY[i])
        key(k)
    key(KEY_F5)
    key(KEY_F9)
    expect(not FileAccess.file_exists(STYLE),"implicit style save")
    key(KEY_F)
    await frames(5)
    expect(game.get("closet"),"panel did not open")
    await click(1180,678)
    expect(options()==defaults and not FileAccess.file_exists(STYLE),"load missing style changes state")
    await click(1290,220)
    await click(1290,280)
    await click(1320,340)
    await click(1320,400)
    await click(1040,503)
    await click(1320,503)
    var custom:=options()
    print("Panel selected ",custom)
    expect(custom==[1,1,2,2,false,true,false],"panel choices")
    presentation()
    await click(1040,678)
    if not FileAccess.file_exists(STYLE):
        push_error("No explicit style file")
        quit(1)
        return
    var content:=FileAccess.get_file_as_string(STYLE)
    var doc=JSON.parse_string(content)
    expect(doc is Dictionary and doc.Face=="face.m" and doc.Hair=="hair.pony" and doc.Robe=="robe.plum" and doc.Charm=="charm.sachet","saved slot IDs")
    expect(not FileAccess.file_exists(STYLE+".tmp"),"leftover style temp file")
    await click(1320,678)
    expect(options()==defaults,"reset appearance")
    expect(FileAccess.get_file_as_string(STYLE)==content,"reset overwrote style")
    await click(1180,678)
    expect(options()==custom,"saved look or sway did not reload")
    presentation()
    await click(1100,220)
    await click(1100,280)
    await click(1180,340)
    await click(1040,400)
    await click(1180,503)
    expect(options()==[0,0,1,0,false,false,false],"second set of panel controls")
    await click(1040,340)
    await click(1180,400)
    expect(outfit()==[0,0,0,1],"white and pendant")
    var old:=options()
    for invalid in ["{broken","{}",content.replace("robe.plum","robe.unknown"),content.replace('"Version": '+str(int(doc.Version)),'"Version": 9'),content+" ".repeat(8192)]:
        expect(invalid!=content,"invalid save setup")
        var bad:=FileAccess.open(STYLE,FileAccess.WRITE)
        bad.store_string(invalid)
        bad.close()
        await click(1180,678)
        expect(options()==old and FileAccess.get_file_as_string(STYLE)==invalid,"bad load changed appearance or file")
        presentation()
    print("Rejected malformed, missing-field, bad part ID, wrong version and oversized data")
    key(KEY_F)
    var valid:=FileAccess.open(STYLE,FileAccess.WRITE)
    valid.store_string(content)
    valid.close()
    game.queue_free()
    await frames(6)
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(32)
    expect(options()==defaults,"unexpected automatic appearance load")
    key(KEY_F)
    await frames(4)
    await click(1180,678)
    expect(options()==custom and FileAccess.get_file_as_string(STYLE)==content,"explicit recall after scene reload")
    expect(FileAccess.get_file_as_string(SAVE)==MARKER and not FileAccess.file_exists(SAVE+".tmp"),"v2 save changed")
    print("Checked absent, saved, reset, load and invalid style data, independent movement toggles and v2 save")
    if errors==0:print("PASS D57 outfit complete")
    quit(1 if errors else 0)
