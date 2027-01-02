"""Sample shoulder plate to upper sleeve proximity for the original R7 animation clips."""
from pathlib import Path
import sys
import numpy as np
from glb import ROOT, read
from footing import poses
from sword import geometry

doc, data = read(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"assets/HumanRealtime/Human.glb")
robes = ["RobeWhite", "RobeJade", "RobePlum"]
shapes = {(side,name):geometry(doc,data,name,["upper_"+side])
          for side in "LR" for name in ["FaceM",*robes]}

def nearest(a,b):
    sq = np.sum(a*a,axis=1)[:,None]+np.sum(b*b,axis=1)[None,:]-2*(a@b.T)
    return np.sqrt(np.clip(sq.min(axis=1),0,None))

print("R7 upper arm weighted shoulder and sleeve vertices. Min and median vertex-to-vertex separation per frame.")
print("clip frames side robe min-peak frame median-peak frame")
for clip in ["Idle","Walk","Run","Draw","Cut","Rise","Thrust","Sweep","Return"]:
    table = {(side,name):[] for side in "LR" for name in robes}
    for world in poses(doc,data,clip):
        m = np.asarray([world(i) for i in range(len(doc["nodes"]))])
        for side in "LR":
            plate = shapes[side,"FaceM"](m)
            for name in robes:
                distances = nearest(plate,shapes[side,name](m))
                table[side,name].append((distances.min(),np.median(distances)))
    for (side,name),row in table.items():
        a = np.asarray(row)
        assert np.isfinite(a).all()
        print(clip,len(row),side,name,*[f"{v.max():.6f} {v.argmax()}" for v in a.T])
print("Geometric indicators only. Excludes run-time secondary motion, screen occlusion and triangle penetration.")
