"""Condense GLB triangle intersections and sampled visible segments, never combine frames and views."""
from pathlib import Path
import argparse,json
from collections import Counter,defaultdict
p=argparse.ArgumentParser()
for k in ('glb','edges','result'):p.add_argument(k,type=Path)
a=p.parse_args()
assert not a.result.exists()
glb=defaultdict(list)
view=defaultdict(list)
unconfirmed=[]
poses=set()
with a.glb.open() as fp:
    meta=json.loads(next(fp))
    assert not meta['sample']
    for line in fp:
        c,t,g,row=json.loads(line)
        assert (c,t,g) not in poses
        poses.add((c,t,g))
        for k,tags in row.items():
            shared=k=='hair'
            if shared:tags={'H13':tags}
            label='shared' if shared else 'old' if k.endswith('00') else 'new'
            for part,labels in tags.items():
                for obj,num in labels.items():
                    glb['/'.join([label,part,obj])].append([num,k,c,t,g])
assert len(poses)==477*6
with a.edges.open() as fp:
    for line in fp:
        c,t,g,records=json.loads(line)
        assert (c,t,g)in poses
        for shape,k,layer,num,angles in records:
            label='/'.join(['old' if k.endswith('00')else 'new','H13' if shape=='H13' else 'head',layer])
            if num==0 and layer=='collar'and not k.endswith('00'):
                unconfirmed.append([c,t,g,k])
            for d,(samples,length)in angles.items():
                if samples>0:
                    view[label].append([round(length,4),k,c,t,int(d)])
def group(records,views=False):
    def brief(rows):
        return dict(count=len(rows),peak=max(rows),clips=sorted(set(e[2]for e in rows)),byOrientation=Counter(e[4]for e in rows),span=[min(e[3]for e in rows),max(e[3]for e in rows)])
    result={}
    for k,rows in sorted(records.items()):
        if not views:result[k]=brief(rows)
        else:
            result[k]={}
            for sub in ('Blender','town'):
                part=[x for x in rows if (x[4]==-1)==(sub=='Blender')]
                if part:result[k][sub]=brief(part)
    return result
summary=dict(asset=meta,poses=len(poses),triangles=group(glb),projectedIntersections=group(view,True),newCollarNotConfirmed=unconfirmed)
a.result.write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
for k,b in summary['projectedIntersections'].items():
    print(k,{d:(x['count'],x['peak'])for d,x in b.items()})
