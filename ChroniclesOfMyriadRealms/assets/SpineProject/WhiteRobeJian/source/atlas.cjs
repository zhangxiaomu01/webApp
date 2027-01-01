const sharp = require("sharp"),
  fs = require("fs"),
  path = require("path");
const dir = process.argv[2],
  out = process.argv[3],
  frames = JSON.parse(fs.readFileSync("frames.json"));
const clip = {
  fps: 60,
  bodyHeight: 256,
  stride: 96,
  clips: { cut: {}, rise: {}, thrust: {}, sweep: {} },
};
sharp.cache(false);
sharp.concurrency(5);
(async () => {
  for (const [key, count] of Object.entries(frames)) {
    const [kind, action] = key.split("-"),
      src = (i) =>
        path.join(
          dir,
          key,
          "frame_" + String(i).padStart(String(count).length, "0") + ".png",
        );
    const {
      data,
      info: { width: W, height: H },
    } = await sharp(src(0))
      .ensureAlpha()
      .raw()
      .toBuffer({ resolveWithObject: true });
    let xr = [],
      yr = [];
    for (let y = H - 33; y < H; y++)
      for (let x = 0; x < W; x++)
        if (data[(y * W + x) * 4 + 3] > 40) {
          xr.push(x);
          yr.push(y);
        }
    const mid = (a) => (Math.max(...a) + Math.min(...a) + 1) / 2;
    let ax = mid(xr),
      ay = mid(yr) - 64 * 0.8;
    if (!xr.length || Math.max(...xr) - Math.min(...xr) > 14)
      throw Error("marker " + key);
    const w = Math.ceil(W / 2) + 4,
      h = Math.floor((H - 30) / 2) + 4,
      ox = ax / 2 + 2,
      oy = ay / 2 + 2,
      cols = 8;
    let pieces = [];
    for (let i = 0; i < count; i++) {
      const input = await sharp(src(i))
        .extract({ left: 0, top: 0, width: W, height: H - 30 })
        .resize(w - 4, h - 4, { fit: "fill" })
        .ensureAlpha()
        .raw()
        .toBuffer();
      pieces.push({
        input,
        raw: { width: w - 4, height: h - 4, channels: 4 },
        left: (i % cols) * w + 2,
        top: Math.floor(i / cols) * h + 2,
      });
    }
    let image = key + ".png";
    let p = await sharp({
      create: {
        width: w * cols,
        height: h * Math.ceil(count / cols),
        channels: 4,
        background: "#00000000",
      },
    })
      .composite(pieces)
      .png({ compressionLevel: 3 })
      .toFile(path.join(out, image));
    const meta = { image, cols, count, w, h, ox, oy };
    if (action === "idle" || action === "walk") {
      for (const row of Object.values(clip.clips)) row[action] = meta;
    } else clip.clips[action].attack = meta;
    console.log(key, w, h, ox, oy, p.size);
  }
  fs.writeFileSync(path.join(out, "clip.json"), JSON.stringify(clip, null, 2));
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
