const fs = require("fs"),
  parts = require("./parts.json"),
  D = Math.PI / 180,
  rot = ([x, y], a) => [
    x * Math.cos(a * D) - y * Math.sin(a * D),
    x * Math.sin(a * D) + y * Math.cos(a * D),
  ],
  add = ([x, y], [u, v]) => [x + u, y + v],
  sub = ([x, y], [u, v]) => [x - u, y - v],
  ln = ([x, y]) => Math.hypot(x, y),
  dir = ([x, y]) => Math.atan2(y, x) / D;
const library = require("./profiles.json"),
  profile = process.argv[2] || "actor";
if (!/^[a-z][a-z0-9_-]*$/.test(profile) || !Object.hasOwn(library, profile))
  throw Error("Invalid profile " + profile);
const model = library[profile];
const { arm: q, leg: L, shoulders: W } = model,
  r1 = 88 * q,
  r2 = 98 * q,
  t1 = 139 * L,
  t2 = 103 * L;
const hipZ = 56 + 242 * L,
  stride = 240 * L;
const bones = [],
  slots = [],
  A = {},
  B = {},
  animations = {},
  M = {};
function bone(name, parent, x = 0, y = 0, rotation = 0, length = 0) {
  let p = B[parent] || { P: [0, 0], a: 0 };
  B[name] = {
    i: bones.length,
    P: add(p.P, rot([x, y], p.a)),
    a: p.a + rotation,
  };
  bones.push({ name, parent, x, y, rotation, length });
}
bone("root");
bone("hips", "root", 0, hipZ);
bone("chest", "hips", 0, 8);
bone("neck", "chest", -13, 119);
bone("head", "neck", 0, 0);
bone("ponytail", "head", -40, 104);
bone("hair-mid", "ponytail", -25, -116);
bone("hair-end", "hair-mid", -29, -109);
bone("robe", "hips");
bone("hem", "robe", 0, -128 * L);
bone("hem-back", "hem", -51, -45);
bone("hem-front", "hem", 44, -45);
bone("sash", "hips", -42, 0);
bone("sash-mid", "sash", -64, -67);
bone("sash-end", "sash-mid", -89, -25);
bone("pendant", "hips", 46, 0);
bone("tassel", "pendant", 0, -64);
bone("back-slot", "chest", -109, 113);
bone("waist-slot", "hips", -50, 0);
for (let s of ["far", "near"]) {
  bone("thigh-" + s, "hips", s === "near" ? -12 : 12, -19, -90, t1);
  bone("shin-" + s, "thigh-" + s, t1, 0, 0, t2);
  bone("boot-" + s, "shin-" + s, t2, 0, 90);
  bone("arm-" + s, "chest", (s === "near" ? -21 : 7) * W, 77, -91, r1);
  bone("forearm-" + s, "arm-" + s, r1, 0, 90, r2);
  bone("drape-" + s, "forearm-" + s, 67 * q, -18);
}
bone("main-grip", "chest", 104, 40);
bone("weapon", "main-grip");
bone("shaft", "weapon");
bone("tip", "shaft", 300, 0);
bone("support-grip", "weapon", -66, 0);
bone("free-hand", "chest", 105, 32);
function slot(name, b, att, color) {
  slots.push({ name, bone: b, attachment: att, color });
  A[name] = {};
  return name;
}
const dims = (n) => {
  let [x, y, w, h] = parts[n];
  return [x, y, w - x, h - y];
};
function part(slot, n, u, v, s, t = s, r = 0, trans = [0, 0], label = n) {
  let [x, y, w, h] = dims(n),
    [xx, yy] = add(trans, rot([(x + w / 2 - u) * s, (v - y - h / 2) * t], r));
  A[slot][label] = {
    path: n,
    x: xx,
    y: yy,
    rotation: r,
    width: w,
    height: h,
    scaleX: s,
    scaleY: t,
  };
}
const sat = (x) => Math.min(1, Math.max(x, 0)),
  sm = (a, b, x) => {
    let t = sat((x - a) / (b - a));
    return t * t * (3 - 2 * t);
  };
function mesh(sl, n, u, v, s, t, fn) {
  const [l, top, width, height] = dims(n),
    b = B[slots.find((q) => q.name === sl).bone],
    vertices = [],
    triangles = [],
    uvs = [],
    ids = {},
    m = 6,
    k = 9;
  function vert(i, j) {
    let x =
        ((sl === "held"
          ? [0, 95, 145, 195, 345, 550, 675][i]
          : (i / m) * width) +
          l -
          u) *
        s,
      y = (v - ((j / k) * height + top)) * t;
    ids[[i, j]] = uvs.length / 2;
    uvs.push(
      sl === "held" ? [0, 95, 145, 195, 345, 550, 675][i] / width : i / m,
      j / k,
    );
    let P = add(b.P, rot(sl === "shoulder-near" ? [-y, x] : [x, y], b.a));
    let weights = Object.entries(sl === "shoulder-near" ? fn(-y, x) : fn(x, y))
      .filter(([a, w]) => w > 0.002)
      .sort((a, b) => B[a[0]].i - B[b[0]].i);
    vertices.push(weights.length);
    let total = weights.reduce((v, q) => v + q[1], 0);
    for (let [name, w] of weights) {
      let z = B[name];
      vertices.push(z.i, ...rot(sub(P, z.P), -z.a), w / total);
    }
  }
  for (let i = 0; i < m; i++) vert(i, 0);
  for (let j = 0; j < k; j++) vert(m, j);
  for (let i = m; i > 0; i--) vert(i, k);
  for (let j = k; j > 0; j--) vert(0, j);
  let hull = uvs.length / 2;
  for (let j = 1; j < k; j++) for (let i = 1; i < m; i++) vert(i, j);
  for (let j = 0; j < k; j++)
    for (let i = 0; i < m; i++)
      triangles.push(
        ...[
          [i, j],
          [i, j + 1],
          [i + 1, j],
          [i + 1, j],
          [i, j + 1],
          [i + 1, j + 1],
        ].map((key) => ids[key]),
      );
  A[sl][n] = {
    path: n,
    type: "mesh",
    vertices,
    uvs,
    hull,
    edges: Array.from({ length: hull }, (_, i) => [
      i * 2,
      ((i + 1) % hull) * 2,
    ]).flat(),
    triangles,
    width,
    height,
  };
}
const chain = (a, b, c, d, e, f, g) => (x, y) => {
  let u = sm(d, e, -y),
    v = sm(f, g, -y);
  return { [a]: 1 - u, [b]: u - v, [c]: v };
};
function arm(s) {
  let tint = s === "far" ? "d7cbbeff" : undefined;
  part(
    slot("shoulder-" + s, "arm-" + s, "upper", tint),
    "upper",
    534,
    458,
    0.565,
    0.63 * q,
    90,
  );
  let fore = "forearm-" + s,
    drape = "drape-" + s;
  mesh(
    slot("sleeve-" + s, fore, "sleeve", tint),
    "sleeve",
    749 + (s === "near" ? (8 + Math.max(0, q - 1) / 0.12) / (0.473 * q) : 0),
    480,
    0.473 * q,
    0.56,
    (x, y) => {
      let w = sm(15, 101, -y);
      return { [fore]: 1 - w, [drape]: w };
    },
  );
}
for (let s of ["far", "near"])
  mesh(
    slot("leg-" + s, "boot-" + s, "boot", s === "far" ? "bbaea5ff" : undefined),
    "boot",
    123,
    945,
    0.56,
    0.685,
    (x, y) => {
      const q = sm(25, 148, y);
      return { hips: q, ["boot-" + s]: 1 - q };
    },
  );
mesh(
  slot("locks", "ponytail", "hair"),
  "hair",
  956,
  90,
  0.758,
  0.87,
  chain("ponytail", "hair-mid", "hair-end", 45, 155, 160, 269),
);
part(
  slot("scabbard", "back-slot", "sheath"),
  "sheath",
  924,
  904,
  0.57,
  0.6,
  -95,
);
part("scabbard", "jadeCase", 176, 450, 0.25, 0.29, -95);
part(
  slot("sheathed", "back-slot", "jian"),
  "jian",
  1045,
  791,
  0.524,
  0.42,
  -95,
);
slots.splice(3, 0, slots.pop());
arm("far");
part(slot("other-hand", "free-hand", "open"), "open", 1336, 531, 0.5);
let wt = (x, y) => {
  let d = sm(6, 153, -y / L),
    a = sm(105, 258, -y / L),
    m = sm(-52, 56, x);
  return {
    robe: 1 - d,
    hem: d - a,
    "hem-back": a * (1 - m),
    "hem-front": a * m,
  };
};
mesh(
  slot("lower-garment", "robe", "skirt"),
  "skirt",
  242,
  395,
  0.736,
  0.842 * L,
  wt,
);
mesh("lower-garment", "blueSkirt", 1126, 539, 0.62, 0.78 * L, wt);
part(slot("face", "head", "head"), "head", 227, 279, 0.806);
part("face", "blink", 584, 279, 0.806);
part(slot("upper-garment", "chest", "tunic"), "tunic", 1340, 248, 0.776, 0.75);
part("upper-garment", "blueTunic", 570, 730, 0.6, 0.594);
mesh(slot("ribbon", "sash", "silk"), "silk", 595, 737, 0.637, 0.626, (x, y) => {
  let a = sm(12, 92, -x),
    b = sm(101, 178, -x);
  return { sash: 1 - a, "sash-mid": a - b, "sash-end": b };
});
mesh(
  slot("charm", "pendant", "jade"),
  "jade",
  747,
  718,
  0.375,
  0.38,
  (x, y) => {
    let a = sm(53, 90, -y);
    return { pendant: 1 - a, tassel: a };
  },
);
function grip(sl, b, n) {
  part(slot(sl, b, undefined), n, 240, 150, 0.182);
}
grip("far-palm", "weapon", "LeftPalm");
grip("back-palm", "support-grip", "RightPalm");
grip("grip-base", "weapon", "RightPalm");
// Keep the hilt fixed inside the closed palm. Only the blade projects in depth.
mesh(
  slot("held", "shaft", undefined),
  "jian",
  937,
  792,
  0.575,
  0.575,
  (x, y) => (x <= 57.5001 ? { weapon: 1 } : { shaft: 1 }),
);
part("held", "great", 450, 108, 0.305);
part("held", "spear", 821, 286, 0.435);
grip("finger-lock", "weapon", "LeftWrap");
part("finger-lock", "LeftWrapSpear", 240, 150, 0.182);
arm("near");
// The sleeve cap stays seated on the tunic while its lower end follows the elbow.
// The arm, wrist and weapon retain their original transforms.
bone("seam-near", "arm-near", 16 * q, 0);
const shoulderPieces = A["shoulder-near"];
const upperRegion = shoulderPieces.upper;
mesh("shoulder-near", "upper", 534, 458, 0.565, 0.63 * q, (x, y) => {
  const cuff = sm(25 * q, 88 * q, x);
  return { "seam-near": 1 - cuff, "arm-near": cuff };
});
shoulderPieces.fitted = shoulderPieces.upper;
shoulderPieces.upper = upperRegion;
grip("support-hand", "support-grip", "RightWrap");
part("support-hand", "RightWrapSpear", 240, 150, 0.182);
grip("sword-hand", "weapon", "RightWrap");
part(slot("main-hand", "main-grip", "open"), "open", 1328, 532, 0.515);
function before(n, at) {
  let [q] = slots.splice(
    slots.findIndex((s) => s.name === n),
    1,
  );
  slots.splice(
    slots.findIndex((s) => s.name === at),
    0,
    q,
  );
}
before("far-palm", "sleeve-far");
before("other-hand", "sleeve-far");
before("support-hand", "sleeve-near");
before("sword-hand", "sleeve-near");
before("main-hand", "sleeve-near");

// Route the free arm underneath the ponytail and back scabbard.
for (let s of ["shoulder-far", "far-palm", "other-hand", "sleeve-far"])
  before(s, "locks");
const ref = require("./reference.cjs"),
  frames = {},
  norm = (a) => a - 360 * Math.round(a / 360);
function build(kind) {
  const name = "jian-" + kind,
    weapon = "jian",
    pole = false,
    two = false,
    empty = false,
    walk = kind === "walk",
    idle = kind === "idle",
    acting = !walk && !idle;
  const base = acting ? kind : "cut",
    K = ref.moves[base],
    last = idle ? 144 : walk ? 56 : K.at(-1)[0],
    p = { reach: 324 };

  let anim = (animations[name] = { slots: {}, bones: {} }),
    tracks = anim.bones;
  frames[name] = last;
  const show = (s, n) =>
    (anim.slots[s] = { attachment: [{ name: n ?? null }] });
  show("held", weapon);
  if (kind === "sweep") show("shoulder-near", "fitted");
  show("scabbard", pole ? null : two ? "jadeCase" : "sheath");
  show("sheathed", empty ? "jian" : null);
  show("main-hand", empty ? "open" : null);
  show("sword-hand", weapon === "jian" ? "RightWrap" : null);
  show("grip-base", weapon === "jian" ? "RightPalm" : null);
  show("far-palm", two ? "LeftPalm" : null);
  show("finger-lock", pole ? "LeftWrapSpear" : two ? "LeftWrap" : null);
  show("back-palm", two ? "RightPalm" : null);
  show("support-hand", pole ? "RightWrapSpear" : two ? "RightWrap" : null);
  show("other-hand", two ? null : "open");
  show("upper-garment", "tunic");
  show("lower-garment", "skirt");

  if (idle)
    anim.slots.face = {
      attachment: [
        { name: "head" },
        { time: 1.22, name: "blink" },
        { time: 1.33, name: "head" },
      ],
    };
  let previous = {};
  for (let i = 0; i <= last; i += idle ? 2 : walk ? 1 : 0.25) {
    let time = i / 60,
      f = (2 * Math.PI * i) / last,
      D2 = Math.sin(f),
      breath = (1 - Math.cos(f)) / 2;
    function record(n, type, k) {
      let q = (tracks[n] ??= {});
      (q[type] ??= []).push({ time, ...k });
    }
    function R(n, q) {
      let last = previous[n];
      q = last == null ? norm(q) : last + norm(q - last);
      previous[n] = q;
      record(n, "rotate", { value: q });
    }
    function T(n, x, y) {
      record(n, "translate", { x, y });
    }

    const at = acting ? i : 0,
      m = ref.pose(base, at),
      [dx, h, body, yaw, step, lift] = ref.sample(K, at);
    const rise = Math.sin(f) ** 2,
      wave = Math.sin(f * 2),
      turn = yaw - 24;
    let hipX = dx * 2.28 * L,
      hipY = (-9 + (h - 86) * 2.16) * L,
      lean = -2 - (body - 4) * 0.94,
      nod = -(body - 4) * 0.14,
      advance = 2.32 * step;
    if (idle) {
      hipY += breath * 3.6;
      lean += breath * 0.8;
      nod += breath * 0.85;
    }
    if (walk) {
      hipY += rise * 5.3;
      lean += -1.6 * rise + 1.35 * D2;
      nod += 0.75 * wave;
    }
    T("hips", hipX, hipY);
    T("back-slot", 19, -8);
    R("chest", lean);
    R("head", nod - lean * 0.72);
    const response = (d) => {
      const k = ref.sample(K, Math.max(0, i - d));
      return (
        ((k[0] - dx) * 0.43 + (k[3] - yaw) * 0.105) * sm(last, last - 10, i)
      );
    };
    const [wind, wind2, wind3] = [3, 6, 11].map((d) =>
      idle ? 0 : walk ? -5.5 * rise + 1.6 * D2 : response(d),
    );
    let sway = walk ? D2 : idle ? D2 * 0.65 : Math.sin(f);
    R("ponytail", wind * 0.35 + 1.2 * sway - lean * 0.18);
    R("hair-mid", wind2 * 0.46 + 2 * sway);
    R("hair-end", wind3 * 0.72 + 3 * sway);
    R("sash", wind * 1.14 + 2 * sway);
    R("sash-mid", wind2 * 0.68 + 4 * sway);
    R("sash-end", wind3 * 0.6 + 5 * sway);
    R("pendant", -wind * 0.77 + 3 * sway);
    R("tassel", -wind2 * 0.79 + 4 * sway);
    R("robe", -0.08 * hipX - (walk ? 3 * rise : 0));
    T("hem", 0, Math.max(0, -hipY - 9) * 0.74);
    R("hem", wind2 * 0.23 - (walk ? 2 * D2 : 0));
    R("hem-back", wind3 * 0.27 - 2 - (walk ? 5 * rise : 0));
    R("hem-front", wind3 * 0.14 + 9 + (walk ? -4 * rise : advance * 0.157));

    // Sample the signed camera projection. The sweep shifts to a three-quarter view.
    const sweeping =
      kind === "sweep" ? sm(0, 14, i) * sm(last, last - 15, i) : 0;
    let ca = 16 + 18 * sweeping,
      el = 10 + 14 * sweeping,
      axis = ref.vec(ca),
      up = ref.cross(ref.vec(ca - 90, el), axis);
    const project = (v) => [ref.dot(v, axis), ref.dot(v, up)];
    const projected = project(m.sword);
    let bearing = dir(projected),
      armAngle = dir(project(ref.sub(m.elbow, m.R)));
    if (idle) {
      bearing -= 1.6 * breath;
      armAngle += D2 * 1.4;
    }
    if (walk) {
      armAngle += 6 * D2 - 3 * rise;
      bearing += 2 * D2 + 1.6 * wave;
    }
    const foreshorten =
      acting && kind !== "thrust" ? sm(0, 9, i) * sm(last, last - 10, i) : 0;
    const foreScale = 1 - 0.58 * foreshorten * (1 - ln(projected));
    let shaftScale = 1 - 0.97 * foreshorten * (1 - ln(projected));
    if (kind === "rise") {
      armAngle -= 40 * sm(7, 18, i) * sm(29, 22, i);
      bearing += 9 * sm(18, 24, i) * sm(30, 25, i);
    }
    if (kind === "cut") armAngle += 30 * sm(8, 19, i) * sm(29, 23, i);
    // Shoulder protraction follows the thorax. Wrist and hilt use the same ray.
    let sx = -21 * W + turn * 0.44,
      sy = 77 + Math.max(0, m.elbow[2] - m.R[2]) * 0.42;
    T("arm-near", sx + 21 * W, sy - 77);
    const a = armAngle - lean;
    let elbow = add([sx, sy], rot([r1, 0], a));
    if (kind === "sweep") {
      const settle = sm(0, 10, i) * sm(last, last - 13, i);
      const socket = [-33 * W, 65];
      const oldCenter = add([sx, sy], rot([16 * q, 0], a));
      const center = oldCenter.map((v, j) => v + (socket[j] - v) * settle);
      const correction = rot(sub(center, oldCenter), -a);
      T("seam-near", ...correction);
      R("seam-near", norm(dir(sub(elbow, center)) - a));
      record("seam-near", "scale", {
        x: 1 + 0.12 * settle,
        y: 1 + 0.16 * settle,
      });
    }
    if (kind === "thrust") {
      const weight = sm(6, 14, i) * sm(46, 38, i);
      let tipY = 334,
        elbowY = hipZ + hipY + 8 + rot(elbow, lean)[1];
      const angle = Math.asin((tipY - elbowY) / (r2 + 27 + p.reach)) / D;
      bearing += weight * (angle - bearing);
    }
    const tilt = bearing - lean,
      main = add(elbow, rot([r2 * foreScale + 27, 0], tilt));
    // Preserve a usable guard width at a foreshortened angle and clear ground.
    const guard = 57.5,
      syTip = Math.sin(bearing * D),
      gy = hipZ + hipY + 8 + rot(main, lean)[1];
    if (syTip < -0.01) {
      let limit = ((gy - 19) / -syTip - guard) / (p.reach - guard);
      if (limit < shaftScale + 0.075) {
        let z = Math.max(0, Math.min(1, (shaftScale + 0.075 - limit) / 0.15));
        shaftScale -= 0.075 * z * z + Math.max(0, shaftScale - 0.075 - limit);
      }
    }
    T("shaft", guard * (1 - shaftScale), 0);
    T("main-grip", main[0] - 104, main[1] - 40);
    R("weapon", tilt);
    T("tip", p.reach - 300, 0);
    record("shaft", "scale", { x: shaftScale, y: 1 });
    record("forearm-near", "scale", { x: foreScale, y: 1 });
    R("arm-near", a + 91);
    R("forearm-near", tilt - a - 90);
    R(
      "drape-near",
      -Math.sin(bearing * D) * 20 + wind2 * 0.17 + Math.sin(f - 0.8) * 2,
    );
    // The off-hand counterbalances without crossing through the chest.
    let freeDelta = project(ref.sub(m.free, m.L));
    let delta = [
      37 + 1.95 * (freeDelta[0] - 17.86) - (walk ? 38 * D2 : 0),
      -110 + 1.9 * (freeDelta[1] + 32.15) - 5 * D2,
    ];
    let backSwing = sm(0, 39, turn);
    delta[0] -= backSwing * (kind === "sweep" ? 6 : 84);
    delta[1] += backSwing * (kind === "sweep" ? -18 : 17);
    let d = ln(delta);
    if (d > 183) delta = delta.map((x) => (x * 183) / d);
    d = ln(delta);
    let alpha =
      dir(delta) - Math.acos((d * d + 88 * 88 - 98 * 98) / (2 * d * 88)) / D;
    let gamma = dir(sub(delta, rot([88, 0], alpha)));
    R("arm-far", alpha + 91);
    R("forearm-far", gamma - alpha - 90);
    R(
      "drape-far",
      -Math.sin((gamma + lean) * D) * 18 + wind2 * 0.13 + Math.sin(f - 0.8) * 2,
    );
    T("free-hand", 7 * W + q * delta[0] - 105, 77 + q * delta[1] - 32);
    R("free-hand", -51 - (walk ? 21 * D2 : hipX * 1.02));
    for (let s of ["near", "far"]) {
      let near = s === "near";
      // Swing forward and reverse the local velocity at each planted contact.
      const phase = (i / 56 + (near ? 0 : 0.5)) % 1,
        h = phase * 2,
        drive = walk && h < 1 ? Math.sin(Math.PI * h) ** 2 : 0;
      let slide = h < 1 ? -0.25 - 0.5 * h + sm(0, 1, h) : 0.25 - 0.5 * (h - 1);
      let px = walk ? stride * slide : (near ? -60 : 60 + advance) * L,
        py = 37 + (walk ? drive * 29 * L : near ? 0 : lift * 2.35 * L);
      let foot = sub([px, py], [hipX + (near ? -12 : 12), hipY + hipZ - 19]);
      let leg =
        dir(foot) +
        Math.acos(
          Math.min(
            1,
            (ln(foot) ** 2 + t1 * t1 - t2 * t2) / (2 * ln(foot) * t1),
          ),
        ) /
          D;
      let shin = dir(sub(foot, rot([t1, 0], leg)));
      R("thigh-" + s, leg + 90);
      R("shin-" + s, shin - leg);
      R("boot-" + s, -shin - 90 - drive * Math.cos(Math.PI * h) * 13);
      T(
        "boot-" + s,
        ...rot(sub(foot, add(rot([t1, 0], leg), rot([t2, 0], shin))), -shin),
      );
    }
  }
  for (let [n, t] of Object.entries(tracks))
    for (let [p, k] of Object.entries(t)) {
      let same = (a, b) =>
        ["x", "y", "value"].every(
          (v) => Math.abs((a[v] || 0) - (b[v] || 0)) < 0.0001,
        );
      if (k.every((q) => same(q, k[0]))) t[p] = [k[0]];
      else {
        const keep = new Set([0, k.length - 1]);
        const rec = (i, j) => {
          if (j <= i + 1) return;
          let e = 0,
            idx = 0;
          for (let z = i + 1; z < j; z++) {
            let t = (z - i) / (j - i);
            for (let a of p === "rotate" ? ["value"] : ["x", "y"]) {
              let dist = Math.abs(k[z][a] - (k[i][a] * (1 - t) + k[j][a] * t));
              if (dist > e) {
                idx = z;
                e = dist;
              }
            }
          }
          if (
            e > (p === "scale" ? 0.00012 : p === "translate" ? 0.02 : 0.012)
          ) {
            keep.add(idx);
            rec(i, idx);
            rec(idx, j);
          }
        };
        rec(0, k.length - 1);
        t[p] = k.filter((q, j) => keep.has(j));
      }
    }
}

for (const kind of ["idle", "walk", "cut", "rise", "thrust", "sweep"])
  build(kind);
for (let b of bones) {
  let tracks = animations["jian-idle"].bones[b.name];
  if (!tracks) continue;
  for (let [type, keys] of Object.entries(tracks)) {
    if (type === "scale") continue;
    for (let p of type === "rotate" ? ["value"] : ["x", "y"]) {
      let val = keys[0][p] || 0;
      if (!val) continue;
      let key = p === "value" ? "rotation" : p;
      b[key] += val;
      for (let a of Object.values(animations)) {
        let k = a.bones[b.name][type];
        for (let q of k) q[p] -= val;
      }
    }
  }
}
let costumes = ["ivory", "indigo"].map((name, i) => {
  let attachments = {};
  for (let sl of ["upper-garment", "lower-garment"]) {
    let keys = Object.keys(A[sl]);
    attachments[sl] = {};
    for (let key of keys)
      attachments[sl][key] = {
        ...A[sl][keys[i]],
        path: keys[i],
        name: name + "-" + key,
      };
  }
  return { name, attachments };
});
delete A["upper-garment"];
delete A["lower-garment"];
const doc = {
  skeleton: { spine: "4.3.26", images: "./images/", fps: 60 },
  bones,
  slots,
  skins: [{ name: "default", attachments: A }, ...costumes],
  animations,
};
const save = (name, x) =>
  fs.writeFileSync(
    name + ".json",
    JSON.stringify(x, (k, v) => (typeof v === "number" ? +v.toFixed(6) : v)),
  );
save(profile === "actor" ? "WhiteRobeJian" : profile, doc);
if (profile !== "actor") process.exit(0);
save("frames", frames);
console.log(bones.length, slots.length);
for (let animation of Object.keys(frames))
  save(animation, {
    class: "export-png",
    name: "PNG",
    exportType: "animation",
    skeletonType: "single",
    skeleton: "WhiteRobeJian",
    animationType: "single",
    animation,
    skinType: "single",
    skin: "ivory",
    maxBounds: true,
    renderImages: true,
    renderBones: false,
    renderOthers: false,
    scale: 80,
    fps: 60,
    lastFrame: true,
    rangeStart: -1,
    rangeEnd: -1,
    transparency: true,
    open: false,
  });
