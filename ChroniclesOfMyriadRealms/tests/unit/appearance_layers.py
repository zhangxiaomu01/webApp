"""Test reversible hair overlays and viewport isolation in a background copy."""
from pathlib import Path
import bpy as b
import json
from itertools import product
import numpy as np
rig=b.data.objects['Human']
scene=b.context.scene
book=json.loads(b.data.texts["D59 · 人族清单.json"].as_string())
ops=b.ops.d59
def setopts(**args):
    for k,v in args.items():rig[k]=v
    rig.update_tag()
    b.context.view_layer.update()
def src_count(ob,key):
    return sum(p.value for p in ob.data.attributes['D59'+key].data)
hair={o['HairID']:o for o in b.data.objects if o.get('HairID')}
parts=[o for o in b.data.objects if o.get('HairDetail')]
print('additional vertices',sum(len(o.data.vertices) for o in parts),'part count',len(parts))
for ob in parts:
    assert all(abs(sum(g.weight for g in v.groups)-1.)<1e-5 for v in ob.data.vertices)
    assert all(g.name=='head' for g in ob.vertex_groups)
def evaluated(ob):
    return ob.evaluated_get(b.context.evaluated_depsgraph_get()).data
def snap(ob):
    m=evaluated(ob)
    xyz=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',xyz)
    colors=m.color_attributes['Palette']
    rgba=np.empty(4*len(colors.data),dtype='f')
    colors.data.foreach_get('color',rgba)
    return xyz.tobytes()+rgba.tobytes()
for n in book['adapted']:
    for val in (0,1,2):
        assert ops.choose(prop='Fringe',value=val)=={'FINISHED'}
        assert ops.choose(prop='Hairpin',value=val)=={'FINISHED'}
        assert rig['Fringe']==val and rig['Hairpin']==val
for n in range(25):
    setopts(Hair=n,Hat=False,Fringe=0,Hairpin=0)
    ref=snap(hair[n]) if n else None
    for hat,f,p in product((False,True),range(3),range(3)):
        setopts(Hat=hat,Fringe=f,Hairpin=p)
        shown=[i for i,o in hair.items() if not o.hide_render]
        assert shown==([8 if hat else n] if n else [])
        visible=[ob for ob in parts if not ob.hide_render]
        adapted=n in book['adapted'] and not hat
        expected=(['Fringe']*(f==2)+['Hairpin']*(p==2)) if adapted else []
        assert sorted(ob.get('HairDetail') for ob in visible)==expected
        assert [ob for ob in parts if ob.visible_get()]==visible
        if adapted:
            ob=hair[n]
            assert len(evaluated(ob).vertices)==len(ob.data.vertices)-(src_count(ob,'Fringe') if f else 0)-(src_count(ob,'Hairpin') if p else 0)
        elif n and not hat:assert snap(hair[n])==ref
    setopts(Hat=False,Fringe=0,Hairpin=0)
    if n:assert snap(hair[n])==ref
print('All 450 hair / hat / fringe / pin choices and restoration passed',flush=True)
def inspected():
    return [(o.name,o.hide_get(),o.visible_get(),o.hide_render) for o in b.data.objects if o.type=='MESH']
def camera():
    rv=next(a.spaces.active.region_3d for a in b.context.screen.areas if a.type=='VIEW_3D')
    return tuple(rv.view_rotation)+tuple(rv.view_location)+(rv.view_distance,)
for n,hat in product((0,1,4,7,13,15,22),(False,True)):
    setopts(Hair=n,Hat=hat,Fringe=2,Hairpin=2,FaceType=3)
    before=inspected();cam=camera()
    assert ops.ears()=={'FINISHED'}
    assert not any(o.visible_get() for o in b.data.objects if o.get('HairID') or o.get('HairDetail') or o.name=='Hat')
    assert [x[-1] for x in before]==[x[-1] for x in inspected()]
    assert ops.choose(prop='Ears',value=4)=={'FINISHED'}
    assert ops.ears()=={'FINISHED'}
    assert before==inspected()
    assert np.allclose(cam,camera(),atol=2e-6)
    assert rig['Ears']==4
print('Ear preview with 14 styles and hats passed',flush=True)
setopts(Hair=4,Hat=False)
for k in ('Fringe','Hairpin'):
    assert rig[k]==2
ops.original(sex=1)
assert rig['Fringe']==0 and rig['Hairpin']==0
setopts(Hair=4,Hat=False,Hairpin=2,Fringe=2,Quiver=True,Scabbard=False,Sword=False)
assert hair[4].data.shape_keys.key_blocks['背箭 · 拢发'].value==1.
setopts(HairTint=0)
bang=next(o for o in parts if o.get('HairDetail')=='Fringe')
ref=snap(bang)
setopts(HairTint=5)
assert snap(bang)!=ref
setopts(HairTint=0)
assert snap(bang)==ref
print('Pigment and quiver overlays passed')

# Save a disposable copy only when requested. Check with and without the hat.
import sys
if '--check-save' in sys.argv:
    assert b.app.background
    root=Path(__file__).resolve().parents[2]/'.godot/testing/d59eng/layers'
    root.mkdir(exist_ok=True,parents=True)
    for hat in (False,True):
        rig=b.data.objects['Human']
        setopts(Hair=15,Fringe=2,Hairpin=2,Hat=hat,HairTint=2)
        assert ops.action(action='Cut')=={'FINISHED'}
        b.context.scene.frame_set(25)
        before=inspected()
        assert ops.ears()=={'FINISHED'}
        assert ops.choose(prop='Ears',value=3)=={'FINISHED'}
        dst=root/('ear-hat.blend' if hat else 'ear.blend')
        b.ops.wm.save_as_mainfile(filepath=str(dst),copy=True,compress=True)
        assert before==inspected()
        b.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
        assert before==inspected()
        r=b.data.objects['Human']
        assert (r['Ears'],r['Hair'],r['Fringe'],r['Hairpin'],r['Hat'],r['HairTint'])==(3,15,2,2,hat,2)
        assert r.animation_data.action.name=='Cut' and b.context.scene.frame_current==25
    print('Inspection closed on save. Hair, ear edits and animation restored in both copies.')
