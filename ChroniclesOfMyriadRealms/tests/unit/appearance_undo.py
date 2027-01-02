"""Run in a dedicated Blender desktop process. Ends that process after testing."""
from pathlib import Path
import bpy as B
import traceback,json,hashlib
from array import array
assert not B.app.background
base=Path(__file__).resolve().parents[2]/'.godot/testing/d59eng/desktop'
assert B.data.filepath and Path(B.data.filepath).resolve()==(base/'Human.blend').resolve(), "Use the isolated copy for desktop testing"
trace=[]
states=[]
def read_state():
    rig=B.data.objects["Human"]
    visible=sorted(o.name for o in B.context.view_layer.objects if o.type=='MESH' and o.visible_get())
    digest=hashlib.sha256()
    graph=B.context.evaluated_depsgraph_get()
    for name in visible:
        mesh=B.data.objects[name].evaluated_get(graph).data
        for data,n,field in [(mesh.vertices,3,'co'),(mesh.color_attributes['Palette'].data,4,'color')]:
            values=array('f',[0.])*(len(data)*n)
            data.foreach_get(field,values)
            digest.update(values)
    keys=('Face','FaceType','Hair','Ears','Fringe','Hairpin','Costume','Eyes','HairTint','Hat')
    return {k:int(rig[k]) for k in keys}|{'visible':visible,'appearance':digest.hexdigest()}
def schedule():
    def choose(prop,val):
        return B.ops.d59.choose('EXEC_DEFAULT',True,prop=prop,value=val)
    trace.append(('start',read_state()))
    yield
    for k,v in [('FaceType',2),('Hair',15),('Fringe',2),('Hairpin',2),('Costume',8),('Eyes',6),('HairTint',2)]:
        assert choose(k,v)=={'FINISHED'}
        yield
        s=read_state()
        assert s[k]==v,(s,k,v)
        states.append(s)
        trace.append(('choose '+k,s))
    B.ops.screen.screenshot(filepath=str(base/'after.png'))
    for i in range(6):
        assert B.ops.ed.undo()=={'FINISHED'}
        yield
        s=read_state()
        trace.append(('undo',s))
        assert s==states[-i-2],(s,states[-i-2])
    B.ops.screen.screenshot(filepath=str(base/'undo.png'))
    for i in range(6):
        assert B.ops.ed.redo()=={'FINISHED'}
        yield
        s=read_state()
        trace.append(('redo',s))
        assert s==states[i+1],(s,states[i+1])
    B.ops.screen.screenshot(filepath=str(base/'redo.png'))
    assert B.ops.d59.ears()=={'FINISHED'}
    yield
    assert choose('Ears',3)=={'FINISHED'}
    yield
    B.ops.screen.screenshot(filepath=str(base/'ear.png'))
    assert B.ops.d59.ears()=={'FINISHED'}
    yield
    t=read_state()
    trace.append(('recover',t))
    assert t==(states[-1]|{'Ears':3,'appearance':t['appearance']})
    changed=t
    assert B.ops.ed.undo()=={'FINISHED'}
    yield
    t=read_state()
    trace.append(('undo after peek',t))
    assert t==states[-1]
    assert B.ops.ed.redo()=={'FINISHED'}
    yield
    t=read_state()
    trace.append(('redo after peek',t))
    assert t==changed
    B.ops.screen.screenshot(filepath=str(base/'restored.png'))
    trace.append(('pass',True))
gen=schedule()
def step():
    try:
        window=B.context.window_manager.windows[0]
        area=next(a for a in window.screen.areas if a.type=='VIEW_3D')
        region=next(r for r in area.regions if r.type=='WINDOW')
        with B.context.temp_override(window=window,area=area,region=region):
            next(gen)
            for a in window.screen.areas:a.tag_redraw()
        return .34
    except StopIteration:pass
    except Exception:trace.append(('error',traceback.format_exc()))
    (base/'undo.json').write_text(json.dumps(trace,ensure_ascii=False,indent=1),encoding='utf8')
    B.ops.wm.quit_blender()
B.app.timers.register(step,first_interval=2.5)


