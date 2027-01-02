"""Ray check where the white robe hides the lower face in fixed idle shots.
The angle estimates using R9Gaze are Blender proxies, not rendered gameplay pixels.
"""
import sys,bpy,json,argparse,math
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import model as m
p=argparse.ArgumentParser()
p.add_argument('model',type=Path)
p.add_argument('output',type=Path)
p.add_argument('--extra',action='store_true',help='Separate the effect of gaze from that of camera pitch')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert not a.output.exists()
m.load(a.model)
cases={}
for sex,maximum in enumerate(m.COUNT):
    for n in range(maximum+1):
        key=m.label(sex,n)
        summary={}
        for gaze in (False,True):
            dg=m.evaluate(**(m.FIXED|dict(Face=sex,D65Face=n,R9Gaze=gaze)))
            face=bpy.data.objects[m.NAMES[sex]].evaluated_get(dg)
            c=bpy.data.objects['RobeWhite'].evaluated_get(dg)
            points=m.get_points(face)
            idx=set(m.components(face.data)['head'])
            head=BVHTree.FromPolygons(points,[tuple(f.vertices) for f in face.data.polygons if f.vertices[0] in idx])
            robe=BVHTree.FromPolygons(m.get_points(c),[tuple(f.vertices) for f in c.data.polygons])
            views=[(0,38,46),(45,38,46),(90,38,46)] if gaze else [(0,20,600/1.98),(55,10,512/1.98),(89,0,512/1.98)]
            if a.extra:
                views=[(yaw,pitch,512/1.98) for yaw in [0,55,89] for pitch in [20,38]]
            for yaw,pitch,scale in views:
                r,t=math.radians(yaw),math.radians(pitch)
                d=Vector((math.sin(r)*math.cos(t),-math.cos(r)*math.cos(t),math.sin(t)))
                u=Vector((math.cos(r),math.sin(r),0))
                vertical=d.cross(u)
                center=Vector((0,-.055,3.085))
                projected=[(Vector(points[i])-center).dot(vertical)*scale for i in idx]
                low=math.floor(min(projected))
                covered=[]
                for y in range(low,low+math.ceil(scale*.23)):
                    start=center+d*6+vertical*((y+.5)/scale)
                    for x in range(-math.ceil(.5*scale),math.ceil(.5*scale)):
                        q=start+u*((x+.5)/scale)
                        dist=head.ray_cast(q,-d)[3]
                        if dist is None or robe.ray_cast(q,-d,dist-1e-5)[0] is None:continue
                        covered.append(y-low)
                if covered:
                    prefix=f'g{int(gaze)}-' if a.extra else ''
                    summary[prefix+f'{yaw}-{pitch}']=[len(covered),max(covered)]
        print(key,summary,flush=True)
        cases[key]=summary
a.output.write_text(json.dumps(dict(source=m.checksum(a.model),extra=a.extra,cases=cases),indent=1),'utf8')
