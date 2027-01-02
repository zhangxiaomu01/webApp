"""Report a completed independent D65 headless run from its log directory."""
import argparse
import csv
import json
from pathlib import Path
from statistics import median


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def distribution(rows, key):
    scale = 1024**2 if key.endswith("_bytes") else 1
    values = [int(row[key])/scale for row in rows]
    n = len(values)
    # Drop the first 10% to exclude startup, and the last sample to omit teardown.
    body = values[n//10:-1]
    q = len(body)
    if q < 4:
        raise ValueError("Insufficient data for a trend. Repeat with more cycles.")
    quarters = [round(median(body[q*i//4:q*(i+1)//4]), 3) for i in range(4)]
    return dict(medians=quarters, low=round(min(body), 3), high=round(max(body), 3),
                peak_full=round(max(values), 3))


def report(path):
    run = json.loads((path / "manifest.json").read_text(encoding="utf-8-sig"))
    if run["code"] or run["process_id"] != run["engine_id"] or "D65 SOAK PASS" not in (
            path / "stdout.log").read_text(encoding="utf-8-sig"):
        raise ValueError("Failed run or mismatched process ID")
    game = read_csv(path / "timeline.csv")
    os = read_csv(path / "private.csv")
    if len(game) != run["cycles"] + 1:
        raise ValueError("Incomplete cycles")
    counts = {key:sorted(set(int(row[key]) for row in game)) for key in
              ("nodes", "skeletons", "bones", "meshes", "orphan_nodes")}
    if any(len(v) != 1 for v in counts.values()) or counts["orphan_nodes"] != [0]:
        raise ValueError(f"Unstable scene counts {counts}")
    last = game[-1]
    result = dict(glb=run["model"], cycles=run["cycles"], elapsed_ms=run["elapsed_ms"],
                  frames=int(last["frame"]), switches=int(last["switches"]),
                  simulated_active_s=float(last["clock"]), scene_counts=counts,
                  game_samples=len(game), process_samples=len(os))
    for rows, keys in ((game, ["static_bytes","objects"]), (os, ["private_bytes","working_bytes","handles"])):
        for key in keys:
            result[key.replace("_bytes", "_MiB")] = distribution(rows, key)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    print(json.dumps(report(parser.parse_args().run_dir), indent=2))

