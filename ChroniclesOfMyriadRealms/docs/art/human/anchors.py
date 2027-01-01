"""Reproduce the V3 human body atlas rectangles without altering source pixels."""
import argparse
import json
from itertools import combinations
from pathlib import Path

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[2] / "assets" / "human"
ROWS = {
    "face": 5, "hair": 6, "locks": 5,
    "eyes": 6, "brows": 6, "mouth": 6,
    "torso": 5, "skirt": 5, "upperarm": 4, "forearm": 4,
    "thigh": 3, "calf": 3, "boot": 3, "hand": 3,
}
FRONT_SIDE = {"eyes", "brows", "mouth"}


def span(profile, count):
    """Find the emptiest gutter near every nominal grid boundary."""
    length = len(profile)
    bounds = [0]
    radius = int(length / count * .28)
    for k in range(1, count):
        target = k * length / count
        lo = max(0, int(target) - radius)
        hi = lo + radius * 2
        penalty = np.abs(np.arange(lo, hi) - target) / length
        bounds.append(lo + int(np.argmin(profile[lo:hi] + penalty)))
    return bounds + [length]


def tight_rect(alpha, left, top, right, bottom):
    cell = alpha[top:bottom, left:right]
    rows = np.flatnonzero(cell.sum(axis=1) > 2)
    cols = np.flatnonzero(cell.sum(axis=0) > 2)
    if not len(rows) or not len(cols):
        raise ValueError(f"Empty cell at {left}, {top}")
    x = left + max(0, int(cols[0]) - 2)
    y = top + max(0, int(rows[0]) - 2)
    w = min(right, left + int(cols[-1]) + 3) - x
    h = min(bottom, top + int(rows[-1]) + 3) - y
    return (x, y, w, h)


def pair(a, b):
    y = min(a[1], b[1])
    return (a[0], y, b[0] + b[2] - a[0], max(a[1]+a[3], b[1]+b[3]) - y)


def boxes(name, alpha):
    ys = span(alpha.sum(axis=1), ROWS[name])
    frames = []
    for top, bottom in zip(ys, ys[1:]):
        xs = span(alpha[top:bottom].sum(axis=0), 2 if name == "mouth" else 3)
        row = [tight_rect(alpha, l, top, r, bottom) for l, r in zip(xs, xs[1:])]
        if name in ("eyes", "brows"):
            row = [pair(row[0], row[1]), row[2]]
        if name in FRONT_SIDE:
            row.append(row[0])  # Back of head never draws a face. Pad the stride.
        frames.extend(row)
    return frames


def validate(name, alpha, frames):
    unique = set(frames)
    expected = ROWS[name] * (2 if name in FRONT_SIDE else 3)
    if len(frames) != 3 * ROWS[name] or len(unique) != expected:
        raise ValueError(f"{name}: wrong number of frames")
    height, width = alpha.shape
    covered = 0
    for x, y, w, h in unique:
        if not (0 <= x < x+w <= width and 0 <= y < y+h <= height):
            raise ValueError(f"{name}: frame out of bounds")
        area = int(alpha[y:y+h, x:x+w].sum())
        if not area:
            raise ValueError(f"{name}: blank frame")
        covered += area
    for (x, y, w, h), (u, v, a, b) in combinations(unique, 2):
        if x < u+a and u < x+w and y < v+b and v < y+h:
            raise ValueError(f"{name}: overlapping regions")
    if covered < .999 * alpha.sum():
        raise ValueError(f"{name}: more than 0.1% of solid pixels are missing")
    if not (HERE / f"{name}.txt").read_text(encoding="utf-8-sig").strip():
        raise ValueError(f"{name}: empty prompt")
    print(f"{name:10} {width:4}x{height:4} slots={len(frames):2} unique={len(unique):2} "
          f"coverage={100*covered/alpha.sum():.3f}%")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="replace the 14 body JSON tables after checking every PNG")
    options = parser.parse_args()
    tables = {}
    for name in ROWS:
        with Image.open(ASSETS / f"{name}.png") as image:
            if "A" not in image.getbands() or image.getchannel("A").getextrema()[0] > 0:
                raise ValueError(f"{name}: missing transparency")
            alpha = np.asarray(image.getchannel("A")) > 106
        frames = boxes(name, alpha)
        validate(name, alpha, frames)
        data = json.dumps(frames, separators=(",", ":")) + "\n"
        path = ASSETS / f"{name}.json"
        if not options.write:
            saved = json.loads(path.read_text(encoding="utf-8-sig"))
            if any(type(value) is not int for rect in saved for value in rect):
                raise ValueError(f"{path} has non-integer coordinates")
            if saved != json.loads(data):
                raise ValueError(f"{path} differs from scan")
        tables[path] = data
    if options.write:
        for path, data in tables.items():
            path.write_text(data, encoding="utf-8")
    print("OK:", len(ROWS), "atlases,", sum(ROWS.values()), "styles,",
          sum(ROWS.values()) * 3, "slots,", sum(ROWS.values()) * 3 -
          sum(ROWS[k] for k in FRONT_SIDE), "distinct frames")


if __name__ == "__main__":
    main()
