"""Background read-only D65 mesh check. Use --python-exit-code 1 --python verify.py."""
from pathlib import Path
import bpy as b
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
ASSETS=ROOT/'assets/HumanWardrobe'

def read(stage):
    b.ops.wm.open_mainfile(filepath=str(ASSETS/f'Human-{stage}.blend'),load_ui=False,use_scripts=False)
    rig=b.data.objects['Human']
    reference={}
    for sex,letter in enumerate('FM'):
        rig['Face']=sex
        for param in ['D61Look','Hair','Hairpin','Fringe']:
            rig[param]=13 if param=='Hair' else 1
        rig['FaceType']=0
        rig['R9Gaze']=False
        rig.animation_data.action=b.data.actions['Idle']
        rig.animation_data.action_slot=rig.animation_data.action.slots[0]
        count=(8-sex if stage=='D65' else 1)
        for index in range(count):
            if stage=='D65':rig['D65Face']=index
            rig.update_tag()
            b.context.scene.frame_set(0)
            b.context.view_layer.update()
            face=b.data.objects['Face'+letter]
            assert face.visible_get()
            ev=face.evaluated_get(b.context.evaluated_depsgraph_get())
            xyz=np.empty(len(ev.data.vertices)*3,np.float32)
            ev.data.vertices.foreach_get('co',xyz)
            reference[letter,index]=xyz.reshape((-1,3))
    return reference

assert b.app.background
old=read('D61')
new=read('D65')
for (letter,index),xyz in new.items():
    ref=old[letter,0]
    a,bound=1498,4110 if letter=='F' else 3314
    delta=np.max(abs(xyz[a:bound]-ref[a:bound]))
    assert delta==0.
    assert np.array_equal(xyz,ref)==(index==0)
    print(letter,index,'evaluated unchanged region',delta,'different vertices',np.any(xyz!=ref,axis=1).sum())

