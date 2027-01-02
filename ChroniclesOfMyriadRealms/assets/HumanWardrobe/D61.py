"""D61 original-face study. Run via Blender 5.3 --background --factory-startup
--disable-autoexec --python-exit-code 1 --python assets/HumanWardrobe/D61.py.
Opens the nearby Human.blend read-only and writes Human-D61.blend as a copy.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import pi, sin, cos
from functools import lru_cache
import bpy as b
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import defaultdict

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'Human.blend'
OUTPUT=ROOT/'Human-D61.blend'
LOOKS=('原版','清和','英气','温柔','沉静')

def islands(mesh):
    parent=list(range(len(mesh.vertices)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for e in mesh.edges:
        a,c=e.vertices
        parent[root(a)]=root(c)
    result=defaultdict(list)
    for i in range(len(parent)):
        result[root(i)].append(i)
    return list(result.values())


@lru_cache(None)
def guide(rings):
    """Evaluate the same Catmull-Clark cage as build.py's eight-spoke pen.
    A temporary mesh supplies a smooth longitudinal and radial coordinate
    per existing vertex, so no material, face or vertex IDs have to change.
    """
    ring=[(sin(i*pi/4),cos(i*pi/4)) for i in range(8)]
    pts=[(j/(rings-1),u,v) for j in range(rings) for u,v in ring]
    quads=[]
    for j in range(rings-1):
        for i in range(8):
            x=8*j+i
            y=8*j+(i+1)%8
            quads.append((x,y,y+8,x+8))
    quads.extend([tuple(range(7,-1,-1)),tuple(range(len(pts)-8,len(pts)))])
    geo=b.data.meshes.new('D61 coordinates')
    geo.from_pydata(pts,[],quads)
    geo.update()
    tool=b.data.objects.new(geo.name,geo)
    b.context.scene.collection.objects.link(tool)
    try:
        tool.modifiers.new('Cage','SUBSURF').levels=1
        graph=b.context.evaluated_depsgraph_get()
        result=tool.evaluated_get(graph).data
        pos=np.array([v.co[:] for v in result.vertices])
        pos[:,0]=(pos[:,0]-pos[:,0].min())/np.ptp(pos[:,0])
        return pos
    finally:
        b.data.objects.remove(tool,do_unlink=True)
        b.data.meshes.remove(geo)

def oval(original,band,tree,side,is_male):
    """Follow the original cheek surface including its curvature in profile."""
    bias=0.154 if is_male else 0.153
    relative,rx,rz,rel_z,relief,depth={
        'lash': (0., .037, .0445, 0., .001, .016),
        'iris': (0., .019, .0033, -.0245, .0, .0015),
        'ink': (0., .018, .020, .004, .0, .0012),
        'cream': (-.011, .0072, .0077, .0125, .0, .0022)
    }[band]
    z0=2.964 if is_male else 2.966
    unit=(original-original.min(axis=0))/np.ptp(original,axis=0)*2-1
    out=[]
    for u,v,w in unit:
        x=side*bias+relative+u*rx
        z=z0+rel_z+w*rz
        # The visible iris is a short crescent, attached to the pupil
        # rather than a second spot. Keep every layer on the same dome.
        if band=='iris':
            z-=.007*(1-u*u)
        if band!='lash':
            radius=((x-side*bias)/.037)**2+((z-z0)/.0445)**2
            relief=.001+.016*max(0.,1.-radius)**.5
            relief+=dict(iris=-.00025,ink=-.0006,cream=.00075)[band]
        y=surface(tree,x,z)-relief+depth*v
        out.append((x,y,z))
    return out

def surface(tree,x,z):
    return tree.ray_cast((x,-1.,z),(0.,1.,0.))[0].y

# Upper-lid and brow ink profiles share one dark, softly rounded eye.
# Values are in original mesh space, independent of pose and equipment.
def stroke(count,tree,side,is_male,look,brow):
    k=look-1
    assert count in (114,146)
    g=guide(4 if count==114 else 5)
    out=[]
    for t,depth,radial in g:
        arc=4*t*(1-t)
        if brow:
            x=.076+(.176 if is_male else .161)*t
            z0=(3.067,3.050,3.093,3.062)[k]
            lift=(.006,.047,-.037,.002)[k]
            peak=(.022,.012,.019,.007)[k]
            z=z0+lift*t+peak*arc-.009*t**6-(.006 if is_male else 0)
            r=(.011,.014,.010,.012)[k]*(1.36 if is_male else 1.)
            r*=.12+.88*(.34*(1-t)+.77*arc)
            y=min(.0048,.52*r)
        else:
            x=(.098,.092,.096,.097)[k]+(.116,.130,.113,.116)[k]*t
            z=(2.964 if is_male else 2.966)+(.029,.021,.036,.024)[k]
            z+=(.001,.023,-.015,.003)[k]*t+(.011,.007,.010,.004)[k]*arc
            r=(.012,.014,.011,.013)[k]*(.18+.86*arc)
            y=.0005+.012*arc**.76
        z+=radial*r
        x*=side
        out.append((x,surface(tree,x,z)-y-depth*min(.008,r),z))
    return out

def install(actor,name):
    obj=b.data.objects[name]
    mesh=obj.data
    assert mesh.shape_keys is None
    xyz=np.array([v.co[:] for v in mesh.vertices],dtype=np.float32)
    groups=islands(mesh)
    skin=max(groups,key=len)
    mats={v:mesh.materials[f.material_index].name for f in mesh.polygons for v in f.vertices}
    faceids=set(skin)
    tree=BVHTree.FromPolygons(xyz,[tuple(f.vertices) for f in mesh.polygons if f.vertices[0] in faceids])
    male=name=='FaceM'
    edits=[ids for ids in groups if mats[ids[0]] in ('lash','ink','iris','cream','brow')]
    assert len(edits)==(10 if male else 12)
    obj.shape_key_add(name='Basis',from_mix=False)
    for look in range(1,5):
        new=xyz.copy()
        for ids in edits:
            band=mats[ids[0]]
            side=1 if xyz[ids,0].mean()>0 else -1
            if band=='brow' or (band=='lash' and len(ids)!=176):
                new[ids]=stroke(len(ids),tree,side,male,look,band=='brow')
            else:
                new[ids]=oval(xyz[ids],band,tree,side,male)
        assert np.isfinite(new).all()
        key=obj.shape_key_add(name=f'D61 · {LOOKS[look]}',from_mix=False)
        key.data.foreach_set('co',new.ravel())
        key.value=float(look==1)
        d=key.driver_add('value').driver
        var=d.variables.new()
        var.name='look'
        var.type='SINGLE_PROP'
        var.targets[0].id=actor
        var.targets[0].data_path='["D61Look"]'
        d.expression=f'look == {look}'

def main():
    if not b.app.background:
        raise RuntimeError('Build the study in a separate Blender background process.')
    if OUTPUT.resolve()==SOURCE.resolve():
        raise RuntimeError('The candidate cannot overwrite the source.')
    b.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=True,use_scripts=False)
    actor=b.data.objects['Human']
    assert actor['FaceType']==0
    actor['D61Look']=1
    actor.id_properties_ui('D61Look').update(min=0,max=4,default=1,
        description='  '.join(f'{i} {n}' for i,n in enumerate(LOOKS)))
    actor.property_overridable_library_set('["D61Look"]',True)
    for name in ('FaceF','FaceM'):
        install(actor,name)
    actor.update_tag()
    b.context.view_layer.update()
    # Save to a new pathname first. This avoids Blender's Windows recovery
    # suffix when an earlier copy already exists. Keep project paths intact.
    with TemporaryDirectory(prefix='.D61-',dir=ROOT) as folder:
        staged=Path(folder)/OUTPUT.name
        b.ops.wm.save_as_mainfile(filepath=str(staged),compress=True,
                                  relative_remap=False,copy=True)
        staged.replace(OUTPUT)

if __name__=='__main__':
    main()

