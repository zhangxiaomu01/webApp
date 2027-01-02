"""Independently recompute D57 R8/R9 render_bench aggregates from recorded files."""
from pathlib import Path
from statistics import median
from itertools import product
from collections import defaultdict
from hashlib import sha256
import argparse
import csv
import json
import math
import struct

PROJECT = Path(__file__).resolve().parents[3]
MIB = 1024**2

def read(path):
    return path.read_text(encoding="utf-8-sig")

def rows(path):
    return list(csv.DictReader(read(path).splitlines()))

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def close(actual, expected, where, tolerance=1e-6):
    assert abs(float(actual)-float(expected)) <= tolerance, (where, actual, expected)

def quantile(values, percent):
    return sorted(values)[(len(values)*percent+99)//100-1]

def atlas(path):
    n=disk=raw=0
    for file in path.glob("*.png"):
        n+=1
        disk+=file.stat().st_size
        with file.open("rb") as stream:
            head=stream.read(24)
        assert head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16]==b"IHDR"
        w,h=struct.unpack(">II",head[16:24])
        assert min(w,h)>0
        for level in range(max(w,h).bit_length()):
            raw += 4 * max(1,w>>level) * max(1,h>>level)
    return n,disk,raw

def audit(batch, project):
    manifest=json.loads(read(batch/"manifest.json"))
    assert not manifest["smoke"] and manifest["repeat"]==3 and manifest["profile"] in {"All","Default"}
    profiles=["Default","Free"] if manifest["profile"]=="All" else ["Default"]
    print("Batch",batch.name,manifest["processor"],manifest["logical_cpus"],"logical CPUs")
    for name,key in [("assets/HumanRealtime/Human.glb","glb"),(".godot/mono/temp/bin/Debug/Daqianlu.dll","dll")]:
        path=project/name
        h=manifest[key+"_sha256"]
        if path.exists():
            assert digest(path)==h.lower(), "Use the frozen R7.1 build as --project"
            if key=="glb": assert path.stat().st_size==manifest["glb_bytes"]
        print(name,h,"verified" if path.exists() else "manifest only")
    for item in rows(batch/"atlases.csv"):
        path=project/item["path"]
        n,disk,raw=atlas(path)
        assert (n,disk,raw)==tuple(int(item[k]) for k in ["count","disk_bytes","rgba8_mip_estimate_bytes"])
        print(path.name,n,"PNG disk",disk,"RGBA8 with all mips",raw,"bytes",round(raw/MIB,4),"MiB")
    modes=["bailu-motion","realtime"]
    wide=["idle_wide","walk_wide","sword_wide"]
    extra=["idle_near","run_near","run_no_swing","sword_near","outfits_near","lamp_day","lamp_dusk","lamp_night","zoom_roundtrips"]
    registry=rows(batch/"startup.csv")
    singles=rows(batch/"phases.csv")
    summaries=rows(batch/"medians.csv")
    assert len(registry)==6*len(profiles) and len(singles)==45*len(profiles) and len(summaries)==15*len(profiles)
    assert {r["id"] for r in registry}=={f"{i}-{p}-{m}" for i,p,m in product(range(1,4),profiles,modes)}
    medians={(r["profile"],r["mode"],r["phase"]):r for r in summaries}
    by_phase={(r["trial"],r["profile"],r["mode"],r["phase"]):r for r in singles}
    values=defaultdict(list)
    loads=defaultdict(list)
    totals=defaultdict(list)
    phases=defaultdict(list)
    limits=defaultdict(list)
    changes=defaultdict(list)
    zoom=defaultdict(list)
    processes=[]
    previous_end=0
    count=0
    for launch in registry:
        trial,profile,mode=[launch[k] for k in ("trial","profile","mode")]
        label="-".join([trial,profile,mode])
        path=batch/label
        assert label==launch["id"] and (path/"finished").is_file() and not read(path/"observer-error.txt").strip()
        text=read(path/"run.log")
        assert "PASS rendered benchmark" in text and not any(k in text for k in ["ERROR:","FATAL","Unhandled exception","WARNING:"])
        for file in ("bailu-v2.json","d57-look.json","d57-look-v2.json"):
            assert not any((path/"profile").rglob(file))
        data=json.loads(read(path/"report.json"))
        real=mode=="realtime"
        assert data["ok"] and not data["smoke"] and data["mode"]==("realtime" if real else "bailu")
        assert data["resolution"]=="(1440, 840)" and data["display"]=="Windows"
        assert (data["fps_cap"],data["vsync"])==((60,1) if profile=="Default" else (0,0))
        assert (data["fps_cap"],data["vsync"])==(int(launch["cap"]),int(launch["vsync"]))
        assert data["driver"]=="NVIDIA GeForce RTX 5080"
        if real: assert data["near_target"]=="(470, 470)" and data["mesh_nodes"]==12
        if not processes: print("Device",data["driver"],data["api"],data["godot"])
        assert [r["phase"] for r in data["phases"]]==wide+(extra if real else [])
        process=[{k:int(v) for k,v in r.items()} for r in rows(path/"process.csv")]
        start=int(read(path/"process-start.txt"))
        assert previous_end < start and len(process)>1
        assert all(a["unix_ms"]<b["unix_ms"] and a["cpu_ms"]<=b["cpu_ms"] for a,b in zip(process,process[1:]))
        processes.append((label,int(read(path/"process.txt")),len(process)))
        actual={"process_to_draw_ms":data["first_epoch_ms"]-start,"process_highwater_mib":max(i["peak_working_bytes"] for i in process)/MIB,
                "private_peak_mib":max(i["private_bytes"] for i in process)/MIB,"engine_to_draw_ms":data["engine_first_draw_ms"],
                "load_ready_ms":data["scene_ready_ms"],"scene_to_draw_ms":data["scene_first_draw_ms"]}
        for field,val in actual.items():close(launch[field],val,(label,field),.00501)
        loads[profile,mode].append(actual)
        frame_rows=rows(path/"frames.csv")
        assert all(int(r["index"])==j for j,r in enumerate(frame_rows))
        pos=0
        marks=[]
        for ph in data["phases"]:
            p=ph["phase"]
            key=(trial,profile,mode,p)
            assert pos==ph["start_index"] and ph["start_ms"]>=previous_end
            newpos=pos
            while newpos<len(frame_rows) and frame_rows[newpos]["phase"]==p:newpos+=1
            part=frame_rows[pos:newpos]
            pos=newpos
            assert part and len(part)==ph["frames"]
            # Integer microseconds avoid ties introduced by float timestamp arithmetic.
            dt=[round(float(r["interval_ms"])*1000) for r in part]
            t=[round(float(r["engine_tick_ms"])*1000) for r in part]
            assert min(dt)>0 and all(j-i==v for i,j,v in zip(t,t[1:],dt[1:]))
            sec=sum(dt)/1e6
            close(ph["duration_s"],sec,key)
            close(ph["end_ms"]-ph["start_ms"],sec*1e3,key,.0003)
            close(ph["end_ms"],data["first_epoch_ms"]+(t[-1]/1000-data["engine_first_draw_ms"]),key,.0005)
            previous_end=ph["end_ms"]
            summary={"frames":len(dt),"fps":len(dt)/sec,"max_ms":max(dt)/1000,"over_20ms":sum(i>20000 for i in dt),"over_33ms":sum(3*i>100000 for i in dt)}
            for q in [50,95,99]:summary[f"p{q}_ms"]=quantile(dt,q)/1000
            for r,elapsed in zip(part,dt):
                marker=int(r["look_change"])
                if marker!=-1:
                    assert p=="outfits_near" and marker==len(marks)
                    marks.append(elapsed/1000)
            if p=="outfits_near":
                records=data["changes"]
                assert len(marks)==len(records)==36
                assert [r["look"] for r in records]==[list(item) for item in product(range(2),range(2),range(3),range(3))]
                latency=[r["input_to_draw_ms"] for r in records]
                assert all(r["index"]==j and 0<latency[j]<=marks[j]+1e-6 for j,r in enumerate(records))
                changes[profile].extend(latency)
                summary.update(change_count=36,change_p50_ms=quantile(latency,50),change_p95_ms=quantile(latency,95),change_max_ms=max(latency))
            if p=="zoom_roundtrips":
                assert len(ph["zoom_ms"])==6 and 0<=sec*1000-sum(ph["zoom_ms"])<2
                zoom[profile].extend(ph["zoom_ms"])
            for field,val in summary.items():close(ph[field],val,(key,field))
            if "change_count" in summary:summary["changes"]=summary.pop("change_count")
            samples=[m for m in process if ph["start_ms"]<=m["unix_ms"]<=ph["end_ms"]]
            assert len(samples)>1
            cpu=(samples[-1]["cpu_ms"]-samples[0]["cpu_ms"])/(samples[-1]["unix_ms"]-samples[0]["unix_ms"])
            summary.update(process_samples=len(samples),cpu_cores=round(cpu,3),focus_misses=ph["focus_misses"])
            for field in ("working","private"):
                summary[field+"_peak_mib"]=round(max(r[field+"_bytes"] for r in samples)/MIB,2)
            for field,name in [("texture","texture"),("buffer","buffers"),("video","godot_video"),("engine_static","static")]:
                summary[name+"_mib"]=round(ph[field+"_peak_bytes"]/MIB,3)
            for field in ("draw_calls","primitives","objects","nodes","resources"):
                summary[field]=ph[field+"_peak"]
            for field,val in summary.items():close(by_phase[key][field],val,(key,field))
            limits[profile,mode].append((max(dt)/1000,label,p))
            values[profile,mode,p].append(dict(summary,duration=sec))
            totals[profile,mode].extend(dt)
            phases[profile,mode,p].extend(dt)
            count+=1
        assert pos==len(frame_rows)
    assert len(set(i[0] for i in processes))==len(registry) and count==len(singles)
    print("Validated",len(processes),"process reports,",sum(i[2] for i in processes),"OS samples,",count,"phases,",sum(len(x) for x in totals.values()),"intervals")
    for key in sorted(totals):
        dl=totals[key]
        fps=len(dl)*1e6/sum(dl)
        print(*key,len(dl),"frames",round(sum(dl)/1e6,3),"s, fps pooled (unmatched activities)",round(fps,3),"over 20ms",sum(t>20000 for t in dl),"over 33.33ms",sum(3*t>100000 for t in dl),"slowest",max(limits[key]))
        print("  startup medians", {field:round(median(r[field] for r in loads[key]),3) for field in loads[key][0]})
    for s,lat in changes.items():
        print(s,len(lat),"look changes input to draw pooled p50/95/max",quantile(lat,50),quantile(lat,95),max(lat),
              "median trial p50",median(r["change_p50_ms"] for r in values[s,"realtime","outfits_near"]),
              "zoom transitions min/median/max",min(zoom[s]),round(median(zoom[s]),4),max(zoom[s]))
        selection=[r for (profile,_,_),records in values.items() if profile==s for r in records]
        print(s,"p95 range",min(r["p95_ms"] for r in selection),max(r["p95_ms"] for r in selection),
              "peak p99",max(r["p99_ms"] for r in selection),"sampled focus losses",sum(r["focus_misses"] for r in selection))
    print("Profile mode phase : trial medians (3) duration_s fps p50_ms p95_ms p99_ms cpu_cores working_peak_mib private_peak_mib texture_mib godot_video_mib worst_frame_ms")
    assert len(values)==len(summaries)
    for key,records in sorted(values.items()):
        ref=medians[key]
        assert len(records)==int(ref["trials"])==3
        s={field:median(r[field] for r in records) for field in records[0]}
        s.update(focus_misses=sum(r["focus_misses"] for r in records),worst_frame_ms=max(r["max_ms"] for r in records))
        for field in set(ref)-{"profile","mode","phase","trials"}:close(ref[field],s[field],(key,field),.000501)
        print(*key,*[round(s[f],3) for f in "duration fps p50_ms p95_ms p99_ms cpu_cores working_peak_mib private_peak_mib texture_mib godot_video_mib worst_frame_ms".split()])
    print("All timed intervals pooled within each profile and mode. Columns: mode phase count p50_ms p95_ms p99_ms max_ms over_20ms")
    for (profile,mode),intervals in sorted(totals.items()):
        sets={"all_measured":intervals}
        sets.update({p:part for (pr,m,p),part in phases.items() if pr==profile and m==mode})
        for key,part in sets.items():
            print("pooled",profile,mode,key,len(part),*(quantile(part,q)/1000 for q in [50,95,99]),max(part)/1000,sum(t>20000 for t in part))
    print("PASS raw frame timing, process intervals, phase tables and trial medians. Renderer counters and input timestamps originate from the engine report.")

if __name__=="__main__":
    opts=argparse.ArgumentParser(description=__doc__)
    opts.add_argument("batch",type=Path)
    opts.add_argument("--project",type=Path,default=PROJECT)
    args=opts.parse_args()
    audit(args.batch,args.project)

