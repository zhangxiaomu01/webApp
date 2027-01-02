"""Evaluate actual shoe vertices in the Run GLB using a 3.06-unit stride."""
import sys
from pathlib import Path
import numpy as np
from glb import ROOT, read

def transform(t, q, s):
    x,y,z,w=q/np.linalg.norm(q)
    m=np.eye(4)
    m[:3,:3]=np.array([
        [1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
        [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
        [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])*s
    m[:3,3]=t
    return m

def poses(doc,data,name):
    nodes=doc["nodes"]
    parent={child:i for i,n in enumerate(nodes) for child in n.get("children",[])}
    run=next(a for a in doc["animations"] if a["name"]==name)
    count=max(len(data[s["input"]]) for s in run["samplers"])
    params={}
    for c in run["channels"]:
        jnt=c["target"]["node"]
        prop=c["target"]["path"]
        sampler=run["samplers"][c["sampler"]]
        times=data[sampler["input"]].ravel()
        values=data[sampler["output"]]
        assert sampler.get("interpolation","LINEAR") in ("STEP","LINEAR") and times[0]==0
        if len(times)==2 and np.allclose(values[0],values[-1],atol=1e-6):
            values=np.repeat(values[:1],count,axis=0)
        else:
            assert np.allclose(times,np.arange(count)/60)
        params[jnt,prop]=values
    for f in range(count):
        mats={}
        def world(i):
            if i not in mats:
                def v(prop,d):
                    return params[i,prop][f] if (i,prop) in params else nodes[i].get(prop,d)
                m=transform(v("translation",[0]*3),np.array(v("rotation",[0,0,0,1])),v("scale",[1]*3))
                mats[i]=world(parent[i])@m if i in parent else m
            return mats[i]
        yield world

def positions(doc,data):
    nodes=doc["nodes"]
    body=next(n for n in nodes if n["name"]=="Body")
    skin=doc["skins"][body["skin"]]
    attrs=doc["meshes"][body["mesh"]]["primitives"][0]["attributes"]
    inv=data[skin["inverseBindMatrices"]].reshape(-1,4,4).transpose(0,2,1)
    p=data[attrs["POSITION"]]
    p=np.column_stack([p,np.ones(len(p))])
    j=data[attrs["JOINTS_0"]].astype(int)
    w=data[attrs["WEIGHTS_0"]]
    groups={}
    for side in ["R","L"]:
        ids=[i for i,b in enumerate(skin["joints"]) if nodes[b]["name"] in ("foot_"+side,"toe_"+side)]
        groups[side]=((w*np.isin(j,ids)).sum(axis=1)>.5)
    result={side:[] for side in groups}
    for f,world in enumerate(poses(doc,data,"Run")):
        final=np.stack([world(k) for k in skin["joints"]])@inv
        for side,g in groups.items():
            deformed=np.einsum("nk,nkij,nj->ni",w[g],final[j[g]],p[g])
            deformed[:,2]+=f*3.06/36
            result[side].append(deformed[:,:3])
    return {side:np.array(samples) for side,samples in result.items()}

if __name__=="__main__":
    feet=positions(*read(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"assets/HumanRealtime/Human.glb"))
    air=np.ones(36,dtype=bool)
    for side,foot in feet.items():
        h=foot[:-1,:,1].min(axis=1)
        air &= h>.001
        contact=foot[:14] if side=="R" else foot[18:32]
        print(side,"minimum heights",h.round(4))
        print(side,"shoe vertices",foot.shape[1])
        # The heel lifts before toe-off. Only test a contact patch over the
        # frames in which those same vertices remain near ground level.
        for eps in [.001,.01]:
            on=contact[:,:,1]<eps
            shared=on[1:] & on[:-1]
            slip=np.abs(np.diff(contact[:,:,2],axis=0))*18.75
            print(side,"contact threshold",eps,"overlapping vertex counts",shared.sum(axis=1))
            print(side,"stride-axis slip per frame (world pixels)",np.round(np.where(shared,slip,0).max(axis=1),4))
    print("both shoes above 0.001",np.flatnonzero(air))
