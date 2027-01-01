// Test all four swings between authored frames too.
const { moves, pose } = require("./draw.cjs");
const assert = require("node:assert/strict");
const delta = (a, b) => a.map((x, i) => x - b[i]);
const norm = (a) => Math.hypot(...a);
const axis = (a, b) => {
  let v = delta(b, a);
  return v.map((x) => x / norm(v));
};
for (const [name, keys] of Object.entries(moves)) {
  let worst = 0,
    ground = 1e9,
    count = 0,
    last = keys.at(-1)[0];
  for (let t = 0; t <= last; t += 0.25) {
    let { R, elbow, wrist, hand, tip } = pose(name, t);
    let dir = axis(hand, tip);
    for (let [a, b, len] of [
      [R, elbow, 32],
      [elbow, wrist, 33],
      [wrist, hand, 6],
      [hand, tip, 101],
    ]) {
      assert.ok(Math.abs(norm(delta(a, b)) - len) < 1e-6);
      if (a !== R) worst = Math.max(worst, norm(delta(axis(a, b), dir)));
    }
    ground = Math.min(ground, tip[2]);
    count++;
  }
  assert.ok(ground > 0 && worst < 1e-7);
  assert.deepStrictEqual(pose(name, 0), pose(name, last));
  console.log(
    name,
    count,
    "samples, max angular error (degrees)",
    (2 * Math.asin(worst / 2) * 180) / Math.PI,
    "minimum tip clearance",
    ground.toFixed(2),
  );
}
