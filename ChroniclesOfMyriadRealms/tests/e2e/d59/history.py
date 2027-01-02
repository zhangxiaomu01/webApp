"""Exercise actual Blender undo and redo on an isolated background copy."""
from pathlib import Path
import bpy, json, hashlib, sys
out=Path(sys.argv[sys.argv.index('--')+1])
report={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'states':[]}
ops=bpy.ops.d59
def capture(tag):
    scene=bpy.context.scene
    rig=bpy.data.objects['Human']
    active=[ob.name for ob in scene.objects if ob.visible_get() and (ob.get('HairID') or ob.get('HairDetail') or ob.name=='Hat')]
    render=[ob.name for ob in scene.objects if not ob.hide_render and (ob.get('HairID') or ob.get('HairDetail') or ob.name=='Hat')]
    report['states'].append(dict(tag=tag,ears=rig['Ears'],visible=sorted(active),render=sorted(render)))
    print(report['states'][-1],flush=True)
    out.write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    return report['states'][-1]
def mode():
    area=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D')
    return bpy.context.temp_override(area=area)
bpy.context.preferences.edit.use_global_undo=True
for h in [15,14,9]:
    for k,v in [('FaceType',1),('Hair',h),('Fringe',2),('Hairpin',2),('Ears',1)]:
        assert ops.choose(prop=k,value=v)=={'FINISHED'}
    before=capture('before')
    with mode():assert bpy.ops.ed.undo_push(message='initial')=={'FINISHED'}
    assert ops.ears()=={'FINISHED'}
    assert ops.choose(prop='Ears',value=4)=={'FINISHED'}
    peek=capture('peek')
    assert not peek['visible'] and peek['render']==before['render']
    with mode():assert bpy.ops.ed.undo_push(message='ear adjustment')=={'FINISHED'}
    assert ops.ears()=={'FINISHED'}
    revived=capture('restored')
    assert revived['visible']==before['visible'] and revived['ears']==4
    with mode():
        assert bpy.ops.ed.undo.poll()
        assert bpy.ops.ed.undo()=={'FINISHED'}
    behind=capture('undo')
    with mode():assert bpy.ops.ed.redo()=={'FINISHED'}
    ahead=capture('redo')
    assert behind['ears']==1 and ahead['ears']==4
    assert behind['visible']==ahead['visible']==before['visible']
