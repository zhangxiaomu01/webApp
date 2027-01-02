"""Check directional hair corrections on W06 against the real animated weapon."""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

rig=bpy.data.objects['Human']
hairs={o['HairID']:o for o in bpy.data.objects if o.get('HairID')}
scene=bpy.context.scene
def select(**kwargs):
    for k,v in kwargs.items():rig[k]=v
    rig.update_tag()
    bpy.context.view_layer.update()
def action(name):
    clip=bpy.data.actions[name]
    rig.animation_data.action=clip
    rig.animation_data.action_slot=clip.slots[0]
    return int(clip.frame_range[1])
def points(obj):
    me=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    xyz=np.empty(3*len(me.vertices),dtype='f')
    me.vertices.foreach_get('co',xyz)
    return xyz
def parts(n):
    return [hairs[n]]+[ob for ob in bpy.data.objects if ob.get('HairDetail') and not ob.hide_render]
def sample(n):
    graph=bpy.context.evaluated_depsgraph_get()
    weapons={name:BVHTree.FromObject(bpy.data.objects[name],graph) for name in ('Sword','Scabbard')}
    for ob in parts(n):
        mesh=BVHTree.FromObject(ob,graph)
        for target,tool in weapons.items():
            hits=mesh.overlap(tool)
            assert not hits,(ob.name,scene.frame_current_final,rig["R9Gaze"],target,len(hits))

select(Face=0,FaceType=1,Costume=5,Trinket=0,Sword=True,Scabbard=True,Build=2,Height=100.)
count=0
for raised in (False,True):
    select(R9Gaze=raised,Fringe=2 if raised else 0,Hairpin=2 if raised else 0)
    for n in (10,15,17,19,22):
        select(Hair=n)
        subset=['Cut']
        if n==10:subset+=['Run']
        if n==19:subset+=['Fit','Rise','Sweep','Thrust','Walk']
        for t in subset:
            for q in range(action(t)*4+1):
                scene.frame_set(q//4,subframe=(q%4)*.25)
                sample(n)
                count+=1
        for t in ('Idle','Walk','Run','Draw','Return','Thrust','Rise','Sweep'):
            if n in (10,19,22) and t!='Idle':continue
            end=action(t)
            select(Sword=False,Scabbard=False)
            ref=[]
            visible=parts(n)
            for q in range(end+1):
                scene.frame_set(q)
                ref.append([points(ob) for ob in visible])
            select(Sword=True,Scabbard=True)
            for q in range(end+1):
                scene.frame_set(q)
                for ob,p in zip(visible,ref[q]):
                    assert np.array_equal(p,points(ob)),(n,t,q,ob.name)
        print(n,raised,'passed',count,flush=True)
print('D59 clearance passed',count,'sampled poses')

