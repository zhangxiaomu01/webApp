"""Save one test copy or verify it in a fresh Blender process. See persistence.ps1."""
from pathlib import Path
import hashlib, json, sys
import bpy as B
import numpy as np

assert B.app.background
base=Path(__file__).resolve().parent
root=base.parents[3]
master=root/'assets/HumanWardrobe/Human.blend'
dest=root/'.godot/testing/d59pm/persistence'
dest.mkdir(exist_ok=True,parents=True)
sample=dest/'Session.blend'
mode,idx=sys.argv[sys.argv.index('--')+1:]
n=int(idx)
assert mode in ('write','read') and 0<=n<88
assert Path(B.data.filepath).resolve()==(master if mode=='write' else sample)
rig=B.data.objects['Human']
scene=B.context.scene
book=json.loads(B.data.texts['D59 · 人族清单.json'].as_string())
assets=sorted(book['adapted'])
assert len(assets)==7
controls=sorted(set([*book['choices'],*book['sliders'],*book['colors'],*book['hairDetails'],
    'Height','LookSeed','PartLocks','BrowLink','R9Gaze','Quiver','Mask','Hood','Bag','Hat','Sword','Scabbard']))
if mode=='write':
    assert B.ops.d59.original(sex=0,robe=0)=={'FINISHED'}
    rig['PartLocks']=''
    if n:
        rig['LookSeed']=128000+n
        assert B.ops.d59.shuffle(next_seed=False)=={'FINISHED'}
        style=assets[(n-1)//9] if n<=63 else n-63
        nr=(n-1)%9 if n<=63 else 0
        variation=dict(Hair=style,Fringe=nr//3,Hairpin=nr%3,
            SkinTint=n%5,HairTint=n%6,IrisTint=(n//2)%5,
            BrowLink=False,BrowTint=(n//2)%6,Height=92.+(n%17),
            Costume=(n-1)%10,EyeOpen=.38 if n%2 else -.41,
            Arms=.43 if n%3 else -.25,Mask=n%4==0,
            Hood=n%6==1,Hat=n>63 and n%4==0,Bag=n%5==0,
            Quiver=n%3==0,Sword=n%3!=0,Scabbard=n%3!=0,PartLocks='Eyes')
        for k,v in variation.items():
            assert k in rig
            rig[k]=v
        rig.update_tag()
        B.context.view_layer.update()
    clip=['Idle','Walk','Run','Draw','Cut','Rise','Thrust','Sweep','Return','Fit'][n%10]
    assert B.ops.d59.action(action=clip)=={'FINISHED'}
    scene.frame_set((n*7)%(scene.frame_end+1))
else:
    assert not hasattr(B.types,'D59_OT_action')
    assert 'd59.action' not in dir(B.ops.d59)
def freeze():
    B.context.view_layer.update()
    dg=B.context.evaluated_depsgraph_get()
    names=sorted(o.name for o in B.context.scene.objects if o.type=='MESH' and not o.hide_render)
    opt={k:rig[k] for k in controls}
    form=dict(names=names,controls=opt,frame=scene.frame_current,
              action=rig.animation_data.action.name,original=n)
    arrays={}
    for label,step in [('saved',scene.frame_current),('next',(scene.frame_current+1)%(scene.frame_end+1))]:
        if step!=scene.frame_current:scene.frame_set(step)
        B.context.view_layer.update()
        for i,k in enumerate(names):
            ob=B.data.objects[k]
            assert not ob.hide_viewport and not ob.hide_get(),k
            comp=ob.evaluated_get(dg)
            me=comp.data
            assert len(me.vertices)>0,k
            a=np.empty(len(me.vertices)*3,dtype='f')
            me.vertices.foreach_get('co',a)
            col=me.color_attributes['Palette'].data
            c=np.empty(len(col)*4,dtype='f')
            col.foreach_get('color',c)
            arrays[f'{label}{i}']=np.concatenate([np.asarray(comp.matrix_world).ravel(),a,c])
    scene.frame_set(form['frame'])
    return form,arrays
form,arrays=freeze()
if mode=='write':
    (dest/'layout.json').write_text(json.dumps(form),encoding='utf8')
    np.savez(dest/'geometry.npz',**arrays)
    B.context.preferences.filepaths.save_version=0
    if hasattr(B.context.preferences.filepaths,'file_preview_type'):
        B.context.preferences.filepaths.file_preview_type='NONE'
    assert B.ops.wm.save_as_mainfile(filepath=str(sample),copy=True,compress=False)=={'FINISHED'}
else:
    expected=json.loads((dest/'layout.json').read_text(encoding='utf8'))
    assert form==expected,(form,expected)
    err=0.
    with np.load(dest/'geometry.npz',allow_pickle=False) as ref:
        assert sorted(ref.files)==sorted(arrays)
        for k,v in arrays.items():
            assert ref[k].shape==v.shape and np.isfinite(v).all(),k
            delta=float(np.max(np.abs(ref[k]-v)))
            assert delta<1.e-5,(n,k,delta)
            err=max(err,delta)
    data=dict(case=n,action=form['action'],frame=form['frame'],hair=rig['Hair'],
              fringe=rig['Fringe'],pin=rig['Hairpin'],garment=rig['Costume']+1,
              maxAbsError=err,visible=len(form['names']))
    (dest/f'case-{n:02}.json').write_text(json.dumps(data),encoding='utf8')
    print('Passed session',data)
