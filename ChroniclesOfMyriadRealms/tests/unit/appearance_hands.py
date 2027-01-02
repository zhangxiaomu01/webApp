"""The W10 apron adjustment must never shrink arms or fingertips."""
import bpy
import numpy as np

rig=bpy.data.objects['Human']
body=bpy.data.objects['Body']
scene=bpy.context.scene
def read(selected):
    rig["Costume"]=selected
    rig.update_tag()
    bpy.context.view_layer.update()
    verts=body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices
    points=np.empty((len(verts),3),np.float32)
    verts.foreach_get("co",points.ravel())
    return points
groups=[body.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in body.data.vertices]
waist=np.array([g in ('hips','spine') for g in groups])
hands=np.array([g.startswith(('hand','fore_','index','middle','ring','little','thumb')) for g in groups])
assert hands.any() and waist.any()
print('hands', np.sum(hands), 'waist', np.sum(waist), 'total', len(groups))
delta=0
for build,h in ((1,108),(2,100),(4,92),(5,92)):
    rig['Build']=build
    rig['Height']=float(h)
    for a,frame in [('Idle',0),('Draw',4),('Sweep',39),('Rise',37),('Run',14),('Cut',32)]:
        rig.animation_data.action=bpy.data.actions[a]
        rig.animation_data.action_slot=rig.animation_data.action.slots[0]
        scene.frame_set(frame)
        original=read(0)
        for i in range(1,10):
            diff=np.max(np.abs(read(i)-original),axis=1)
            delta=max(delta,diff[hands].max())
            assert np.count_nonzero(diff[~waist]>.000001)==0,(a,frame,i,'outside waist',np.sum(diff[hands]>.000001))
            if i!=9:assert np.count_nonzero(diff>.000001)==0
            else:assert np.max(diff[waist])>.0001
print("D59 hand checks passed",4*6*9,"comparisons, maximum hand displacement",delta)
