"""Read the 30 Hz real-input sequence and report cuts and repeated frames."""
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from PIL import Image

base = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[3]/".godot/testing/d57/run"
events = [15,67,121,*range(150,158),223,241,268,314,330,384]
count=430
chapters=[0,106,211,311,419,525,630,730,838]
movie=base.name=="movie"
if base.name=="wardrobe":
    count=450
    events=[25,45,68,85,105,110,116,122,128,142,160,190,196,214,240,250,260,290,310,320,340,365,400,406,420]
if base.name=="travel":
    count=510
    events=[1,30,60,84,121,141,176,206,219,238,252,285,312,342,348,354,360,366,372,402,412,445,480,493,509]
if movie:
    count=chapters[-1]
    events=[start+t for start in chapters[:-1] for t in [1,6,8,10,32,38,42,45,48]]
files = sorted(base.glob("*.png"))
assert [p.name for p in files] == [f"{i:04}.png" for i in range(count)]
print("Source",base)
check=sha256()
seen={}
same=[]
diff=[]
for i,path in enumerate(files):
    digest=sha256(path.read_bytes()).digest()
    check.update(digest)
    if digest in seen:
        same.append((i,seen[digest]))
    seen[digest]=i
    with Image.open(path) as im:
        assert im.size==(1440,840)
        frame=np.array(im.crop((500,175,940,640) if movie else (570,260,870,510)).convert("RGB"),dtype=np.int16)
    if i:diff.append((float(np.mean(np.abs(frame-prev))),i))
    prev=frame
    if i in events or not movie and 268<=i<=277:
        print(i,digest.hex(),"mean absolute RGB step",round(diff[-1][0],2))
print(len(files),"images. SHA256 over concatenated binary digests",check.hexdigest())
print("Repeated whole frames",same[:30],"total",len(same))
print("Largest motion ROI changes including moving background",
      [(i,round(v,2)) for v,i in sorted(diff,reverse=True)[:15]])
if movie:
    for index,(a,b) in enumerate(zip(chapters,chapters[1:])):
        points=[a+38,a+48,a+48+[36,35,30,38][index%4],b-6]
        print("Chapter",a,"to",b-1)
        for stage,x,y in zip(["draw","strike","return"],points,points[1:]):
            best,at=max((v,f) for v,f in diff if x<=f<y)
            print(stage,"whole-ROI peak",round(best,2),"at",at)
