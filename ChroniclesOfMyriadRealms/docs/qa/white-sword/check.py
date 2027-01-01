"""Read-only reference and atlas checks. Requires Pillow and NumPy."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image


PROJECT = Path(__file__).resolve().parents[3]
REF = PROJECT / "Ref/wuxia-xianxia-free-pack"
FRAMES = PROJECT / "docs/pm/week-01/white-sword/frames"
WIDTH, HEIGHT, COLS, ROWS = 576, 448, 6, 4
ORIGIN = (244, 396)
FPS, COUNT = 32, 264
SECTIONS = (("idle", 0, 40), ("walk", 40, 136), ("draw", 136, 176),
            ("slash", 176, 212), ("return", 212, 264))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bbox(mask):
    y = np.flatnonzero(mask.any(axis=1))
    x = np.flatnonzero(mask.any(axis=0))
    require(len(x) and len(y), "empty foreground")
    return tuple(map(int, (x[0], y[0], x[-1], y[-1])))


def shape_delta(a, b, dx=0):
    """Symmetric difference / union. Optional relative translation without wrapping."""
    size = int(a.sum() + b.sum())
    if abs(dx) >= a.shape[1]:
        return 1.
    if dx < 0:
        return shape_delta(b, a, -dx)
    if dx:
        a, b = a[:, dx:], b[:, :-dx]
    common = int(np.count_nonzero(a & b))
    return (size - 2*common) / (size - common)


def reference():
    files = sorted(REF.glob("*.png"))
    require(len(files) == 20, "expected twenty reference sheets")
    scene = (REF / "character.tscn").read_text(encoding="utf-8-sig")
    player = (REF / "player.gd").read_text(encoding="utf-8-sig")
    speed = re.search(r'"name": &"run_left",\s*"speed": ([0-9.]+)', scene)
    movement = re.search(r'move_speed: float = ([0-9.]+)', player)
    require(speed and movement, "reference speed not found")
    rate = float(speed[1])
    require(all(f"region = Rect2({i*64}, 512, 64, 64)" in scene for i in range(6)),
            "unexpected reference region")
    print(f"Reference run_left: {rate:g} fps, 6 frames, {6/rate:.3f}s; player {movement[1]} px/s")
    bottoms, tops, spans, changes = [], [], [], []
    for path in files:
        with Image.open(path) as image:
            require(image.size == (384, 832) and image.mode == "RGBA", path.name)
            row = np.asarray(image)[512:576].reshape(64, 6, 64, 4).swapaxes(0, 1)
        masks = row[..., 3] >= 128
        coords = [bbox(mask) for mask in masks]
        bottom = [rect[3] for rect in coords]
        bottoms.append(bottom)
        tops.append([rect[1] for rect in coords])
        spans.append([int(np.ptp(np.flatnonzero(m[y-2:y+1].any(axis=0)))) + 1
                      for m, y in zip(masks, bottom)])
        delta = [shape_delta(masks[i], masks[(i+1) % 6]) for i in range(6)]
        changes.append(delta)
        distinct = len({np.where(f[..., 3:] > 0, f, 0).tobytes() for f in row})
        print(path.stem[:3], "bottom", *bottom, "unique", distinct,
              "delta %", *(f"{d*100:.1f}" for d in delta))
    print("Lowest opaque y histogram", dict(Counter(y for row in bottoms for y in row)))
    print("Median height", np.median(np.subtract(bottoms, tops)+1))
    print("Median top y", np.median(tops, axis=0))
    print("Median width across bottom 3 rows", np.median(spans, axis=0))
    print("Mean shape change %, including wrap", np.round(np.mean(changes, axis=0)*100, 1))


def stats(values):
    a = np.asarray(values)
    return " / ".join(f"{v:.3f}" for v in np.percentile(a, [0, 50, 95, 100]))


def peak(values, first=0, limit=5):
    indices = np.argsort(-np.asarray(values), kind="stable")[:limit]
    return "  ".join(f"{first+i}->{first+i+1} {values[i]:.3f}" for i in indices)


def intervals(active):
    """First and last active sample, inclusive."""
    indices = np.flatnonzero(active)
    if len(indices):
        for span in np.split(indices, np.flatnonzero(np.diff(indices)>1)+1):
            yield int(span[0]), int(span[-1])


def inspect_sockets(data, root, masks):
    require(len(data) == COUNT, "socket count mismatch")
    feet = np.array([sample["feet"] for sample in data], dtype=float)
    grip = np.array([sample["sword"] for sample in data], dtype=float)
    angle = np.array([sample["radians"] for sample in data], dtype=float)
    require(feet.shape == (COUNT, 4) and grip.shape == (COUNT, 2)
            and angle.shape == (COUNT,), "socket layout mismatch")
    require(all(np.isfinite(values).all() for values in (feet, grip, angle)), "nonfinite socket value")
    feet = feet.reshape(COUNT, 2, 2)
    print("Foot reset at seam, local px", (feet[0]-feet[-1]).reshape(-1))
    feet[:, :, 0] += root[:, None]
    for j in range(2):
        foot = feet[:, j]
        stance = np.abs(foot[:, 1]) <= .005
        for a, b in intervals(stance):
            xs = foot[a:b+1, 0]
            print(f"  Foot {j+1} grounded {a}..{b}, world x {xs[0]:.3f} to {xs[-1]:.3f}, span {np.ptp(xs):.3f}")
        print(f"  Foot {j+1} airborne", list(intervals(~stance)))
    print("Frames with no grounded foot", np.flatnonzero((feet[:,:,1] < -.005).all(axis=1)).tolist())
    # Test the actual atlas as well as the metadata. Independent of the drawing code.
    ox, oy = ORIGIN
    paired = []
    for i in range(COUNT):
        runs = list(intervals(masks[i][oy-1]))
        if len(runs)==2:
            paired.append((i, *[round((x0+x1)*.5-ox+float(root[i]), 3) for x0,x1 in runs]))
    print("Sole centres at y=395, world px (frame, left, right)",
          [s for s in paired if s[0] in (0, 136, 186, 190, 195, 200, 205, 210, 215, 263)])
    stance_pixels = np.asarray([s[1:] for s in paired if 186 <= s[0] <= 215])
    print("Sole centre spans in px during stance 186..215", len(stance_pixels), "frames",
          np.ptp(stance_pixels, axis=0) if len(stance_pixels) else "none")
    speed = np.linalg.norm(np.diff(grip, axis=0), axis=1)
    spin = np.abs(np.diff(np.unwrap(angle))) * 180 / np.pi
    print("Grip step px", peak(speed), "rotation degrees", peak(spin))
    # Geometry from blade() in figure.js when the sword is fully drawn.
    tip = grip + 98*np.column_stack([np.cos(angle), np.sin(angle)])
    for name, a, b in (("slash",176,212), ("return",212,232)):
        dist = np.linalg.norm(np.diff(tip[a:b], axis=0), axis=1)
        print(f"{name} local blade tip step px", peak(dist, a, 3))
        print(f"{name} rotation deg", peak(spin[a:b-1], a, 3))
    uncovered = []
    for i, (mask, handle) in enumerate(zip(masks, grip)):
        x, y = np.rint(handle).astype(int) + (ox, oy)
        require(0 <= x < WIDTH and 0 <= y < HEIGHT, f"grip outside tile on frame {i}")
        if not mask[max(0, y-3):y+4, max(0, x-3):x+4].any():
            uncovered.append(i)
    print("Hilt socket without nearby opaque pixels", uncovered)


def inspect_frames(folder):
    meta = json.loads((folder / "clip.json").read_text(encoding="utf-8-sig"))
    expected = dict(fps=FPS, count=COUNT, width=WIDTH, height=HEIGHT, cols=COLS, rows=ROWS,
                    origin=list(ORIGIN), sections=[list(section) for section in SECTIONS])
    for key, value in expected.items():
        require(meta.get(key)==value, f"unexpected metadata for {key}")
    root = meta["root"]
    require(isinstance(root, list) and len(root) == COUNT, "invalid root length")
    require(all(type(v) in (int, float) and math.isfinite(v) for v in root), "invalid root value")
    print("clip metadata", {k: v for k, v in meta.items() if k != "root" and len(str(v)) < 300})
    pages = [folder / f"atlas-{i:02d}.png" for i in range(COUNT//(ROWS*COLS))]
    actual = set(folder.glob("atlas-*.png"))
    require(actual == set(pages), f"missing or extra pages {actual.symmetric_difference(pages)}")
    masks, bounds, feet, colour = [], [], [], []
    keys = defaultdict(list)
    prev = None
    for page in pages:
        with Image.open(page) as image:
            require(image.size == (WIDTH*COLS, HEIGHT*ROWS), f"wrong dimensions on {page.name}")
            require("A" in image.getbands() or "transparency" in image.info, f"missing alpha on {page.name}")
            atlas = np.asarray(image.convert("RGBA"))
        for local in range(ROWS*COLS):
            index = len(masks)
            y, x = (local//COLS)*HEIGHT, (local%COLS)*WIDTH
            f = atlas[y:y+HEIGHT, x:x+WIDTH].copy()
            alpha = f[..., 3]
            require(alpha.max() >= 128, f"no opaque subject in frame {index}")
            f[alpha == 0] = 0
            keys[hashlib.blake2b(f.tobytes(), digest_size=16).digest()].append(index)
            bounds.append(bbox(alpha > 0))
            mask = alpha >= 128
            masks.append(mask)
            # Lower envelope near the expected foot anchor. Long hems may obscure shoes.
            ox, oy = ORIGIN
            contact = np.flatnonzero(mask[oy-50:oy+30, ox-110:ox+111].any(axis=1))
            require(len(contact) > 0, f"no subject near feet in frame {index}")
            feet.append(int(contact[-1])-50)
            # Premultiply to discount RGB changes in nearly transparent pixels.
            premul = f.astype(np.int16)
            premul[..., :3] = (f[..., :3].astype(np.uint16)*alpha[..., None])//255
            if prev is not None:
                union = np.count_nonzero(mask | masks[-2])
                colour.append(float(np.abs(premul-prev).sum())/(4*255*union))
            prev = premul
    require(len(masks) == COUNT, "frame count mismatch")
    repeated = [group for group in keys.values() if len(group) > 1]
    print(f"{len(pages)} pages, {len(masks)} readable frames, {len(keys)} distinct visible images")
    print("Duplicate groups", repeated)
    left, top, right, bottom = np.asarray(bounds).T
    margins = np.column_stack((left, top, WIDTH-1-right, HEIGHT-1-bottom))
    print("Minimum clear margin L/T/R/B px", margins.min(axis=0), "at", margins.argmin(axis=0))
    print("Touching borders", np.flatnonzero(margins.min(axis=1)==0).tolist())
    root = np.asarray(root, dtype=float)
    dx = np.diff(root)
    delta = [shape_delta(a, b) for a, b in zip(masks, masks[1:])]
    world = [shape_delta(a, b, round(move)) for a, b, move in zip(masks, masks[1:], dx)]
    print(f"Clip {COUNT/FPS:g}s. Stats show min / median / p95 / max. Indices zero-based.")
    print("Root step px", stats(dx), "absolute peaks", peak(np.abs(dx)))
    print("Shape delta", stats(delta), "peaks", peak(delta))
    print("Shape delta with root", stats(world), "peaks", peak(world))
    print("Colour delta", stats(colour), "peaks", peak(colour))
    print("Near-foot y minus 396", stats(feet), "largest jumps", peak(np.abs(np.diff(feet))))
    for name, start, end in SECTIONS:
        values = delta[start:end-1]
        print(f"{name} [{start},{end}) {(end-start)/FPS:g}s",
              f"root {root[start]:.2f} to {root[end-1]:.2f}",
              "foot y offset", stats(feet[start:end]), "shape delta", stats(values),
              "peaks", peak(values, start, 2))
        if start:
            print(f"  Entry {start-1}->{start} shape {delta[start-1]:.4f}",
                  f"colour {colour[start-1]:.4f} root step {dx[start-1]:.2f}px")
    print(f"Last to first shape {shape_delta(masks[-1], masks[0]):.4f}",
          f"root reset {root[0]-root[-1]:.2f}px")
    for name, start, end in SECTIONS:
        print(f"Single-section {name} end to start shape {shape_delta(masks[end-1],masks[start]):.4f}")
    walk = masks[40:136]
    sampled = [shape_delta(a,b) for a,b in zip(walk, walk[4:])]
    print("Walk shape change at reference interval (125ms)", stats(sampled))
    periods = {lag: float(np.mean([shape_delta(a,b) for a,b in zip(walk, walk[lag:])]))
               for lag in range(10, 39)}
    print("Walk lags, smallest mean shape change", sorted(periods.items(), key=lambda p:p[1])[:4])
    print(f"Walk lag 24: {periods[24]:.4f}")
    inspect_sockets(meta["sockets"], root, masks)
    # Motion peaks and repeated frames can be deliberate holds or cycles.
    # Review them in context before considering the clip approved.


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", action="store_true", help="analyse only reference sheets")
    args = parser.parse_args()
    try:
        reference() if args.reference else inspect_frames(FRAMES)
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"FAILED: {error}")
