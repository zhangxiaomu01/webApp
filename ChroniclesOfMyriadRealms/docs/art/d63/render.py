"""D63 static art study. Run with Blender 5.3 in background, no autoexec.
Uses only the project's Human-D61.blend. This script never saves a blend.
"""
from pathlib import Path
from math import radians, cos, sin
import bpy as b
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PROJECT=Path(__file__).resolve().parents[3]
OUT=PROJECT/'.godot/testing/d63art'
BASE=PROJECT/'assets/HumanWardrobe/Human-D61.blend'

def jaw_ratio(head,mesh):
    z=head[:,2].min()+.10*np.ptp(head[:,2])
    xs=[]
    for edge in mesh.edges:
        a,b=edge.vertices
        if max(a,b)>=len(head):continue
        x,_,h=head[a]
        x2,_,h2=head[b]
        if (h-z)*(h2-z)<0:
            xs.append(x+(x2-x)*(z-h)/(h2-h))
    return float(np.ptp(xs)/np.ptp(head[:,0]))

def make_shape(obj):
    m=obj.data
    assert len(m.vertices)==4274
    p=np.array([v.co[:] for v in m.shape_keys.reference_key.data])
    # Preserve the crown, ears, both eyes and every brow vertex.
    old=jaw_ratio(p[:1498],m)
    x,y,z=p[:1498].T
    h=z.copy()
    anatomical=np.array([
        [2.5716,1.57],[2.5792,1.60],[2.5815,1.58],[2.5941,1.53],
        [2.6213,1.42],[2.6609,1.323],[2.7118,1.232],[2.7722,1.138],
        [2.8368,1.06],[2.9023,1.012],[2.916,1.],[3.57,1.]])
    x*=np.interp(h,*anatomical.T)
    u=np.clip((2.930-h)/.358,0,1)
    u=u*u*(3-2*u)
    z+=.047*u
    y-=.012*u
    head=p[:1498]
    new=jaw_ratio(head,m)
    assert .525<old<.535 and .695<new<.705
    print('D63 jaw ratio',old,new,'chin',min(z))
    surface=BVHTree.FromPolygons(head,[f.vertices[:] for f in m.polygons if max(f.vertices)<1498])
    # Bring the original nose and lip strokes onto the new cheek surface.
    # Preserve the tiny upturn of the lip and the original nose width.
    for j in range(4110,4274):
        a,d,h=p[j]
        if j>=4192:
            h+=.007
            offset=.001+.59*(-d-.372)
        else:
            h+=.002
            offset=.001+.35*(-d-.376)
        hit=surface.ray_cast((a,-1,h),(0,1,0))[0]
        p[j]=(a,hit.y-offset,h)
    k=obj.shape_key_add(name='D63 · temporary jaw',from_mix=False)
    k.data.foreach_set('co',p.astype(np.float32).ravel())
    return k

def main():
    if not b.app.background:raise RuntimeError('Background Blender only')
    OUT.mkdir(parents=True,exist_ok=True)
    b.ops.wm.open_mainfile(filepath=str(BASE),load_ui=False,use_scripts=False)
    sc=b.context.scene
    rig=b.data.objects['Human']
    for k,v in dict(Face=0,FaceType=0,D61Look=1,Fringe=0,Hairpin=0,Costume=0,
                    Hat=False,Mask=False,Trinket=0,Sword=False,Scabbard=False,R9Gaze=False).items():
        rig[k]=v
    rig.animation_data.action=b.data.actions['Idle']
    rig.animation_data.action_slot=rig.animation_data.action.slots[0]
    rig.update_tag()
    sc.frame_set(0)
    obj=b.data.objects['FaceF']
    jaw=make_shape(obj)
    cam=b.data.cameras.new('D63 frontal')
    ob=b.data.objects.new('D63 frontal',cam)
    sc.collection.objects.link(ob)
    cam.type='ORTHO'
    sc.camera=ob
    sc.render.resolution_percentage=100
    sc.render.resolution_x=396
    sc.render.resolution_y=506
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.film_transparent=True
    sc.render.use_freestyle=False
    sc.cycles.samples=18
    sc.cycles.device='CPU'
    cam.ortho_scale=2.01
    for hair,yaw,tilt in [(1,0,20),(13,0,20),(13,89,0),(13,55,10)]:
        a,r=radians(yaw),radians(tilt)
        target=Vector((0,-.05,3.05))
        ob.location=target+Vector((sin(a)*cos(r),-cos(a)*cos(r),sin(r)))*12
        ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
        for mode in (0,1):
            jaw.value=mode
            rig['Hair']=hair
            rig['Fringe']=int(hair==13)
            rig.update_tag()
            sc.frame_set(0)
            b.context.view_layer.update()
            actual=obj.evaluated_get(b.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks
            assert actual[1].value==1 and actual[-1].value==mode
            sc.render.filepath=str(OUT/f'H{hair:02}-{yaw}-{mode}.png')
            b.ops.render.render(write_still=True)

if __name__=='__main__':main()

