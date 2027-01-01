"""Read only the portable game pack. Coordinates and alpha are checked at exported scale."""
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image
from audit import SPINE, WEAPONS, STATES, check


def independent_export():
    directory=SPINE/"WhiteRobeMotion"/"game"
    config=json.loads((directory/"clip.json").read_text(encoding="utf-8-sig"))
    check(config["fps"]==30 and config["bodyHeight"]==256 and config["stride"]==96,"unexpected game scale")
    total=0
    for weapon,duration in zip(WEAPONS,(48,64,52)):
        for action,count in zip(STATES,(72,28,duration)):
            clip=config["clips"][weapon][action]
            name=weapon+"-"+action
            check(clip["count"]==count and clip["image"]==name+".png","wrong clip "+name)
            w,h,cols,ox,oy=[clip[k] for k in ("w","h","cols","ox","oy")]
            rows=(count+cols-1)//cols
            with Image.open(directory/clip["image"]) as image:
                check(image.size==(cols*w,rows*h),name+" dimensions")
                atlas=np.asarray(image.convert("RGBA"))
            margin,feet,hashes=[],[],set()
            for index in range(rows*cols):
                x=(index%cols)*w
                y=(index//cols)*h
                frame=atlas[y:y+h,x:x+w]
                a=frame[...,3]
                if index>=count:
                    check(not a.any(),name+" extra data after clip")
                    continue
                check(a.max()>=128,f"{name} blank frame {index}")
                digest=hashlib.blake2b(frame[a>0].tobytes()+a.tobytes(),digest_size=16).digest()
                hashes.add(digest)
                yy,xx=np.nonzero(a>0)
                margin.append(min(xx.min(),yy.min(),w-1-xx.max(),h-1-yy.max()))
                near_ground=a[:,round(ox-70):round(ox+70)]>=128
                feet.append(int(np.nonzero(near_ground)[0].max())+1-oy)
                total+=1
            print(f"{name} frames={count} distinct={len(hashes)} clear_margin={min(margin)}px "
                  f"sole_offset={min(feet):+.2f}..{max(feet):+.2f}px")
            check(min(margin)>0,name+" touches border")
            check(len(hashes)==count,name+" duplicate image")
            check(max(map(abs,feet))<3,name+" ground alignment")
    print(f"Checked {total} frames with declared page sizes, margins and origin alignment")


if __name__=="__main__":
    independent_export()
