"""Read actual Godot frames. Ignore antialiased seams when testing colour independence."""
from itertools import combinations
from pathlib import Path
import json, sys
from PIL import Image
import numpy as np

root=Path("docs/pm/week-01")
captures=root/"tints"
result={"pairs":[]}
pair=json.loads((captures/"pair.js").read_text(encoding="utf8").splitlines()[0].split("=",1)[1].rstrip(";"))
run=Path(sys.argv[1])
seed=json.loads((run/"audit1.json").read_text(encoding="utf8"))["1702"]
ref=json.loads(Path("docs/qa/d67/r1/final/audit1.json").read_text(encoding="utf8"))["alternate"]
def pixels(p):
    return np.array(Image.open(p).convert("RGBA"),dtype=np.int16)
def diff(x,y):
    return np.abs(x-y).max(axis=-1)
def count(d):
    return int((d>12).sum())
def frame(i,h,s,k):
    return pixels(captures/"pictures"/f"{i}-{h}-{s}-{k}.png")

for i in range(3):
    for k in range(2):
        d={(h,s):frame(i,h,s,k) for h in range(6) for s in range(5)}
        base=d[0,0]
        if i:
            slot=[19,47][i-1]
            p=pair[i-1]
            assert ref[str(slot)]==[p["Person"],p["Code"]]
            assert seed[str(slot)]==[p["Hair"],p["Skin"]]
            assert diff(base,pixels(root/"crowd"/"images"/f"p1-{slot}-{k}.png")).max()<=1
        assert base.shape==(462,280,4)
        assert all(np.array_equal(base[:,:,3],v[:,:,3]) for v in d.values())
        hair=[(count(diff(d[h,0],d[j,0])),h,j) for h,j in combinations(range(6),2)]
        skin=[(count(diff(d[0,s],d[0,j])),s,j) for s,j in combinations(range(5),2)]
        # No pixel may change outside the union of the two individual controls.
        for (h,s),pic in d.items():
            keep=(diff(d[h,0],base)==0)&(diff(d[0,s],base)==0)
            assert not np.any(diff(pic,base)[keep]>1)
        result["pairs"].append(dict(person=i,back=k,minHair=min(hair),minSkin=min(skin),exact=len(set(a.tobytes() for a in d.values()))))
result["back"]={}
for name,parts in [("original",[(0,0),(0,0)]),("auto",[seed["19"],seed["47"]]),("hairOnly",[(3,0),(4,0)]),("skinOnly",[(0,0),(0,3)])]:
    a,b=[frame(j+1,*v,1) for j,v in enumerate(parts)]
    val=diff(a,b)
    result["back"][name]=dict(over12=count(val),exact=int((val!=0).sum()))
assert result["back"]["original"]["over12"]==0 and result["back"]["auto"]["over12"]>0
print(json.dumps(result))
(run/"photos.json").write_text(json.dumps(result,indent=1)+"\n",encoding="utf8")

