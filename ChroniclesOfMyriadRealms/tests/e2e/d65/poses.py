"""D65 paired native action sweep. Run with Blender background -t 2. No GPU.
Cache only the meshes whose vertices have a single unit weight on the head.
Compare cached reconstruction to a separate random-access pass of evaluated objects.
"""
import bpy,sys,argparse,json,math,time
from collections import Counter
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import model as m
T0=time.monotonic()
ACTIONS=['Idle','Walk','Run','Draw','Cut','Rise','Thrust','Sweep','Return']
BASE=m.FIXED|dict(Sword=True,Scabbard=True)
def setup(path):
    global r,act,src
    src=path
    m.load(path)
    r=m.rig
    act=r.animation_data
def pose(clip,t,sex=None,n=None,tilt=False):
    if act.action.name!=clip:
        act.action=bpy.data.actions[clip]
        act.action_slot=act.action.slots[0]
    if sex is not None:
        for k,v in (BASE|dict(Face=sex,D65Face=n,R9Gaze=tilt)).items():r[k]=type(r[k])(v)
        r.update_tag()
    m.scene.frame_set(t)
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()
def ob(dg,name):return bpy.data.objects[name].evaluated_get(dg)
def head_pose():
    b=r.pose.bones['head']
    return r.matrix_world@b.matrix@b.bone.matrix_local.inverted()@r.matrix_world.inverted()
def world_pivot():
    return r.matrix_world@r.pose.bones['head'].head
def tilted(base,pivot,degrees,lift=True):
    if not lift:return base
    T=Matrix.Translation(pivot)
    return T@Matrix.Rotation(math.radians(degrees),4,'Z')@Matrix.Rotation(math.radians(-13.),4,'X')@T.inverted()@base
def transform(v,mat):
    a=np.array(mat,dtype='float64')
    return v@a[:3,:3].T+a[:3,3]
def labels(obj):
    groups=[g.name for g in obj.vertex_groups]
    names=[]
    for f in obj.data.polygons:
        w=Counter()
        for i in f.vertices:
            for g in obj.data.vertices[i].groups:w[groups[g.group]]+=g.weight
        primary=w.most_common(1)[0][0]
        if obj.name=='RobeWhite':
            if primary.endswith(('_R','_L')) and primary.startswith(('fore','sleeve','upper','hand')):k='sleeve'+primary[-2:]
            else:k='collar'
        elif obj.name=='Body':
            k='arm'+primary[-2:] if primary.endswith(('_R','_L')) else 'trunk'
        elif obj.name=='MaleBinding':k='shoulder'
        elif obj.name=='Sword':k='blade' if obj.data.materials[f.material_index].name in ('silver','edge','shade') else 'hilt'
        else:k=obj.name
        names.append(k)
    return names
def model_info():
    cases={}
    hair=None
    samples=None
    for sex,max_n in enumerate(m.COUNT):
        for n in range(max_n+1):
            key=m.label(sex,n)
            dg=pose('Idle',0,sex,n)
            obj=ob(dg,m.NAMES[sex])
            parts=m.components(obj.data)
            rest=head_pose().inverted()
            verts=transform(m.get_points(obj),rest)
            assert all(len(v.groups)==1 and obj.vertex_groups[v.groups[0].group].name=='head' and v.groups[0].weight>.99999 for v in obj.data.vertices)
            def indices(group):
                ids=set(parts[group])
                return [tuple(f.vertices)for f in obj.data.polygons if f.vertices[0] in ids]
            face=BVHTree.FromPolygons(verts,indices('head'))
            features=BVHTree.FromPolygons(verts,indices('eyes')+indices('nose')+indices('lips'))
            eye={i for f in obj.data.polygons if obj.data.materials[f.material_index].name in ('iris','ink','cream','lash')for i in f.vertices}
            samples={}
            for ident,idx in [('eye_L',[i for i in sorted(eye) if verts[i,0]>0]),('eye_R',[i for i in sorted(eye) if verts[i,0]<0]),
                              ('nose',parts['nose']),('lips',parts['lips'])]:
                count=54 if ident.startswith('eye') else 32
                samples[ident]=[Vector(verts[idx[i]]) for i in np.linspace(0,len(idx)-1,num=count,dtype=int)]
            cases[key]=dict(verts=verts,face=face,features=features,sex=sex,samples=samples,headidx=indices('head'))
            name,=[s for s in m.visible(sex) if s.startswith('H13')]
            h=ob(dg,name)
            hv=transform(m.get_points(h),rest)
            assert all(len(v.groups)==1 and h.vertex_groups[v.groups[0].group].name=='head' and v.groups[0].weight>.99999 for v in h.data.vertices)
            if hair is None:
                hair=dict(name=name,verts=hv,tree=BVHTree.FromPolygons(hv,[tuple(f.vertices)for f in h.data.polygons]))
            else:assert np.max(np.abs(hv-hair['verts']))<1e-5
            cases[key]['featureHair']=len(features.overlap(hair['tree']))
    return cases,hair
class Obstacles:
    def __init__(self):
        dg=pose('Idle',0,1,1)
        self.items={}
        for name in ('RobeWhite','MaleBinding','Body','Sword','Scabbard'):
            obj=ob(dg,name)
            groups=labels(obj)
            # Include arm/hand meshes but omit body/trunk that normally joins jaw internally.
            used=[f for f in obj.data.polygons if groups[f.index]!='trunk']
            self.items[name]=([tuple(f.vertices) for f in used],[groups[f.index] for f in used],len(obj.data.vertices))
    def sample(self,dg):
        self.v={k:m.get_points(ob(dg,k)) for k in self.items}
        assert all(len(self.v[k])==self.items[k][-1] for k in self.items)
    def trees(self,inverse):
        result={}
        for key,(polys,groups,_) in self.items.items():
            pts=transform(self.v[key],inverse)
            result[key]=(BVHTree.FromPolygons(pts,polys),groups)
        return result
def direction(yaw,pitch,inv):
    a,r=math.radians(yaw),math.radians(pitch)
    world=Vector((math.sin(a)*math.cos(r),-math.cos(a)*math.cos(r),math.sin(r)))
    return (inv.to_3x3()@world).normalized()
def trace(case,hair,trees,d):
    out={}
    rayh=hair['tree'].ray_cast
    rays=case['face'].ray_cast
    other=[(tr.ray_cast,groups) for name,(tr,groups) in trees.items() if case['sex'] or name!='MaleBinding']
    for name,origins in case['samples'].items():
        counts=Counter()
        for p in origins:
            origin=p+d*.00002
            if rays(origin,d)[0] is not None:continue
            counts['skinVisible']+=1
            distance=-1
            label='free'
            hh=rayh(origin,d)
            if hh[0] is not None:
                label='hair'
                distance=hh[3]
            for ray,groups in other:
                pt,normal,index,dist=ray(origin,d)
                if pt is not None and dist>distance:
                    distance=dist
                    label=groups[index]
            counts[label]+=1
        out[name]=dict(counts)
    return out
def groups():
    # + yaw is the camera on the actor's right side (projected face left).
    modes=[('base',False,0,[(-1,0,20)]),('up',True,0,[(0,0,38),(4,180,38)])]
    for sign,dirs in [(1,[1,3]),(-1,[5,7])]:
        modes.append(('diag'+str(sign),True,sign*math.sqrt(.5)*16,[(d,d*45,38)for d in dirs]))
        side=2 if sign==1 else 6
        modes.append(('side'+str(sign),True,sign*22,[(side,side*45,38)]))
    return modes
def verify(cases,hair,clips):
    worst=0
    yaw_diff=0
    num=0
    static=Obstacles()
    sex_delta=0
    for k,case in cases.items():
        for j,clip in enumerate(clips):
            t=(j*19+13*int(k[1:]))%(clips[clip]+1)
            dg=pose(clip,t,case['sex'],int(k[1:]))
            unlifted=head_pose()
            pivot=world_pivot()
            static.sample(dg)
            dg=pose(clip,t,1-case['sex'],1)
            for name in ('RobeWhite','Body','Sword','Scabbard'):
                sex_delta=max(sex_delta,float(np.max(np.abs(m.get_points(ob(dg,name))-static.v[name]))))
            for gaze in [False,True]:
                dg=pose(clip,t,case['sex'],int(k[1:]),gaze)
                mat=head_pose()
                yaw_diff=max(yaw_diff,float(np.max(np.abs(np.array(mat)-np.array(tilted(unlifted,pivot,0,gaze))))))
                for name,original in [(m.NAMES[case['sex']],case['verts']),(hair['name'],hair['verts'])]:
                    measured=m.get_points(ob(dg,name))
                    predicted=transform(original,mat)
                    worst=max(worst,float(np.max(np.abs(measured-predicted))))
                num+=1
    print('checked',num,worst,yaw_diff,sex_delta,flush=True)
    assert worst<1e-5 and sex_delta<1e-5
    return dict(count=num,maxAbs=worst,maxTiltDifference=yaw_diff,sexMax=sex_delta)
def contacts(case,hair,trees):
    hits={}
    for ob_name,(tree,names) in trees.items():
        if not case['sex'] and ob_name=='MaleBinding':continue
        for part in ('face','features'):
            pairs=case[part].overlap(tree)
            if pairs:hits.setdefault(part,{}).update(dict(Counter(names[j] for _,j in pairs)))
    return hits
def run():
    p=argparse.ArgumentParser()
    p.add_argument('model',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--sample',action='store_true')
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert not a.output.exists()
    setup(a.model)
    clips={k:int(bpy.data.actions[k].frame_range[1]) for k in ACTIONS}
    assert sum(x+1 for x in clips.values())==477
    cases,hair=model_info()
    print('source ok',len(cases),[c['featureHair'] for c in cases.values()],flush=True)
    results=verify(cases,hair,clips)
    obstacles=Obstacles()
    info=dict(source=m.checksum(src),clips=clips,cases=list(cases),groups=groups(),verify=results,
              featureHair={k:c['featureHair'] for k,c in cases.items()},sample=a.sample)
    with a.output.open('x',encoding='utf8') as dest:
        dest.write(json.dumps(info)+'\n')
        steps=0
        for clip,last in clips.items():
            for t in range(last+1):
                if a.sample and t not in [0,last//2,last,25]:continue
                dg=pose(clip,t,1,1)
                obstacles.sample(dg)
                base=head_pose()
                pivot=world_pivot()
                for ident,lift,turn,views in groups():
                    mat=tilted(base,pivot,turn,lift)
                    inv=mat.inverted()
                    trees=obstacles.trees(inv)
                    row=dict(clip=clip,t=t,group=ident,contacts={},vis={})
                    row['hair']=dict(Counter(n[j]for k,(b,n) in trees.items()for _,j in hair['tree'].overlap(b)))
                    for k,case in cases.items():
                        hits=contacts(case,hair,trees)
                        if hits:row['contacts'][k]=hits
                    for ix,yaw,pitch in views:
                        d=direction(yaw,pitch,inv)
                        row['vis'][ix]={key:trace(c,hair,trees,d)for key,c in cases.items()}
                    dest.write(json.dumps(row,separators=(',',':'))+'\n')
                steps+=1
                if t==last or t%20==0:
                    dest.flush()
                    print(clip,t,steps,'time',round(time.monotonic()-T0,2),flush=True)
if __name__=='__main__':run()
