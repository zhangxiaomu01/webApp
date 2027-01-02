extends SceneTree

# Load the exported asset through Godot's GLTF importer, separately from Main.
const PATH := "res://assets/HumanRealtime/Human.glb"
const TRACK := ["foot_L","foot_R","hairTip_C","backHem_L","sleeve_R","pendant","tassel"]
var issues:=0

func check(ok:bool, context:String):
    if not ok:
        push_error(context)
        issues+=1

func _initialize():
    run.call_deferred()

func run():
    var importer:=GLTFDocument.new()
    var data:=GLTFState.new()
    if importer.append_from_file(ProjectSettings.globalize_path(PATH),data)!=OK:
        push_error("Failed to parse GLB")
        quit(1)
        return
    var actor:=importer.generate_scene(data,60,true,false)
    root.add_child(actor)
    await process_frame
    var skeletons:=actor.find_children("*","Skeleton3D",true,false)
    check(skeletons.size()==1,"expected one skeleton")
    var rig:=skeletons[0] as Skeleton3D
    var player:=actor.find_children("*","AnimationPlayer",true,false)[0] as AnimationPlayer
    player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    var blade:=rig.find_bone("Sword_R")
    var hand:=rig.find_bone("hand_R")
    check(blade>=0 and hand>=0 and rig.get_bone_parent(blade)==hand,"sword parent")
    for n in TRACK:
        check(rig.find_bone(n)>=0,n)
    print("Rig ",rig.get_bone_count()," bones, ",actor.find_children("*","MeshInstance3D",true,false).size()," meshes")
    var entries:={}
    var exits:={}
    for title in player.get_animation_list():
        var clip:=player.get_animation(title)
        var first:=clip.length
        for i in clip.get_track_count():
            if clip.track_get_key_count(i)>0: first=minf(first,clip.track_get_key_time(i,0))
        var count:=roundi((clip.length-first)*60)
        player.play(title)
        player.seek(first,true)
        var start:Array[Transform3D]=[]
        for j in rig.get_bone_count(): start.append(rig.get_bone_pose(j))
        var edge_start:=rig.get_bone_global_pose(hand).affine_inverse()*rig.get_bone_global_pose(blade)
        var edge_error:=0.0
        var angles:={}
        var displacements:={}
        for n in TRACK: angles[n]=0.0
        for n in TRACK: displacements[n]=0.0
        for i in count+1:
            player.seek(minf(first+i/60.0,clip.length),true)
            var offset:=rig.get_bone_global_pose(hand).affine_inverse()*rig.get_bone_global_pose(blade)
            edge_error=maxf(edge_error,offset.origin.distance_to(edge_start.origin))
            for n in TRACK:
                var j:=rig.find_bone(n)
                var angle:=start[j].basis.get_rotation_quaternion().angle_to(rig.get_bone_pose(j).basis.get_rotation_quaternion())
                angles[n]=snappedf(maxf(angles[n],rad_to_deg(angle)),.01)
                displacements[n]=maxf(displacements[n],rig.get_bone_pose(j).origin.distance_to(start[j].origin))
        var jump:=0.0
        entries[title]=start
        var final:Array[Transform3D]=[]
        for j in rig.get_bone_count():
            var pose:=rig.get_bone_pose(j)
            final.append(pose)
            check(pose.is_finite(),"invalid bone "+rig.get_bone_name(j))
            jump=maxf(jump,pose.origin.distance_to(start[j].origin))
            jump=maxf(jump,(pose.basis.x-start[j].basis.x).length())
            jump=maxf(jump,(pose.basis.y-start[j].basis.y).length())
        print(title," first=",first," span=",count," frames, seam=",jump," relative sword position span=",edge_error," local rotation span (deg) ",angles)
        print(title," local displacement ",displacements)
        exits[title]=final
        if title not in ["Draw","Return"]:check(jump<.001,"open loop "+title)
        if title in ["Cut","Rise","Thrust","Sweep"]: check(edge_error<.001,"hand to sword "+title)
    if player.has_animation("Draw"):
        for a in ["Draw","Cut","Rise","Thrust","Sweep"]:
            for b in ["Cut","Rise","Thrust","Sweep","Return"]:
                if a==b or (a=="Draw" and b=="Return"):continue
                var max_gap:=0.0
                var worst:=""
                for j in rig.get_bone_count():
                    var x:Transform3D=exits[a][j]
                    var y:Transform3D=entries[b][j]
                    var gap:=maxf(x.origin.distance_to(y.origin),maxf(x.basis.x.distance_to(y.basis.x),x.basis.y.distance_to(y.basis.y)))
                    if gap>max_gap:
                        worst=rig.get_bone_name(j)
                        max_gap=gap
                print("Transition ",a," to ",b," largest component gap ",max_gap," ",worst)
                check(max_gap<.001,"discontinuous transition "+a+" to "+b)
    if issues==0: print("PASS D57 import complete")
    quit(1 if issues else 0)
