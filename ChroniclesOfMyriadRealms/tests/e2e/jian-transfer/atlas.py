"""Validate the published PNGs against clip.json and the exported skeleton."""

import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image

from reference import DURATIONS, FPS, MOVES, PACK
from verify import transform


def require(test, description):
    if not test:
        raise ValueError(description)


def inspect(path,skeleton=None):
    data=json.loads((path/"game/clip.json").read_text("utf-8-sig"))
    doc=json.loads((skeleton or path/"WhiteRobeJian.json").read_text("utf-8-sig"))
    require(data["fps"]==FPS and data["bodyHeight"]==256 and data["stride"]==96,"unexpected time/scale")
    clips=data["clips"]
    require(clips.keys()==MOVES.keys(),"unexpected moves")
    entries={}
    for name,row in clips.items():
        require(set(row)=={"idle","walk","attack"},"missing state for "+name)
        for state,info in row.items():
            label=name if state=="attack" else state
            require(entries.setdefault(label,info)==info,"non-shared metadata "+label)
    require(len({i["image"] for i in entries.values()})==6,"reused image")
    problems=[]
    total=0
    for name,clip in entries.items():
        count=DURATIONS[name]
        require(clip["count"]==count and clip["image"]=="jian-"+name+".png","invalid "+name)
        w,h,cols,ox,oy=[clip[k] for k in ("w","h","cols","ox","oy")]
        rows=(count+cols-1)//cols
        require(0<ox<w and 0<oy<h,"invalid origin "+name)
        with Image.open(path/"game"/clip["image"]) as image:
            require(image.mode=="RGBA" and image.size==(w*cols,h*rows),"invalid page "+name)
            atlas=np.asarray(image)
        p,_,_=transform(doc,doc["animations"]["jian-"+name],np.arange(count)/FPS)
        scale=data["stride"]/240
        # The blade tip is usually anti-aliased. Locate the closest actual
        # visible texel, independent of how the renderer crops its frame.
        tips=ox+1j*oy+scale*p["tip"].conjugate()
        hashes=set()
        margin,feet,error=[],[],[]
        for index in range(rows*cols):
            x,y=index%cols*w,index//cols*h
            frame=atlas[y:y+h,x:x+w]
            alpha=frame[...,3]
            if index>=count:
                require(not alpha.any(),name+" stray pixels in padding")
                continue
            hashes.add(hashlib.blake2b(alpha.tobytes()+frame[alpha>0].tobytes(),digest_size=16).digest())
            yy,xx=np.nonzero(alpha>0)
            require(len(xx)>0,f"blank {name}/{index}")
            margin.append(min(xx.min(),yy.min(),w-1-xx.max(),h-1-yy.max()))
            # Test the support boot, excluding the far end of the blade.
            foot="far" if name=="walk" and index<count//2 else "near"
            mid=round(ox+scale*p["boot-"+foot][index].real)
            contact=np.flatnonzero(np.any(alpha[:,mid-6:mid+10]>=128,axis=1))
            require(contact.size>0,f"no boot {name}/{index}")
            feet.append(contact[-1]+1-oy)
            z=tips[index]
            tx,ty=round(z.real),round(z.imag)
            x0,y0=max(0,tx-8),max(0,ty-8)
            ty0,tx0=np.nonzero(alpha[y0:ty+9,x0:tx+9]>=32)
            distances=np.hypot(tx0+x0+.5-z.real,ty0+y0+.5-z.imag)
            error.append(np.min(distances,initial=np.inf))
        print(f"{name} n={count} distinct={len(hashes)} min margin={min(margin)}px"
              f" foot offset={min(feet):+.2f}..{max(feet):+.2f}px"
              f" tip distance max={max(error):.2f}px@{np.argmax(error)}")
        if min(margin)<=0 or len(hashes)!=count or max(map(abs,feet))>=3 or max(error)>4:
            problems.append(name)
        total+=count
    print(f"Checked {total} frames in 6 unique clips, 4 moves sharing idle and walk.")
    require(not problems,"review "+str(problems))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path",nargs="?",type=Path,default=PACK)
    parser.add_argument("--skeleton",type=Path)
    args=parser.parse_args()
    inspect(args.path,args.skeleton)
