"""Compare matched 1440 x 840 captures with no rendered UI."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

base=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[3]/".godot/testing/d57"

def frame(name):
    with Image.open(base/(name+".png")) as pic:
        assert pic.size==(1440,840)
        return np.array(pic.convert("RGB"),dtype=np.int16)

for day,night in [("close","night"),("bridge-day","bridge-night"),("clinic-day","clinic-night")]:
    diff=abs(frame(day)-frame(night)).max(axis=-1)
    for edge,strip in zip(["top","bottom","left","right"],[diff[:3],diff[-3:],diff[:,:3],diff[:,-3:]]):
        ratio=float((strip>2).mean())
        print(day,night,edge,"changed fraction",round(ratio,4),"median max channel delta",np.median(strip))
        assert ratio>.9
    for corner in [diff[:32,:32],diff[:32,-32:],diff[-32:,:32],diff[-32:,-32:]]:
        assert np.median(corner)>2

delta=abs(frame("natural")-frame("close")).max(axis=-1)>2
y=np.where(np.any(delta,axis=1))[0]
print("UI vs hidden, changed y intervals",[(int(g[0]),int(g[-1])) for g in np.split(y,np.flatnonzero(np.diff(y)>1)+1)])
print("Changed pixels inside y=58..789",int(delta[58:790].sum()))
