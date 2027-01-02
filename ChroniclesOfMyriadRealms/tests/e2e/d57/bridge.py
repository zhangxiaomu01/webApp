"""Measure the R7 blue-green robe stopping at the bridge. Assumes 1440x840 --realtime-run."""
import sys
from hashlib import sha256
from pathlib import Path
import numpy as np
from PIL import Image

base = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[3]/".godot/testing/d57/run"
print("frame last_coloured_y pixels_below_412 pixels_x730_754_y413_431 SHA256")
empty, missing = [], []
for i in range(375,430):
    file = base/f"{i:04d}.png"
    with Image.open(file) as img:
        assert img.size == (1440,840)
        a = np.array(img.crop((675,380,755,465)).convert("RGB"), dtype=np.int16)
    y,x = np.where((a[:,:,1]-a[:,:,0]>20) & (a[:,:,2]-a[:,:,0]>20))
    y+=380
    x+=675
    count = np.sum(y>=413)
    window = np.sum((x>=730)&(y>=413)&(y<432))
    print(i, max(y,default=-1), count, window, sha256(file.read_bytes()).hexdigest())
    if not window:empty.append(i)
    if not count:missing.append(i)
print("Window empty on",len(empty),"frames. First",empty[:1],"last",empty[-1:])
print("No robe colour at y >= 413 on",len(missing),"frames. First",missing[:1],"last",missing[-1:])
print("Review in context. Rail posts partially obscure the hem.")

# The fixed projection raises the actor onto the ramp. Measure the full
# projected colour span, independent of the earlier cut-off row.
if len(sys.argv)>2:
    before=Path(sys.argv[2])
    print("frame old_y_range span area new_y_range span area")
    def span(file):
        with Image.open(file) as img:
            a=np.array(img.crop((692,320,752,465)).convert("RGB"),dtype=np.int16)
        hits=((a[:,:,1]-a[:,:,0]>20) & (a[:,:,2]-a[:,:,0]>20)).sum(axis=1)
        # Exclude sparse blue glints between planks and through the railing.
        y=np.flatnonzero(hits>=6)
        return min(y)+320,max(y)+320,np.ptp(y)+1,hits[y].sum()
    for i in range(375,430):
        file=f"{i:04d}.png"
        print(i,*span(before/file),*span(base/file))
