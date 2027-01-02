"""Use Blender -b -P capture.py for GLB, then python capture.py for a local D61 capture stage."""
from pathlib import Path
import hashlib,json,shutil,sys

here=Path(__file__).resolve().parent
root=here.parents[3]
stage=root/'.godot/testing/d61pm'
dest=stage/'assets/HumanRealtime'
src=root/'assets/HumanWardrobe/Human-D61.blend'
def export():
    import bpy as b
    assert b.app.background
    dest.mkdir(exist_ok=True,parents=True)
    b.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    rig=b.data.objects['Human']
    rig['R9Gaze']=False
    rig['FaceType']=0
    rig['D61Look']=0
    rig.animation_data.action=b.data.actions['Idle']
    rig.animation_data.action_slot=rig.animation_data.action.slots[0]
    rig.update_tag()
    b.context.scene.frame_set(0)
    mat=b.data.materials.new('SilkPalette')
    mat.diffuse_color=(1,1,1,1)
    mat.roughness=.88
    b.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    selected=[]
    def freeze(obj,label):
        # Bake the driven morph at rest. Keep the skin and the original palette.
        from array import array
        ob=obj.copy()
        ob.data=obj.data.copy()
        b.context.scene.collection.objects.link(ob)
        ob.animation_data_clear()
        if obj.data.shape_keys:
            ob.shape_key_clear()
            key=obj.shape_key_add(name='Audit',from_mix=True)
            coords=array('f',[0.0])*len(key.data)*3
            key.data.foreach_get('co',coords)
            ob.data.vertices.foreach_set('co',coords)
            obj.shape_key_remove(key)
            ob.data.update()
        selected.append((ob,label))
    for sex,name in enumerate(['FaceF','FaceM']):
        for k in range(5):
            rig['Face']=sex
            rig['D61Look']=k
            rig.update_tag()
            b.context.scene.frame_set(0)
            b.context.view_layer.update()
            face=b.data.objects[name]
            assert not face.hide_render
            values=[int(t.value) for t in face.data.shape_keys.key_blocks[1:]]
            print(name,k,values)
            assert values==[int(k==i) for i in range(1,5)]
            freeze(face,name if k==0 else f'FaceNew{sex}{k}')
    for k in ['Body','HairLong','HairPony','RobeWhite','RobeJade','RobePlum','MaleBinding','Pendant','Sachet','Sword','Scabbard']:
        selected.append((b.data.objects[k],k))
    for obj,k in selected:
        if obj.name!=k:
            if k in b.data.objects:b.data.objects[k].name='Unselected'+k
            obj.name=k
        obj.animation_data_clear()
        for m in obj.modifiers:
            if m.type=='NODES':m.show_viewport=m.show_render=False
        obj.hide_viewport=obj.hide_render=False
        obj.hide_set(False)
        obj.select_set(True)
        me=obj.data
        if me.shape_keys:
            assert all(abs(v.value)<.00001 for v in me.shape_keys.key_blocks[1:]),k
            obj.shape_key_clear()
        assert 'Palette' in me.color_attributes
        for f in me.polygons:f.material_index=0
        me.materials.clear()
        me.materials.append(mat)
    b.context.view_layer.update()
    path=dest/'Human.glb'
    b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_apply=True,
        export_materials='EXPORT',export_animation_mode='ACTIONS',export_frame_range=False,export_force_sampling=True,
        export_all_influences=False,export_cameras=False,export_lights=False,export_texcoords=True,
        export_tangents=False,export_vertex_color='ACTIVE')
    raw=path.read_bytes()
    info=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
    assert len(info['skins'])==1 and len(info['skins'][0]['joints'])==74
    assert {a['name'] for a in info['nodes'] if 'mesh' in a}=={k for _,k in selected}
    assert all('COLOR_0' in m['primitives'][0]['attributes'] for m in info['meshes'])
    (dest/'receipt.json').write_text(json.dumps({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (src,path)},indent=2))
def prepare():
    for name in ['Main.tscn','Daqianlu.csproj','project.godot']:
        stage.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(root/name,stage/name)
    for name in ['assets/region','assets/demo','src','tests/unit']:
        (stage/name).mkdir(exist_ok=True,parents=True)
        for f in (root/name).iterdir():
            if f.suffix in ('.cs','.png','.json'):shutil.copyfile(f,stage/name/f.name)
    def patch(path,a,b):
        f=stage/path
        s=f.read_text(encoding='utf8')
        assert s.count(a)==1
        f.write_text(s.replace(a,b),encoding='utf8')
    patch('project.godot','custom_user_dir_name="DaqianluDemo"','custom_user_dir_name="DaqianluReviewD61"')
    patch('src/HumanRig.cs','name.StartsWith("Face") ? 3','(name.StartsWith("Face") || name == "MaleBinding") ? 3')
    patch('src/HumanRig.cs','    public void Dress(HumanLook look)',r'''
    public void CompareEyes(int sex,int choice) {
        parts["MaleBinding"].Visible=sex==1;
        foreach(var (name,node) in parts)
            if(name.StartsWith("Face")) node.Visible=name==(choice==0?(sex==1?"FaceM":"FaceF"):$"FaceNew{sex}{choice}");
    }
    public void Dress(HumanLook look)''')
    f=stage/'src/RealtimeCapture.cs'
    s=f.read_text(encoding='utf8')
    f.write_text(s[:s.index('    void SetRigFrame(int index)')]+r'''
    static readonly string[] Views = ["front","turn","street","night","forehead","walk","side"];
    void SetRigFrame(int i){
        int sex=i/5%2;
        var view=Views[i/10];
        Wear(HumanLook.FromSlots(sex,view=="forehead"?1:sex,0,1));
        rig.CompareEyes(sex,i%5);
        hideUi=true;closet=false;zoom=aim=view=="street"?DefaultZoom:CloseView;
        rig.FrameForZoom(zoom);
        lighting=view=="night"?2:0;
        running=false;motionDir=view=="turn"?1:view=="side"?2:0;
        motionClip=view=="walk"?1:0;motionChoice=0;
        rig.ResetSwing();
        rig.Pose(motionDir,motionClip,0,false,false,motionClip==1?10.0/60:0);
    }
    void CaptureRealtime(){
        int t=++frameCount-8;
        if(t<0||t%6!=0)return;
        int i=t/6;
        using var screen=GetViewport().GetTexture().GetImage();
        if(screen.GetWidth()!=1440 || screen.GetHeight()!=840)throw new Exception("Wrong viewport");
        using var view=screen.GetRegion(new Rect2I(617,282,206,212));
        string id=$"{Views[i/10]}-{i/5%2}-{i%5}";
        if(view.SavePng(Path.Combine(rigDir,id+".png"))!=Error.Ok)throw new IOException(id);
        if(i+1==Views.Length*10){GD.Print($"D61 complete {i+1}"); GetTree().Quit();return;}
        SetRigFrame(i+1);
    }
}
''',encoding='utf8')
if 'bpy' in sys.modules:export()
else:prepare()
