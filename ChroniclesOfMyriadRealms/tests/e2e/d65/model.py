"""D65 independent read-only geometry check. Use Blender 5.3 in background, autoexec off."""
import argparse, hashlib, itertools, json, math, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[3]
NAMES=['FaceF','FaceM']
COUNT=[7,6]
REFERENCE='2ab68ab9291dfccd6a89e925ea4d806c71a76ad5e9cd52c4647cc107037eeb52'
FIXED=dict(FaceType=0,D61Look=1,Hair=13,Fringe=1,Hairpin=1,Costume=0,Height=100.,Build=2,
           Mask=False,Hat=False,Bag=False,Hood=False,Trinket=0,Sword=False,Scabbard=False,
           Quiver=False,R9Gaze=False,BrowLink=True,HairTint=0,SkinTint=0,BrowTint=0,IrisTint=0,
           Shoulders=0.,Chest=0.,Waist=0.,Hips=0.,Arms=0.,Legs=0.)
def checksum(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def signature(data):return hashlib.sha256(data.tobytes()).hexdigest()
def need(statement,text):
    if not statement:raise AssertionError(text)
def label(sex,n):return 'FM'[sex]+str(n).zfill(2)

def load(path):
    global scene,rig
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    rig=bpy.data.objects['Human']
    scene=bpy.context.scene
    anim=rig.animation_data
    anim.action=bpy.data.actions['Idle']
    anim.action_slot=anim.action.slots[0]

def evaluate(**opts):
    for key,val in opts.items():rig[key]=type(rig[key])(val)
    rig.update_tag()
    scene.frame_set(0)
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()

def visible(sex):
    active={k for k in bpy.data.objects.keys() if bpy.data.objects[k].type=='MESH' and bpy.data.objects[k].visible_get()}
    other={ob.name for ob in bpy.data.objects if ob.type=='MESH' and not ob.hide_render}
    need(active==other,'viewport/render disagreement '+str(active^other))
    need(active.intersection(['FaceM','FaceF','Portrait'])=={NAMES[sex]},'hidden or doubled face')
    return active

def get_points(ob):
    mesh=ob.data
    p=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',p.ravel())
    m=np.array(ob.matrix_world,dtype='f')
    return p@m[:3,:3].T+m[:3,3]

def topology(m):
    h=hashlib.sha256()
    for f in m.polygons:
        h.update(m.materials[f.material_index].name.encode())
        h.update(np.asarray(tuple(f.vertices),'i').tobytes())
    return h.hexdigest()

def components(m):
    adj=[set() for v in m.vertices]
    for edge in m.edges:
        i,j=edge.vertices
        adj[i].add(j)
        adj[j].add(i)
    groups={}
    for f in m.polygons:
        k=m.materials[f.material_index].name
        groups.setdefault(k,set()).update(f.vertices)
    skin=groups['skin'].copy()
    islands=[]
    while skin:
        seed=skin.pop()
        part={seed}
        todo=[seed]
        while todo:
            current=todo.pop()
            linked=skin.intersection(adj[current])
            todo.extend(linked)
            part.update(linked)
            skin-=linked
        islands.append(part)
    islands.sort(key=len)
    need([len(v) for v in islands]==[82,176,176,1498],'unexpected head mesh topology')
    eye=set().union(*(groups.get(k,set()) for k in ('lash','iris','ink','cream','brow')))
    return {'head':sorted(islands[-1]),'ears':sorted(islands[1]|islands[2]),
            'nose':sorted(islands[0]),'lips':sorted(groups['mouth']),
            'eyes':sorted(eye),'fixed':sorted(set(range(len(adj)))-islands[-1]-islands[0]-groups['mouth'])}

def sections(p,edges):
    # Intersect each horizontal plane with edges. No dependence on generator ring order.
    heights=p[:,2]
    lo=float(heights.min())
    height=float(np.ptp(heights))
    width=float(np.ptp(p[:,0]))
    a,b=p[edges[:,0]],p[edges[:,1]]
    def width_at(z):
        yes=(a[:,2]<=z) != (b[:,2]<=z)
        m,n=a[yes],b[yes]
        return float(np.ptp(m[:,0]+(z-m[:,2])*(n[:,0]-m[:,0])/(n[:,2]-m[:,2])))
    widths=[width_at(lo+height*k/100) for k in (5,10,15,20,25,30,35,40,45,50,55)]
    return dict(low=round(lo,6),height=round(height,6),width=round(width,6),
                widths=[round(w,6) for w in widths],pct=[round(100*w/width,3) for w in widths])

def surface(face,mesh,groups):
    ids=groups['head']
    idx={k:i for i,k in enumerate(ids)}
    faces=[tuple(idx[v] for v in f.vertices) for f in mesh.polygons if f.vertices[0] in idx]
    head=face[ids]
    edges=np.array([(idx[i],idx[j]) for e in mesh.edges for i,j in [e.vertices] if i in idx])
    tree=BVHTree.FromPolygons(head,faces)
    result=dict(profile=sections(head,edges))
    for piece in ['lips','nose']:
        offsets=[]
        for x,y,z in face[groups[piece]]:
            hit=tree.ray_cast((x,-2,z),(0,1,0))[0]
            if hit:offsets.append(round(float(hit.y-y),6))
        result[piece]=dict(rays=len(offsets),min=min(offsets),max=max(offsets),above=sum(v>0 for v in offsets))
    return result

def measure(sex,n,old=False):
    cfg=FIXED|{'Face':sex}
    if not old:cfg['D65Face']=n
    dg=evaluate(**cfg)
    active=visible(sex)
    need(any(k.startswith('H13') for k in active) and 'RobeWhite' in active and
         ('MaleBinding' in active)==bool(sex),'wrong hairstyle, robe or shoulders')
    others={}
    for k in active-{NAMES[sex]}:
        others[k]=signature(get_points(bpy.data.objects[k].evaluated_get(dg)))
    obj=bpy.data.objects[NAMES[sex]].evaluated_get(dg)
    mesh=obj.data
    world=get_points(obj)
    need(np.isfinite(world).all(),'invalid geometry')
    parts=components(mesh)
    pal=mesh.attributes['Palette']
    colors=np.empty((len(pal.data),4),'f')
    pal.data.foreach_get('color',colors.ravel())
    face=world.astype(float)
    bone=rig.evaluated_get(dg).pose.bones['head']
    # Return deformed face to rest space. Supports matching a slight idle head tilt.
    matrix=rig.matrix_world@bone.matrix@bone.bone.matrix_local.inverted()
    inv=np.array(matrix.inverted(),float)
    rest=face@inv[:3,:3].T+inv[:3,3]
    return dict(body=others,points=signature(world),eyes=signature(world[parts['eyes']]),
                fixed=signature(world[parts['fixed']]),palette=signature(colors),topology=topology(mesh),
                num_eyes=len(parts['eyes']),num_fixed=len(parts['fixed']),
                **surface(rest,mesh,parts))

def run():
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    parser.add_argument('--reference',type=Path,default=ROOT/'assets/HumanWardrobe/Human-D61.blend')
    parser.add_argument('--model',type=Path,default=ROOT/'assets/HumanWardrobe/Human-D65.blend')
    parser.add_argument('--baseline',action='store_true')
    a=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    need(not a.output.exists() and a.output.resolve().is_relative_to(ROOT),'fresh project output required')
    report={'blender':bpy.app.version_string,'reference':checksum(a.reference),
            'controls':FIXED,'reference_cases':{},'cases':{},'checks':{}}
    try:
        need(report['reference']==REFERENCE,'unexpected D61 reference')
        load(a.reference)
        for sex in range(2):
            name=label(sex,0)
            info=measure(sex,0,True)
            print(name,info['profile'],info['nose'],info['lips'],flush=True)
            report['reference_cases'][name]=info
        if a.baseline:
            report['result']='reference only'
            return
        report['model']=checksum(a.model)
        load(a.model)
        previous={}
        for n in (0,7,1,5,3,4,2,6,7,0):
            for sex in (0,1):
                key=label(sex,n)
                case=measure(sex,n)
                if key in previous:need(previous[key]==case,'non-reversible '+key)
                previous[key]=case
                ref=report['reference_cases'][label(sex,0)]
                checks={k:case[k]==ref[k] for k in ['body','eyes','fixed','palette','topology']}
                if n==0:checks['restored']=case['points']==ref['points']
                report['checks'][key]=checks
                if n and n<=COUNT[sex]:
                    report['cases'][key]={k:v for k,v in case.items() if k not in ('body','fixed','topology','palette')}
                print(key,case['profile']['pct'][1],checks,flush=True)
        need(previous['M07']==previous['M01'],'male 7 did not fall back to 1')
        report['male7']='same as M01'
        for sex in [0,1]:
            rows=[previous[label(sex,i)] for i in range(COUNT[sex]+1)]
            need(len({row['points'] for row in rows})==len(rows),'duplicate face mesh')
        for k,v in report['checks'].items():need(all(v.values()),f'{k} diverged {v}')
        need(checksum(a.model)==report['model'] and checksum(a.reference)==REFERENCE,'source changed')
        report['result']='passed'
    except Exception as error:
        report['result']='failed'
        report['error']=repr(error)
        raise
    finally:
        a.output.write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
        print(report['result'])

if __name__=='__main__':run()
