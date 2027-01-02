"""Compare D65 4.4x preview frames with the first, uncompressed PM motion frames."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image, ImageChops

root = Path(__file__).resolve().parents[3]
temp = root / ".godot/testing"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--archive", help="Recorded D65 round, for example r3. Defaults to the latest -Capture.")
args = parser.parse_args()
live = temp / "d65tech"
review = live / args.archive if args.archive else live
movie = temp / "d65motion"
reference = movie / ".godot/testing/d65"
model = movie / "assets/HumanRealtime/Human.glb"
active = review / "Human.glb" if args.archive else live / "live/assets/HumanRealtime/Human.glb"

digest = sha256(model.read_bytes()).hexdigest()
if sha256(active.read_bytes()).hexdigest() != digest:
    raise SystemExit("The movie and interactive review use different models.")

result = {"glb": digest, "region": [560, 196, 320, 384], "comparison": {}}
for idx, name in [(1, "F07"), (2, "M04"), (3, "M00")]:
    still = review / f"face-{idx}.png"
    frame = reference / name / "000.png"
    if frame.stat().st_mtime < model.stat().st_mtime:
        raise SystemExit(f"Stale motion frame: {frame}")
    with Image.open(still) as a, Image.open(frame) as b:
        if a.size != (1440, 840) or b.size != (320, 384):
            raise SystemExit("Expected 1440x840 and 320x384 images.")
        diff = ImageChops.difference(a.crop((560, 196, 880, 580)).convert("RGB"), b.convert("RGB"))
    peak = [hi for lo, hi in diff.getextrema()]
    channels = diff.split()
    count = 320 * 384 - ImageChops.lighter(ImageChops.lighter(*channels[:2]), channels[2]).histogram()[0]
    result["comparison"][name] = {"pixels": count, "peak_rgb": peak, "bounds": diff.getbbox()}

print(json.dumps(result, indent=2))
if any(max(pair["peak_rgb"]) > 1 for pair in result["comparison"].values()):
    raise SystemExit("Difference greater than one RGB code value. Inspect the reported locations.")
