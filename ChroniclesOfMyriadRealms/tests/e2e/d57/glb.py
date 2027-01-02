"""Read the shipped GLB directly. No Blender, Godot importer or asset generator."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import re
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
TYPES = {5120:"i1",5121:"u1",5122:"<i2",5123:"<u2",5125:"<u4",5126:"<f4"}
WIDTH = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}


def check(ok,message):
    if not ok:
        raise ValueError(message)


def read(path):
    data=path.read_bytes()
    print(path.name,len(data),"bytes SHA256",sha256(data).hexdigest())
    magic,version,size,count,fmt=struct.unpack_from("<4sIII4s",data)
    check((magic,version,size,fmt)==(b"glTF",2,len(data),b"JSON"),"GLB header")
    doc=json.loads(data[20:20+count])
    n,kind=struct.unpack_from("<I4s",data,20+count)
    binary=data[28+count:]
    check(kind==b"BIN\x00" and n==len(binary) and len(doc["buffers"])==1,"embedded binary")
    check(0<=len(binary)-doc["buffers"][0]["byteLength"]<=3,"binary size")
    for v in doc["bufferViews"]:
        check(v.get("buffer",0)==0 and 0<=v.get("byteOffset",0)<=n-v["byteLength"],"buffer view")
    arrays=[]
    for i,a in enumerate(doc["accessors"]):
        check("sparse" not in a,"sparse accessor requires decoding")
        v=doc["bufferViews"][a["bufferView"]]
        fmt=np.dtype(TYPES[a["componentType"]])
        off=a.get("byteOffset",0)
        width=WIDTH[a["type"]]
        count=a["count"]
        stride=v.get("byteStride",width*fmt.itemsize)
        check(count>0 and off+(count-1)*stride+width*fmt.itemsize<=v["byteLength"],f"accessor {i} bounds")
        arr=np.ndarray((count,width),fmt,binary,v.get("byteOffset",0)+off,(stride,fmt.itemsize))
        if a.get("normalized"):
            arr=np.maximum(-1,arr.astype(float)/np.iinfo(fmt).max)
        check(np.isfinite(arr).all(),f"accessor {i} non-finite")
        arrays.append(arr)
    return doc,arrays


def inspect(path,contract=True,looks=False,detail=False):
    doc,arr=read(path)
    nodes=doc["nodes"]
    skins=doc["skins"]
    skeletons={tuple(s["joints"]) for s in skins}
    print("nodes",len(nodes),"skin tables",len(skins),"unique joint sets",len({frozenset(s) for s in skeletons}))
    parent={}
    for i,node in enumerate(nodes):
        for c in node.get("children",[]):
            check(c not in parent and 0<=c<len(nodes),"invalid parent")
            parent[c]=i
    names=[x.get("name",str(i)) for i,x in enumerate(nodes)]
    required={"FaceF","FaceM","HairLong","HairPony","Body","RobeWhite","RobeJade","Pendant","Sword","Scabbard"}
    if looks:
        required.update(["Sachet","RobePlum"])
        check("sheathCover" in names and names[parent[names.index("sheathCover")]]=="sheath","sheath cover parent")
    meshes={names[i] for i,o in enumerate(nodes) if "mesh" in o}
    if contract:
        check(required<=meshes,f"missing D57 meshes {required-meshes}")
        check(len({frozenset(s) for s in skeletons})==1,"unexpected separate skeletons")
    for skin in skins:
        js=skin["joints"]
        check(len(js)==len(set(js)) and min(js)>=0 and max(js)<len(nodes),"invalid joint indices")
        if "inverseBindMatrices" in skin:
            m=arr[skin["inverseBindMatrices"]].reshape(-1,4,4)
            check(len(m)==len(js) and np.min(abs(np.linalg.det(m)))>1e-10,"invalid inverse binds")
    motion_nodes={j for js in skeletons for j in js if re.search(r"hair|hem|jade|tassel|belt|pendant|sash|tail|sleeve|sheathCover",names[j],re.I)}
    weighted=set()
    triangles=0
    for i,node in enumerate(nodes):
        if "mesh" not in node:
            continue
        parts=doc["meshes"][node["mesh"]]["primitives"]
        bones=set()
        count=0
        for p in parts:
            attrs=p["attributes"]
            pos=arr[attrs["POSITION"]]
            count+=len(pos)
            if contract and names[i] in required:
                check("skin" in node and "COLOR_0" in attrs,"skin or vertex colours missing "+names[i])
            if detail and names[i].startswith(("Robe","Hair")):
                check("TEXCOORD_0" in attrs, names[i]+" missing rest-space UV")
                uv=arr[attrs["TEXCOORD_0"]]
                x,y,z=pos.T
                rest=np.column_stack([x+.75*z,y+.15*x+.2*z])
                error=np.max(np.abs(rest-uv))
                print(names[i],"UV count",len(uv),"max rest position error",float(error))
                check(len(uv)==len(pos) and error<1e-5,names[i]+" UV mismatch")
            check(p.get("mode",4)==4,"non-triangle geometry")
            if "indices" in p:
                ix=arr[p["indices"]]
                check(ix.max()<len(pos) and ix.min()>=0 and len(ix)%3==0,"triangle index")
                triangles+=len(ix)//3
            else:
                triangles+=len(pos)//3
            if "skin" not in node:
                continue
            joints=np.array(skins[node["skin"]]["joints"])
            total=np.zeros(len(pos))
            for wt in sorted(k for k in attrs if k.startswith("WEIGHTS_")):
                w=arr[attrs[wt]]
                j=arr[attrs[wt.replace("WEIGHTS_","JOINTS_")]]
                check(len(w)==len(pos) and j.shape==w.shape and w.min()>=0 and j.max()<len(joints),names[i]+" influence")
                total+=w.sum(axis=1)
                bones.update(int(k) for k in joints[np.unique(j[w>1e-6])])
            check(np.max(abs(total-1))<.005,f"{names[i]} vertex weight sums {total.min()}..{total.max()}")
        weighted.update(bones)
        if detail and names[i]=="FaceM":
            attachments=sorted(names[b] for b in bones)
            print("Male shoulder and face bone set",attachments)
            check({"head","chest","upper_L","upper_R"}<=set(attachments),"male shoulder bindings")
        if looks:
            ask={"Sachet":{"pendant","tassel"},"Scabbard":{"sheath","sheathCover"},
                 "RobePlum":{"sleeve_L","sleeve_R","frontHem_L","backHem_R"}}
            check(ask.get(names[i],set())<={names[b] for b in bones},names[i]+" missing required influences")
        print(f"{names[i]} verts={count} surfaces={len(parts)} joints={len(bones)} secondary={sorted(names[j] for j in bones & motion_nodes)}")
    check(triangles>0 and weighted,"expected skinned geometry")
    print("triangles",triangles,"weighted joints",len(weighted),"unweighted follow candidates",sorted(names[j] for j in motion_nodes-weighted))
    seen=set()
    motion_sets={}
    for clip in doc.get("animations",[]):
        name=clip.get("name","")
        check(name and name not in seen,"duplicate/unnamed animation")
        seen.add(name)
        moving=set()
        end=0
        worst=(0.0,"-")
        samples=set()
        for c in clip["channels"]:
            key=c["target"]
            j=key["node"]
            mode=key["path"]
            sampler=clip["samplers"][c["sampler"]]
            times=arr[sampler["input"]].ravel()
            check(len(times) and times[0]>=0 and (np.diff(times)>0).all(),name+" key times")
            end=max(end,float(times[-1]))
            samples.add(len(times))
            values=arr[sampler["output"]]
            if sampler.get("interpolation")=="CUBICSPLINE":
                values=values[1::3]
            if mode=="weights":
                continue
            check(len(values)==len(times),name+" key count")
            if mode=="rotation":
                check(np.max(abs(np.linalg.norm(values,axis=1)-1))<.002,name+" quaternion")
                values=values*np.where(values@values[0]<0,-1,1)[:,None]
            if np.max(np.ptp(values,axis=0))>1e-5:
                moving.add(j)
            worst=max(worst,(float(np.linalg.norm(values[-1]-values[0])),names[j]+"/"+mode))
        print(f"clip {name} {end:.4f}s samples={min(samples)}..{max(samples)} moving={len(moving)}"
              f" end_delta={worst[0]:.6f} at {worst[1]} secondary={sorted(names[j] for j in moving & motion_nodes)}")
        motion_sets[name]=moving
    if contract:
        expected={"Idle","Walk","Cut","Rise","Thrust","Sweep"}
        if looks:expected.update(["Draw","Return","Run"])
        check(expected<=seen,f"missing D57 actions {expected-seen}")
        for a in expected:
            check(motion_sets[a] & weighted,a+" has no weighted motion")
        required_bones={"hairTip_L","hairTip_C","hairTip_R","pendant","tassel","beltTip",
                        "frontHem_L","frontHem_R","backHem_L","backHem_R","Sword_R"}
        missing=required_bones-{names[j] for j in weighted}
        check(not missing,f"unweighted or missing parts {missing}")
    print("PASS binary structure and finite skin data. Appearance and in-game motion require separate checks.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path",nargs="?",type=Path,default=ROOT/"assets/HumanRealtime/Human.glb")
    parser.add_argument("--generic",action="store_true",help="only inspect structure, e.g. on a previous round")
    parser.add_argument("--looks",action="store_true",help="require R5 wardrobe and sheath cover")
    parser.add_argument("--detail",action="store_true",help="require R7 shoulder and UV data")
    args=parser.parse_args()
    inspect(args.path,not args.generic,args.looks or args.detail,args.detail)
