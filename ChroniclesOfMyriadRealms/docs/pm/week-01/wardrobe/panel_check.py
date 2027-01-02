"""Audit the launched Blender panel in a dedicated UI process, without saving the source."""
from pathlib import Path
import hashlib, json, traceback, bpy as B
out=Path(__file__).resolve().parent
rig=B.data.objects['Human']
book=json.loads(B.data.texts['D59 · 人族清单.json'].as_string())
results={'blender':B.app.version_string,'controls':[],
         'blend':hashlib.sha256(Path(B.data.filepath).read_bytes()).hexdigest()}
stage=0
def snapshot():
    global stage
    try:
        if stage==0:
            area=next(a for a in B.context.screen.areas if a.type=='VIEW_3D')
            region=next(r for r in area.regions if r.type=='UI')
            results['tab']=region.active_panel_category
            results['view']=area.spaces.active.region_3d.view_perspective
            assert results['tab']=='大千录' and results['view']=='ORTHO'
            assert rig['FaceType']==0 and rig['Costume']==0 and rig['R9Gaze']
            B.ops.screen.screenshot(filepath=str(out/'Panel.png'))
            for prop,value in [('Face',1),('Hair',19),('FaceType',4),('Eyes',7),('Brows',5),('Costume',5),('Build',4),('Trinket',0)]:
                assert B.ops.d59.choose(prop=prop,value=value)=={'FINISHED'}
                assert rig[prop]==value
                results['controls'].append([prop,value])
            rig['Height']=106.
            rig.update_tag()
            B.context.view_layer.update()
            for area in B.context.screen.areas:area.tag_redraw()
            stage=1
            return 1.5
        if stage==1:
            B.ops.screen.screenshot(filepath=str(out/'Hunter.png'))
            if book.get('adapted'):
                for prop,value in [('Hair',book['adapted'][0]),('Fringe',2),('Hairpin',2)]:
                    assert B.ops.d59.choose(prop=prop,value=value)=={'FINISHED'}
                    assert rig[prop]==value
                area=next(a for a in B.context.screen.areas if a.type=='VIEW_3D')
                rv=area.spaces.active.region_3d
                prev=(rv.view_rotation.copy(),rv.view_location.copy(),rv.view_distance)
                visible={ob.name for ob in B.context.view_layer.objects if ob.visible_get()}
                assert B.ops.d59.ears()=={'FINISHED'}
                during={ob.name for ob in B.context.view_layer.objects if ob.visible_get()}
                assert len(visible-during)>=3
                assert B.ops.d59.ears()=={'FINISHED'}
                assert visible=={ob.name for ob in B.context.view_layer.objects if ob.visible_get()}
                assert abs(abs(prev[0].dot(rv.view_rotation))-1)<.0001
                assert (prev[1]-rv.view_location).length<.0001 and abs(prev[2]-rv.view_distance)<.0001
                results['temporaryHidden']=sorted(visible-during)
                results['adapted']=book['adapted']
            assert B.ops.d59.original(sex=0,robe=0)=={'FINISHED'}
            assert B.ops.d59.action(action='Idle')=={'FINISHED'}
            assert rig['FaceType']==0 and rig['Hair']==1 and rig['Build']==2 and rig['Costume']==0
            assert not rig.get('Fringe') and not rig.get('Hairpin')
            results['restored']=True
            results['profiles']=len(book.get('presets',[]))
            results['ok']=True
    except Exception:
        results['error']=traceback.format_exc()
    (out/'panel-check.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf8')
    B.ops.wm.quit_blender()
B.app.timers.register(snapshot,first_interval=3)
