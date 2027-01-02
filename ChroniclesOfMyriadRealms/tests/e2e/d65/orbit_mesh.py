"""D65 symmetric 20 degree downward camera orbit, straight orthographic rays."""
import sys,bpy,json,argparse,math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import model as m
p=argparse.ArgumentParser()
p.add_argument('source',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert not a.output.exists()
m.load(a.source)
scale=600/1.98
origin=Vector((0,-.055,3.085))
pitch=math.radians(20.)
sweep=list(range(-90,91,2))
out={}
def tree(ob,ids=None):
    faces=[tuple(poly.vertices) for poly in ob.data.polygons if ids is None or poly.vertices[0] in ids]
    return BVHTree.FromPolygons(m.get_points(ob),faces)
def spans(y):
    stop=edges[:,0,1]>y
    start=edges[:,1,1]>y
    e=edges[stop!=start]
    p,q=e[:,0],e[:,1]
    xs=p[:,0]+(y-p[:,1])*(q[:,0]-p[:,0])/(q[:,1]-p[:,1])
    return xs.min(),xs.max()
for sex,limit in enumerate(m.COUNT):
    for i in range(limit+1):
        label=m.label(sex,i)
        dg=m.evaluate(**m.FIXED,Face=sex,D65Face=i)
        obj=bpy.data.objects[m.NAMES[sex]].evaluated_get(dg)
        ids=set(m.components(obj.data)['head'])
        edges_i=np.array([tuple(e.vertices) for e in obj.data.edges if e.vertices[0] in ids])
        head=tree(obj,ids)
        wear=tree(bpy.data.objects['RobeWhite'].evaluated_get(dg))
        locks,=[bpy.data.objects[x].evaluated_get(dg) for x in m.visible(sex) if x.startswith('H13')]
        hair=tree(locks)
        verts=(m.get_points(obj)-np.array(origin))*scale
        results=[]
        for yaw in sweep:
            r=math.radians(yaw)
            d=Vector((math.sin(r)*math.cos(pitch),-math.cos(r)*math.cos(pitch),math.sin(pitch)))
            u=Vector((math.cos(r),math.sin(r),0))
            v=d.cross(u)
            proj=verts@np.stack([u,v],axis=1)
            edges=proj[edges_i]
            low=float(edges[:,:,1].min())
            left,right=spans(low+10)
            width=right-left
            l2,r2=spans(low+30)
            # Relative to projected jaw base, sample 3-pixel grid extending to lower cheeks.
            occlusion=[0,0,0]
            points=0
            for y in range(1,90,3):
                base=origin+d*6+v*((low+y)/scale)
                l,h=spans(low+y)
                for x in range(math.ceil(l/3)*3,math.ceil(h),3):
                    point=base+u*(x/scale)
                    dist=head.ray_cast(point,-d)[3]
                    if dist is None:continue
                    points+=1
                    if wear.ray_cast(point,-d,dist-1e-5)[0] is not None:occlusion[0]+=1
                    if hair.ray_cast(point,-d,dist-1e-5)[0] is not None:
                        occlusion[1]+=1
                        if y<25:occlusion[2]+=1
            results.append([yaw,round(300-low,3),round(float(width),3),round(float(r2-l2),3),points,*occlusion])
        rows=np.array(results)
        def peak(values,fn=max):
            j=list(values).index(fn(values))
            return [round(float(values[j]),4),sweep[j]]
        summary=dict(minWidth10=peak(rows[:,2],min),maxDy=peak(np.abs(np.diff(rows[:,1]))),
                     maxWidthStep=peak(np.abs(np.diff(rows[:,2]))),minTaper=peak(rows[:,2]/rows[:,3],min),
                     blockedByRobe=peak(rows[:,5]),blockedByHair=peak(rows[:,6]/rows[:,4]),blockedChinByHair=peak(rows[:,7]))
        out[label]=summary
        print(label,summary,flush=True)
a.output.write_text(json.dumps(dict(source=m.checksum(a.source),view='yaw -90..90 step 2, pitch20, 600 px, 1.98 ortho',
               notes='values and yaw in degrees; steps refer to first of two views; occlusion 3px grid in bottom 90px',
               cases=out),indent=1),'utf8')

