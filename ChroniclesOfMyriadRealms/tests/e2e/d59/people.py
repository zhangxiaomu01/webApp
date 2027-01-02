"""Independent D59 comparison with the six R9 combinations in realtime/people.png.
Run in Blender in background with --disable-autoexec. Never saves the workspace.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils.kdtree import KDTree


def parse():
    p = argparse.ArgumentParser()
    p.add_argument('output', type=Path)
    p.add_argument('--reference', type=Path)
    p.add_argument('--woman', type=json.loads, default=dict(Face=0, Hair=0))
    p.add_argument('--man', type=json.loads, default=dict(Face=1, Hair=1))
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])


def coords(obj):
    mesh = obj.data
    xyz = np.empty((len(mesh.vertices), 3), dtype=np.float32)
    mesh.vertices.foreach_get('co', xyz.ravel())
    mat = np.array(obj.matrix_world, dtype=np.float32)
    return xyz @ mat[:3,:3].T + mat[:3,3]


def distances(a, b):
    # Vertex-set correspondence survives a shoulder trim split or a merge.
    tree = KDTree(len(b))
    for i, p in enumerate(b):
        tree.insert(p, i)
    tree.balance()
    d = np.fromiter((tree.find(v)[2] for v in a), float)
    return [int((d > 1e-5).sum()), round(float(np.percentile(d, 99)), 6), round(float(d.max()), 6)]


def select(rig, values):
    for k, v in values.items():
        if k not in rig:
            raise KeyError(f'Missing control {k}')
        rig[k] = v
    rig.update_tag()
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()


def run():
    args = parse()
    data = bpy.data
    source = Path(data.filepath)
    rig = data.objects['Human']
    anim = rig.animation_data
    anim.action = data.actions['Idle']
    anim.action_slot = anim.action.slots[0]
    old = np.load(args.reference) if args.reference else None
    points = {}
    report = dict(file=source.name, sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  blender=bpy.app.version_string, poses={})
    for sex, settings in [('F', args.woman), ('M', args.man)]:
        for index in range(3):
            key = f'{sex}{index+1}'
            # R9 RigShots: close/jade/plum, male-white/male/plum-male.
            charm = 1 if sex=='F' else (1,0,2)[index]
            config = dict(Costume=index, Trinket=charm, Sword=True, Scabbard=True)
            config.update(settings)
            select(rig, config)
            graph = bpy.context.evaluated_depsgraph_get()
            meshes = {ob.name: coords(ob.evaluated_get(graph)) for ob in data.objects
                      if ob.type=='MESH' and ob.visible_get()}
            vertices = points[key] = np.concatenate(list(meshes.values()))
            bones = rig.evaluated_get(graph).pose.bones
            names = sorted(bones.keys())
            pose = points[key+'_bones'] = np.array([bones[n].matrix for n in names])
            points[key+'_names'] = np.array(names)
            size = np.ptp(vertices, axis=0)
            row = dict(controls=config, vertices=len(vertices), size=[round(float(x),6) for x in size],
                       parts={n:[len(v),hashlib.sha256(v.tobytes()).hexdigest()[:16]] for n,v in meshes.items()})
            if old is not None:
                row['same_bones'] = np.array_equal(old[key+'_names'], names)
                if row['same_bones']:
                    row['max_bone_matrix_delta'] = float(np.abs(pose-old[key+'_bones']).max())
                row['old_to_new'] = distances(old[key], vertices)
                row['new_to_old'] = distances(vertices, old[key])
            report['poses'][key] = row
            print(key, len(vertices), row['size'], row.get('old_to_new'), row.get('new_to_old'),
                  row.get('max_bone_matrix_delta'), flush=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(args.output.with_suffix('.npz'), **points)
    args.output.with_suffix('.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), 'utf8')


run()
