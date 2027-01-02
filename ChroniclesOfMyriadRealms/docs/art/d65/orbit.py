"""Real D65 orbit proofs. Blender 5.3 background only. No scene changes saved.

blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python docs/art/d65/orbit.py -- r3 --trial
For later stages replace r3 and --trial with e.g. r4 --all, or
r4 --ids F01 M06 --frames 0:44 45 90. Ranges include both bounds.
Files with verified hashes are reused unless --rerender is supplied.
Use --model for a frozen backup. Distinct masters require distinct stages.
"""
import argparse, hashlib, json, os, sys, time
from contextlib import contextmanager
from math import sin,cos,radians
from pathlib import Path
import bpy as b
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[3]
MODEL=ROOT/'assets/HumanWardrobe/Human-D65.blend'
ORDER=[f'{s}{j:02}' for s,n in [('F',7),('M',6)] for j in range(1,n+1)]+['F00','M00']
ANGLES=list(range(-90,91,2))
FIXED=dict(Hair=13,FaceType=0,D61Look=1,Fringe=1,Hairpin=1,Costume=0,Trinket=0,
           Sword=False,Scabbard=False,Hat=False,Mask=False,Hood=False,Quiver=False,Bag=False,
           R9Gaze=False,Height=100,Build=2,BrowLink=True,Shoulders=0,Hips=0,Chest=0,Arms=0,
           Legs=0,Waist=0,IrisTint=0,SkinTint=0,BrowTint=0,HairTint=0)
TARGET=(0,-.055,3.085)
CAMERA=dict(target=list(TARGET),distance=12,pitch_deg=20,projection='ORTHO',ortho_scale=1.98,
            width=600,height=600,samples=18,device='CPU',format='RGB8 PNG',
            azimuth='0 front at -Y, positive toward +X, 090.png looks to screen left')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def options():
    parser=argparse.ArgumentParser(description='Render a D65 inspection sequence')
    parser.add_argument('stage')
    parser.add_argument('--model',type=Path,default=MODEL)
    parser.add_argument('--ids',nargs='+',choices=ORDER,default=ORDER)
    batch=parser.add_mutually_exclusive_group(required=True)
    batch.add_argument('--trial',action='store_true')
    batch.add_argument('--all',action='store_true')
    batch.add_argument('--frames',nargs='+')
    parser.add_argument('--rerender',action='store_true')
    opt=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not opt.stage.isascii() or not opt.stage.isalnum():parser.error('Use a stage such as r3')
    opt.ids=[k for k in ORDER if k in opt.ids]
    frames=set()
    for pair in (['0','45','90'] if opt.trial else ['0:90'] if opt.all else opt.frames):
        lo,sep,hi=pair.partition(':')
        hi=hi if sep else lo
        if not (lo.isdigit() and hi.isdigit() and 0<=int(lo)<=int(hi)<=90):
            parser.error('Specify 0..90 or a closed range such as 12:28')
        frames.update(range(int(lo),int(hi)+1))
    opt.frames=sorted(frames)
    return opt

@contextmanager
def exclusive(folder):
    """Only one batch at a time per stage. A process exit releases the lock."""
    with (folder/'.orbit.lock').open('a+b') as fp:
        if not fp.tell():
            fp.write(b'0')
            fp.flush()
        fp.seek(0)
        if os.name=='nt':
            import msvcrt
            msvcrt.locking(fp.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(fp,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield

def write_manifest(path,state):
    count={k:len(v) for k,v in state['rendered'].items()}
    state['counts']=count
    state['completed']=sum(count.values())
    state['complete']=state['completed']==state['target_count']
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(state,indent=2,ensure_ascii=False),encoding='utf8')
    tmp.replace(path)

def prepare(path,master,stage):
    header=dict(schema=1,stage=stage,model_sha256=master,
                blender=b.app.version_string,camera=CAMERA,fixed=FIXED,action='Idle',frame=0,
                order=ORDER,frames_per_id=len(ANGLES),target_count=len(ANGLES)*len(ORDER),
                frames=[dict(index=i,file=f'{i:03}.png',yaw_deg=a) for i,a in enumerate(ANGLES)])
    if not path.exists():
        if any(path.parent.glob('*/*.png')):
            raise ValueError('Untracked orbit images in this stage. Use another stage.')
        state=dict(**header,rendered={k:{} for k in ORDER},batches=[])
        write_manifest(path,state)
        return state
    state=json.loads(path.read_text(encoding='utf8'))
    for k,v in header.items():
        if state.get(k)!=v:raise ValueError(f'Stage mismatch ({k}). Refusing to mix outputs.')
    for key in ORDER:
        for frame,digest in state['rendered'][key].items():
            if sha(path.parent/key/frame)!=digest:raise ValueError(f'Invalid stored file {key}/{frame}')
    return state

def set_face(sc,rig,key):
    sex=int(key[0]=='M')
    i=int(key[1:])
    rig['Face']=sex
    rig['D65Face']=i
    rig.update_tag()
    sc.frame_set(0)
    b.context.view_layer.update()
    obj=b.data.objects['Face'+key[0]]
    assert obj.visible_get()
    actual=obj.evaluated_get(b.context.evaluated_depsgraph_get()).data.shape_keys.key_blocks
    assert [k.value for k in actual][1:5]==[1.,0.,0.,0.]
    assert [k.value for k in actual][5:]==[float(j==i) for j in range(1,8-sex)]

def render(opt,out):
    began=time.perf_counter()
    master=sha(opt.model)
    frozen=ROOT/'.godot/testing/d65art'/opt.stage/'Human-D65.blend'
    if frozen.exists() and sha(frozen)!=master:raise ValueError('Model differs from the frozen stage master')
    manifest=out/'manifest.json'
    state=prepare(manifest,master,opt.stage)
    b.ops.wm.open_mainfile(filepath=str(opt.model.resolve()),load_ui=False,use_scripts=False)
    if sha(opt.model)!=master:raise ValueError('Model changed while loading')
    rig=b.data.objects['Human']
    sc=b.context.scene
    cam=b.data.cameras.new('D65 orthographic camera')
    ob=b.data.objects.new('D65 orthographic camera',cam)
    sc.collection.objects.link(ob)
    cam.type='ORTHO'
    sc.camera=ob
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8'
    sc.render.film_transparent=False
    sc.render.use_freestyle=False
    sc.cycles.device='CPU'
    cam.ortho_scale=CAMERA['ortho_scale']
    for k,v in FIXED.items():assert rig[k]==v,(k,rig[k],v)
    assert rig.animation_data.action.name=='Idle'
    sc.render.resolution_x=sc.render.resolution_y=600
    sc.cycles.samples=18
    target=Vector(TARGET)
    pitch=radians(20)
    rendered=0
    start=time.perf_counter()
    for key in opt.ids:
        folder=out/key
        folder.mkdir(exist_ok=True)
        known=state['rendered'][key]
        for i in opt.frames:
            filename=f'{i:03}.png'
            final=folder/filename
            if filename in known and not opt.rerender:continue
            yaw=radians(ANGLES[i])
            ob.location=target+Vector((sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))*12
            ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
            set_face(sc,rig,key)
            pending=out/'.pending.png'
            sc.render.filepath=str(pending)
            if 'FINISHED' not in b.ops.render.render(write_still=True):raise RuntimeError(filename)
            digest=sha(pending)
            if filename in known:
                del known[filename]
                write_manifest(manifest,state)
            pending.replace(final)
            known[filename]=digest
            rendered+=1
            write_manifest(manifest,state)
        print('D65 orbit',key,len(known),'of',len(ANGLES),flush=True)
    batch=dict(ids=opt.ids,frames=opt.frames,rerender=opt.rerender,rendered=rendered,
               seconds=round(time.perf_counter()-began,3),render_seconds=round(time.perf_counter()-start,3))
    state['batches'].append(batch)
    write_manifest(manifest,state)
    print('D65 orbit',batch,'total',state['completed'],flush=True)

if __name__=='__main__':
    if not b.app.background:raise RuntimeError('Background Blender only')
    opt=options()
    out=ROOT/'.godot/testing/d65orbit'/opt.stage
    out.mkdir(parents=True,exist_ok=True)
    with exclusive(out):render(opt,out)
