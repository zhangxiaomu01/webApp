"""D45. Probe shoulder sockets separately from alpha contact along both arms."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image
from verify import transform, d42
from reference import PACK, FPS, DURATIONS, SUB


def spans(arr):
    ix=np.flatnonzero(arr)
    chunks=np.split(ix,np.flatnonzero(np.diff(ix)>1)+1)
    return ", ".join(f"{p[0]/SUB:g}..{p[-1]/SUB:g}" for p in chunks if p.size) or "none"


def project(mats,slot,points):
    p,x,y=mats
    return p[slot][:,None]+x[slot][:,None]*points.real+y[slot][:,None]*points.imag


def inverse(mats,slot,world):
    p,x,y=mats
    point=world-p[slot][:,None]
    a,b=x[slot][:,None],y[slot][:,None]
    return ((point.conjugate()*b).imag+1j*(a.conjugate()*point).imag)/(a.conjugate()*b).imag


def weighted(mats,att):
    p,r,s=[np.column_stack(list(d.values())) for d in mats]
    it=iter(att["vertices"])
    v=np.zeros((len(p),len(att["uvs"])//2),complex)
    for j in range(v.shape[1]):
        for _ in range(int(next(it))):
            k,x,y,w=int(next(it)),next(it),next(it),next(it)
            v[:,j]+=w*(p[:,k]+x*r[:,k]+y*s[:,k])
    return v,att


def mesh_hit(points,mesh,mask):
    # Reuse the D42 barycentric texture lookup, retaining every quarter-frame.
    v,a=mesh
    return d42.covered_by_mesh(points,(v.repeat(d42.SUB,axis=0),a),mask)


def mesh_points(mesh,mask,step=5):
    """Locate opaque source texels on the deformed upper arm by barycentrics."""
    v,a=mesh
    yy,xx=np.nonzero(mask[::step,::step])
    uv=np.asarray(a["uvs"]).reshape(-1,2)
    probe=(np.column_stack([xx,yy])*step+.5)/mask.shape[::-1]
    mapped=np.zeros((len(v),len(xx)),complex)
    found=np.zeros(len(xx),bool)
    for tri in np.asarray(a["triangles"]).reshape(-1,3):
        q,r,s=uv[tri]
        t=(probe-q)@np.linalg.inv(np.array([r-q,s-q]))
        take=(t.min(axis=1)>=-1e-8)&(t.sum(axis=1)<=1.00000001)&~found
        if not take.any():
            continue
        a0,b0,c0=v[:,tri].T
        mapped[:,take]=a0[:,None]+(b0-a0)[:,None]*t[take,0]+(c0-a0)[:,None]*t[take,1]
        found|=take
    if not found.all():
        raise ValueError("Unmapped upper arm texels")
    return mapped


def measure(desc,hits):
    n=hits.sum(axis=1)
    print(f"  {desc}: min {min(n)}/{hits.shape[1]} samples @{n.argmin()/SUB:g}, zero {spans(n==0)}")
    return bool(min(n))


def check(doc,images,name):
    print(name,flush=True)
    anim=doc["animations"]["jian-"+name]
    mat=transform(doc,anim,np.arange(DURATIONS[name]*SUB+1)/(FPS*SUB))
    default=next(s["attachments"] for s in doc["skins"] if s["name"]=="default")
    slots={s["name"]:s["bone"] for s in doc["slots"]}
    ok=True
    def mask(item,key):
        return d42.pixels(images/(item.get("path",key)+".png"))
    for side in ("near","far"):
        shoulder="shoulder-"+side
        keys=anim.get("slots",{}).get(shoulder,{}).get("attachment",[])
        if len(keys)>1 or keys and keys[0].get("time",0)!=0:
            raise ValueError("changing upper attachment")
        upper_key=keys[0]["name"] if keys else next(s["attachment"] for s in doc["slots"] if s["name"]==shoulder)
        upper=default[shoulder][upper_key]
        up=mask(upper,"upper")
        arm=weighted(mat,upper) if upper.get("type")=="mesh" else None
        upper_world=mesh_points(arm,up) if arm else project(mat,slots[shoulder],d42.region_points(upper,up,step=5))
        if arm:
            v,a=arm
            i,j,k=np.asarray(a["triangles"]).reshape(-1,3).T
            signed=((v[:,j]-v[:,i]).conj()*(v[:,k]-v[:,i])).imag
            ratio=signed/signed[0]
            seam=abs(v[-1]-v[0]).max()
            print(f"  {side} {upper_key} min area ratio={ratio.min():.3f}, flipped {spans((ratio<=0).any(axis=1))},"
                  f" first/last vertex delta={seam:.4f}px")
            ok &= bool(ratio.min()>0 and seam<.01)
        sleeve=default["sleeve-"+side]["sleeve"]
        mesh=weighted(mat,sleeve)
        smask=mask(sleeve,"sleeve")
        ok &= measure(side+" elbow",mesh_hit(upper_world,mesh,smask))
        slot,key=("sword-hand","RightWrap") if side=="near" else ("other-hand","open")
        hand=default[slot][key]
        fingers=project(mat,slots[slot],d42.region_points(hand,mask(hand,key),step=6 if side=="near" else 3))
        ok &= measure(side+" wrist",mesh_hit(fingers,mesh,smask))
        for skin in doc["skins"]:
            if "upper-garment" not in skin["attachments"]:
                continue
            label=skin["name"]
            body=skin["attachments"]["upper-garment"]["tunic"]
            tex=mask(body,"tunic")
            contact=d42.region_hit(body,tex,inverse(mat,slots["upper-garment"],upper_world))
            ok &= measure(label+" "+side+" shoulder",contact)
            if side!="near":
                continue
            # Conservative interior of the painted socket, not the whole opaque
            # garment. Report uncovered area even if the arm still touches cloth.
            x,y,rx,ry=(59,103,20,29) if label=="ivory" else (64,125,23,35)
            j,i=np.indices(tex.shape)
            patch=tex & (((i-x)/rx)**2+((j-y)/ry)**2<=1)
            local=d42.region_points(body,patch,step=2)
            body_world=project(mat,slots["upper-garment"],local)
            covered=mesh_hit(body_world,arm,up) if arm else d42.region_hit(upper,up,inverse(mat,slots[shoulder],body_world))
            covered|=mesh_hit(body_world,mesh,smask)
            exposed=100*(1-covered.mean(axis=1))
            print(f"  {label} shoulder socket uncovered: max {exposed.max():.1f}% @{exposed.argmax()/SUB:g}"
                  f" >50% {spans(exposed>50)}, >95% {spans(exposed>95)}")
            if name=="sweep":
                print(f"  {label} uncovered at f21={exposed[21*SUB]:.1f}%, f41={exposed[41*SUB]:.1f}%")
                # Both shoulder socket regions stay within 20% at idle and
                # when walking. Flag regression on the corrected attack.
                ok &= bool(exposed.max()<=20)
    return ok


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path",nargs="?",type=Path,default=PACK/"WhiteRobeJian.json")
    parser.add_argument("--images",type=Path)
    parser.add_argument("--all",action="store_true")
    args=parser.parse_args()
    print("Rig",args.path,"alpha>=128, 60 fps, 4 samples/frame")
    doc=json.loads(args.path.read_text("utf-8-sig"))
    passed=[check(doc,args.images or args.path.parent/"images",name)
            for name in (DURATIONS if args.all else ["sweep"])]
    if not all(passed):
        raise SystemExit("Review arm contacts, mesh continuity and sweep socket coverage")
    print("PASS arm contacts and sweep socket coverage. Other attacks measured for comparison only.")
