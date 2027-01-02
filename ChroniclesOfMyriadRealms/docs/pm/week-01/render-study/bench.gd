extends SceneTree
# Isolated D54 vs D53 character benchmark. Run from the disposable project.
const RES = Vector2i(1440,840)
const PPU = 18.75 * .87
const SUN_ANGLE = 38.0
var models = {}
var atlas = []
var sprites = []
var batch
var vp
var shader
var slots_mat
var report = []
var home
var outpath
var sun
var clock = 0.0
var count = 0
var motions = []
var dry = false
var problem = false
func _initialize():
    home = ProjectSettings.globalize_path('res://').path_join('../../..').simplify_path()
    outpath = ProjectSettings.globalize_path("res://")
    dry = "--test" in OS.get_cmdline_user_args()
    call_deferred('run')

func _process(dt):
    clock += dt
    var i = 0
    for s in sprites:
        s.frame = (int(clock*30)+i*7)%26
        i += 1
    return false

func load_glb(key):
    var doc=GLTFDocument.new()
    var state=GLTFState.new()
    if doc.append_from_file(outpath+key+'.glb',state)!=OK: return false
    var scene = doc.generate_scene(state)
    var skeleton = scene.find_children('*','Skeleton3D',true,false)[0]
    var player = scene.find_children('*','AnimationPlayer',true,false)[0]
    var anim = player.get_animation_list()[0]
    var clip = player.get_animation(anim)
    clip.loop_mode=Animation.LOOP_LINEAR
    var surfaces=0
    var faces=0
    for m in scene.find_children('*','MeshInstance3D',true,false):
        for j in m.mesh.get_surface_count():
            surfaces+=1
            faces+=m.mesh.surface_get_array_index_len(j)/3
        m.material_override=shader if key=='flat' else slots_mat
    print("MODEL ",key," ",surfaces," surfaces ",faces," triangles ",skeleton.get_bone_count()," bones ",anim," length ",clip.length," tracks ",clip.get_track_count())
    models[key]=scene
    return surfaces>0 and clip.length>.8 and skeleton.get_bone_count()>=60

func load_atlas():
    var total=0
    var walktex=[]
    for d in 8:
        for clip in ['idle','walk','cut','rise','thrust','sweep']:
            var p=home.path_join('assets/BailuMotion/%d-%s.png'%[d,clip])
            var im=Image.load_from_file(p)
            im.generate_mipmaps()
            total+=im.get_data_size()
            var t=ImageTexture.create_from_image(im)
            atlas.append(t)
            if clip=="walk":walktex.append(t)
    print("ATLAS generated image byte count ",total)
    return walktex

func make_vp():
    vp=SubViewport.new()
    vp.size=RES
    vp.transparent_bg=true
    vp.own_world_3d=true
    vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
    root.add_child(vp)
    var tex=TextureRect.new()
    tex.size=RES
    tex.texture=vp.get_texture()
    root.add_child(tex)
    var camera=Camera3D.new()
    camera.projection=Camera3D.PROJECTION_ORTHOGONAL
    camera.size=RES.y/PPU
    camera.far=250
    camera.position=Vector3(0,sin(deg_to_rad(SUN_ANGLE)),cos(deg_to_rad(SUN_ANGLE)))*100
    vp.add_child(camera)
    camera.look_at(Vector3.ZERO)
    camera.current=true
    sun=DirectionalLight3D.new()
    sun.rotation_degrees=Vector3(-54,28,0)
    sun.directional_shadow_max_distance=180
    sun.directional_shadow_mode=DirectionalLight3D.SHADOW_ORTHOGONAL
    vp.add_child(sun)

func populate(kind,n,walktex):
    sprites.clear()
    motions.clear()
    if batch!=null:
        batch.free()
    batch=Node.new()
    if kind=='2d':
        root.add_child(batch)
    else:
        vp.add_child(batch)
        sun.shadow_enabled=(kind=='shadow')
    var cols=ceili(sqrt(n))
    for i in n:
        var x=(float(i%cols)+.5)*RES.x/cols-RES.x*.5
        var y=(float(i/cols)+.5)*RES.y/cols-RES.y*.5+24
        if kind=='2d':
            var ob=Sprite2D.new()
            ob.texture=walktex[i%8]
            ob.hframes=8
            ob.vframes=4
            ob.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
            ob.position=Vector2(x,y)+Vector2(RES)*.5
            ob.offset=Vector2(0,-12)
            ob.scale=Vector2.ONE*.87
            batch.add_child(ob)
            sprites.append(ob)
        else:
            var inst=models['slots' if kind=='slots' else 'flat'].duplicate()
            batch.add_child(inst)
            inst.position=Vector3(x/PPU,0,y/PPU/sin(deg_to_rad(SUN_ANGLE)))
            inst.rotation_degrees.y=-(i%8)*45
            var ap=inst.find_children('*','AnimationPlayer',true,false)[0]
            var action=ap.get_animation_list()[0]
            ap.play(action)
            ap.seek(fmod(i*7.0/30,52.0/60),true)
            motions.append(ap)

func texture_mem():
    return RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)
func measure(k,n,rep):
    var warm=4 if dry else 35
    var samples=8 if dry else 120
    for j in warm: await RenderingServer.frame_post_draw
    var times=[]
    var t0=motions[0].current_animation_position if motions.size() else 0.0
    var last=Time.get_ticks_usec()
    for j in samples:
        await RenderingServer.frame_post_draw
        var now=Time.get_ticks_usec()
        times.append((now-last)/1000.0)
        last=now
    times.sort()
    var calls=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
    var prim=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
    var r={"k":k,"n":n,"pass":rep,"median_ms":times[samples/2],"p95_ms":times[ceili(.95*samples)-1],"calls":calls,"primitives":prim,"texture_bytes":texture_mem()}
    if k!='2d' and n>0:
        r['clip_t']=motions[0].current_animation_position
        r['playing']=motions[0].is_playing()
        if not motions[0].is_playing() or is_equal_approx(t0,motions[0].current_animation_position):problem=true
    print("BENCH ",r)
    report.append(r)
    if n==16 and rep==0:
        root.get_texture().get_image().save_png(outpath+k+'.png')

func run():
    print('GPU ',RenderingServer.get_video_adapter_name(),' ',RenderingServer.get_current_rendering_method(),' ',root.size)
    Engine.max_fps=0
    DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
    shader=ShaderMaterial.new()
    shader.shader=Shader.new()
    shader.shader.code="""shader_type spatial;
render_mode cull_disabled, specular_disabled;
void fragment(){ ALBEDO=COLOR.rgb; EMISSION=ALBEDO*0.28; }
void light(){ float nd = dot(NORMAL,LIGHT); DIFFUSE_LIGHT+= ALBEDO*LIGHT_COLOR*ATTENUATION*(0.25+0.36*smoothstep(0.14,0.19,nd)+0.23*smoothstep(0.59,0.65,nd))/PI; }"""
    slots_mat=ShaderMaterial.new()
    slots_mat.shader=Shader.new()
    slots_mat.shader.code=shader.shader.code.replace('COLOR.rgb','vec3(.82,.75,.58)')
    if not load_glb('flat') or not load_glb('slots'):
        quit(1)
        return
    await measure("empty",0,0)
    var start=Time.get_ticks_usec()
    var walktex=load_atlas()
    var loading=(Time.get_ticks_usec()-start)/1000.0
    print('LOAD_MS ',loading)
    await measure('loaded',0,0)
    var populations=[1,16,32,64]
    for rep in (1 if dry else 3):
        for n in populations:
            populate('2d',n,walktex)
            await measure('2d',n,rep)
        if vp==null:
            make_vp()
        else:
            vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
            vp.get_parent().get_child(vp.get_index()+1).show()
        for k in ['flat','shadow','slots']:
            for n in populations:
                populate(k,n,walktex)
                await measure(k,n,rep)
        vp.render_target_update_mode=SubViewport.UPDATE_DISABLED
        vp.get_parent().get_child(vp.get_index()+1).hide()
        populations.reverse()
    var file=FileAccess.open(outpath+('smoke.json' if dry else 'run.json'),FileAccess.WRITE)
    file.store_string(JSON.stringify({'gpu':RenderingServer.get_video_adapter_name(),'samples':report,'load_ms':loading},'  '))
    file.close()
    for model in models.values():model.free()
    quit(1 if problem else 0)

