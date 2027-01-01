const sharp = require("sharp"),
  fs = require("fs"),
  moves = require("./moves.cjs");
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
const size = 2,
  W = 720 * size,
  H = 560 * size,
  px = new Uint8Array(W * H * 4),
  depth = new Float32Array(W * H),
  lit = unit([0.35, -0.6, 0.95]);
let project, scale;
const colors = {};
function rgb(h) {
  return (
    colors[h] ??
    (colors[h] = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)))
  );
}
function tri(a, b, c, color, shade = 1) {
  let [x, y, z] = a,
    u = b[0] - x,
    v = b[1] - y,
    m = c[0] - x,
    n = c[1] - y,
    g = u * n - v * m;
  if (abs(g) < 1e-6) return;
  let left = max(0, Math.ceil(min(x, b[0], c[0]))),
    right = min(W - 1, max(x, b[0], c[0])),
    top = max(0, Math.ceil(min(y, b[1], c[1]))),
    bottom = min(H - 1, max(y, b[1], c[1]));
  let [r, s, t] = rgb(color).map((k) => min(255, round(k * shade)));
  for (let j = top; j <= bottom; j++)
    for (let i = left; i <= right; i++) {
      let p = ((i - x) * n - (j - y) * m) / g,
        q = (u * (j - y) - v * (i - x)) / g;
      if (p < 0 || q < 0 || p + q > 1) continue;
      let h = z + (b[2] - z) * p + (c[2] - z) * q,
        I = j * W + i;
      if (h <= depth[I]) continue;
      depth[I] = h;
      px[I * 4] = r;
      px[I * 4 + 1] = s;
      px[I * 4 + 2] = t;
      px[I * 4 + 3] = 255;
    }
}
const ivory = "fff5da",
  cloth = "d9d5c3",
  white = "fffceb",
  boots = "314048",
  pants = "405766",
  ink = "28242a",
  copper = "d99646",
  gold = "ffcc73",
  red = "d84a33",
  jade = "217675",
  skin = "fac599",
  dark = "292732";
function tube(a, b, rows, col, rad = X, N = 16) {
  const w = unit(sub(b, a)),
    u = unit(cross(cross(w, rad), w)),
    x = len(u) < 0.1 ? unit(cross(w, Y)) : u,
    y = cross(w, x);
  let pre;
  for (let [t, r, h, c] of rows) {
    let ring = [];
    for (let i = 0; i < N; i++) {
      let k = (i * 2 * PI) / N,
        dir = add(mul(x, cos(k)), mul(y, sin(k))),
        v = at(at(mix(a, b, t), x, r * cos(k)), y, (h ?? r) * sin(k));
      ring.push([project(v), dir]);
    }
    if (pre)
      for (let i = 0; i < N; i++) {
        let j = (i + 1) % N,
          l = dot(lit, unit(add(ring[i][1], ring[j][1]))),
          s = 0.84 + 0.2 * l + (l > 0.35 ? 0.05 : 0);
        let color = c || col;
        tri(pre[i][0], pre[j][0], ring[i][0], color, s);
        tri(pre[j][0], ring[j][0], ring[i][0], color, s);
      }
    pre = ring;
  }
}
function line(a, b, r, col, r2 = r) {
  tube(
    a,
    b,
    [
      [0, 0],
      [0, r],
      [1, r2],
      [1, 0],
    ],
    col,
    X,
    10,
  );
}
function ball(p, x, y, z, col, axis = Z, rad = X) {
  let a = at(p, axis, -z),
    b = at(p, axis, z);
  tube(
    a,
    b,
    Array.from({ length: 13 }, (_, i) => {
      let k = (i * PI) / 12;
      return [0.5 - 0.5 * cos(k), x * sin(k), y * sin(k)];
    }),
    col,
    rad,
  );
}
function render(name, t, top = false) {
  let K = moves[name],
    P = pose(name, t);
  let {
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
    tip,
  } = P;
  let ca = top ? 0 : name === "sweep" ? 34 : 16,
    elev = top ? 89 : name === "sweep" ? 24 : 10;
  scale =
    (top ? 1.12 : name === "sweep" ? 1.69 : name === "thrust" ? 1.96 : 1.57) *
    size;
  let right = vec(ca),
    cam = vec(ca - 90, elev),
    up = cross(cam, right),
    origin = top
      ? [320, 283]
      : name === "sweep"
        ? [309, 430]
        : name === "thrust"
          ? [196, 479]
          : [238, 508];
  project = (v) => [
    origin[0] * size + scale * dot(v, right),
    origin[1] * size - scale * dot(v, up),
    scale * dot(v, cam),
  ];
  depth.fill(-1e9);
  px.fill(0);
  let weight = Math.min(1, (K.at(-1)[0] - t) / 9);
  weight = weight * weight * (3 - 2 * weight);
  let delay = (dt) => sample(K, t - dt),
    drag = (dt) => (delay(dt)[0] - hips[0]) * weight,
    spin = (dt) => (delay(dt)[3] - yaw) * weight;
  for (let [a, k, b, dir, hh] of [
    [lh, lf, back, vec(42), heel],
    [rh, rf, front, vec(-7), 0],
  ]) {
    tube(
      a,
      k,
      [
        [0.12, 0],
        [0.28, 7],
        [0.48, 8],
        [0.83, 8],
        [1.08, 7.5],
        [1.13, 0],
      ],
      pants,
    );
    tube(
      k,
      b,
      [
        [-0.1, 0],
        [0, 7.7],
        [0.18, 8],
        [0.28, 7.8, 7.8, jade],
        [0.31, 7.8, 7.8, gold],
        [0.42, 7.6],
        [0.93, 5.2],
        [1.12, 6],
        [1.13, 0],
      ],
      boots,
    );
    let toe = at(b, dir, 16);
    toe[2] = b[2] - 4 - hh;
    let heelpt = at(b, dir, -4);
    heelpt[2] -= 3;
    let uv = unit(sub(toe, heelpt));
    ball(mix(heelpt, toe, 0.46), 5.6, 5.7, 14, boots, uv, Z);
    ball(at(mix(heelpt, toe, 0.49), Z, -3.5), 1.75, 5.9, 14, ink, uv, Z);
  }
  let waist = mix(hips, neck, 0.18),
    mid = mix(hips, neck, 0.65),
    bod = unit(sub(neck, hips));
  // Separate skirt panels are carried by the two thighs.
  for (let [a, k] of [
    [lh, lf],
    [rh, rf],
  ]) {
    let hem = add(mix(a, k, 0.83), [drag(4) * 0.23, 0, 0]);
    tube(
      mix(hips, a, 0.6),
      hem,
      [
        [-0.1, 0, 0],
        [0, 11, 10],
        [0.44, 13, 12],
        [0.88, 15, 13],
        [0.91, 15, 13, copper],
        [1, 15.5, 13.5, cloth],
        [1.02, 0, 0, jade],
      ],
      ivory,
      fwd,
    );
  }
  tube(
    hips,
    neck,
    [
      [-0.14, 11, 16],
      [-0.03, 13, 16],
      [0.22, 10, 12],
      [0.65, 11, 17],
      [0.87, 11, 18],
      [1, 8, 16],
      [1.07, 0, 0],
    ],
    ivory,
    fwd,
    24,
  );
  tube(
    hips,
    neck,
    [
      [0.07, 12.5, 15],
      [0.1, 12.5, 15, gold],
      [0.24, 12, 14, red],
      [0.27, 12, 14, gold],
    ],
    red,
    fwd,
  );
  for (let i of [-1, 1]) {
    let a = at(at(neck, side, 7 * i), fwd, 6),
      b = at(at(waist, side, -9 * i), fwd, 8);
    let c = at(mix(a, b, 0.4), fwd, 4);
    line(a, c, 2.35, jade);
    line(c, b, 2.35, jade);
    line(at(a, fwd, 1.8), at(c, fwd, 1.8), 0.75, gold);
    line(at(c, fwd, 1.8), at(b, fwd, 1.8), 0.75, gold);
  }
  // Wrist and forearm guards leave the hand silhouette clear.
  for (let [a, b, c] of [
    [L, elbowL, free],
    [R, elbow, hand],
  ]) {
    ball(a, 9, 9, 9, ivory);
    tube(
      a,
      b,
      [
        [0, 8.75],
        [0.3, 9.6],
        [0.73, 10],
        [1, 9.3],
        [1.15, 7],
        [1.16, 0],
      ],
      ivory,
    );
    tube(
      b,
      c,
      [
        [-0.14, 0],
        [-0.08, 8],
        [0.22, 9],
        [0.4, 9.7],
        [0.45, 9.9, 9.9, gold],
        [0.5, 9.9, 9.9, jade],
        [0.5, 6.8, 6.8, jade],
        [0.55, 6.5, 6.5, gold],
        [0.82, 4.5, 4.5, boots],
        [0.85, 4.5, 4.5, gold],
        [0.94, 3.4, 3.4, dark],
        [0.97, 0],
      ],
      cloth,
    );
  }
  let finger = unit(sub(free, elbowL));
  ball(free, 4, 3.4, 6, skin, finger);
  line(free, at(free, finger, 10), 2, skin, 1.4);
  let face = vec(yaw * 0.18 - 9),
    hs = vec(yaw * 0.18 + 81),
    head = add(neck, [3 + lean * 0.13, 0, 19]);
  line(neck, head, 6.2, skin);
  ball(head, 11.3, 11.8, 14, skin, Z, face);
  ball(at(at(head, face, -3), Z, 4), 12.6, 13, 14, ink, Z, face);
  ball(at(at(head, face, -8), Z, 17), 7, 7, 7.6, dark);
  line(
    at(at(head, face, -8), Z, 13),
    at(at(head, face, -8), Z, 15.4),
    7.2,
    copper,
  );
  line(
    at(at(at(head, face, -8), Z, 15), hs, -12),
    at(at(at(head, face, -8), Z, 17), hs, 10),
    0.9,
    gold,
  );
  for (let i of [-1, 1]) {
    let ear = at(head, hs, 11 * i);
    ball(ear, 2, 2, 3, skin);
    let eye = at(at(head, face, 10), hs, 5 * i);
    line(at(eye, Z, 0.8), at(at(eye, hs, i * 3.6), Z, 1.8), 1.05, ink, 0.5);
    ball(at(eye, Z, -0.4), 1.15, 1.25, 1.3, ink);
    line(
      at(at(at(head, face, 6), hs, i * 7), Z, 10),
      at(at(at(head, face, 3), hs, i * 10.5), Z, -7),
      3.5,
      dark,
      0.7,
    );
  }
  ball(at(at(head, face, 10.5), Z, -3), 1.65, 1.7, 1.6, skin);
  let root = at(at(head, face, -12), Z, 10),
    p = root;
  for (let j = 1; j <= 9; j++) {
    let u = j / 9,
      end = add(root, [
        -u * 26 + drag(j) * 0.5 * u,
        spin(j) * u * 0.22,
        -u * u * 43 + u * 4 + abs(drag(j)) * 0.2 * u,
      ]);
    line(p, end, 6.6 - 4 * u, dark, j === 9 ? 0.25 : 6.3 - 4 * u);
    p = end;
  }
  for (let i of [0, 1]) {
    let a = at(waist, side, -13);
    for (let j = 1; j <= 10; j++) {
      let u = j / 10,
        b = add(at(waist, side, -12), [
          -(37 + i * 12) * u + drag(j) * 0.59 * u,
          (i * 7 - 7) * u + spin(j) * 0.42 * u,
          -(22 + i * 14) * u + (abs(drag(j)) * 0.6 + 4 * sin(u * 6 + i)) * u,
        ]);
      line(
        a,
        b,
        2.9 - u * 1.8,
        i ? red : "b0322a",
        j === 10 ? 0.2 : 2.9 - u * 1.8,
      );
      a = b;
    }
  }
  let normal = name === "sweep" ? vec(turn + 90) : vec(turn, pitch + 90);
  let center = (d) => at(hand, sword, d),
    guard = center(9);
  line(center(-14), guard, 2.35, ink);
  ball(center(-14), 3.3, 3.3, 3.9, gold, sword);
  for (let i = -11; i <= 7; i += 4)
    line(center(i), center(i + 0.9), 2.5, copper);
  line(at(guard, normal, -10), at(guard, normal, 10), 2.3, copper);
  ball(guard, 4.6, 5.2, 3.5, gold, sword);
  ball(hand, 5, 5.6, 6, skin, sword, normal);
  line(at(hand, normal, 4), at(center(4), normal, 3.8), 2.2, skin);
  let across = unit(cross(normal, sword));
  let B = (u, v, h) => project(at(at(center(u), normal, v), across, h));
  for (let sign of [-1, 1])
    for (let fl of [-1, 1]) {
      let near = B(11, 0, 1.45 * sign),
        far = B(91, 0, 0.8 * sign),
        a = B(11, 3.1 * fl, 0),
        b = B(91, 1.85 * fl, 0);
      let hue = fl === 1 ? "fffee9" : "91c3ce";
      tri(near, far, a, hue);
      tri(far, b, a, hue);
      tri(far, b, project(tip), hue);
    }
  let img = new Uint8Array(px);
  for (let i = W + 1; i < depth.length - W - 1; i++) {
    let z = depth[i],
      near = max(depth[i - 1], depth[i + 1], depth[i - W], depth[i + W]);
    if (near - z > scale * 3.8) {
      img[i * 4] = 16;
      img[i * 4 + 1] = 24;
      img[i * 4 + 2] = 29;
      img[i * 4 + 3] = 228;
    }
  }
  const uv = (p) =>
    project(p)
      .slice(0, 2)
      .map((v) => round((v / size) * 10) / 10);
  return {
    img,
    points: {
      elbow: uv(elbow),
      wrist: uv(wrist),
      hand: uv(hand),
      tip: uv(tip),
      front: uv(front),
      rear: uv(back),
      hips: uv(hips),
      heel,
      orig: origin,
      scale: scale / size,
    },
  };
}
async function main() {
  let meta = {},
    test = process.argv[2] === "test";
  for (let name of Object.keys(moves)) {
    let dir = name + (test ? "-sample" : "");
    fs.mkdirSync(dir, { recursive: true });
    let n = moves[name].at(-1)[0];
    meta[name] = [];
    let seq = test
      ? moves[name].map((k) => k[0])
      : Array.from({ length: n + 1 }, (_, i) => i);
    for (let i of seq) {
      let { img, points } = render(name, i);
      meta[name][i] = points;
      await sharp(Buffer.from(img.buffer), {
        raw: { width: W, height: H, channels: 4 },
      })
        .resize(720, 560)
        .png()
        .toFile(dir + "/" + i + ".png");
      if (name === "sweep" && !test) {
        let alt = render(name, i, true);
        points.top = alt.points;
        await sharp(Buffer.from(alt.img.buffer), {
          raw: { width: W, height: H, channels: 4 },
        })
          .resize(360, 280)
          .png()
          .toFile(dir + "/top" + i + ".png");
      }
    }
    console.log(name, n);
  }
  fs.writeFileSync(test ? "samples.json" : "poses.json", JSON.stringify(meta));
}
if (require.main === module)
  main().catch((e) => {
    console.error(e);
    process.exitCode = 1;
  });
module.exports = { pose, moves, render };
