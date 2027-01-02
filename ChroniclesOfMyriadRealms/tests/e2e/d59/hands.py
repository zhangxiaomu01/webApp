"""Check unchanged arm and hand coordinates against W01 across all ten outfits."""
import sys
import json
import hashlib
from pathlib import Path
import numpy as np
import bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q

q.get()
b=q.meshes['Body']
output=Path(sys.argv[sys.argv.index('--')+1])
result={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'swaps':0,'failures':[]}
groups=['fore_','hand_','thumb','middle','index','ring','little']
indices=[v.index for v in b.data.vertices
         if b.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name.startswith(tuple(groups))]
result['vertices']=len(indices)
assert len(indices)>200
for sex,h,build,d in [(0,100,2,0),(1,100,2,0),(0,92,4,0),(1,108,1,0),(0,108,1,-1),(1,92,5,1)]:
    for a,t in [('Idle',0),('Run',16),('Walk',10),('Draw',10),('Cut',19),('Rise',37),
                ('Thrust',26),('Sweep',39),('Return',8)]:
        for c in range(10):
            graph=q.frame(t,a,Costume=c,Face=sex,Height=h,Build=build,
                          **{x:d for x in ['Shoulders','Chest','Waist','Hips','Arms','Legs']})
            now=q.world(b,graph)[indices]
            if c==0:
                ref=now
                continue
            result['swaps']+=1
            distances=np.linalg.norm(now-ref,axis=1)
            if distances.max()>1e-5:
                result['failures'].append(dict(sex=sex,height=h,build=build,local=d,action=a,t=t,
                    wear=c+1,changed=int((distances>1e-5).sum()),max=float(distances.max())))
output.write_text(json.dumps(result,indent=2),'utf8')
print(result['swaps'],result['vertices'],len(result['failures']),result['failures'][:1])
