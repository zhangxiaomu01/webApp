"""Visibility of sampled mesh/mesh contact edges. No image synthesis.
Candidate input comes from poses.py. Cast toward the camera from 3 points per
actual crossing segment, against both participants and all opaque visible meshes.
"""
import sys,json,time,argparse
from collections import defaultdict
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import poses as s
from poses import m

def crossing(ta,tb):
    ends=[]
    for a,b in ((ta,tb),(tb,ta)):
        for n in range(3):
            v=a[n]
            delta=a[(n+1)%3]-v
            hit=intersect_ray_tri(b[0],b[1],b[2],delta,v,True)
            if hit is None:continue
            if (hit-v).length>delta.length+2e-6:continue
            if all((p-hit).length>1e-6 for p in ends):ends.append(hit)
    if len(ends)<2:return
    best=max(((p,q)for i,p in enumerate(ends)for q in ends[:i]),key=lambda pair:(pair[0]-pair[1]).length)
    return best
def mesh(verts,triangles):
    return BVHTree.FromPolygons(verts,triangles,all_triangles=True),verts,triangles
def tri(group,i):
    return [Vector(group[1][p])for p in group[2][i]]
def exposure(segments,casts,d):
    visible=0
    total=0.
    for a,b,layer in segments:
        n=0
        for w in (.16,.5,.84):
            point=a.lerp(b,w)+d*2e-5
            if all(ray(point,d)[0] is None for ray in casts):n+=1
        if n:
            total+=((b-a).cross(d)).length*(n/3)
            visible+=1
    return (visible,round(82.5*total,4))
def main():
    start=time.monotonic()
    parser=argparse.ArgumentParser()
    for arg in ('model','candidates','output'):parser.add_argument(arg,type=Path)
    parser.add_argument('--limit',type=int)
    parser.add_argument('--all-controls',action='store_true')
    a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.output.exists()
    s.setup(a.model)
    records=a.candidates.open(encoding='utf8')
    meta=json.loads(next(records))
    assert meta['source']==m.checksum(a.model)
    cases,hair=s.model_info()
    for key,c in cases.items():
        dg=s.pose('Idle',0,c['sex'],int(key[1:]))
        obj=s.ob(dg,m.NAMES[c['sex']])
        ids=set(m.components(obj.data)['head'])
        triangles=[tuple(f.vertices) for f in obj.data.loop_triangles]
        c['all']=mesh(c['verts'],triangles)
        c['jaw']=mesh(c['verts'],[tri for tri in triangles if tri[0] in ids])
    dg=s.pose('Idle',0,1,1)
    h=s.ob(dg,hair['name'])
    wig=mesh(hair['verts'],[tuple(f.vertices) for f in h.data.loop_triangles])
    names=['RobeWhite','Body','Sword','Scabbard','MaleBinding']
    obstacles={}
    for name in names:
        obj=s.ob(dg,name)
        obstacles[name]=(s.labels(obj),len(obj.data.vertices))
    turns={g:(up,yaw,angles) for g,up,yaw,angles in s.groups()}
    # In principle any of the old male's 650k triangle contacts may occur.
    # Limit detailed controls to the matching new positives and authored key poses.
    controls=dict(Idle=[0],Walk=[10],Run=[8],Draw=[10],Return=[13],Cut=[11,22,24,25,26],Rise=[19,35,37],Thrust=[31],Sweep=[18,43,44])
    last=None
    processed=0
    with a.output.open('x',encoding='utf8') as output:
        for line in records:
            row=json.loads(line)
            clip,t,group=row['clip'],row['t'],row['group']
            hairhit=row['hair']
            new=[k for k in row['contacts'] if not k.endswith('00')]
            if not a.all_controls and not new and not hairhit and t not in controls[clip]:continue
            if last!=(clip,t):
                dg=s.pose(clip,t,1,1)
                base=s.head_pose()
                pivot=s.world_pivot()
                shells={}
                for name in names:
                    obj=s.ob(dg,name)
                    pts=m.get_points(obj)
                    index=[tuple(f.vertices) for f in obj.data.loop_triangles]
                    groups=[obstacles[name][0][f.polygon_index]for f in obj.data.loop_triangles]
                    assert len(pts)==obstacles[name][1]
                    shells[name]=(pts,index,groups)
                last=clip,t
            up,yaw,angles=turns[group]
            inv=s.tilted(base,pivot,yaw,up).inverted()
            moving={name:mesh(s.transform(pts,inv),idx)for name,(pts,idx,_) in shells.items()}
            angles={d:s.direction(theta,degrees,inv)for d,theta,degrees in angles}
            obj=lambda k:wig if k=='H13' else cases[k]['jaw']
            records_here=[]
            per=dict(H13=hairhit)
            for k,surf in row['contacts'].items():per[k]=surf.get('face',{})
            for shape,layer_counts in per.items():
                if not layer_counts:continue
                body=obj(shape)
                lines=defaultdict(list)
                for name,cloth in moving.items():
                    if shape.startswith('F') and name=='MaleBinding':continue
                    if name=='Body' and not any(k.startswith('arm')for k in layer_counts):continue
                    if name=='MaleBinding' and 'shoulder' not in layer_counts:continue
                    if name=='RobeWhite' and not any(k in layer_counts for k in ('sleeve_L','sleeve_R','collar')):continue
                    if name=='Sword' and 'blade' not in layer_counts and 'hilt' not in layer_counts:continue
                    if name=='Scabbard' and 'Scabbard' not in layer_counts:continue
                    for i,j in body[0].overlap(cloth[0]):
                        kind=shells[name][2][j]
                        if kind not in layer_counts:continue
                        segment=crossing(tri(body,i),tri(cloth,j))
                        if segment is not None:lines[kind].append((*segment,kind))
                for layer in layer_counts:
                    segments=lines[layer]
                    # All hair meshes are the same. Check the two controls and all 13 faces
                    # for visibility differences, not just for a physical intersection.
                    keys=cases.keys() if shape=='H13' else [shape]
                    for key in keys:
                        casts=[o[0].ray_cast for k,o in moving.items()if (cases[key]['sex'] or k!='MaleBinding')]
                        casts+=[wig[0].ray_cast,cases[key]['all'][0].ray_cast]
                        details={d:exposure(segments,casts,vec) for d,vec in angles.items()}
                        records_here.append([shape,key,layer,len(segments),details])
            output.write(json.dumps([clip,t,group,records_here],separators=(',',':'))+'\n')
            processed+=1
            if processed%20==0:
                output.flush()
                print(clip,t,processed,'elapsed',round(time.monotonic()-start,1),flush=True)
            if a.limit and processed>=a.limit:break
    print('finished',processed,'elapsed',round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
