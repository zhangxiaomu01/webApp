"""Check authored sword transitions by CPU skinning the raw GLB at 60 Hz."""
import sys
from pathlib import Path
import numpy as np
from glb import ROOT, read
from footing import poses

def geometry(doc,data,name,bones=()):
    nodes=doc["nodes"]
    mesh=next(n for n in nodes if n["name"]==name)
    skin=doc["skins"][mesh["skin"]]
    attrs=doc["meshes"][mesh["mesh"]]["primitives"][0]["attributes"]
    inv=data[skin["inverseBindMatrices"]].reshape(-1,4,4).transpose(0,2,1)
    p=data[attrs["POSITION"]]
    p=np.column_stack([p,np.ones(len(p))])
    j=data[attrs["JOINTS_0"]].astype(int)
    w=data[attrs["WEIGHTS_0"]]
    if bones:
        ids=[i for i,b in enumerate(skin["joints"]) if nodes[b]["name"] in bones]
        g=(w*np.isin(j,ids)).sum(axis=1)>.5
        p,j,w=p[g],j[g],w[g]
    assert len(p)>0 and "WEIGHTS_1" not in attrs
    def skin_points(frame):
        mats=frame[skin["joints"]]@inv
        return np.einsum("nk,nkij,nj->ni",w,mats[j],p)[:,:3]
    return skin_points

def measure(doc,data):
    ids={n["name"]:i for i,n in enumerate(doc["nodes"])}
    shapes={k:geometry(doc,data,k,["head"]) for k in ["FaceF","FaceM"]}
    shapes["Sword"]=geometry(doc,data,"Sword")
    for side in "LR":
        shapes["shoe"+side]=geometry(doc,data,"Body",["foot_"+side,"toe_"+side])
    shapes["hand"]=geometry(doc,data,"Body",["hand_R"])
    shapes["arm"]=geometry(doc,data,"Body",["fore_R"])
    for robe in ["RobeWhite","RobeJade"]:
        shapes[robe]=geometry(doc,data,robe,["sleeve_R"])
    catalog={}
    for clip in ["Idle","Draw","Return","Cut","Rise","Thrust","Sweep"]:
        catalog[clip]=np.array([np.array([world(i) for i in range(len(ids))]) for world in poses(doc,data,clip)])
    for a in ["Idle","Draw","Cut","Rise","Thrust","Sweep","Return"]:
        for b in ["Draw","Return","Cut","Rise","Thrust","Sweep","Idle"]:
            if a==b or (a=="Idle")!=(b=="Draw") or (a=="Return")!=(b=="Idle") or (a=="Draw" and b=="Return"):continue
            diff=abs(catalog[a][-1]-catalog[b][0])
            print(a,"to",b,"world matrix max component",round(diff.max().item(),8))
    def relative(m,base):
        return np.linalg.inv(m[ids[base]])@m[ids["Sword_R"]]
    dock=relative(catalog["Idle"][0],"sheath")
    held=relative(catalog["Cut"][0],"hand_R")
    if "sheathCover" in ids:
        def closure(m):
            return np.linalg.inv(m[ids["sheath"]])@m[ids["sheathCover"]]
        rest=closure(catalog["Idle"][0])
        for title in ["Idle","Walk","Run","Cut","Rise","Thrust","Sweep","Draw","Return"]:
            samples=catalog.get(title)
            if samples is None:
                samples=[np.array([world(i) for i in range(len(ids))]) for world in poses(doc,data,title)]
            values=np.array([np.max(abs(closure(m)-rest)) for m in samples])
            active=np.flatnonzero(values>.0001)
            print(title,"cover max matrix change",round(values.max().item(),7),"active frames",active)
            assert (len(active)>0)==(title in ["Draw","Return"])
        plum=geometry(doc,data,"RobePlum",["sleeve_R"])
        for title in ["Draw","Return"]:
            gaps=[]
            for m in catalog[title]:
                p=plum(m)
                gaps.append([np.sqrt((((p[:,None,:]-shapes[s](m))**2).sum(axis=2)).min()) for s in ["hand","arm"]])
            print(title,"plum right sleeve-palm, sleeve-forearm maximum nearest vertex distances",np.max(gaps,axis=0))
    print("translation and basis matrix comparisons in model space")
    for clip in ["Draw","Return"]:
        records=[]
        for f,m in enumerate(catalog[clip]):
            pts={k:s(m) for k,s in shapes.items()}
            sword=m[ids["Sword_R"]]
            tip=pts["Sword"][np.linalg.norm(pts["Sword"]-sword[:3,3],axis=1).argmax()]
            head=min(np.linalg.norm(pts[k]-tip,axis=1).min() for k in ["FaceF","FaceM"])
            shoe=min(np.linalg.norm(pts[k]-tip,axis=1).min() for k in ["shoeL","shoeR"])
            delta=relative(m,"sheath")-dock
            drift=np.linalg.norm(delta[:3,3])
            basis=np.max(abs(delta[:3,:3]))
            grip=relative(m,"hand_R")-held
            gap=[np.sqrt(np.min(((pts[k][:,None]-pts["hand"])**2).sum(axis=2))) for k in ["RobeWhite","RobeJade"]]
            fill=[np.sqrt(np.min(((pts[k][:,None]-pts["arm"])**2).sum(axis=2))) for k in ["RobeWhite","RobeJade","hand"]]
            records.append([drift,basis,np.linalg.norm(grip[:3,3]),np.max(abs(grip[:3,:3])),head,shoe,tip[1],*gap,*fill])
        print(clip,"frame dock_position dock_basis grip_position grip_basis tip_head tip_shoe tip_height white_hand jade_hand white_arm jade_arm hand_arm")
        for f,row in enumerate(records):
            print(f,*[f"{v:.5f}" for v in row])
        arr=np.array(records)
        stored=arr[:8] if clip=="Draw" else arr[19:]
        print(clip,"stored max position, basis",stored[:,:2].max(axis=0))
        print(clip,"minimum face/shoe/ground",arr[:,4:7].min(axis=0),"at",arr[:,4:7].argmin(axis=0))
        print(clip,"maximum sleeve-palm nearest vertex gaps",arr[:,7:9].max(axis=0),"at",arr[:,7:9].argmax(axis=0))
        print(clip,"maximum forearm to white, jade, hand nearest vertex gaps",arr[:,9:].max(axis=0),"at",arr[:,9:].argmax(axis=0))

if __name__=="__main__":
    measure(*read(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"assets/HumanRealtime/Human.glb"))
