"""Blender 5.3 independent wardrobe QA. Never imports the builder. Run with -b."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import argparse
import itertools
import re
import sys
import time
import json
import bpy
import numpy as np

CLOTHES = ['Robe'+k for k in 'White Jade Plum Wind Night Pine Herb Rain Guard Ferry'.split()]
CLIPS = dict(Idle=52, Walk=52, Run=36, Draw=21, Cut=72, Rise=69, Thrust=60, Sweep=76, Return=30)
FACE = dict(FaceType=6, Eyes=12, Brows=8, Nose=4, Mouth=4, Ears=4)
ATTACK = ('Cut','Rise','Thrust','Sweep')
B = bpy
report = {'failures': [], 'mesh': {}, 'clips': {}, 'unique': {}}
start = time.monotonic()


def check(ok, msg):
    if not ok:
        report['failures'].append(msg)
        if len(report['failures']) < 20:
            print('FAIL', msg, flush=True)


def get():
    global rig, scene, meshes
    rig = B.data.objects['Human']
    scene = B.context.scene
    meshes = {m.name:m for m in scene.objects if m.type == 'MESH'}


def frame(n, name=None, **settings):
    if name and rig.animation_data.action != B.data.actions[name]:
        a = rig.animation_data
        a.action = B.data.actions[name]
        a.action_slot = a.action.slots[0]
    for k, value in settings.items():
        if k not in rig:
            raise KeyError(k)
        rig[k] = type(rig[k])(value)
    rig.update_tag()
    scene.frame_set(n)
    B.context.view_layer.update()
    return B.context.evaluated_depsgraph_get()


def world(obj, graph):
    e = obj.evaluated_get(graph)
    p = np.empty((len(e.data.vertices),3), np.float32)
    e.data.vertices.foreach_get('co', p.ravel())
    matrix = np.array(e.matrix_world, np.float32)
    return p @ matrix[:3,:3].T + matrix[:3,3]


def fingerprint(obj, graph):
    return sha256(np.around(world(obj, graph), 6).tobytes()).hexdigest()[:16]


def visible():
    v = sorted(k for k,m in meshes.items() if m.visible_get())
    check(v == sorted(k for k,m in meshes.items() if not m.hide_render),
          f'viewport/render mismatch {v}')
    return v


def binding():
    names = {b.name for b in rig.data.bones if b.use_deform}
    report['rig_bones'] = len(rig.data.bones)
    report['base_controls'] = {p:rig[p] for p in rig.keys() if isinstance(rig[p],(str,float,int))}
    check(sum(o.type=='ARMATURE' for o in scene.objects)==1, 'single armature')
    check(len(rig.data.bones)==74, '74 R9 bones')
    check(scene.render.fps / scene.render.fps_base == 60, '60 fps')
    for k, ob in meshes.items():
        linked = [m for m in ob.modifiers if m.type=='ARMATURE' and m.object==rig and m.show_viewport and m.show_render]
        check(len(linked)==1, f'{k} armature')
        vertices = ob.data.vertices
        xyz = np.empty((len(vertices),3),np.float32)
        vertices.foreach_get('co', xyz.ravel())
        check(np.isfinite(xyz).all() and len(vertices) and len(ob.data.polygons), f'{k} invalid geometry')
        groups = {g.index:g.name for g in ob.vertex_groups if g.name in names}
        used = Counter()
        counts = Counter()
        bad = 0
        for v in vertices:
            w = [g for g in v.groups if g.group in groups and g.weight > 0]
            used.update(groups[g.group] for g in w)
            counts[len(w)] += 1
            bad += not abs(sum(g.weight for g in w)-1) < 1e-4
        check(not bad, f'{k} {bad} unbound or nonnormalized weights')
        report['mesh'][k] = dict(n=len(vertices), faces=len(ob.data.polygons), weights=counts,
                                 bad=bad, groups=sorted(used), geometry=sha256(xyz.tobytes()).hexdigest()[:16])
    report['missing'] = [n for n in CLOTHES if n not in meshes]
    check(len({report['mesh'][CLOTHES[i]]['geometry'] for i in cuts})==len(cuts),'duplicate clothing geometry')
    print('Mesh check', len(meshes), 'objects, pending',report['missing'],flush=True)


def wardrobe():
    # Reverse order, direct jumps, repeats, switches mid-attack and all four weapon states.
    sequence = cuts + cuts[::-1] + cuts[::2] + cuts[1::2] + [cuts[0],cuts[0]]
    report['switches'] = 0
    old = {k:rig[k] for k in ['Costume','Face','Trinket','Hair','Sword','Scabbard']}
    if 'FaceType' in rig:
        old['FaceType'] = rig['FaceType']
    signatures = {}
    for i, (sex, charm, cut) in enumerate(itertools.product([0,1], range(3), sequence)):
        hair = (7 if sex else 1) if args.portrait or args.hair else sex
        settings = dict(Face=sex, Hair=hair, Costume=cut, Trinket=charm, Sword=bool(i&1), Scabbard=bool(i&2))
        pose = ('Idle', 'Run', 'Cut', 'Draw')[i%4]
        graph = frame(11, pose, **settings)
        on = visible()
        report['switches'] += 1
        key = f'{pose} F{sex} W{cut+1:02} T{charm}'
        check([n for n in on if n in CLOTHES] == [CLOTHES[cut]], f'{key} costume {on}')
        for n, wanted in [('Sword', settings['Sword']), ('Scabbard', settings['Scabbard']),
                          ('Pendant',charm==1),('Sachet',charm==2)]:
            check((n in on)==wanted, f'{key} {n}')
        if not args.r9:
            check(('MaleBinding' in on)==(sex==1 and cut<=2), f'{key} shoulder')
        if 'FaceF' in meshes:
            check(('FaceF' in on)==(sex==0) and ('FaceM' in on)==(sex==1), f'{key} face')
        sig = fingerprint(meshes[CLOTHES[cut]],graph)
        check(signatures.setdefault((pose,cut,sex),sig)==sig,f'{key} shape drift')
    frame(0,'Idle',**old)
    print('Wardrobe checks',report['switches'], flush=True)


def portrait():
    old = {k:rig[k] for k in [*FACE,'Face','Hair','Build','Height'] if k in rig}
    for control, stop in FACE.items():
        sigs = {}
        for i in [*range(1,stop+1), 1, stop]:
            settings = dict(FaceType=1)
            settings[control] = i
            graph = frame(0,'Idle', **settings)
            check('Portrait' in visible(), f'{control} {i} face hidden')
            check(not {'FaceF','FaceM'}.intersection(visible()),f'{control} {i} stacked face')
            h = fingerprint(meshes['Portrait'],graph)
            check(sigs.setdefault(i,h)==h,f'{control} {i} repeat drift')
        check(len(set(sigs.values()))==stop, f'{control} duplicates {sigs}')
        report['unique'][control] = len(set(sigs.values()))
        frame(0, **old)
    single={}
    for k in ('FaceLength BrowWidth CheekWidth CheekFull JawWidth JawAngle ChinLength ChinRound '
              'ChinDepth EyeSpacing EyeHeight EyeLength EyeOpen EyeTilt LowerLid IrisSize BrowHeight '
              'BrowWeight BrowArch BrowSpacing Bridge NoseWing NoseTip MouthWidth LipWeight '
              'MouthCorner MouthHeight EarSize EarHeight EarFlare Lobe').split():
        original=rig[k]
        sigs=[fingerprint(meshes['Portrait'],frame(0,FaceType=1,**{k:t})) for t in [-1.,0.,1.,0.]]
        single[k]=len(set(sigs))
        check(single[k]==3 and sigs[1]==sigs[3],f'{k} unresponsive or drifts {sigs}')
        frame(0, **old, **{k:original})
    report['sliders']=single
    if args.face_only and not args.hair:
        return
    hair = {}
    for i in [*range(25),*range(24,-1,-1)]:
        graph = frame(0,Hair=i)
        names = [n for n in visible() if re.match(r'^(Hair|H[0-9]{2})',n)]
        check(len(names)==int(i!=0),f'Hair {i} visible {names}')
        if names:
            default={1:'HairLong',7:'HairPony'}.get(i,f'H{i:02}')
            check(names[0].startswith(default),f'Hair {i} wrong {names}')
        sig = tuple(fingerprint(meshes[n],graph) for n in names)
        check(hair.setdefault(i,sig)==sig,f'Hair {i} repeat drift')
    check(len(set(hair.values()))==25,'hair duplicates')
    report['unique']['Hair+none'] = len(set(hair.values()))
    frame(0, **old)
    if not args.portrait:
        return
    profiles=[('Height',[92,100,108]),('Build',list(range(1,6)))]
    profiles.extend((x,[-1,0,1]) for x in ['Shoulders','Chest','Waist','Hips','Arms','Legs'])
    for control, values in profiles:
        initial=rig[control]
        sigs={}
        for value in values:
            graph=frame(0, **{control:value})
            sigs[value] = [fingerprint(meshes[k],graph) for k in ['Body', CLOTHES[rig['Costume']]]]
        check(all(len(set(col))==len(values) for col in zip(*sigs.values())),f'{control} unresponsive {sigs}')
        report['unique'][control]=sigs
        frame(0, **{control:initial})
    frame(0, **old)
    print('Portrait and stature', report['unique'],flush=True)


def motions():
    ends, grips, worst = {}, {}, {}
    for name, end in CLIPS.items():
        action = B.data.actions.get(name)
        if not action:
            check(False, f'missing {name}')
            continue
        check(tuple(action.frame_range)==(0,end),f'{name} range {list(action.frame_range)}')
        sample = range(end+1) if not args.quick else sorted({0, end//2, end, 7,19})
        max_delta = 0
        previous = None
        for t in sample:
            graph = frame(t,name)
            pose = rig.evaluated_get(graph).pose.bones
            matrices = np.array([b.matrix for b in pose])
            check(np.isfinite(matrices).all(), f'{name} {t} invalid bone')
            if t in (0,end):
                ends[name,t] = matrices
            if previous is not None:
                max_delta = max(max_delta, float(np.abs(previous-matrices).max()))
            previous = matrices
            seated = name in ('Idle','Walk','Run') or (name=='Draw' and t<=7) or (name=='Return' and t>=19)
            held = name in ATTACK or (name=='Draw' and t>=7) or (name=='Return' and t<=19)
            for test, bone in [(seated,'sheath'),(held,'hand_R')]:
                if not test:
                    continue
                m = np.array(pose[bone].matrix.inverted() @ pose['Sword_R'].matrix)
                delta = float(np.abs(m-grips.setdefault(bone,m)).max())
                worst[bone] = max(worst.get(bone,(0,'',0)), (delta,name,t))
        check(max_delta>1e-4, f'{name} static pose')
        report['clips'][name]=dict(sampled=len(sample), end=end, max_change=max_delta)
    report['max_attachment']=worst
    for parent, (error,name,t) in worst.items():
        check(error<1e-4,f'{parent} sword {name}/{t} drift {error:g}')
    transitions = [('Idle','Idle'),('Run','Run'),('Walk','Walk'),('Idle','Draw'),('Return','Idle')]
    transitions += [('Draw',a) for a in ATTACK]+[(a,'Return') for a in ATTACK]
    report['joins']={}
    for a,b in transitions:
        if (a,CLIPS[a]) not in ends or (b,0) not in ends:
            continue
        d = float(np.abs(ends[a,CLIPS[a]]-ends[b,0]).max())
        report['joins'][a+'-'+b]=d
        check(d<1e-4,f'{a} to {b} {d:g}')
    print('Animations sampled',sum(d['sampled'] for d in report['clips'].values()),worst,flush=True)


def reopen():
    path = args.output.parent / (args.output.stem + '-save.blend')
    if path.exists() or Path(B.data.filepath).resolve()==path.resolve():
        raise FileExistsError(path)
    settings = dict(Face=1, Costume=cuts[-1], Sword=False, Scabbard=True, Trinket=2)
    if args.hair or args.portrait:
        settings.update(FaceType=6, Hair=24, Eyes=12, EyeHeight=-.5)
    if args.portrait:
        settings.update(Height=92, Build=5)
    graph=frame(19,'Sweep',**settings)
    before = {k:fingerprint(meshes[k],graph) for k in visible()}
    B.context.preferences.filepaths.file_preview_type='NONE'
    B.ops.wm.save_as_mainfile(filepath=str(path), copy=True,compress=True)
    B.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    get()
    graph=B.context.evaluated_depsgraph_get()
    after = {k:fingerprint(meshes[k],graph) for k in visible()}
    check(settings=={k:rig[k] for k in settings},'saved controls')
    check(scene.frame_current==19 and rig.animation_data.action.name=='Sweep','saved action and frame')
    check(before==after, f'saved geometry mismatch {before} {after}')
    report['reopen']=dict(settings=settings, visible=after)


def main():
    global args,cuts
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path)
    p.add_argument('--costumes',default='1,2,3,4,5,6,7,8,9,10')
    p.add_argument('--r9',action='store_true')
    p.add_argument('--quick',action='store_true')
    p.add_argument('--portrait',action='store_true')
    p.add_argument('--face-only',action='store_true')
    p.add_argument('--hair',action='store_true')
    p.add_argument('--reopen',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    cuts=[int(i)-1 for i in args.costumes.split(',')]
    assert len(set(cuts))==len(cuts) and all(0<=i<10 for i in cuts)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    source=Path(B.data.filepath)
    report.update(file=source.name, sha256=sha256(source.read_bytes()).hexdigest(),
                  version=B.app.version_string,expected=[CLOTHES[i] for i in cuts])
    get()
    binding()
    wardrobe()
    if args.portrait or args.face_only or args.hair:
        portrait()
    motions()
    drivers=[(ob.name,f.data_path) for group in (B.data.objects,B.data.shape_keys,B.data.materials)
             for ob in group if ob.animation_data for f in ob.animation_data.drivers if not f.driver.is_valid]
    report['bad_drivers']=drivers
    check(not drivers, f'bad drivers {drivers}')
    if args.reopen:
        reopen()
    check(report['sha256']==sha256(source.read_bytes()).hexdigest(),'source changed')
    report['seconds']=round(time.monotonic()-start,2)
    args.output.write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
    print('QA errors',len(report['failures']),report['seconds'],'s',flush=True)
    if report['failures']:
        raise AssertionError(report['failures'][:3])


if __name__=='__main__':
    main()
