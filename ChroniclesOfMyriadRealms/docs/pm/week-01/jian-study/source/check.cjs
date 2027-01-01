let { pose, moves } = require("./draw.cjs");
for (let [n, K] of Object.entries(moves)) {
  let ps = Array.from({ length: K.at(-1)[0] + 1 }, (_, i) => pose(n, i));
  let l = (a, b) => Math.hypot(...a.map((v, j) => v - b[j]));
  console.log(
    n,
    "minZ",
    Math.min(...ps.map((p) => p.tip[2])),
    "heel",
    Math.max(...ps.map((p) => p.heel)),
    "maxleg",
    Math.max(...ps.map((p) => l(p.rh, p.front))),
  );
  for (let k of ["elbow", "elbowL", "rf", "lf", "tip", "hand"]) {
    let ds = ps.slice(1).map((p, i) => l(p[k], ps[i][k])),
      v = Math.max(...ds);
    console.log(k, v.toFixed(1), ds.indexOf(v));
  }
  console.log(
    ps
      .map((p, i) => (i >= 16 && i <= 30 ? Math.round(p.tip[2]) : null))
      .filter((x) => x !== null),
  );
}
