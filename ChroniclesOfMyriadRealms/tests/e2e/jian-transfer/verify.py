"""Check D44 animation data without launching Spine, Godot or a generator."""

import argparse
import json
from pathlib import Path
import sys
import numpy as np

from reference import DURATIONS, FPS, MOVES, PACK, SUB, reference

# Only the general image sampling and static slot checks are shared with D42.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"white-robe-motion"))
import audit as d42


def channel(keys, field, time, default=0):
    if not keys:
        return np.full_like(time,default)
    ts = [k.get("time",0) for k in keys]
    if not np.all(np.diff(ts)>0) or any(k.get("curve") not in (None,"stepped") for k in keys):
        raise ValueError("Expected ordered linear or stepped keys")
    y = [k.get(field,default) for k in keys]
    result = np.interp(time,ts,y,left=default)
    for i,key in enumerate(keys[:-1]):
        if key.get("curve")=="stepped":
            result[(time>=ts[i]) & (time<ts[i+1])] = y[i]
    return result


def transform(doc, anim, time):
    # Each world matrix has complex columns encoding X and Y. A single unit
    # direction would lose the non-uniform shaft and forearm foreshortening.
    identity = np.ones_like(time,dtype=complex)
    pos, ex, ey = {}, {}, {}
    for bone in doc["bones"]:
        name, parent = bone["name"],bone.get("parent")
        p,q = (ex[parent],ey[parent]) if parent else (identity,1j*identity)
        tracks = anim.get("bones",{}).get(name,{})
        if set(tracks)-{"translate","rotate","scale","scalex","scaley"} or any(k in bone for k in ("shearX","shearY","inherit")):
            raise ValueError("unsupported transform "+name+" "+str(list(tracks)))
        xy = tracks.get("translate")
        x = bone.get("x",0)+channel(xy,"x",time)
        y = bone.get("y",0)+channel(xy,"y",time)
        a = np.deg2rad(bone.get("rotation",0)+channel(tracks.get("rotate"),"value",time))
        sx = bone.get("scaleX",1)*channel(tracks.get("scale"),"x",time,1)*channel(tracks.get("scalex"),"value",time,1)
        sy = bone.get("scaleY",1)*channel(tracks.get("scale"),"y",time,1)*channel(tracks.get("scaley"),"value",time,1)
        pos[name] = pos.get(parent,0)+x*p+y*q
        ex[name] = sx*(np.cos(a)*p+np.sin(a)*q)
        ey[name] = sy*(-np.sin(a)*p+np.cos(a)*q)
        if not np.isfinite(pos[name]).all() or not np.all((ex[name].conj()*ey[name]).imag>0):
            raise ValueError("singular, reflected or invalid matrix "+name)
    return pos,ex,ey


def meshes(doc, matrices, setup):
    p,r,s = [np.column_stack([np.r_[b[k],d[k]] for k in b]) for b,d in zip(setup,matrices)]
    worst, inv, sleeve, blade = (1., "-", 0),0,None,None
    for skin in doc["skins"]:
        for slot,items in skin["attachments"].items():
            for key,a in items.items():
                if a.get("type")!="mesh":
                    continue
                u = iter(a["vertices"])
                verts = np.zeros((len(p),len(a["uvs"])//2),complex)
                for j in range(verts.shape[1]):
                    weights = 0
                    for _ in range(int(next(u))):
                        k,x,y,w = int(next(u)),next(u),next(u),next(u)
                        verts[:,j] += w*(p[:,k]+x*r[:,k]+y*s[:,k])
                        weights+=w
                    if abs(weights-1)>.001:
                        raise ValueError("unnormalised weights "+slot)
                i,j,k = np.array(a["triangles"]).reshape(-1,3).T
                area = ((verts[:,j]-verts[:,i]).conj()*(verts[:,k]-verts[:,i])).imag
                ratio = area[1:]/area[0]
                inv+=np.count_nonzero(ratio<=0)
                m = np.unravel_index(np.argmin(ratio),ratio.shape)
                worst=min(worst,(float(ratio[m]),slot,int(m[0])/SUB))
                if slot=="sleeve-near" and key=="sleeve":
                    sleeve = verts[1:],a
                if slot=="held" and key=="jian":
                    blade = verts[1:],a
    return inv,worst,sleeve,blade


def art(doc,images,matrices,sleeve,blade):
    pos,ex,ey = matrices
    attach = next(s["attachments"] for s in doc["skins"] if s["name"]=="default")
    item = attach["held"]["jian"]
    mask = d42.pixels(images/(item.get("path","jian")+".png"))
    origin,u,v = pos["shaft"],ex["shaft"],ey["shaft"]
    pivot=24
    if blade:
        # The segmented D44 blade uses D42's 675 x 123 texture. Verify the
        # two affine patches against every weighted vertex, then sample alpha
        # independently on each side of the guard.
        pivot=57.5
        verts,att=blade
        uv=np.array(att["uvs"]).reshape(-1,2)
        xs,ys=(uv[:,0]*675-95)*.575,(62-uv[:,1]*123)*.575
        local=[]
        for anchor in ("weapon","shaft"):
            local.append(pos[anchor][:,None]+ex[anchor][:,None]*xs+ey[anchor][:,None]*ys)
        rigid=xs<57.501
        delta=abs(np.where(rigid,local[0],local[1])-verts)
        print(f"  weighted patches: grip error={delta[:,rigid].max():.4f}px blade error={delta[:,~rigid].max():.4f}px")
        if delta.max()>.05:
            raise ValueError("unexpected blade weighting")
        origin,u,v = pos["weapon"],ex["weapon"],ey["weapon"]
        item={"x":139.4375,"y":.2875,"scaleX":.575,"scaleY":.575}
    texels = d42.region_points(item,mask)
    edge = texels.real.max()
    alignment = abs(pos["shaft"]+edge*ex["shaft"]-pos["tip"]).max()
    # D44 compresses the blade around its guard, not the shaft origin.
    # Check contact with the *artwork* at the centre of the palm.
    point = pos["main-grip"]-origin
    local_grip = ((point.conj()*v).imag+1j*(u.conj()*point).imag)/(u.conj()*v).imag
    misses = np.flatnonzero(~d42.region_hit(item,mask,local_grip))
    guard_shift = abs(pos["shaft"]+pivot*ex["shaft"]-pos["weapon"]-pivot*ex["weapon"])
    rear_end = ((texels.real.min()*u-point)/ex["weapon"]).real
    print(f"  guard shift={maximum(guard_shift)}px handle end x max={maximum(rear_end)}px"
          f" palm centre misses={len(misses)}"+(f" @{misses[0]/SUB:g}..{misses[-1]/SUB:g}" if len(misses) else ""))
    coverage=[]
    for slot,key in (("grip-base","RightPalm"),("sword-hand","RightWrap")):
        a = attach[slot][key]
        points = d42.region_points(a,d42.pixels(images/(a.get("path",key)+".png")),3)
        samples = points[::max(1,len(points)//1400)]
        offset = pos["weapon"][:,None]-origin[:,None]
        world = offset+ex["weapon"][:,None]*samples.real+ey["weapon"][:,None]*samples.imag
        a1,a2=u[:,None],v[:,None]
        local = ((world.conj()*a2).imag+1j*(a1.conj()*world).imag)/(a1.conj()*a2).imag
        coverage.append(int(d42.region_hit(item,mask,local).sum(axis=1).min()))
    hand = world[::SUB]+origin[::SUB,None]
    occluded = d42.covered_by_mesh(hand,sleeve,d42.pixels(images/"sleeve.png"))
    fingers = samples.real>=a.get("x",0)+(140-a["width"]/2)*a.get("scaleX",1)
    hidden = occluded[:,fingers].mean(axis=1)*100
    head = attach["face"]["head"]
    alpha = d42.pixels(images/(head.get("path","head")+".png"))
    sy,sx = np.indices(alpha.shape)
    eye = d42.region_points(head,alpha & (sx>=205)&(sx<230)&(sy>=193)&(sy<218),2)
    pts = pos["head"][::SUB,None]+ex["head"][::SUB,None]*eye.real+ey["head"][::SUB,None]*eye.imag
    oc = d42.covered_by_mesh(pts,sleeve,d42.pixels(images/"sleeve.png"))
    print(f"  eye crossed by sleeve frames={np.flatnonzero(oc.any(axis=1)).tolist()}")
    print(f"  hilt contact samples palm/wrap min={coverage} tip marker to blade edge={alignment:.3f}px"
          f" wrap under cuff min={occluded.mean(axis=1).min()*100:.1f}%"
          f" finger zone hidden max={hidden.max():.2f}%@{hidden.argmax()}")
    return (not len(misses) and min(coverage)>0 and not np.any(hidden)
            and np.all(occluded.any(axis=1)) and guard_shift.max()<.1 and alignment<1)


def maximum(x):
    return f"{x.max():.4f}@{x.argmax()/SUB:g}"


def compare(name,tip,grip,far):
    target,hand,step,lift = reference(name)
    key = np.array(MOVES[name])*SUB
    unit = tip-grip
    diff = abs(np.angle(unit/(target-hand),deg=True))
    print(f"  D43 frame | D43 tip (x,y) | D44 tip (x,y) | blade angle target/actual | length D44")
    for i in key:
        print(f"  {i//SUB:3} {target[i].real:7.1f} {target[i].imag:7.1f} {tip[i].real:8.1f} {tip[i].imag:7.1f}"
              f" {np.angle(target[i]-hand[i],deg=True):7.1f} {np.angle(unit[i],deg=True):7.1f} {abs(unit[i]):7.1f}")
    # Compare phases in time, not pixel sizes across the two different rigs.
    print(f"  max blade angle difference={maximum(diff)} min length={abs(unit).min():.2f}@{abs(unit).argmin()/SUB:g}"
          f" peak speed D43/D44={abs(np.diff(target)).argmax()/SUB:g}/{abs(np.diff(tip)).argmax()/SUB:g}")
    contact = np.flatnonzero((lift<1e-6) & (step==step.max()))
    print(f"  D43 planted interval={contact[0]/SUB:g}..{contact[-1]/SUB:g}"
          f" D44 far foot drift={np.ptp(far[contact].real):.3f}/{np.ptp(far[contact].imag):.3f}px")
    if name=="thrust":
        line=tip[key[1]:key[4]+1]
        print(f"  thrust advance={line[-1].real-line[0].real:.1f}px vertical span={np.ptp(line.imag):.2f}px")
        return np.all(np.diff(line.real)>-.25) and np.ptp(line.imag)<.08*np.ptp(line.real)
    if name=="sweep":
        return tip[key[1]].real<0<tip[key[3]].real and abs(unit).min()<.5*abs(unit).max()
    d = np.diff(tip[key[2:5]].imag)
    return np.all(d<0) if name=="cut" else np.all(d>0)


def run(path,images):
    doc = json.loads(path.read_text("utf-8-sig"))
    print(f"{path.name} version={doc['skeleton']['spine']} bones={len(doc['bones'])} slots={len(doc['slots'])}")
    if doc["skeleton"].get("fps")!=FPS or not doc["skeleton"]["spine"].startswith("4.3."):
        raise ValueError("unexpected skeleton frame rate or version")
    if path.parent.resolve()==PACK.resolve() and any(s["name"]=="registration" for s in doc["slots"]):
        raise ValueError("release still contains rendering registration marker")
    setup=transform(doc,{},np.zeros(1))
    bones={b["name"]:b for b in doc["bones"]}
    failures=[]
    for name,duration in DURATIONS.items():
        anim=doc["animations"]["jian-"+name]
        d42.attachment_order(doc,anim,"jian")
        keys=[k.get("time",0) for tr in anim["bones"].values() for seq in tr.values() for k in seq]
        if abs(max(keys)*FPS-duration)>.001:
            failures.append(name+" duration")
        mat=transform(doc,anim,np.arange(duration*SUB+1)/(SUB*FPS))
        p,x,y=mat
        if name=="idle":
            rest=mat
        loop=max(abs(v[-1]-v[0]) for v in p.values())
        seam=max(abs(v[0]-rest[0][k][0]) for k,v in p.items())
        columns=max(abs(v[i]-rest[c][k][0]) for c in (1,2) for k,v in mat[c].items() for i in (0,-1))
        inv,worst,sleeve,blade=meshes(doc,mat,setup)
        print(f"{name} n={duration} loop={loop:.4f}px idle seam={seam:.4f}px basis={columns:.6f}"
              f" flips={inv} min area={worst[0]:.3f} {worst[1]}@{worst[2]:g}")
        if inv or max(loop,seam)>.01 or columns>.0002:
            failures.append(name+" mesh/seam")
        wrist=p["forearm-near"]+bones["forearm-near"]["length"]*x["forearm-near"]
        grip=p["main-grip"]
        tip=p["tip"]
        vector=tip-grip
        axis=abs(np.angle(x["forearm-near"]/vector,deg=True))
        err=abs(wrist+27*x["weapon"]-grip)
        off=abs(((wrist-grip)*np.conjugate(vector)/abs(vector)).imag)
        print(f"  wrist offset error={maximum(err)}px forearm deviation={maximum(axis)}deg"
              f" off-axis={maximum(off)}px hand binding error={max(abs(grip-p['weapon'])):.4f}px"
              f" lowest tip={tip.imag.min():.2f}@{tip.imag.argmin()/SUB:g}")
        if tip.imag.min()<=0:
            failures.append(name+" tip below ground")
        if max(err.max(),off.max(),max(abs(grip-p["weapon"])))>=1 or axis.max()>.05:
            failures.append(name+" wrist or grip")
        if not art(doc,images,mat,sleeve,blade):
            failures.append(name+" hand coverage")
        if name in MOVES:
            if not compare(name,tip,grip,p["boot-far"]):
                failures.append(name+" tip motion")
            # The reference and transfer may use different cameras, but the
            # expected central strike should still be the fast part of the clip.
            peak_frame=abs(np.diff(tip)).argmax()/SUB
            if abs(peak_frame-MOVES[name][3])>5:
                failures.append(name+" timing")
        for side in ("near","far"):
            b=p["boot-"+side]
            if name=="walk":
                n=duration*SUB
                idx=np.arange(n//2+1)+(n//2 if side=="near" else 0)
                drift=np.ptp(b.real[idx]+idx*240/n),np.ptp(b.imag[idx])
            elif side=="near" or name=="idle":
                drift=np.ptp(b.real),np.ptp(b.imag)
            else:
                _,_,step,lift=reference(name)
                idx=np.flatnonzero((step==step.max()) & (lift<1e-6))
                drift=np.ptp(b.real[idx]),np.ptp(b.imag[idx])
            print(f"  {side} support drift={drift[0]:.3f}/{drift[1]:.3f}px height range={b.imag.min():.2f}..{b.imag.max():.2f}")
            if max(drift)>=1:
                failures.append(name+" foot "+side)
    if failures:
        raise SystemExit("REVIEW "+", ".join(failures))
    print("PASS 6 animations")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path",nargs="?",type=Path,default=PACK/"WhiteRobeJian.json")
    parser.add_argument("--images",type=Path,default=PACK/"images")
    args=parser.parse_args()
    run(args.path,args.images)
