"""Read only the original game captures. Report scene and avatar changes separately."""
import argparse
from pathlib import Path
from hashlib import sha256
import numpy as np
from PIL import Image

REQUIRED="day close male pony jade plain sunset night run cut rise thrust sweep wardrobe".split()
DIRECTIONS="side diagonal rear-angle back rear-left left diagonal-left".split()
OUTFITS="plum sachet plum-male plum-back plum-side sachet-male controls".split()
LIGHT="bridge-day bridge-dusk bridge-night eaves clinic-day clinic-night bamboo lamp outing shade behind entry natural lantern".split()
DETAIL="herb-pair herb-male male-white male-long female-pony male-profile male-back".split()
ROOT=Path(__file__).resolve().parents[3]


def check(condition,msg):
    if not condition:
        raise ValueError(msg)


def inspect(path):
    shots={}
    sums=set()
    print("Source",path)
    views=DIRECTIONS if (path/"details.png").exists() else []
    extras=OUTFITS if (path/"plum.png").exists() else []
    lights=LIGHT if (path/"bridge-day.png").exists() else []
    detail=DETAIL if (path/"male-white.png").exists() else []
    for name in REQUIRED+views+extras+lights+detail:
        file=path/(name+".png")
        digest=sha256(file.read_bytes()).hexdigest()
        with Image.open(file) as frame:
            check(frame.size==(1440,840),f"size {name} {frame.size}")
            im=np.asarray(frame.convert("RGB"))
        other={"outing":"day","female-pony":"pony"}.get(name)
        alias=other and np.array_equal(im,shots[other])
        if alias:print(name,"repeats",other,"(same look, stop, time and zoom)")
        check(im.std()>5 and (alias or digest not in sums),"flat or unexpected duplicate frame "+name)
        shots[name]=im
        sums.add(digest)
        print(f"{name} {digest}")
    if views:
        print("details",sha256((path/"details.png").read_bytes()).hexdigest())
    base=shots["close"].astype(int)
    for name in ["male","pony","jade","plain","run","cut","rise","thrust","sweep"]+views+extras[:-1]:
        diff=np.abs(base-shots[name]).max(axis=2)>3
        y,x=np.nonzero(diff)
        check(len(x)>0,"unchanged "+name)
        changed=int(diff[255:510,490:950].sum())
        print(f"{name} changed pixels={len(x)} bounds x={x.min()}..{x.max()} y={y.min()}..{y.max()} outside review zone={len(x)-changed}")
        check(changed>0,"no visible avatar change "+name)
    # The probe windows are deliberately fixed for comparison across versions.
    # The screenshots must also be read visually before judging material quality.
    for name in ["close","sunset","night"]+[j for j in lights if j not in ["lamp","outing","natural"]]:
        im=shots[name]
        areas={"bun":im[307:319,714:726],"fringe":im[333:344,708:732],
               "face":im[352:363,711:730],"robe":im[425:441,704:715],
               "stone":im[423:453,805:835]}
        print(name,"RGB medians",[(k,np.median(v,axis=(0,1)).astype(int).tolist()) for k,v in areas.items()])
    if lights:
        for label in ["close","night","bridge-day","bridge-night","eaves","entry","clinic-day","clinic-night","behind"]:
            rgb=shots[label]@np.array([.2126,.7152,.0722])
            print(label,"median weighted RGB samples (hair face robe)",
                  [round(float(np.median(v)),2) for v in (rgb[333:344,708:732],rgb[352:363,711:730],rgb[425:441,704:715])])
    if detail:
        for a,b in [("close","male-long"),("female-pony","male-white")]:
            diff=np.max(abs(shots[a].astype(int)-shots[b]),axis=2)>3
            y,x=np.nonzero(diff)
            print(a,b,"isolated gender variation",len(y),"pixels","bounds",x.min(),x.max(),y.min(),y.max(),
                  "face",diff[340:365,700:740].sum(),"shoulders",diff[365:384,688:752].sum(),"hem",diff[415:470,670:770].sum())
    print(f"PASS {len(shots)} frames, {len(sums)} distinct. Difference boxes and colour samples require visual review.")


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("path",nargs="?",type=Path,default=ROOT/".godot/testing/d57")
    inspect(arg.parse_args().path)
