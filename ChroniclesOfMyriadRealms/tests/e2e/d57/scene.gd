extends SceneTree

# Use only with the disposable APPDATA created by scene.ps1.
const SAVE := "user://bailu-v2.json"
const MARKER := "D57 disposable save"
const PAIRS := [["FaceF","FaceM"],["HairLong","HairPony"],["RobeWhite","RobeJade"]]
const FLAGS := ["male","ponytail","jadeRobe"]
const BUTTONS := [KEY_X,KEY_H,KEY_R]
const ATTACKS := ["Cut","Rise","Thrust","Sweep","Run","Draw","Return"]
const DIRS := [[KEY_S],[KEY_A,KEY_S],[KEY_LEFT],[KEY_UP,KEY_LEFT],[KEY_W],[KEY_W,KEY_D],[KEY_RIGHT],[KEY_RIGHT,KEY_DOWN]]
const OFFSETS := [Vector2.DOWN,Vector2(-1,1),Vector2.LEFT,Vector2(-1,-1),Vector2.UP,Vector2(1,-1),Vector2.RIGHT,Vector2(1,1)]
var game: Node
var rig: Skeleton3D
var player: AnimationPlayer
var errors := 0
var mesh := {}
var lens:Camera3D
var sword_local:=PackedVector3Array()
var min_edge:=INF
var at:=""
var min_z:=INF
var tip:=Vector3.ZERO
var seated:=Vector3.ZERO
var seated_peak:=0.0
var seated_at:=""

func blade_setup():
    var sword:=mesh.Sword as MeshInstance3D
    var arrays:=sword.mesh.surface_get_arrays(0)
    var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
    var ids:PackedInt32Array=arrays[Mesh.ARRAY_BONES]
    var w:PackedFloat32Array=arrays[Mesh.ARRAY_WEIGHTS]
    var skin:=sword.skin
    var joint:=rig.find_bone("Sword_R")
    var slot:=-1
    for j in skin.get_bind_count():
        if skin.get_bind_name(j)=="Sword_R" or skin.get_bind_bone(j)==joint: slot=j
    expect(slot>=0,"sword bind")
    for i in ids.size():
        if w[i]>.000001: expect(ids[i]==slot,"nonrigid blade")
    sword_local=skin.get_bind_pose(slot)*v
    for vertex in sword_local:
        if vertex.length()>tip.length(): tip=vertex
    if rig.find_bone("sheath")>=0:seated=sheath_point()
    print("Sword vertices ",v.size()," tip ",tip," target ",lens.get_viewport().size," orthographic size ",lens.size)

func sheath_point()->Vector3:
    return rig.get_bone_global_pose(rig.find_bone("sheath")).affine_inverse()*rig.get_bone_global_pose(rig.find_bone("Sword_R"))*tip

func blade_bounds(d:int,i:int,tick:int):
    var transform:=rig.global_transform*rig.get_bone_global_pose(rig.find_bone("Sword_R"))
    var cam:=lens.global_transform.affine_inverse()*transform
    var square:int=lens.get_viewport().size.x
    var edge:=lens.size*.5
    for p in cam*sword_local:
        edge=minf(edge,lens.size*.5-maxf(absf(p.x),absf(p.y)))
    edge=edge*square/lens.size
    if edge<min_edge:
        min_edge=edge
        at="%d-%s frame %d"%[d,ATTACKS[i],tick]
    var endpoint:=transform*tip
    min_z=minf(min_z,endpoint.y)
    if i==2 and tick==28:
        var offset:=Vector2(endpoint.x,endpoint.z)
        print("Thrust d",d," projected floor (x,z) ",offset)
        expect(offset.normalized().dot(OFFSETS[d].normalized())>.90,"thrust does not follow walk direction")

func freeze_attack():
    key(KEY_HOME)
    key(KEY_3)
    key(KEY_SPACE)
    if player.has_animation("Draw"):await frames(21)
    await frames(20)
    key(KEY_P)
    await frames(2)
    var before:=player.current_animation_position
    var pose:=[]
    for i in rig.get_bone_count():pose.append(rig.get_bone_pose(i))
    for k in [KEY_X,KEY_H,KEY_R,KEY_V,KEY_V,KEY_R,KEY_H,KEY_X]:
        key(k)
        await frames(6)
        presentation()
    var changed:=[]
    for i in rig.get_bone_count():
        if not rig.get_bone_pose(i).is_equal_approx(pose[i]):changed.append(rig.get_bone_name(i))
    print("Paused 48 frames, appearance switches during thrust, pose changes ",changed)
    expect(player.current_animation_position==before and changed.is_empty(),"paused motion continued")
    key(KEY_P)
    await frames(4)
    expect(player.current_animation_position>before and game.get("motionClip")==4,"resume in place")
    key(KEY_H)
    key(KEY_R)
    await frames(4)
    presentation()
    expect(game.get("motionClip")==4,"in-flight change resets attack")
    key(KEY_H)
    key(KEY_R)
    await frames(44)
    if player.has_animation("Draw"):await frames(30)

func _initialize():
    var path := ProjectSettings.globalize_path(SAVE).replace("\\","/").simplify_path()
    var base := ProjectSettings.globalize_path("res://.godot/testing/d57qa").replace("\\","/").simplify_path()
    if not path.begins_with(base+"/") or FileAccess.file_exists(SAVE):
        push_error("Fresh isolated APPDATA required")
        quit(1)
        return
    run.call_deferred()

func expect(ok:bool, info:String):
    if not ok:
        errors+=1
        push_error(info)

func send(k:Key, down:bool):
    var event:=InputEventKey.new()
    event.keycode=k
    event.pressed=down
    root.push_input(event,true)

func key(k:Key):
    send(k,true)
    send(k,false)

func frames(n:int):
    for _i in n:
        await process_frame

func presentation():
    for i in 3:
        var choice := int(game.get(FLAGS[i]))
        if i==2 and mesh.has("RobePlum"):
            expect(not (game.get("plumRobe") and game.get("jadeRobe")),"robe flags overlap")
            if game.get("plumRobe"):choice=2
            expect(mesh.RobePlum.is_visible_in_tree()==(choice==2),"plum visibility")
        for j in 2:
            var node:MeshInstance3D=mesh[PAIRS[i][j]]
            expect(node.is_visible_in_tree()==(choice==j),"mismatched appearance "+node.name)
    expect(mesh.Pendant.is_visible_in_tree()==game.get("pendant"),"pendant visibility")
    if mesh.has("Sachet"):
        expect(mesh.Sachet.is_visible_in_tree()==game.get("sachet"),"sachet visibility")
        expect(not (game.get("sachet") and game.get("pendant")),"charm flags overlap")

func wardrobe():
    key(KEY_F)
    await frames(2)
    expect(game.get("closet"),"open wardrobe")
    # Traverse every binary combination, crossing only one switch at a time.
    var states:={}
    for i in [0,1,0,2,0,1,0,3,0,1,0,2,0,1,0,3]:
        var flag:String=(FLAGS+["pendant"])[i]
        var was:bool=game.get(flag)
        key((BUTTONS+[KEY_V])[i])
        await frames(2)
        expect(game.get(flag)!=was,"toggle "+flag)
        presentation()
        var id:=int(game.get("pendant"))<<3
        for bit in 3:
            id|=int(game.get(FLAGS[bit]))<<bit
        states[id]=true
    expect(states.size()==16,"sixteen combinations")
    key(KEY_V)
    await frames(2)
    presentation()
    key(KEY_V)
    key(KEY_F)
    await frames(2)
    presentation()
    expect(not game.get("closet"),"return to play")
    print("Appearance combinations ",states.keys())

func run():
    var sentinel:=FileAccess.open(SAVE,FileAccess.WRITE)
    sentinel.store_string(MARKER)
    sentinel.close()
    game=load("res://Main.tscn").instantiate()
    root.add_child(game)
    await frames(30)
    var skeletons:=game.find_children("*","Skeleton3D",true,false)
    var players:=game.find_children("*","AnimationPlayer",true,false)
    if skeletons.size()!=1 or players.size()!=1:
        push_error("Expected one live rig and animation player")
        quit(1)
        return
    rig=skeletons[0]
    player=players[0]
    var viewport:=game.get_node_or_null("RigViewport") as SubViewport
    expect(viewport!=null and viewport.transparent_bg and viewport.get_camera_3d()!=null,"live 3D viewport, camera and alpha")
    for item in game.find_children("*","MeshInstance3D",true,false):
        mesh[str(item.name)]=item
    lens=viewport.get_camera_3d()
    blade_setup()
    print("Loaded ",rig.get_bone_count()," bones ",player.get_animation_list()," meshes ",mesh.keys())
    expect(game.get("paused"),"paused launch")
    var home:Vector2=game.get("visual")
    var base_zoom:float=game.get("zoom")
    key(KEY_F5)
    key(KEY_F9)
    await wardrobe()
    for n in [1,2,0]:
        key(KEY_T)
        await frames(2)
        expect(game.get("lighting")==n,"light "+str(n))
    for entry in [[KEY_I,"inertia"],[KEY_F2,"hideUi"]]:
        var old:bool=game.get(entry[1])
        key(entry[0])
        expect(game.get(entry[1])!=old,"toggle "+entry[1])
        key(entry[0])
    var head:=rig.find_bone("head")
    var neutral:=rig.get_bone_pose_rotation(head)
    var turns:=[]
    for i in 8:
        key(KEY_E)
        await frames(2)
        var turn:=rad_to_deg(neutral.angle_to(rig.get_bone_pose_rotation(head)))
        turns.append(snappedf(turn,.01))
        expect(game.get("motionDir")==((i+1)%8),"turn direction")
    print("Paused heading correction (degrees) ",turns)
    if turns[1]>1.0:
        expect(turns[5]>1.0 and turns[7]<.2,"head fails to return")
    key(KEY_G)
    expect(game.get("motionRate")==1,"half speed")
    key(KEY_G)
    key(KEY_G)
    key(KEY_P)
    key(KEY_Z)
    await frames(65)
    print("Zoom ",base_zoom," -> ",game.get("zoom"))
    expect(absf(game.get("zoom")-2.45)<.01,"zoom in")
    key(KEY_Z)
    await frames(65)
    expect(abs(game.get("zoom")-base_zoom)<.05,"zoom out")
    var step:float=await directions(home)
    key(KEY_Z)
    await frames(65)
    await directions(home)
    key(KEY_Z)
    await frames(65)
    await freeze_attack()
    key(KEY_HOME)
    send(KEY_SHIFT,true)
    send(KEY_D,true)
    await frames(10)
    var run_distance:float=game.get("visual").distance_to(home)
    print("East 10 frames walk/run ",step," / ",run_distance)
    expect(game.get("running") and run_distance>step,"run faster than walk")
    send(KEY_SHIFT,false)
    send(KEY_D,false)
    await frames(32)
    if player.has_animation("Run"): await running_cycle(home)
    if player.has_animation("Draw"):
        print("Peak locked tip displacement ",seated_peak," at ",seated_at)
        expect(seated_peak<.001,"seated blade drift")
        for i in 4:
            key(KEY_HOME)
            await sword_sequence(0,i,true)
    key(KEY_HOME)
    key(KEY_F5)
    key(KEY_F9)
    await frames(5)
    expect(FileAccess.get_file_as_string(SAVE)==MARKER and not FileAccess.file_exists(SAVE+".tmp"),"save isolation")
    expect(game.get("visual")==home,"home resets position")
    if errors==0: print("PASS D57 scene complete")
    quit(1 if errors else 0)

func directions(home:Vector2) -> float:
    min_edge=INF
    min_z=INF
    var intended_zoom:float=game.get("zoom")
    var intended_size:Vector2i=lens.get_viewport().size
    print("Zoom ",intended_zoom," viewport ",intended_size)
    var step:=0.0
    for d in 8:
        key(KEY_HOME)
        if absf(game.get("zoom")-intended_zoom)>.05:
            key(KEY_Z)
            await frames(65)
        expect(absf(game.get("zoom")-intended_zoom)<.05 and intended_size==lens.get_viewport().size,"zoom after Home")
        var keys=DIRS[d]
        for k in keys: send(k,true)
        await frames(5)
        key(KEY_R)
        await frames(5)
        presentation()
        var move:Vector2=game.get("visual")-home
        expect(game.get("motionClip")==1 and game.get("motionDir")==d,"walk direction "+str(d))
        expect(move.normalized().dot(OFFSETS[d].normalized())>.93,"walk displacement "+str(d))
        if d==6: step=move.length()
        for k in keys: send(k,false)
        await frames(10)
        var point:Vector2=game.get("visual")
        var lengths:=[]
        for i in 4:
            if player.has_animation("Draw"):
                lengths.append(await sword_sequence(d,i,false))
                continue
            key(KEY_1+i)
            key(KEY_SPACE)
            for j in 5:
                await frames(1)
                blade_bounds(d,i,j+1)
            expect(game.get("motionDir")==d and game.get("motionClip")==i+2,"begin "+ATTACKS[i])
            key(KEY_R)
            key(KEY_SPACE)
            key(KEY_1+((i+1)%4))
            var ticks:=5
            while game.get("motionClip")>=2 and ticks<130:
                if ticks==8: presentation()
                blade_bounds(d,i,ticks)
                expect(game.get("motionDir")==d and game.get("motionClip")==i+2,"lock "+ATTACKS[i])
                await frames(1)
                ticks+=1
            expect(ticks<130 and ticks>40 and game.get("visual")==point,"recover "+ATTACKS[i])
            expect(lens.get_viewport().size==intended_size,"resize during attack")
            lengths.append(ticks)
        print("Direction ",d," final jade ",game.get("jadeRobe")," walk ",move," attack frames ",lengths)
    print("Minimum blade margin ",min_edge," target pixels at ",at," tip minimum height ",min_z)
    expect(min_edge>0,"blade exceeds subviewport")
    return step

func sword_sequence(d:int,i:int,chain:bool)->int:
    var start:Vector2=game.get("visual")
    var follow:=(i+1)%4
    var durations:=[72,69,60,76]
    var expected:=[7,i+2,8]
    var spans:=[21,durations[i],30]
    if chain:
        expected.insert(2,follow+2)
        spans.insert(2,durations[follow])
    key(KEY_1+i)
    key(KEY_SPACE)
    var seen:=[]
    var lengths:=[]
    var tick:=0
    while game.get("motionClip")>=2 and tick<260:
        var state:int=game.get("motionClip")
        if seen.is_empty() or seen[-1]!=state:
            seen.append(state)
            lengths.append(0)
        lengths[-1]+=1
        if state==i+2 and lengths[-1]==8:
            key(KEY_R)
            if chain:
                key(KEY_1+follow)
                key(KEY_SPACE)
            else:
                key(KEY_E)
        await frames(1)
        tick+=1
        var actual:int=game.get("motionClip")
        if actual>=2:
            var index:=roundi(player.current_animation_position*60)
            blade_bounds(d,actual-2,index)
            if (actual==7 and index<7) or (actual==8 and index>=20):
                var drift:=seated.distance_to(sheath_point())
                if drift>seated_peak:
                    seated_peak=drift
                    seated_at="%d %d/%d"%[d,actual,index]
            if lengths[-1]==10:presentation()
        expect(game.get("motionDir")==d and game.get("visual")==start,"attack moved, turned or unlocked")
    if chain or d==0:print("Sword stages ",seen," frames ",lengths)
    expect(seen==expected and lengths==spans,"sword stages or durations "+str(seen)+" "+str(lengths))
    return tick

func running_cycle(home:Vector2):
    var duration:=player.get_animation("Run").length
    expect(absf(duration*60-36)<.01,"expected 36-frame run clip")
    for d in 8:
        key(KEY_HOME)
        var keys=DIRS[d]
        for k in keys:send(k,true)
        send(KEY_SHIFT,true)
        await frames(12)
        expect(game.get("running") and player.current_animation=="Run","sprint should play Run")
        if d==6:
            key(KEY_P)
            var frozen:Vector2=game.get("visual")
            var time:=player.current_animation_position
            await frames(24)
            expect(game.get("visual")==frozen and time==player.current_animation_position,"sprint pause")
            key(KEY_P)
        await frames(24)
        var step:Vector2=game.get("visual")-home
        var target:Vector2=OFFSETS[d].normalized()*Vector2(1,.61566)*57.375
        print("Run d",d," 36 frames ",step," vs target ",target)
        expect(step.distance_to(target)<.08,"sprint displacement "+str(d))
        for k in keys:send(k,false)
        send(KEY_SHIFT,false)
        await frames(1)
        expect(not game.get("running") and game.get("motionClip")==0,"sprint release")
        await frames(23)
        expect(player.current_animation=="Idle" and game.get("visual")==home+step,"stopped position and animation")
    key(KEY_HOME)
    send(KEY_D,true)
    for state in ["Walk","Run","Walk"]:
        send(KEY_SHIFT,state=="Run")
        await frames(14)
        expect(player.current_animation==state,"on-the-move transition "+state)
    send(KEY_D,false)
    await frames(24)
    print("Walk/Run/Walk and pause/resume verified")
