"""Verify that a stowed or blocked quiver cannot keep deforming the hair during swaps."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import argparse,json,sys,itertools
import bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q

q.get()
p=argparse.ArgumentParser()
p.add_argument('output',type=Path)
p.add_argument('--compare',type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
prev=json.loads(a.compare.read_text('utf8')) if a.compare else None
book=dict(sha256=sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),samples=0,errors=[],
          hash={},changed=Counter(),checks=0)
if prev:book['reference']=prev['sha256']
shapes=['Shoulders','Chest','Waist','Hips','Arms','Legs']
sizes={'female':(0,100,2,0),'male':(1,100,2,0),'wide':(1,92,5,1),'thin':(0,108,1,-1)}
poses={'Idle':[0,47],'Walk':[13,42],'Run':[5,30,33],'Draw':[9,16],'Return':[6,22],
       'Cut':[14,15,24,25,26,29],'Rise':[19,39],'Thrust':[20,27],'Sweep':[14,17,18,19,21,22,24]}
hair={o.get('HairID'):o for o in q.meshes.values() if o.get('HairID')}
states=[(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1),(0,0,0),(1,0,0)]
for size,h,gaze in itertools.product(sizes,[11,19,21],range(2)):
    face,height,build,extra=sizes[size]
    q.frame(0,'Idle',Face=face,FaceType=0,Hair=h,R9Gaze=bool(gaze),Costume=5,Height=height,Build=build,
            **{k:extra for k in shapes},Trinket=0)
    for action,frames in poses.items():
        digests={s:sha256() for s in states}
        for t in frames:
            results={}
            for quiver,sw,sc in states:
                dg=q.frame(t,action,Quiver=quiver,Sword=sw,Scabbard=sc)
                state=(quiver,sw,sc)
                visible=bool(quiver and not (sw or sc))
                assert q.meshes['Quiver'].visible_get()==visible== (not q.meshes['Quiver'].hide_render)
                assert q.meshes['Sword'].visible_get()==bool(sw) and q.meshes['Scabbard'].visible_get()==bool(sc)
                assert hair[h].visible_get() and q.scene.frame_current==t
                value=q.world(hair[h],dg).tobytes()
                if state in results:
                    book['checks']+=1
                    if results[state]!=value:book['errors'].append([size,h,gaze,action,t,'round trip'])
                results[state]=value
                digests[state].update(value)
                book['samples']+=1
            for sw,sc in [(1,0),(0,1),(1,1)]:
                book['checks']+=1
                if results[(0,sw,sc)]!=results[(1,sw,sc)]:
                    book['errors'].append([size,h,gaze,action,t,sw,sc,'blocked'])
        for state,hash_ in digests.items():
            key=f'{size}-H{h}-g{gaze}-{action}-'+''.join(map(str,state))
            value=hash_.hexdigest()
            book['hash'][key]=value
            if prev and value!=prev['hash'][key]:
                correct=state==(1,0,0) if h in (11,19) else bool(state[1])
                if not correct or action not in q.ATTACK:book['errors'].append([key,'unintended change'])
                book['changed'][f'H{h}-{action}']+=1
    print(size,h,gaze,len(book['errors']),flush=True)
if prev:assert set(prev['hash'])==set(book['hash'])
book['combined']=sha256(json.dumps(book['hash'],sort_keys=True).encode()).hexdigest()
a.output.write_text(json.dumps(book,indent=1),'utf8')
print(book['samples'],book['checks'],book['changed'],book['errors'][:2])
assert not book['errors']
