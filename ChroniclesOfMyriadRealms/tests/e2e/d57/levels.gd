extends "res://tests/e2e/d57/outfit.gd"

const V1:="user://d57-look.json"
const V2:="user://d57-look-v2.json"
const LEGACY:='{"Version":1,"Face":"face.m","Hair":"hair.pony","Robe":"robe.plum","Charm":"charm.sachet","Motion":true,"HairSwing":false,"RobeSwing":true,"CharmSwing":false}'
const BONES:=["hairTip_C","backHem_L","tassel"]

func levels()->Array:
    return [game.get("hairLevel"),game.get("robeLevel"),game.get("charmLevel")]

func point(group:int,level:int):
    await click(1005+134*group+42*level,545)

func put(path:String,body:String):
    var f:=FileAccess.open(path,FileAccess.WRITE)
    f.store_string(body)
    f.close()

func angles()->Array:
    var out:=[]
    for name in BONES:out.append(rig.get_bone_pose_rotation(rig.find_bone(name)))
    return out

func run():
    put(SAVE,MARKER)
    put(V1,LEGACY)
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(24)
    rig=game.find_children("*","Skeleton3D",true,false)[0]
    var original:=options()
    expect(levels()==[1,1,1] and outfit()==[0,0,0,1],"default no auto-load")
    key(KEY_F)
    await frames(3)
    for i in 3:await point(i,2)
    await click(1180,678)
    expect(levels()==[1,1,1] and options()==[1,1,2,2,false,true,false],"legacy levels fallback")
    expect(not FileAccess.file_exists(V2),"implicit v2 write")
    await click(1320,678)
    expect(options()==original,"reset after fallback")
    for a in 3:
        await point(0,a)
        for b in 3:
            await point(1,b)
            for c in 3:
                await point(2,c)
                expect(levels()==[a,b,c] and options()==original,"mixed controls changed another slot")
    print("All 27 level tuples selected via clicks")
    await point(0,0)
    await point(2,1)
    key(KEY_R)
    await frames(3)
    var custom:=options()+levels()
    expect(levels()==[0,2,1] and outfit()[2]==1,"new choice")
    await click(1040,678)
    if not FileAccess.file_exists(V2):
        push_error("no V2")
        quit(1)
        return
    var good:=FileAccess.get_file_as_string(V2)
    var cfg:Dictionary=JSON.parse_string(good)
    expect([int(cfg.Version),int(cfg.HairLevel),int(cfg.RobeLevel),int(cfg.CharmLevel)]==[2,0,2,1],"V2 persisted levels")
    await click(1320,678)
    expect(levels()==[1,1,1],"reset levels")
    await click(1180,678)
    expect(options()+levels()==custom,"V2 not preferred")
    await click(1320,678)
    for field in ["Version","HairLevel","RobeLevel","CharmLevel"]:cfg[field]=int(cfg[field])
    expect(JSON.parse_string(JSON.stringify(cfg))==JSON.parse_string(good),"bad base fixture")
    var errors_tested:=0
    var cases:=[LEGACY,good.replace('"HairLevel": 0','"HairLevel": 0, "HairLevel": 1')]
    for field in ["HairLevel","RobeLevel","CharmLevel"]:
        for value in [-1,3,1.5,"0",null]:
            var broken:=cfg.duplicate()
            if value==null:broken.erase(field)
            else:broken[field]=value
            cases.append(JSON.stringify(broken))
    for body in cases:
        expect(body!=good,"invalid fixture")
        put(V2,body)
        await click(1180,678)
        expect(options()==original and levels()==[1,1,1] and FileAccess.get_file_as_string(V2)==body,"bad V2 must not fall through")
        errors_tested+=1
    print("V1 explicit read, V2 precedence, protected old file, rejected ",errors_tested," invalid files")
    put(V2,good)
    key(KEY_F)
    key(KEY_P)
    send(KEY_D,true)
    send(KEY_SHIFT,true)
    await frames(45)
    key(KEY_P)
    key(KEY_F)
    await frames(4)
    var start:=angles()
    var t:float=game.get("clock")
    for i in 3:
        key([KEY_U,KEY_J,KEY_K][i])
        await frames(2)
        var none:Quaternion=angles()[i]
        key([KEY_U,KEY_J,KEY_K][i])
        var deg:=[]
        for level in 3:
            await point(i,level)
            var ar:=angles()
            deg.append(snappedf(rad_to_deg(none.angle_to(ar[i])),.001))
            for j in 3:
                if i!=j:expect(start[j].is_equal_approx(ar[j]),"level changed another group")
        print(BONES[i]," degrees for light / standard / strong ",deg)
        expect(deg[0]<deg[1] and deg[1]<=deg[2],"intensity has no measurable effect")
        await point(i,1)
        expect(start[i].is_equal_approx(angles()[i]),"level reversal")
    expect(t==game.get("clock"),"time advanced during pause")
    send(KEY_D,false)
    send(KEY_SHIFT,false)
    expect(FileAccess.get_file_as_string(V1)==LEGACY and FileAccess.get_file_as_string(SAVE)==MARKER,"legacy save modified")
    if errors==0:print("PASS D57 levels complete")
    quit(1 if errors else 0)
