"""D65 measurements on the evaluated mesh. Side nose/lip gaps and robe overlap."""
import sys, bpy, json, argparse
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
import model as m
parser=argparse.ArgumentParser()
parser.add_argument('path',type=Path)
parser.add_argument('output',type=Path)
p=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
assert not p.output.exists()
m.load(p.path)
cases={}
def tree(v,mesh,ids=None):
    return BVHTree.FromPolygons(v,[tuple(f.vertices) for f in mesh.polygons
                                   if ids is None or f.vertices[0] in ids])
def region(v,mesh,ids):
    mask=np.zeros(len(v),bool)
    mask[ids]=True
    return v[np.array([tuple(e.vertices) for e in mesh.edges if mask[e.vertices[0]]])]
def interval(edges,z):
    a=edges[:,0]
    b=edges[:,1]
    mask=(a[:,2]<=z)!=(b[:,2]<=z)
    a,b=a[mask],b[mask]
    return (a[:,0]+(z-a[:,2])*(b[:,0]-a[:,0])/(b[:,2]-a[:,2]))
def horizontal_gap(a,b):
    delta=[]
    for z in np.linspace(b[:,:,2].min(),b[:,:,2].max(),121)[1:-1]:
        delta.append(float(interval(a,z).min()-interval(b,z).max()))
    # Positive if the whole cross section is in front of the head edge at that height.
    return [round(v*512/1.98,3) for v in (min(delta),np.median(delta),max(delta))]
for sex,maximum in enumerate(m.COUNT):
    for n in range(maximum+1):
        key=m.label(sex,n)
        dg=m.evaluate(**m.FIXED,Face=sex,D65Face=n)
        face=bpy.data.objects[m.NAMES[sex]].evaluated_get(dg)
        wear=bpy.data.objects['RobeWhite'].evaluated_get(dg)
        w=m.get_points(wear)
        v=m.get_points(face)
        parts=m.components(face.data)
        head=tree(v,face.data,set(parts['head']))
        coat=tree(w,wear.data)
        info={}
        for k in ('nose','lips'):
            info[k+'-intersections']=len(tree(v,face.data,set(parts[k])).overlap(head))
        info['side']={}
        for yaw in [85.,89.,90.]:
            a=np.radians(yaw)
            side=v.copy()
            side[:,0]=v[:,0]*np.cos(a)+v[:,1]*np.sin(a)
            panels=region(side,face.data,parts['head'])
            info['side'][str(int(yaw))]={k:horizontal_gap(panels,region(side,face.data,parts[k])) for k in ('nose','lips')}
        info['robe']={}
        for gaze in [False,True]:
            for clip,t in [('Idle',0),('Walk',10),('Run',8),('Cut',25),('Rise',19),('Thrust',31),('Sweep',18)]:
                a=m.rig.animation_data
                a.action=bpy.data.actions[clip]
                a.action_slot=a.action.slots[0]
                m.rig['R9Gaze']=gaze
                m.rig.update_tag()
                m.scene.frame_set(t)
                bpy.context.view_layer.update()
                dg=bpy.context.evaluated_depsgraph_get()
                face=bpy.data.objects[m.NAMES[sex]].evaluated_get(dg)
                wear=bpy.data.objects['RobeWhite'].evaluated_get(dg)
                hits=tree(m.get_points(face),face.data,set(parts['head'])).overlap(tree(m.get_points(wear),wear.data))
                info['robe'][f'{clip}{t}-g{int(gaze)}']=len(hits)
        a=m.rig.animation_data
        a.action=bpy.data.actions['Idle']
        a.action_slot=a.action.slots[0]
        cases[key]=info
        print(key,info['side']['89'],{k:v for k,v in info['robe'].items() if v>0},flush=True)
p.output.write_text(json.dumps(dict(model=m.checksum(p.path),side_resolution=512,cases=cases),indent=1),'utf8')
