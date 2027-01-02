"""D59. Head-relative travel of sword-dodging buns and braid, and full scabbard placement."""
from pathlib import Path
import hashlib,json,sys,itertools
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import verify as q

q.get()
extended='--extended' in sys.argv
out=Path(sys.argv[sys.argv.index('--')+1])
report=dict(sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
            idle={},sheath={},poses=[],contacts=[],samples=0)
hair={o.get('HairID'):o for o in q.meshes.values() if o.get('HairID')}
extras=[o for o in q.meshes.values() if o.get('HairDetail')]
sw=q.meshes['Sword']
sc=q.meshes['Scabbard']
blade={p.index for p in sw.data.polygons if sw.data.materials[p.material_index].name in ('silver','edge','shade')}
assert blade

def opts(h,d,g):
    return dict(Face=0,FaceType=1,Eyes=1,Brows=2,Costume=5,Hair=h,Hairpin=d,Fringe=d,Trinket=0,
                R9Gaze=g,Sword=True,Scabbard=True)

def points(h,dg):
    rig=q.rig.evaluated_get(dg)
    inv=np.array((rig.matrix_world@rig.pose.bones['head'].matrix).inverted())
    p=np.concatenate([q.world(o,dg) for o in [hair[h],*extras] if o.visible_get()])
    return p@inv[:3,:3].T+inv[:3,3]

def sheathtest():
    for a,t in (('Idle',7),('Cut',15),('Cut',25),('Sweep',22),('Draw',16)):
        dg=q.frame(t,a,**opts(15,2,False))
        robe=q.meshes['RobePine']
        assert robe.visible_get() and robe.matrix_world==sc.matrix_world
        sv=q.world(sc,dg)
        axis=np.linalg.eigh(np.cov(sv.T))[1][:,-1]
        axis*=np.sign(axis[2])
        r=sv@axis
        s=(r-r.min())/(r.max()-r.min())
        tree=BVHTree.FromObject(robe,dg)
        pairs=tree.overlap(BVHTree.FromObject(sc,dg))
        distance=np.array([tree.find_nearest(v)[3] for v in sv])
        bins=[round(float(distance[(s>=k/5)&(s<=(k+1)/5)].min()),6) if np.any((s>=k/5)&(s<=(k+1)/5)) else None
              for k in range(5)]
        report['sheath'][a+str(t)]=dict(length=round(float(r.max()-r.min()),6),cross=len(pairs),
                                         distance_bins_bottom_to_top=bins)
    print('sheath',report['sheath'],flush=True)

def idletest():
    for h,d in [(15,2),(15,0),(17,0),(19,0)]+([(10,0),(22,0)] if extended else []):
        for a in ('Idle','Walk','Run'):
            p=opts(h,d,False)
            vals=[]
            for t in sorted({0,7,13,26,31,q.CLIPS[a]}):
                base=points(h,q.frame(t,a,**p))
                bare=points(h,q.frame(t,a,**(p|dict(Sword=False,Scabbard=False))))
                vals.append([t,round(float(np.linalg.norm(base-bare,axis=1).max()),7)])
            report['idle'][f'H{h:02}-d{d}-{a}']=vals
    print('idle',report['idle'],flush=True)

def sweep(h,d,g,clip):
    q.frame(0,clip,**opts(h,d,g))
    obs=[o for o in [hair[h],*extras] if o.visible_get()]
    assert len(obs)==(3 if d==2 else 1)
    recent=[]
    local=[]
    hits={}
    for n in range(q.CLIPS[clip]*4+1):
        q.scene.frame_set(n//4,subframe=(n%4)/4)
        dg=bpy.context.evaluated_depsgraph_get()
        trees=[BVHTree.FromObject(ob,dg) for ob in (sw,sc)]
        for ob in obs:
            assert ob.matrix_world==sc.matrix_world==sw.matrix_world
            tree=BVHTree.FromObject(ob,dg)
            a=tree.overlap(trees[0]);b=tree.overlap(trees[1])
            for kind,count in [('sword',len(a)),('blade',sum(1 for _,i in a if i in blade)),('scabbard',len(b))]:
                if count:
                    hits.setdefault((ob.name,kind),[]).append([n/4,count])
        p=points(h,dg)
        if recent:
            local.append((n/4,float(np.linalg.norm(p-recent[-1],axis=1).max()),
                          float(np.linalg.norm(p-recent[0],axis=1).max()) if len(recent)==4 else 0))
        recent=(recent+[p])[-4:]
        report['samples']+=1
    label=f'H{h:02}-d{d}-g{int(g)}-{clip}'
    for (name,kind),seq in hits.items():
        report['contacts'].append(dict(test=label,part=name,hit=kind,count=len(seq),peak=max(seq,key=lambda p:p[1]),
                                       first=seq[0][0],last=seq[-1][0]))
    row=dict(test=label)
    for i,key in ((1,'quarter'),(2,'integer')):
        movement=local if i==1 else [r for r in local if r[0].is_integer()]
        peak=max(movement,key=lambda r:r[i])
        row[key]=dict(end_frame=peak[0],max=round(peak[i],7),p95=round(float(np.percentile([r[i] for r in movement],95)),7),
                      near_peak=[[r[0],round(r[i],5)] for r in movement if abs(peak[0]-r[0])<=(1 if i==1 else 3)])
    report['poses'].append(row)
    print(label,len(hits),row['quarter']['max'],row['integer']['max'],flush=True)
    out.write_text(json.dumps(report,indent=1),'utf8')

sheathtest()
idletest()
out.write_text(json.dumps(report,indent=1),'utf8')
baseline=[(15,2),(15,0),(17,0),(19,0),(4,2),(13,2)]
for h,d in ([(10,0),(22,0)]+baseline+[(9,2),(14,2),(16,2),(18,2)] if extended else baseline):
    for g in (False,True):
        for clip in (q.ATTACK if h==19 else ('Cut','Run','Idle','Walk') if h==10 else ('Cut',)):
            sweep(h,d,g,clip)
