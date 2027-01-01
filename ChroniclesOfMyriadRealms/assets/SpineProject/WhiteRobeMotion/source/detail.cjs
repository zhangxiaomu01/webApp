const sharp = require("sharp"),
  fs = require("fs"),
  path = require("path");
const [bake, out] = process.argv.slice(2);
const d = JSON.parse(fs.readFileSync(path.join(out, "WhiteRobeMotion.json"))),
  bank = JSON.parse(fs.readFileSync(path.join(out, "game", "clip.json")));
function at(arr, key, t) {
  if (!arr || !arr.length) return 0;
  const b = arr.findIndex((k) => (k.time || 0) > t);
  if (b < 0) return arr.at(-1)[key] || 0;
  if (!b) return 0;
  const p = arr[b - 1],
    q = arr[b],
    a = p.time || 0;
  return (p[key] || 0) + (((q[key] || 0) - (p[key] || 0)) * (t - a)) / (q.time - a);
}
function focus(name, i) {
  const t = i / 30,
    tracks = d.animations[name].bones,
    pose = {};
  for (let b of d.bones) {
    let q = tracks[b.name] || {},
      p = pose[b.parent] || [0, 0, 0],
      a = p[2],
      c = Math.cos(a),
      s = Math.sin(a),
      x = (b.x || 0) + at(q.translate, "x", t),
      y = (b.y || 0) + at(q.translate, "y", t);
    pose[b.name] = [
      p[0] + x * c - y * s,
      p[1] + x * s + y * c,
      a + (Math.PI / 180) * ((b.rotation || 0) + at(q.rotate, "value", t)),
    ];
  }
  const m = pose["main-grip"],
    r = name.startsWith("jian-") ? m : pose["support-grip"];
  return [(m[0] + r[0]) / 2, (m[1] + r[1]) / 2];
}
(async () => {
  for (const [k, rows] of Object.entries(bank.clips))
    for (const [key, clip] of Object.entries(rows)) {
      const name = k + "-" + key,
        w = 204,
        h = 152,
        tile = [];
      for (let i = 0; i < clip.count; i++) {
        const [x, y] = focus(name, i),
          left = Math.round(2 * (clip.ox - 2) + 0.8 * x - w / 2),
          top = Math.round(2 * (clip.oy - 2) - 0.8 * y - h / 2);
        const input = await sharp(
          path.join(bake, name, "frame_" + String(i).padStart(2, "0") + ".png"),
        )
          .extract({ left, top, width: w, height: h })
          .png()
          .toBuffer();
        tile.push({ input, left: (i % 8) * w, top: Math.floor(i / 8) * h });
      }
      await sharp({
        create: {
          width: w * 8,
          height: h * Math.ceil(clip.count / 8),
          channels: 4,
          background: "#00000000",
        },
      })
        .composite(tile)
        .webp({ quality: 95, alphaQuality: 100, effort: 4 })
        .toFile(path.join(out, "preview", name + ".webp"));
    }
  let pieces = [];
  for (const [i, n] of ["short", "WhiteRobeMotion", "tall"].entries()) {
    for (const [j, f] of [24, 31].entries()) {
      const input = path.resolve("final", n, "frame_" + f + ".png"),
        { width, height } = await sharp(input).metadata();
      pieces.push({
        input,
        left: i * 548 + Math.round((548 - width) / 2),
        top: 516 - height + j * 412,
      });
    }
  }
  await sharp({ create: { width: 1644, height: 950, channels: 3, background: "#25363b" } })
    .composite(pieces)
    .webp({ quality: 95 })
    .toFile(path.join(out, "preview", "profiles.webp"));
  let template = fs.readFileSync(path.join(__dirname, "template.html"), "utf8");
  fs.writeFileSync(
    path.join(out, "Review.html"),
    template.replace("__DATA__", JSON.stringify(bank)),
  );
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
