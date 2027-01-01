const moves = require("./moves.cjs");
const { sin, cos, PI, sqrt, hypot, min, max, abs, round } = Math,
  D = PI / 180;
const add = (a, b) => a.map((x, i) => x + b[i]),
  sub = (a, b) => a.map((x, i) => x - b[i]),
  mul = (a, s) => a.map((x) => x * s),
  dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross = ([x, y, z], [a, b, c]) => [
    y * c - z * b,
    z * a - x * c,
    x * b - y * a,
  ],
  len = (a) => hypot(...a),
  unit = (a) => mul(a, 1 / (len(a) || 1)),
  at = (a, d, k) => add(a, mul(d, k)),
  mix = (a, b, k) => at(a, sub(b, a), k);
const X = [1, 0, 0],
  Y = [0, 1, 0],
  Z = [0, 0, 1],
  vec = (az, el = 0) => [
    cos(az * D) * cos(el * D),
    sin(az * D) * cos(el * D),
    sin(el * D),
  ];
function joint(a, b, r, l, pole) {
  let d = sub(b, a),
    e = len(d),
    u = unit(d),
    v = unit(at(pole, u, -dot(u, pole))),
    x = (r * r - l * l + e * e) / 2 / e;
  return at(at(a, u, x), v, sqrt(max(0, r * r - x * x)));
}
function sample(K, t) {
  if (t <= 0) return K[0].slice(1);
  if (t >= K.at(-1)[0]) return K.at(-1).slice(1);
  let i = K.findIndex((k) => k[0] >= t),
    a = K[i - 1],
    b = K[i],
    dt = b[0] - a[0],
    f = (t - a[0]) / dt;
  return a.slice(1).map((v, j) => {
    j++;
    let s = (x, y) => (y[j] - x[j]) / (y[0] - x[0]),
      m = (x, y) => (x * y <= 0 ? 0 : (2 * x * y) / (x + y));
    let q = s(a, b),
      l = i > 1 ? m(s(K[i - 2], a), q) : 0,
      r = K[i + 1] ? m(q, s(b, K[i + 1])) : 0;
    return (
      v +
      (b[j] - v) * f * f * (3 - 2 * f) +
      dt * f * (1 - f) * (l * (1 - f) - r * f)
    );
  });
}
function pose(n, t) {
  let [dx, h, lean, yaw, step, lift, ex, ey, ez, pitch, turn, left, up] =
    sample(moves[n], t);
  let hips = [dx, 0, h],
    neck = at(hips, vec(0, 90 - lean), 48),
    side = vec(yaw + 90),
    fwd = vec(yaw);
  let R = at(neck, side, -17),
    L = at(neck, side, 17);
  // Drive the distal chain from the wrist, never aim a blade separately at the fist.
  const elbow = at(R, unit([ex, ey, ez]), 32);
  if (n === "thrust") {
    // Keep the tip on the attack line after the shoulder has committed.
    let w = min(1, max(0, (t - 6) / 8), max(0, (46 - t) / 8));
    pitch +=
      (Math.asin((118 - elbow[2]) / 140) / D - pitch) * w * w * (3 - 2 * w);
  }
  const wristAxis = vec(turn, pitch),
    wrist = at(elbow, wristAxis, 33);
  const hand = at(wrist, wristAxis, 6),
    sword = unit(sub(hand, wrist));
  let free = add(L, [14 - left * 1.95, 16 + left * 0.17, -31 + up * 1.63]);
  if (len(sub(free, L)) > 64) free = at(L, unit(sub(free, L)), 64);
  let elbowL = joint(L, free, 32, 36, [-0.68, 1.4, -0.28]);
  let legside = vec(90 + yaw * 0.3),
    rh = at(hips, legside, -9),
    lh = at(hips, legside, 9);
  let front = [28 + step, -12, 9 + lift],
    back = [-25, 12, 9],
    heel = 0;
  if (len(sub(lh, back)) > 85.5) {
    heel =
      lh[2] -
      sqrt(max(0, 85.5 ** 2 - (lh[0] + 25) ** 2 - (lh[1] - 12) ** 2)) -
      9;
    back[2] += heel;
  }
  let rf = joint(rh, front, 44, 43, [1, -0.28, 0]),
    lf = joint(lh, back, 44, 43, [0.55, 1, 0]);
  return {
    hips,
    neck,
    side,
    fwd,
    R,
    L,
    wrist,
    hand,
    sword,
    elbow,
    free,
    elbowL,
    rh,
    lh,
    front,
    back,
    heel,
    rf,
    lf,
    yaw,
    lean,
    turn,
    pitch,
    tip: at(hand, sword, 101),
  };
}

module.exports = { pose, moves, sample, dot, vec, sub, cross };
