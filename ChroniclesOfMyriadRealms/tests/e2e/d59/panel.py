"""Exercise registered Blender operators. Load the provided control panel via -P first."""
import bpy as b
import hashlib
import json
import sys
from pathlib import Path

ops=b.ops.d59
rig=b.data.objects['Human']
scene=b.context.scene
book=json.loads(b.data.texts['D59 · 人族清单.json'].as_string())
panel=b.data.texts['大千录 · 衣冠面板.py']
result={'sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),
        'version':b.app.version_string, 'errors':[], 'frames':{}, 'views':[]}
output=Path(sys.argv[sys.argv.index('--')+1])
source=Path(__file__).resolve().parents[3]/'assets/HumanWardrobe/appearance/panel.py'
result['embedded_matches_source']=panel.as_string().strip()==source.read_text('utf8').strip()
result['embedded_sha256']=hashlib.sha256(panel.as_string().encode()).hexdigest()
result['operator_sha256']=hashlib.sha256(source.read_bytes()).hexdigest()


def expect(value, msg):
    if not value:
        print('FAIL',msg)
        result['errors'].append(msg)


def state():
    return {k:rig[k] for k in [*book['choices'],*book.get('colors',{})]}


def check_choice(k,v):
    before=state()
    ok = ops.choose(prop=k,value=v)
    before[k]=v
    expect(ok=={'FINISHED'} and before==state(),f'unauthorized side effect {k}/{v}')


expect(not panel.use_module,'auto-run embedded panel')
expect(result['embedded_matches_source'],'loaded panel differs from embedded panel')
missing=[i for i,n in enumerate(book['robes']) if n not in b.data.objects]
result['missing'] = missing
for k,v in [('Face',2),('Hair',-1),('Costume',10),('Eyes',0),('invalid',1)]+[('Costume',i) for i in missing]:
    before=state()
    expect(ops.choose(prop=k,value=v)=={'CANCELLED'} and before==state(),f'invalid changed {k}/{v}')
assert ops.original(sex=1)=={'FINISHED'}
rig['Height']=107.5
rig['EyeTilt']=.7
rig['Legs']=-.55
rig['LookSeed']=1701
check_choice('Hair',24)
check_choice('FaceType',6)
check_choice('Eyes',12)
for item in ['Hair','Eyes','Costume']:
    ops.lock(prop=item)
locked=state()
for k in range(20):
    expect(ops.shuffle(next_seed=True)=={'FINISHED'},f'shuffle {k}')
    expect(rig['LookSeed']==1702+k,f'seed {k}')
    expect(all(rig[name]==locked[name] for name in ('Hair','Eyes','Costume')),f'locked choices {k}')
    expect(rig['Height']==107.5 and abs(rig['EyeTilt']-.7)<1e-5 and abs(rig['Legs']+.55)<1e-5,f'slider drift {k}')
check_choice('Hair',7)
for item in ['Costume','Hair','Eyes']:
    ops.lock(prop=item)
values={}
for seed in [1701,1702,7781,45,56,70,72,999999,1,1702,1701]:
    rig['LookSeed']=seed
    ops.shuffle(next_seed=False)
    after=state()
    expect(values.setdefault(seed,after)==after,f'unstable seed {seed}')
    expect(after['Costume'] not in missing and after['Hair']>0 and after['FaceType']>0,f'bad random pool {seed}')
result['samples']=values
rig['LookSeed']=999999
ops.shuffle(next_seed=True)
expect(rig['LookSeed']==1 and values[1]==state(),'seed wrap')
check_choice('FaceType',0)
ops.lock(prop='FaceType')
if 'colors' in book:
    rig['BrowLink']=False
    for k, palette in book['colors'].items():
        for value in reversed(range(len(palette))):
            check_choice(k,value)
        check_choice(k,len(palette)-1)
    for sex in [0,1]:
        for outfit in (2,0,1):
            ops.original(sex=sex,robe=outfit)
            b.context.view_layer.update()
            expect(rig['Trinket']==((1,0,2)[outfit] if sex else 1) and rig['Costume']==outfit,
                   f'R9 wardrobe {sex} {outfit}')
            expect(rig['BrowLink'] and not any(rig[k] for k in book['colors']), 'R9 palette reset')
before=state()
ops.shuffle(next_seed=True)
expect(rig['FaceType']==0 and all(before[k]==rig[k] for k in ('Eyes','Brows','Ears','Mouth','Nose')),
       'locked original lost its hidden facial settings')
ops.lock(prop='FaceType')
for sex in [0,1,0]:
    ops.original(sex=sex)
    b.context.view_layer.update()
    expected=dict(FaceType=0,Face=sex,Build=2,Hair=1+6*sex,Costume=0,Height=100.,Trinket=1,Sword=True,Scabbard=True)
    expect(all(rig[k]==v for k,v in expected.items()),'original controls')
    expect(all(rig[k]==0 for k in book['sliders'] if k!='Height'),'reset sliders')
    expect(b.data.objects['FaceM' if sex else 'FaceF'].visible_get(),'original face invisible')
    expect(b.data.objects['MaleBinding'].visible_get()==bool(sex),'original shoulder')
for name in ['Return','Run','Walk','Sweep','Rise','Cut','Thrust','Draw','Fit','Idle']:
    expect(ops.action(action=name)=={'FINISHED'},f'missing {name}')
    clip=b.data.actions[name]
    result['frames'][name]=[scene.frame_start,scene.frame_end,list(clip.frame_range)]
    expect(scene.frame_current==int(clip.frame_range[0]) and rig.animation_data.action==clip, f'first key {name}')
    if 'colors' in book:
        last=int(clip.frame_range[1])-int(name in ('Idle','Walk','Run'))
        expect(scene.frame_end==last,f'last frame {name} expected {last}, got {scene.frame_end}')
    if name!='Fit':
        scene.frame_set(13)
        check_choice('Costume',2)
        check_choice('Trinket',0)
        expect(scene.frame_current==13 and rig.animation_data.action==clip,f'switch reset {name}')
ops.action(action='Idle')
ops.original(sex=0)
area=next((a for a in b.context.screen.areas if a.type=='VIEW_3D'),None)
if area:
    with b.context.temp_override(area=area):
        for v in ['白芦津','侧脸','斜面','正脸','后发','全身','白芦津','全身']:
            expect(ops.view(view=v)=={'FINISHED'},'view '+v)
            b.context.view_layer.update()
            result['views'].append([v,rig['R9Gaze']])
            expect(bool(rig['R9Gaze'])==(v=='白芦津'),'gaze '+v)
            expect(area.spaces.active.region_3d.view_perspective=='ORTHO','projection '+v)
            for bone in ['head','hair']:
                constraints=rig.pose.bones[bone].constraints
                expect(any(abs(c.influence-float(v=='白芦津'))<1e-5 for c in constraints if c.type=='COPY_ROTATION'),f'{bone} pose {v}')
output.write_text(json.dumps(result,indent=2,ensure_ascii=False),'utf8')
print('Panel',result['sha256'],result['embedded_matches_source'],result['views'],result['errors'])
assert not result['errors']
