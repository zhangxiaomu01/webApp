"""Summarise a D57 soak directory. Use --live to inspect an active run."""
import argparse
import csv
import json
import re
from pathlib import Path
from statistics import median
from hashlib import sha256


def describe(items, field, unit=1):
    values = [float(e[field]) / unit for e in items]
    if values:
        print(f"  {field} {'MiB ' if unit > 1 else ''}first={values[0]:.2f} "
              f"min={min(values):.2f} max={max(values):.2f} last={values[-1]:.2f}")


def report(root, live):
    read = lambda name: (root / name).read_text(encoding="utf-8-sig")
    m = json.loads(read("manifest.json"))
    print(root.name, m["utc"], m["mode"], "requested", m["requested_seconds"], "seconds")
    for name, digest in m["inputs"].items():
        print(Path(name).name, digest)
    issues = []
    events = []
    with (root / "events.jsonl").open(encoding="utf-8-sig") as stream:
        for line in stream:
            if live and not line.endswith("\n"):
                break
            e = json.loads(line)
            e.pop("recent", None)
            events.append(e)
    if not events:
        raise SystemExit("No heartbeat yet")
    last = events[-1]
    proc = list(csv.DictReader(read("process.csv").splitlines()))
    if live and proc and None in proc[-1].values():
        proc.pop()
    if any(int(row["pid"]) != m["process"] for row in events + proc):
        issues.append("mixed process IDs")
    wall = last["wall_ms"] / 1000
    elapsed = last["frame"]/60 if m["mode"] == "fast" else wall
    if not live:
        if not (root / "exit.json").exists() or json.loads(read("exit.json"))["code"] != 0:
            issues.append("missing or abnormal process exit")
        if last["kind"] != "end" or elapsed < m["requested_seconds"]:
            issues.append("incomplete duration")
    goal=last.get("look_count",16)
    if last["cycle"] >= 32 and (last["combos"],last["pairs"]) != (goal,32):
        issues.append("incomplete coverage")
    delta = max(abs(e["clock_delta"]) for e in events)
    if m["mode"] != "render" and delta > 0.0001:
        issues.append("clock drift")
    if events[0]["kind"] != "start" or any(e["kind"]=="first-error" for e in events):
        issues.append("bad startup or assertion failure")
    print(f"events={len(events)} frames={last['frame']} wall={wall:.3f}s "
          f"cycles={last['cycle']} looks={last['combos']}/{goal} attacks={last['pairs']}/32")
    print("counts", last["counts"])
    if "strength_sets" in last:
        print("independent sway settings",last["strength_sets"],"/ 27")
        if last["cycle"] >=27 and last["strength_sets"]!=27:
            issues.append("incomplete sway settings")
    if m["mode"]=="paced":
        offsets=[e["frame"]*1000/60-e["wall_ms"] for e in events]
        print(f"paced timeline minus wall ms at heartbeats min={min(offsets):.3f} "
              f"max={max(offsets):.3f} final={offsets[-1]:.3f}")
    if "draws" in last:
        print("draw/return starts", last["draws"],last["returns"])
        if not live and last["draws"] and (last["draws"]!=last["returns"] or last["draws"]!=last["cycle"]):
            issues.append("incomplete sword transitions")
    if m["mode"]=="render":
        drawn=last["drawn"]-events[0]["drawn"]
        print("Graphics",last["display"],last["adapter"],"drawn frames",drawn)
        describe(events,"calls")
        describe(events,"triangles_and_primitives")
        if not live and (drawn<=0 or max(e["calls"] for e in events)<=0):
            issues.append("no recorded rendering activity")
        for key in ("frame_ms","switch_window_ms"):
            windows=[e[key] for e in events if e[key]]
            if windows:
                total=sum(e["count"] for e in windows)
                print(key,"samples",total,
                      f"median window p95={median(e['p95'] for e in windows):.3f}",
                      f"largest window p95={max(e['p95'] for e in windows):.3f}",
                      f"longest frame={max(e['max'] for e in windows):.3f}")
            elif not live:
                issues.append("missing "+key+" samples")
        if not live:
            for name in ("start.png","finish.png"):
                path=root/name
                if not path.is_file():
                    issues.append("no "+name)
                    continue
                pic=path.read_bytes()
                if not pic.startswith(b"\x89PNG\r\n\x1a\n"):issues.append("invalid "+name)
                print(name,sha256(pic).hexdigest(),"dimensions",int.from_bytes(pic[16:20],"big"),int.from_bytes(pic[20:24],"big"))
    print(f"clock={last['clock']:.6f}s", "variable step" if m["mode"]=="render" else f"max abs drift={delta:.8f}s")
    for key in ("objects","nodes","orphans"):
        describe(events,key)
    for key in ("native_bytes","render_bytes"):
        describe(events,key,1048576)
    print(f"process sample count={len(proc)} including startup")
    for key in ("private_bytes","working_set_bytes"):
        describe(proc,key,1048576)
    for key in ("cpu_s","handles"):
        describe(proc,key)
    steady = [row for row in proc if float(row["elapsed_s"]) >= 600]
    if len(steady) >= 6 and wall >= 1800 and float(steady[-1]["elapsed_s"]) >= wall-2*m["interval"]:
        n = len(steady)//5
        print("Change in median MiB, final vs initial fifth after 10 min warmup")
        for key in ("private_bytes","working_set_bytes"):
            early = median(float(r[key]) for r in steady[:n])
            late = median(float(r[key]) for r in steady[-n:])
            print(f"  {key} {(late-early)/1048576:+.2f}")
    else:
        print("No long-duration trend estimate")
    for name in ("first-error.json", "watchdog.txt"):
        if (root / name).exists():
            issues.append(name)
    log = read("engine.log")
    for name in ("engine.log","stdout.log","stderr.log"):
        if (root / name).exists() and (not live or name=="engine.log"):
            error = re.search(r"^.*(?:SCRIPT ERROR|ERROR:|Unhandled exception|Fatal error).*",read(name),re.M)
            if error:
                issues.append(name+" "+error.group(0))
    if not live and "PASS D57 soak finished" not in log:
        issues.append("no engine completion marker")
    if issues:
        raise SystemExit("; ".join(issues))
    print("IN PROGRESS" if live else "Completed requested interval without detected errors")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--live", action="store_true")
    args = p.parse_args()
    report(args.root, args.live)
