"""Read-only review of the Blender master. Run via Blender --background --factory-startup --disable-autoexec --python showcase.py -- [options]."""
from pathlib import Path
from math import radians, sin, cos
from mathutils import Vector
import bpy as B
import sys, argparse, hashlib, json

assert B.app.background
base = Path(__file__).resolve().parent
root = base.parents[3]
p = argparse.ArgumentParser()
p.add_argument('--base', action='store_true', help='Review the unchanged D57 master')
p.add_argument('--file', type=Path)
p.add_argument('--out', default='tailoring')
p.add_argument('--height', type=int, default=720)
p.add_argument('--numbers', type=int, nargs='+')
p.add_argument('--views', nargs='+', default=['front','back','high','male'])
p.add_argument('--ink', action='store_true')
p.add_argument('--study', action='store_true', help='Controlled D58 comparisons instead of the garment set')
p.add_argument('--pins', action='store_true', help='One hairstyle at a time, all applicable fringe and hairpin combinations')
p.add_argument('--motion', action='store_true', help='Game-angle and half-speed Blender hair clearance study')
p.add_argument('--probes',type=int,nargs='+',help='Individual timeline indices to preview')
p.add_argument('--samples', type=int, default=8)
args = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
master = args.file or root/'assets'/('HumanRealtime' if args.base else 'HumanWardrobe')/'Human.blend'
dest = (base/args.out).resolve()
assert dest.is_relative_to(root)
dest.mkdir(exist_ok=True, parents=True)
source = hashlib.sha256(master.read_bytes()).hexdigest()
B.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
s = B.context.scene
rig = B.data.objects['Human']
camera = B.data.objects.new('ReviewCamera', B.data.cameras.new('ReviewLens'))
s.collection.objects.link(camera)
s.camera = camera
camera.data.type='ORTHO'
r=s.render
r.engine='CYCLES'
s.cycles.samples=args.samples
s.cycles.use_denoising=False
s.cycles.max_bounces=0
r.resolution_percentage=100
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.use_freestyle=args.ink
s.world.color=(.93,.791,.624)
if s.world.node_tree:
    for node in s.world.node_tree.nodes:
        if node.type=='BACKGROUND':
            node.inputs[0].default_value=(.96,.808,.634,1)
            node.inputs[1].default_value=1.
s.view_settings.view_transform='Standard'
if args.ink:
    lines=B.context.view_layer.freestyle_settings.linesets[0]
    lines.linestyle.thickness=max(.9,args.height*.0021)
    lines.linestyle.color=(.053,.027,.018)
    lines.linestyle.alpha=.87
def setprops(values):
    for key,v in values.items():
        assert key in rig,(key,list(rig.keys()))
        rig[key]=v
    rig.update_tag()
    B.context.view_layer.update()
def pose(action='Idle',frame=0):
    a=B.data.actions[action]
    anim=rig.animation_data
    anim.action=a
    anim.action_slot=a.slots[0]
    s.frame_set(frame)
def aim(yaw,pitch,span,z=2.04,ratio=.60,lead=0):
    a,t=radians(yaw),radians(pitch)
    target=Vector((lead*cos(a),lead*sin(a),z))
    camera.location=target+Vector((sin(a)*cos(t),-cos(a)*cos(t),sin(t)))*13
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=span*max(1,ratio)
    r.resolution_x=round(args.height*ratio)
    r.resolution_y=args.height
def render(name):
    r.filepath=str(dest/(name+'.png'))
    B.ops.render.render(write_still=True)
    assert Path(r.filepath).is_file()
views={
    'front':(0,0,4.67), 'back':(180,0,4.67), 'side':(-90,0,4.67),
    'male':(-21,9,4.67), 'high':(-35,38,4.26,2.00,.72),
    'rear':(145,38,4.26,2.00,.72), 'profile':(-56,10,1.86,3.19,1),
    'portrait':(0,0,1.86,3.19,1), 'run':(-60,34,4.45,1.97,.94),
    'slash':(-31,38,5.66,1.94,1.34)
}
log=dict(blender=B.app.version_string,master=master.name,sha256=source,options=sys.argv[sys.argv.index('--')+1:],frames={})
if args.study:
    rig.data.pose_position='POSE'
    pose('Fit',0)
    baseopts=dict(Face=0,FaceType=1,Eyes=1,Brows=1,Nose=1,Mouth=1,Ears=1,Hair=7,
                  Costume=0,Build=2,Height=100.,Sword=False,Scabbard=False,Trinket=0,
                  SkinTint=0,HairTint=0,IrisTint=0,BrowTint=0,BrowLink=True)
    def study(key,num,opts,cam):
        if args.numbers and num not in args.numbers:return
        settings=baseopts|opts
        setprops(settings)
        aim(*cam)
        name=f'{key}{num:02d}'
        log['frames'][name]=dict(controls=settings,view=cam,action='Fit',frame=0)
        render(name)
    for i in range(1,25):
        study('H',i,dict(Hair=i,FaceType=0),(-85,3,3.68,2.59,.78))
    front=(0,0,1.64,3.15,1)
    for i in range(1,13):
        study('E',i,dict(Eyes=i),front)
    for i in range(1,9):
        study('B',i,dict(Brows=i),front)
    for i in range(1,7):
        study('F',i,dict(FaceType=i,Hair=0),front)
        study('T',i,dict(Hair=1,HairTint=i-1,SkinTint=(i-1)%5,IrisTint=(i-1)%5),(12,4,2.32,3.05,.94))
    for i in range(1,5):
        study('N',i,dict(Nose=i),(-75,0,1.15,3.10,1,.24))
        study('M',i,dict(Mouth=i),front)
        study('A',i,dict(Ears=i,Hair=0),(-24,1,1.48,3.11,1))
    for i in range(1,6):
        study('D',i,dict(Build=i,Costume=3,FaceType=0),(0,0,4.74,2.21,.62))
    for i,h in enumerate([92.,100.,108.],1):
        study('Z',i,dict(Height=h,Costume=3,FaceType=0),(0,0,4.74,2.21,.62))
if args.pins:
    book=json.loads(B.data.texts['D59 · 人族清单.json'].as_string())
    rig.data.pose_position='POSE'
    pose('Fit',0)
    for n in book['adapted']:
        if args.numbers and n not in args.numbers:continue
        cam=(-12,6,2.18 if n==16 else 2.04,3.33,.98)
        aim(*cam)
        for fringe in range(3):
            for pin in range(3):
                opts=dict(Face=0,FaceType=1,Hair=n,Fringe=fringe,Hairpin=pin,
                          Costume=0,Build=2,Height=100.,Sword=False,Scabbard=False,Trinket=0)
                setprops(opts)
                name=f'H{n:02}-{fringe}{pin}'
                log['frames'][name]=dict(controls=opts,view=cam,action='Fit',frame=0)
                render(name)
                if n==14 and fringe==0:
                    rear=(157,7,2.04,3.24,.98)
                    aim(*rear)
                    log['frames'][name+'-back']=dict(controls=opts,view=rear,action='Fit',frame=0)
                    render(name+'-back')
                    aim(*cam)
if args.motion:
    assert dest.is_relative_to(root/'.godot')
    rig.data.pose_position='POSE'
    for j,(hair,robe,attack,wide,near) in enumerate([
            (15,6,'Cut',(-36,38,5.53,2.,1.6),(-121,20,2.75,2.98,1.6)),
            (17,5,'Cut',(28,38,5.53,2.,1.6),(-108,17,2.75,2.98,1.6)),
            (19,9,'Sweep',(-30,38,5.53,2.,1.6),(183,20,2.95,2.60,1.6))]):
        for close,cam in enumerate((wide,near)):
            opts=dict(Costume=robe-1,Hair=hair,Face=0,FaceType=1,Eyes=1,Brows=2,
                      Height=100.,Build=2,Sword=True,Scabbard=True,Trinket=0,
                      R9Gaze=not close,Fringe=2 if hair==15 else 0,Hairpin=2 if hair==15 else 0)
            setprops(opts)
            aim(*cam)
            offsets=[('Idle',0),('Draw',16), (attack,37),('Return',37+int(B.data.actions[attack].frame_range[1]))]
            offsets.append(('Idle',offsets[-1][1]+int(B.data.actions['Return'].frame_range[1])))
            for i in range(160 if close else 80):
                ix=240*j+80*close+i
                if args.probes and ix not in args.probes:continue
                clock=i if close else 2*i
                action,first=next(p for p in reversed(offsets) if p[1]<=clock)
                frame=clock-first
                assert frame<=B.data.actions[action].frame_range[1]
                pose(action,frame)
                name=f'{ix:04}'
                log['frames'][name]=dict(controls=opts,view=cam,action=action,frame=frame)
                render(name)
for w in ([] if args.study or args.pins or args.motion else args.numbers or range(1,4 if args.base else 11)):
    for v in args.views:
        male=v=='male'
        armed=v=='slash'
        opts=dict(Costume=w-1,Face=int(male),Hair=(7 if male else 1) if 'FaceType' in rig else int(male),Sword=armed,Scabbard=armed,Trinket=int(w==1))
        setprops(opts)
        act,frame={'run':('Run',9),'slash':('Sweep',27)}.get(v,('Idle',0))
        if v in ('front','back','side','male') and 'Fit' in B.data.actions:
            act='Fit'
        rest=act=='Idle' and v in ('front','back','side','male')
        rig.data.pose_position='REST' if rest else 'POSE'
        pose(act,frame)
        aim(*views[v])
        f=f'W{w:02d}-{v}'
        log['frames'][f]=dict(controls=opts,view=views[v],action='Rest' if rest else act,frame=frame)
        render(f)
(dest/'manifest.json').write_text(json.dumps(log,indent=2),encoding='utf-8')
print(f"{len(log['frames'])} frames from {source[:10]} in {dest}")
