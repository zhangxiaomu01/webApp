"""Read-only Spine JSON audit for the right-facing WhiteRobe motion study.

No Spine runtime, renderer, game assembly or generated animation code is used.
Use --baseline for the original study. Pass the motion snapshot(s) for D42.
"""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

PROJECT = Path(__file__).resolve().parents[3]
SPINE = PROJECT / "assets/SpineProject"
BASE = SPINE / "WhiteRobeLayers/WhiteRobeLayers.json"
FPS = 30
SUB = 4
WEAPONS = ("jian", "great", "spear")
STATES = ("idle", "walk", "attack")
OLD = {"03-jian":"jian","04-greatsword":"great","05-spear":"spear"}


def check(test, reason):
    if not test:
        raise ValueError(reason)


def angle(degrees):
    return np.exp(1j*np.deg2rad(degrees))


def key_value(keys, field, t):
    if not keys:
        return 0
    times = [k.get("time",0) for k in keys]
    check(all(k.get("curve") in (None,"stepped") for k in keys), "non-linear keys require different sampling")
    check(np.all(np.diff(times)>=0), "unordered key times")
    out=np.interp(t, times, [k.get(field,0) for k in keys], left=0)
    for a,b in zip(keys,keys[1:]):
        if a.get("curve")=="stepped":
            out[(t>=a.get("time",0)) & (t<b["time"])]=a.get(field,0)
    return out


def poses(doc, anim, t):
    """2D rigid transforms represented by complex translation and unit rotation."""
    positions, axes = {}, {}
    for bone in doc["bones"]:
        name = bone["name"]
        parent = bone.get("parent")
        check(parent is None or parent in positions, f"unordered hierarchy {name}")
        check(bone.get("scaleX",1)==bone.get("scaleY",1)==1 and
              not any(k in bone for k in ("shearX","shearY","inherit")), "non-rigid bone "+name)
        tracks = anim.get("bones",{}).get(name,{})
        check(set(tracks)<= {"rotate","translate"}, "unsupported timeline "+name)
        xy = tracks.get("translate")
        q = bone.get("x",0)+1j*bone.get("y",0)+key_value(xy,"x",t)+1j*key_value(xy,"y",t)
        a = angle(bone.get("rotation",0)+key_value(tracks.get("rotate"),"value",t))
        parent_axis = axes.get(parent,np.ones(t.shape,complex))
        positions[name] = positions.get(parent,0)+parent_axis*q
        axes[name] = parent_axis*a
        check(np.isfinite(positions[name]).all() and np.isfinite(axes[name]).all(), "invalid joint "+name)
    return positions, axes


def mesh_points(att, positions, axes):
    count = len(att["uvs"])//2
    stream = att["vertices"]
    check(len(stream)>count*2, "expected weighted mesh")
    vertices = np.zeros((len(positions),count),dtype=complex)
    cursor = 0
    for i in range(count):
        n = int(stream[cursor])
        cursor += 1
        total = 0
        for _ in range(n):
            bone,x,y,w = stream[cursor:cursor+4]
            cursor += 4
            check(0<=bone<positions.shape[1] and 0<=w<=1, "bad mesh influence")
            total += w
            vertices[:,i] += w*(positions[:,int(bone)]+axes[:,int(bone)]*(x+1j*y))
        check(abs(total-1)<=.001,"weights not normalised")
    check(len(stream)==cursor,"mesh vertex count")
    return vertices


def geometry(skins, pos, axis):
    """Compare every triangle to bind pose, including both garment skins."""
    p, r = np.column_stack(list(pos.values())), np.column_stack(list(axis.values()))
    worst = (1., "-", 0)
    high, inverted = 1., 0
    meshes = {}
    for skin in skins:
        for slot, items in skin["attachments"].items():
            for key, a in items.items():
                if a.get("type")!="mesh":
                    continue
                points = mesh_points(a,p,r)
                i,j,k = np.asarray(a["triangles"],int).reshape(-1,3).T
                area = ((points[:,j]-points[:,i]).conj()*(points[:,k]-points[:,i])).imag
                check(np.all(np.abs(area[0])>1e-6),"zero-area bind triangle")
                ratio = area[1:]/area[0]
                inverted += np.count_nonzero(ratio<=0)
                high = max(high, float(np.max(ratio)))
                m = np.unravel_index(np.argmin(ratio),ratio.shape)
                worst = min(worst,(float(ratio[m]),skin["name"]+"/"+slot,int(m[0])/SUB))
                meshes[(slot,key)] = (points[1:],a)
    return meshes, inverted, worst, high


@lru_cache(None)
def pixels(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGBA"))[...,3]>=128


def region_points(info, mask, step=1):
    y,x = np.nonzero(mask[::step,::step])
    uv = ((step*x+.5-mask.shape[1]/2)*info.get("scaleX",1)
        + 1j*(mask.shape[0]/2-step*y-.5)*info.get("scaleY",1))
    return info.get("x",0)+1j*info.get("y",0)+uv*angle(info.get("rotation",0))


def region_hit(info, mask, local):
    uv = (local-info.get("x",0)-1j*info.get("y",0))/angle(info.get("rotation",0))
    col = np.floor(mask.shape[1]/2+uv.real/info.get("scaleX",1)).astype(int)
    row = np.floor(mask.shape[0]/2-uv.imag/info.get("scaleY",1)).astype(int)
    valid = (row>=0)&(col>=0)&(col<mask.shape[1])&(row<mask.shape[0])
    found = np.zeros_like(valid)
    found[valid] = mask[row[valid],col[valid]]
    return found


def attachment_order(doc, anim, weapon):
    slots = {slot["name"]: slot for slot in doc["slots"]}
    order = list(slots)
    check("drawOrder" not in anim and "draworder" not in anim,"moving draw order needs temporal check")
    expected = {"far-palm":None,"back-palm":None,"support-hand":None,"sword-hand":None,
                "finger-lock":None,"main-hand":None,"other-hand":None,"grip-base":None,
                "held":weapon,"sheathed":None}
    if weapon=="jian":
        expected.update({"grip-base":"RightPalm","sword-hand":"RightWrap","other-hand":"open"})
        layers = [("grip-base","sword-hand","weapon")]
    elif weapon:
        expected.update({"far-palm":"LeftPalm","finger-lock":"LeftWrap",
                         "back-palm":"RightPalm","support-hand":"RightWrap"})
        if weapon=="spear" and any("LeftWrapSpear" in s["attachments"].get("finger-lock",{}) for s in doc["skins"]):
            expected.update({"finger-lock":"LeftWrapSpear","support-hand":"RightWrapSpear"})
        layers = [("far-palm","finger-lock","weapon"),
                  ("back-palm","support-hand","support-grip")]
    else:
        expected.update({"sheathed":"jian","other-hand":"open","main-hand":"open"})
        layers = []
    for name, target in expected.items():
        keys = anim.get("slots",{}).get(name,{}).get("attachment",[])
        values = [x.get("name") for x in keys]
        if not keys or keys[0].get("time",0)>0:
            values.append(slots[name].get("attachment"))
        check(all(v==target for v in values), f"{name} expected {target}, got {values}")
    for palm, wrap, anchor in layers:
        check(order.index(palm)<order.index("held")<order.index(wrap)<order.index("sleeve-near"),
              "wrong depth "+wrap)
        check(slots[palm]["bone"]==slots[wrap]["bone"]==anchor and slots["held"]["bone"] in ("shaft","weapon"),
              "wrong hand parent "+wrap)
    return layers


def covered_by_mesh(points, mesh, mask):
    vertices,att=mesh
    verts=vertices[::SUB]
    uv=np.asarray(att["uvs"]).reshape(-1,2)
    covered=np.zeros(points.shape,bool)
    for tri in np.asarray(att["triangles"],int).reshape(-1,3):
        a,b,c=verts[:,tri].T
        limit=np.abs(points-a[:,None])<=np.maximum(abs(b-a),abs(c-a))[:,None]
        it,ip=np.nonzero(limit & ~covered)
        if not len(it):
            continue
        e1,e2=(b-a)[it],(c-a)[it]
        q=points[it,ip]-a[it]
        area=(e1.conj()*e2).imag
        s=(q.conj()*e2).imag/area
        t=(e1.conj()*q).imag/area
        valid=(s>=0)&(t>=0)&(s+t<=1)
        if not valid.any():
            continue
        u,v,w=uv[tri]
        sample=u+s[valid,None]*(v-u)+t[valid,None]*(w-u)
        x,y=np.minimum((sample*mask.shape[::-1]).astype(int),np.array(mask.shape[::-1])-1).T
        covered[it[valid],ip[valid]]=mask[y,x]
    return covered


def weapon_details(weapon, layers, attach, images, pos, axis, meshes, strict):
    """Measure alpha overlaps in local weapon coordinates. Projection is not 3D collision."""
    item = attach["held"][weapon]
    mask = pixels(images/(item.get("path",weapon)+".png"))
    hand_hits, blocked = [], []
    shaft="shaft" if "shaft" in pos else "weapon"
    spacing=abs(pos["weapon"]-pos["support-grip"])
    for palm, wrap, anchor in layers:
        offset = (pos[anchor]-pos[shaft])/axis[shaft]
        check(region_hit(item,mask,offset).all(),"missing shaft at "+anchor)
        if anchor=="support-grip" and shaft=="shaft":
            print(f"  spacing={spacing.min():.3f}..{spacing.max():.3f} shaft_support={-offset.real.min():.3f}..{-offset.real.max():.3f} off_axis={max(abs(offset.imag)):.5f}")
            check(np.max(abs(offset+(112 if weapon=="spear" else 68)))<.01,"support hand slipped on shaft")
            if weapon=="spear" and np.ptp(spacing)>.01:
                check(abs(spacing.min()-86)<.01 and abs(spacing.max()-118)<.01,"unexpected slide extent")
        parts = []
        for slot in (palm,wrap):
            key = next(iter(attach[slot]))
            if weapon=="spear" and key+"Spear" in attach[slot]:
                key+="Spear"
            att=attach[slot][key]
            points = region_points(att, pixels(images/(att.get("path",key)+".png")),step=3)
            parts.append(int(region_hit(item,mask,points+offset[0]).sum()))
        check(min(parts)>0,"palm/fingers miss handle at "+anchor)
        hand_hits.append(str(round(float(abs(offset[0])),2)))
        # Near sleeve is the uppermost visible slot over both finger wraps.
        # Sample at integer frames, with the same coverage rule on each hand.
        samples=points[::max(1,len(points)//750)]
        hand=pos[anchor][::SUB,None]+axis[anchor][::SUB,None]*samples
        occluded=covered_by_mesh(hand,meshes["sleeve-near","sleeve"],pixels(images/"sleeve.png"))
        if wrap=="finger-lock":
            shoulder=attach["shoulder-near"]["upper"]
            local=(hand-pos["arm-near"][::SUB,None])/axis["arm-near"][::SUB,None]
            occluded |= region_hit(shoulder,pixels(images/"upper.png"),local)
        overlap=occluded.mean(axis=1)*100
        # On the 480x300 hand projections, all visible fingers lie to the
        # right of x=140. Include the back of the hand as a conservative ROI.
        boundary=att.get("x",0)+(140-att["width"]/2)*att.get("scaleX",1)
        outer=samples.real>=boundary
        fingers=occluded[:,outer].mean(axis=1)*100
        if strict:
            check(not np.any(fingers),f"fingers under sleeve at {np.argmax(fingers)}")
            if wrap!="finger-lock":
                check(min(overlap)>0,"near wrist lost contact with sleeve")
        affected=samples.real[occluded.any(axis=0)]
        last=f"{max(affected)/att['scaleX']+240:.2f}" if len(affected) else "none"
        blocked.append(f"{key}={min(overlap):.1f}..{max(overlap):.1f}%@{np.argmax(overlap)} "
                       f"hand_zone={max(fingers):.1f}%@{np.argmax(fingers)} xmax={last}")
        if wrap!="finger-lock":
            # Inner areas of painted finger pads on RightWrap, separate from the palm.
            ref = [(148,181,195,217),(191,227,205,234),(242,279,207,237),
                   (305,333,207,233),(309,328,65,88)]
            basis=[]
            lengths=[]
            for x0,x1,y0,y1 in ref:
                yy,xx=np.mgrid[y0:y1:4,x0:x1:4]
                visible=pixels(images/(att.get("path",key)+".png"))[yy,xx]
                q=(xx[visible]+.5-240)*att["scaleX"]+1j*(150-yy[visible]-.5)*att["scaleY"]
                basis.extend(q); lengths.append(len(q))
            palm=pos[anchor][::SUB,None]+axis[anchor][::SUB,None]*basis
            hide=covered_by_mesh(palm,meshes["sleeve-near","sleeve"],pixels(images/"sleeve.png"))
            by_pad=[h.mean(axis=1)*100 for h in np.split(hide,np.cumsum(lengths)[:-1],axis=1) if h.shape[1]]
            blocked.append("pads="+",".join(f"{max(h):.0f}%@{np.argmax(h)}" for h in by_pad))
            if strict:
                check(len(by_pad)==5 and not any(np.any(h) for h in by_pad),"finger pad obscured")
            if weapon=="great" and len(pos[anchor])==64*SUB+1:
                # The contour near the first pad was the last affected area.
                # At frames 34..40 test every opaque texel of the contested strip.
                yy,xx=np.nonzero(pixels(images/(att.get("path",key)+".png")))
                band=(xx>=140)&(xx<=175)
                local=(xx[band]+.5-240)*att["scaleX"]+1j*(150-yy[band]-.5)*att["scaleY"]
                region=slice(34*SUB,40*SUB+1)
                sample=pos[anchor][region,None]+axis[anchor][region,None]*local
                vertices,desc=meshes["sleeve-near","sleeve"]
                blocked_pixels=covered_by_mesh(sample,(np.repeat(vertices[region],SUB,axis=0),desc),pixels(images/"sleeve.png"))
                worst=int(blocked_pixels.sum(axis=1).max())
                blocked.append(f"pad_edge_max_texels={worst}")
                if strict:
                    check(not worst,"greatsword finger edge obscured")
    # Sample every 3rd pixel of the weapon at every timeline quarter-frame.
    head = attach["face"]["head"]
    head_mask = pixels(images/(head.get("path","head")+".png"))
    points = region_points(item,mask,step=3)
    overlap = []
    for i in range(0,len(pos["weapon"]),20):
        batch = slice(i,i+20)
        local = (pos[shaft][batch,None]+points*axis[shaft][batch,None]-pos["head"][batch,None])/axis["head"][batch,None]
        hits = region_hit(head,head_mask,local)
        overlap.extend(hits.sum(axis=1)*9*item.get("scaleX",1)*item.get("scaleY",1))
    tip = (pos["tip"]-pos[shaft])/axis[shaft]
    edge = np.max(region_points(item,mask).real)
    return (f"grips={','.join(hand_hits)} tip_dx={edge-tip[0].real:+.2f} "
            f"head_overlap_px2={max(overlap):.1f}@{np.argmax(overlap)/SUB:g} "
            f"wrap_under_near_sleeve {' '.join(blocked)}")


def analyse(doc, path, images, old, strict):
    bones = {b["name"]:b for b in doc["bones"]}
    anims = doc["animations"]
    if not old:
        required = {w+"-"+s for w in WEAPONS for s in STATES}
        check(required<=set(anims),f"missing clips {required-set(anims)}")
    print(f"Snapshot {path.name}  {len(bones)} bones  {len(doc['slots'])} slots  {len(anims)} clips")
    print("Arm and leg lengths",*[bones[n+"-near"].get("length") for n in ("arm","forearm","thigh","shin")])
    setup = poses(doc,{},np.zeros(1))
    attach = next(s for s in doc["skins"] if s["name"]=="default")["attachments"]
    entries = {}
    for name, anim in sorted(anims.items()):
        weapon = OLD.get(name) if old else name.split("-")[0]
        keys = [key for tracks in anim["bones"].values() for timeline in tracks.values() for key in timeline]
        total = round(max(k.get("time",0) for k in keys)*FPS)
        t = np.arange(total*SUB+1)/(FPS*SUB)
        pos, axis = poses(doc,anim,t)
        layers = attachment_order(doc,anim,weapon)
        combined = [{k:np.r_[pre[k],part[k]] for k in part} for pre,part in zip(setup,(pos,axis))]
        meshes, flips, worst, high = geometry(doc["skins"],*combined)
        loop, joint = max((abs(v[-1]-v[0]),k) for k,v in pos.items())
        loop_rot, rot_joint = max((abs(np.angle(v[-1]/v[0],deg=True)),k) for k,v in axis.items())
        print(f"{name} n={total} loop={loop:.4f}px/{loop_rot:.4f}deg({rot_joint}) "
              f"flips={flips} min_area={worst[0]:.3f} {worst[1]}@{worst[2]:g} max_area={high:.3f}")
        gap = []
        for side in ("near","far"):
            limb = "forearm-"+side
            wrist = pos[limb]+bones[limb]["length"]*axis[limb]
            if weapon in ("great","spear"):
                target = (pos["support-grip"]+(-27-5j)*axis["weapon"] if side=="near"
                          else pos["main-grip"]+(-28-8j)*axis["weapon"])
            elif side=="near":
                target = pos["main-grip"]+((-27-5j)*axis["weapon"] if weapon else 0)
            else:
                target = pos["free-hand"]
            err = abs(target-wrist)
            if strict:
                check(err.max()<1,"wrist deviates by a full project pixel at "+name)
            gap.append(f"{side}={err.max():.3f}@{np.argmax(err)/SUB:g}")
        print("  wrist",*gap)
        if weapon:
            print(" ",weapon_details(weapon,layers,attach,images,pos,axis,meshes,strict))
        if strict:
            check(not flips and loop<.01 and loop_rot<.01,"flip or open clip on "+name)
        if not old and not name.endswith("-walk"):
            for side in ("near","far"):
                b=pos["boot-"+side]
                planted=np.abs(b.imag-37)<.1
                spans=[a for a in np.split(np.flatnonzero(planted),np.flatnonzero(np.diff(np.flatnonzero(planted))>1)+1) if len(a)]
                drift=max((np.ptp(b.real[s]) for s in spans),default=0)
                tilt=np.angle(axis["boot-"+side][planted],deg=True)
                print(f"  {side} planted x_span={drift:.3f} boot_tilt_span={np.ptp(tilt):.3f}deg")
        if name.endswith("-walk"):
            if not old:
                check(total==28,"wrong walk cycle duration")
            for side in ("near","far"):
                b = pos["boot-"+side]
                # Select the lowest contiguous half-cycle, with wrap at the seam.
                n = len(b)-1
                windows = (np.arange(n)[:,None]+np.arange(n//2+1))%n
                idx = windows[np.argmin(b.imag[windows].mean(axis=1))] if old else np.arange(n//2+1)+(n//2 if side=="near" else 0)
                stride=240*bones["thigh-"+side]["length"]/139
                raw = b.real[idx]
                fixed = raw+stride*np.arange(len(idx))/n
                if strict:
                    check(np.ptp(fixed)<1 and np.ptp(b.imag[idx])<1,"stance slips on "+name)
                print(f"  {side} stance={idx[0]/SUB:g}..{(idx[0]+n//2)/SUB:g} "
                      f"boot_y={b.imag.min():.2f}..{b.imag.max():.2f} inferred_stride={2*(raw[0]-raw[-1]):.2f} "
                      f"x_span@{stride:g}={np.ptp(fixed):.3f} y_span={np.ptp(b.imag[idx]):.3f}")
        entries[name]=(pos,axis)
    if not old:
        for w in WEAPONS:
            for a,b in (("idle","attack"),("attack","idle"),("idle","walk"),("walk","idle")):
                first=entries[w+"-"+a]
                other=entries[w+"-"+b]
                jump, joint=max((abs(v[-1]-other[0][k][0]),k) for k,v in first[0].items())
                rot=max(abs(np.angle(v[-1]/other[1][k][0],deg=True)) for k,v in first[1].items())
                if strict:
                    check(jump<.01 and rot<.01,f"boundary discontinuity on {w} {a}->{b}")
                print(f"{w} {a}->{b} {jump:.3f}px {joint} {rot:.2f}deg")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--baseline",action="store_true")
    args.add_argument("--strict",action="store_true",help="gate motion against the reviewed D42 sample")
    args.add_argument("--images",type=Path)
    args.add_argument("files",nargs="*",type=Path)
    opts = args.parse_args()
    for path in opts.files or [BASE if opts.baseline else SPINE/"WhiteRobeMotion/WhiteRobeMotion.json"]:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
        images = opts.images or path.parent/"images"
        check(images.is_dir(),"supply --images path for a readback or variant")
        analyse(doc,path,images,opts.baseline,opts.strict)


if __name__=="__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        sys.exit("FAIL "+str(exc))
