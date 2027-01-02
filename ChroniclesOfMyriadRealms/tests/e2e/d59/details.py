"""Blender CLI. Load the distributed panel before this script, on a disposable copy."""
from pathlib import Path
from itertools import product
import hashlib,json,sys
import bpy
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
ops=bpy.ops.d59
out=Path(sys.argv[sys.argv.index('--')+1])
saved=out.with_name(out.stem+'-save.blend').resolve()
assert not saved.exists() and saved.parent==Path(bpy.data.filepath).resolve().parent
report=dict(sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),errors=[],
            combinations=0,per_style={},restore=[],tint={},operators=0)
styles={ob.get('HairID'):ob for ob in q.meshes.values() if ob.get('HairID')}
extras=[ob for ob in q.meshes.values() if ob.get('HairDetail')]
allhair=[*styles.values(),*extras,q.meshes['Hat']]
adaptation=json.loads(bpy.data.texts['D59 · 人族清单.json'].as_string())['adapted']
assert set((4,13,15))<=set(adaptation) and len(styles)==24 and len(extras)>=4
report['styles']=adaptation

def expect(test,msg):
    if not test:
        report['errors'].append(msg)
        if len(report['errors'])<=6:print('FAIL',msg,flush=True)

def control(op,**kw):
    assert getattr(ops,op)(**kw)=={'FINISHED'}
    report['operators']+=1

def color(ob,dg):
    arr=ob.evaluated_get(dg).data.color_attributes['Palette'].data
    values=np.empty((len(arr),4),np.float32)
    arr.foreach_get('color',values.ravel())
    return hashlib.sha256(values.tobytes()).hexdigest()[:16]

def view():
    return sorted(ob.name for ob in q.meshes.values() if ob.visible_get())

def render():
    return sorted(ob.name for ob in q.meshes.values() if not ob.hide_render)

def active():
    return sorted(ob.name for ob in allhair if ob.visible_get())

for h,hat in product(range(25),[False,True]):
    effective=8 if h and hat else h
    adapted=effective in adaptation
    signatures=set()
    for f,k in product(range(3),repeat=2):
        dg=q.frame(0,'Idle',Hair=h,Hat=hat,Fringe=f,Hairpin=k,FaceType=1)
        label=f'H{h:02} HAT{int(hat)} f{f} p{k}'
        expect(render()==view(),label+' render mismatch')
        expect([n for n,ob in styles.items() if ob.visible_get()]==([effective] if h else []),label+' wrong base')
        wanted=sorted(tag for tag,v in [('Fringe',f),('Hairpin',k)] if adapted and v==2)
        visible=[ob for ob in extras if ob.visible_get()]
        expect(sorted(ob['HairDetail'] for ob in visible)==wanted,label+' parts')
        pin={16:9,18:13}.get(h,h)
        expect(all(f'H{pin:02}' in ob.name for ob in visible if ob['HairDetail']=='Hairpin'),label+' pin mismatch')
        signatures.add(tuple((name,q.fingerprint(q.meshes[name],dg)) for name in active()))
        report['combinations']+=1
    expect(len(signatures)==(9 if adapted else 1),label+' wrong number of unique outputs')
    if adapted:report['per_style'][h]=len(signatures)

for h in adaptation:
    control('choose',prop='Hair',value=h)
    q.frame(0,'Idle',Hat=False)
    for key in ('Fringe','Hairpin'):
        for v in [0,1,2]:
            control('choose',prop=key,value=v)
            expect(q.rig[key]==v,f'H{h} {key} {v}')
    variants={}
    for tint in range(6):
        dg=q.frame(0,'Idle',HairTint=tint)
        for ob in [styles[h]]+[o for o in extras if o.visible_get()]:
            variants.setdefault(ob.get('HairDetail','base'),set()).add(color(ob,dg))
    n={k:len(v) for k,v in variants.items()}
    report['tint'][h]=n
    expect(n=={'base':6,'Fringe':6,'Hairpin':1},f'H{h} color variants {n}')

def camera():
    area=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D')
    rv=area.spaces.active.region_3d
    return tuple(round(v,5) for v in (*rv.view_rotation,*rv.view_location,rv.view_distance))+(rv.view_perspective,)

for h,hat in ((0,True),(22,False),(15,False),(15,True),(4,False),(13,False)):
    q.frame(0,'Idle',Hair=h,Hat=hat,Fringe=2,Hairpin=2)
    visible=active()
    select=q.meshes[visible[0]]
    select.select_set(True)
    styles[24].hide_set(True)
    before=view()
    origin=camera()
    expect(before==render(),f'H{h} before')
    control('ears')
    expect(camera()!=origin,f'H{h} camera unchanged')
    expect(not active() and render()==before and view()==sorted(set(before)-set(visible)),f'H{h} peek')
    control('ears')
    expect(origin==camera(),f'H{h} camera not restored')
    expect(before==view()==render() and select.select_get() and styles[24].hide_get(),f'H{h} restore')
    styles[24].hide_set(False)
    report['restore'].append([h,hat,visible])

for operator,kw in [('choose',dict(prop=k,value=v)) for k,v in [('Fringe',0),('Hairpin',1),('Hair',7)]]+[
                      ('trial',dict(slot=i)) for i in range(6)]+[
                      ('original',dict(sex=s,robe=c)) for s,c in product(range(2),range(3))]:
    q.frame(0,'Idle',Hair=15,Hat=False,Fringe=2,Hairpin=2)
    control('ears')
    control(operator,**kw)
    expect(view()==render() and all(not ob.hide_get() for ob in allhair),f'peek reset {operator} {kw}')
    if operator=='original':
        expect(not q.rig['Fringe'] and not q.rig['Hairpin'],f'original {kw}')
q.frame(7,'Idle',Hair=15,Hat=False,Fringe=2,Hairpin=2,Costume=5)
state=render()
origin=camera()
control('ears')
assert not active()
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(saved),copy=True)
report['restored_at_save']=view()==state and origin==camera()
bpy.ops.wm.open_mainfile(filepath=str(saved),load_ui=False,use_scripts=False)
q.get()
report['restored_on_load']=view()==state==render() and [q.rig[k] for k in ['Hair','Fringe','Hairpin']]==[15,2,2]
expect(report['restored_at_save'] and report['restored_on_load'],'save/reopen')
out.write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
print('details',report['combinations'],report['operators'],report['tint'],len(report['errors']),flush=True)
assert not report['errors']
