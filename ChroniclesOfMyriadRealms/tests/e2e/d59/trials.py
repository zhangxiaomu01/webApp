"""Check D59 R4 trial operators and actual object visibility independent of the builder.
Load the reviewed matching panel first. All changes stay in memory."""
import bpy
import hashlib
import json
import itertools
import sys
from pathlib import Path

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q
q.get()
ops=bpy.ops.d59
rig=q.rig
book=json.loads(bpy.data.texts['D59 · 人族清单.json'].as_string())
output=Path(sys.argv[sys.argv.index('--')+1])
report={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        'errors':q.report['failures'],'trials':{},'states':0,'hair':0,'original':0}
extras=['Mask','Hood','Bag','Hat','Quiver']
all_on={k:True for k in extras}
hair={v.get('HairID'):k for k,v in q.meshes.items() if v.get('HairID')}
assert set(hair)==set(range(1,25))
check=q.check


def assess(label):
    bpy.context.view_layer.update()
    actual=q.visible()
    graph=bpy.context.evaluated_depsgraph_get()
    for k in extras+['Sword','Scabbard']:
        expected=rig[k] and (k!='Quiver' or not (rig['Sword'] or rig['Scabbard']))
        check((k in actual)==expected,f'{label} {k} occupancy')
        if expected:
            check(len(q.meshes[k].evaluated_get(graph).data.polygons)>0,f'{label} {k} empty')
    check([k for k in q.CLOTHES if k in actual]==[q.CLOTHES[rig['Costume']]],f'{label} wardrobe')
    active=8 if rig['Hat'] and rig['Hair'] else rig['Hair']
    check([i for i,n in hair.items() if n in actual]==([active] if active else []),f'{label} hair')
    return actual


for n, flags in enumerate(itertools.product([False,True],repeat=7)):
    opts=dict(zip(extras+['Sword','Scabbard'],flags))
    for sex in range(2):
        q.frame(n%21,['Idle','Cut','Return'][n%3],Face=sex,Hair=1+n%24,Costume=n%10,**opts)
        assess(f'{sex} {n}')
        report['states']+=1
for h in range(25):
    q.frame(19,'Cut',Hair=h,Sword=True,Scabbard=True,**all_on)
    assess('all on')
    for kind in ('Hair','Quiver'):
        check(ops.clear_conflict(item=kind)=={'FINISHED'},f'failed {kind}')
        assess(kind)
    check(rig['Hair']==h and not rig['Hat'] and rig['Quiver'] and
          not rig['Sword'] and not rig['Scabbard'],f'restore H{h}')
    report['hair']+=1
for slot in [x for seq in (range(6),range(5,-1,-1)) for x in seq]:
    record=book['presets'][slot]
    options=record['options']
    label=record['name']
    q.frame(19,'Sweep',Hair=24,Costume=9,Face=1,CheekWidth=1,Legs=-1,LookSeed=7781,
            SkinTint=3,R9Gaze=True,Sword=True,Scabbard=True,**all_on)
    check(ops.trial(slot=slot)=={'FINISHED'},label)
    actual=assess(label)
    check(all(abs(rig[k]-v)<1e-5 for k,v in options.items()),f'{label} options')
    check(rig.animation_data.action.name=='Sweep' and q.scene.frame_current==19 and
          rig['LookSeed']==7781 and rig['R9Gaze'],f'{label} modified action/view/seed')
    check('Portrait' in actual and not {'FaceF','FaceM'}.intersection(actual),label)
    graph=bpy.context.evaluated_depsgraph_get()
    signatures={k:q.fingerprint(q.meshes[k],graph) for k in actual}
    data={'slot':slot,'options':options,'evaluated':signatures}
    check(report['trials'].setdefault(label,data)==data,f'{label} inconsistent reuse')
for sex,robe in itertools.product(range(2),range(3)):
    q.frame(0,'Idle',Hair=0,R9Gaze=False,Sword=False,Scabbard=False,**all_on)
    check(ops.original(sex=sex,robe=robe)=={'FINISHED'},'original')
    v=assess('original')
    check(not set(extras).intersection(v) and rig['Sword'] and rig['Scabbard'] and
          rig['Hair']==(7 if sex else 1) and rig['FaceType']==0 and rig['Face']==sex
          and rig['Costume']==robe and (('MaleBinding' in v)==bool(sex)),f'original {sex}/{robe}')
    report['original']+=1
output.write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('states',report['states'],'restores',report['hair'],'trials',list(report['trials']),'errors',report['errors'][:5])
assert not report['errors']
