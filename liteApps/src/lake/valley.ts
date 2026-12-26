import { carpentry, type Pt } from './cabin'
import { ground, random, type Paint } from './palette'

export function valley(ink: Paint) {
  const { box, rod, face, finish } = carpentry(ink)
  const rand = random(742)
  const { PI, sin, cos } = Math
  // Weathered split rails on the dry side of the path.
  function fence(a: number, b: number, x: number, d: number, n: number) {
    const point = (t: number, h: number): Pt => {
      const u = a + ((x - a) * t) / n,
        z = b + ((d - b) * t) / n
      return [u, ground(u, z) + h, z]
    }
    for (let j = 0; j <= n; j++) {
      rod(point(j, -0.08), point(j, 1.03 + 0.15 * rand()), 0.096, 0x98613c, 0.076)
      if (j)
        for (const h of [0.43, 0.836]) rod(point(j - 1, h), point(j, h + 0.055), 0.058, 0xba834d)
    }
  }
  fence(-9.85, 17, -10.81, 2, 8)
  fence(-10.81, 2, -16, -11, 7)
  fence(-15.4, 20.95, -11.57, 20.95, 2)
  fence(-12, -12, -4, -9.2, 5)
  fence(-20.2, 22.1, -19.44, 41, 9)
  // Red mailbox and flag beside the front steps
  box(-10.43, 0.24, 21.44, 0.124, 1.155, 0.114, 0x764126)
  box(-10.43, 1.33, 21.44, 0.456, 0.402, 0.653, 0xb73522)
  box(-10.43, 1.678, 21.44, 0.508, 0.092, 0.716, 0xf26934)
  box(-10.43, 1.543, 21.103, 0.312, 0.046, 0.029, 0x4d2831)
  box(-10.196, 1.467, 21.496, 0.038, 0.436, 0.037, 0xf1b13c)
  box(-10.196, 1.796, 21.411, 0.057, 0.126, 0.18, 0xe44721)
  // Orchard washing line, knitted towels, folded shirts and wooden pegs.
  for (const x of [-18.7, -13.88]) {
    rod([x, 0.21, 19.5], [x, 2.742, 19.5], 0.049, 0x865738)
    box(x, 2.5, 19.5, 0.156, 0.111, 0.21, 0xc88c4d)
  }
  const line = (u: number): Pt => [-18.7 + u * 4.82, 2.59 - 0.27 * sin(PI * u), 19.5]
  for (let j = 0; j < 24; j++) rod(line(j / 24), line((j + 1) / 24), 0.012, 0x4a4946)
  for (let i = 0; i < 5; i++) {
    const color = [0xe8ecff, 0xffda77, 0xfcf6dc, 0x74b1d2, 0xe97452][i]
    const w = i === 2 ? 0.201 : 0.128,
      lo = [0.04, 0.208, 0.376, 0.617, 0.798][i]
    function cloth(u: number, v: number): Pt {
      const [x, y, d] = line(lo + w * u)
      return [
        x - 0.107 * v,
        y - (i === 2 ? 1.26 : 0.837) * v,
        d - 0.27 * v * v + 0.06 * sin(17 * u + v * 2),
      ]
    }
    for (let j = 0; j < 12; j++)
      for (let k = 0; k < 6; k++) {
        const u = j / 12,
          v = k / 6
        face(
          [cloth(u, v), cloth(u + 1 / 12, v), cloth(u + 1 / 12, v + 1 / 6), cloth(u, v + 1 / 6)],
          k === 4 && i % 2 ? 0xffefcc : color,
          0.92 + 0.08 * sin(u * 16),
          6,
        )
      }
    for (const u of [0.07, 0.93]) {
      const [x, y, d] = cloth(u, 0)
      box(x, y - 0.077, d, 0.045, 0.155, 0.068, 0xa86a3a)
    }
  }
  // Picnic bench beside the flower walk.
  for (const [x, d] of [
    [-9.43, 7.02],
    [-12, -5.7],
  ]) {
    for (const offset of [-0.732, 0.732]) {
      for (const u of [-0.224, 0.224]) box(x + u, 0.214, d + offset, 0.104, 0.566, 0.106, 0x493435)
      box(x - 0.228, 0.584, d + offset, 0.079, 0.754, 0.094, 0x473030)
    }
    for (let j = 0; j < 3; j++) {
      box(x - 0.197 + 0.2 * j, 0.747, d, 0.187, 0.062, 1.925, 0xbc7442, 1)
      box(x - 0.237, 0.897 + 0.144 * j, d, 0.066, 0.126, 1.925, 0xde9052, 2)
    }
  }
  // Each hamlet shares the carpentry batch. Leave the distribution RNG
  // independent of the small differences between the cottages.
  const detail = random(352)
  const tile = 7,
    plaster = 8,
    trim = 9
  function village(x: number, d: number, scale: number) {
    const w = scale * (2 + rand()),
      h = scale * (1.96 + rand())
    const terracotta = rand() > 0.41
    const roof = terracotta ? 0xb64b30 : 0x3c536e
    const shutter = detail() > 0.42 ? 0x29655c : 0x87523d
    const wall = detail() > 0.36 ? 0xffe6bb : 0xf6ce95
    const timber = 0x603e35
    const bottom = 0.26,
      eave = bottom + h,
      peak = eave + scale * 1.48
    box(x, 0.15, d, w, 0.285, w * 1.28, 0x827060, trim)
    box(x, 0.435, d, w, eave - 0.435, w * 1.28, wall, plaster)
    for (const s of [-1, 1]) {
      const end = d + s * w * 0.64
      face(
        [
          [x - w * 0.5, eave, end],
          [x + w * 0.5, eave, end],
          [x, peak, end],
        ],
        wall,
        s < 0 ? 1 : 0.74,
        plaster,
      )
      const far = x + s * w * 0.59
      const low = eave - (peak - eave) * 0.18
      const sheet = (z: number, dy: number): Pt[] => [
        [x, peak + dy, z],
        [far, low + dy, z],
      ]
      const front = d - w * 0.736,
        back = d + w * 0.736
      const [a, b] = sheet(front, 0.086),
        [c, e] = sheet(back, 0.086)
      face([a, b, e, c], roof, s < 0 ? 1.14 : 0.75, tile)
      for (const z of [front, back]) {
        const [u, v] = sheet(z, 0),
          [p, q] = sheet(z, 0.086)
        face([u, v, q, p], timber, 1, trim)
      }
      face([b, e, [far, low - 0.037, back], [far, low - 0.037, front]], timber, 0.84, trim)
      box(x + s * w * 0.506, eave - 0.37 * scale, d, 0.035, 0.37 * scale, 1.279 * w, 0x926649, trim)
    }
    box(x, peak + 0.048, d, 0.158, 0.108, w * 1.5, terracotta ? 0xe1824a : 0x718491, trim)
    const chimney = x + w * (terracotta ? 0.245 : -0.245),
      chimneyD = d + w * (detail() - 0.5) * 0.78
    box(
      chimney,
      eave + 0.18 * scale,
      chimneyD,
      0.315 * scale,
      1.59 * scale,
      0.37 * scale,
      0x9d4937,
      trim,
    )
    box(
      chimney,
      eave + 1.77 * scale,
      chimneyD,
      0.415 * scale,
      0.137 * scale,
      0.47 * scale,
      timber,
      trim,
    )
    // Paint the two elevations visible from the whole walk. Use a local
    // horizontal axis on each wall so side doors and shutters face the lake.
    for (const side of [true, false]) {
      const sign = side ? (x > 0 ? -1 : 1) : d > 15 ? -1 : 1
      const at = (u: number, v: number, lift: number): Pt =>
        side
          ? [x + sign * (0.5 + lift) * w, bottom + v * h, d + u * w]
          : [x + u * w, bottom + v * h, d + sign * (0.64 + lift) * w]
      const panel = (
        u: number,
        v: number,
        width: number,
        height: number,
        depth: number,
        color: number,
      ) => {
        const a = u - width / 2,
          b = u + width / 2
        face(
          [at(a, v, depth), at(b, v, depth), at(b, v + height, depth), at(a, v + height, depth)],
          color,
          sign < 0 ? 1 : 0.82,
          trim,
        )
      }
      if (!side) {
        panel(0, 1.035, 0.186, 0.169, 0.007, timber)
        panel(0, 1.05, 0.129, 0.128, 0.014, 0x426379)
      }
      // Only the elevation facing the middle of the walk gets an entrance.
      const entrance = side === Math.abs(x + 5) >= Math.abs(d - 14)
      const span = entrance ? (side ? 0.39 : 0.303) : side ? 0.323 : 0.242
      for (const u of [-span, span]) {
        panel(u, 0.258, 0.226, 0.405, 0.011, timber)
        panel(u, 0.289, 0.177, 0.333, 0.017, 0x223954)
        panel(u, 0.461, 0.177, 0.161, 0.022, 0x91b9bf)
        panel(u, 0.297, 0.021, 0.338, 0.027, 0xffe5ae)
        panel(u, 0.449, 0.185, 0.027, 0.028, 0xffefd4)
        for (const s of [-1, 1]) panel(u + s * 0.156, 0.276, 0.069, 0.381, 0.018, shutter)
        panel(u, 0.238, 0.285, 0.047, 0.038, 0x9b5531)
        if (side && (detail() > 0.42 || (!terracotta && u > 0))) {
          panel(u, 0.188, 0.24, 0.089, 0.043, 0xbf5334)
          panel(u, 0.264, 0.255, 0.075, 0.05, 0x497534)
          for (let i = -1; i <= 1; i++)
            panel(
              u + i * 0.079,
              0.31 + detail() * 0.044,
              0.051,
              0.045,
              0.055,
              i ? 0xff9455 : 0xffed9c,
            )
        }
      }
      if (!entrance) continue
      panel(0, 0.023, 0.257, 0.698, 0.01, timber)
      panel(0, 0.028, 0.199, 0.64, 0.018, shutter)
      panel(0, 0.436, 0.142, 0.175, 0.025, 0x263847)
      panel(0, 0.523, 0.142, 0.019, 0.028, 0xf3cc8d)
      panel(0.068, 0.33, 0.03, 0.032, 0.028, 0xffce73)
      panel(0, 0.013, 0.308, 0.073, 0.038, 0xb59170)
      panel(0, 0.676, 0.339, 0.082, 0.021, 0x653e36)
      face(
        [
          at(-0.186, 0.813, 0),
          at(0.186, 0.813, 0),
          at(0.186, 0.728, 0.136),
          at(-0.186, 0.728, 0.136),
        ],
        terracotta ? 0xde7542 : 0x728698,
        1,
        trim,
      )
    }
  }
  for (const [x, d] of [
    [-39, 2],
    [-47, -19],
    [-40, -27],
    [22, -54],
    [66, 28],
    [72, 5],
    [78, 23],
    [68, 39],
    [45, 101],
    [-16, 88],
  ]) {
    for (let i = 0; i < 5; i++)
      village(x + (i % 3) * 5 + rand(), d + Math.floor(i / 3) * 5 + rand(), 0.64 + 0.54 * rand())
  }
  // A few short garden fences, with gaps for the lanes to the shore.
  for (const [x, d] of [
    [68.5, 6.48],
    [64, 28.7],
    [65.5, 39.8],
    [42.4, 99.3],
    [-36, -27.2],
  ]) {
    const alongX = d > 90
    for (let i = 0; i < 7; i++) {
      const u = alongX ? x + i * 0.43 : x,
        v = alongX ? d : d + i * 0.43
      box(u, 0.24, v, 0.104, 0.82 + 0.11 * detail(), 0.11, 0x9a633c, trim)
    }
    for (const y of [0.535, 0.872])
      box(
        x + (alongX ? 1.29 : 0),
        y,
        d + (alongX ? 0 : 1.29),
        alongX ? 2.7 : 0.13,
        0.093,
        alongX ? 0.13 : 2.7,
        0xe1b880,
        trim,
      )
  }
  // Linen beside the easternmost row, perpendicular to the orchard line.
  for (const d of [-0.36, 2.94]) box(70.3, 0.23, d, 0.092, 1.97, 0.092, 0x794630, trim)
  box(70.3, 2.02, 1.29, 0.063, 0.053, 3.3, 0x584338, trim)
  for (const [i, color] of [0xfff1ce, 0xe36a40, 0x8dc3d0, 0xfff8df].entries()) {
    const d = -0.11 + i * 0.723
    const y = i === 3 ? 0.95 : 1.29
    face(
      [
        [70.3, 2.06, d],
        [70.3, 2.06, d + 0.583],
        [70.16, y, d + 0.56],
        [70.18, y + 0.05, d - 0.036],
      ],
      color,
      1,
      6,
    )
  }
  const mx = -14,
    md = -32
  rod([mx, 0.1, md], [mx, 9, md], 2.92, 0xffe6b9, 1.87, 16)
  rod([mx, 8.8, md], [mx, 11.97, md], 2.48, 0xd15634, 0.16, 14)
  for (const [h, d] of [
    [4.32, 2.5],
    [1.03, 2.894],
  ]) {
    box(mx, h, md + d, 0.97, 1.47, 0.45, 0x764031)
    box(mx, h + 0.09, md + d + 0.23, 0.75, 1.27, 0.1, 0x395464)
    box(mx, h + 0.71, md + d + 0.29, 0.75, 0.065, 0.04, 0xffcb73)
    box(mx, h + 0.09, md + d + 0.29, 0.064, 1.27, 0.044, 0xffcb73)
  }
  rod([mx, 3.78, md], [mx, 3.98, md], 3.36, 0x7d4635, 3.4, 24)
  for (let j = 0; j < 24; j++) {
    const pt = (i: number, h: number): Pt => [
      mx + 3.33 * cos((i * PI) / 12),
      h,
      md + 3.33 * sin((i * PI) / 12),
    ]
    rod(pt(j, 3.97), pt(j, 4.85), 0.046, 0x612f28)
    for (const h of [4.39, 4.84]) rod(pt(j, h), pt(j + 1, h), 0.042, 0x713932)
  }
  rod([mx, 7.82, md], [mx, 7.82, md + 3.75], 0.27, 0x713a28)
  const rotor = carpentry(ink)
  for (let j = 0; j < 4; j++) {
    const a = (j * PI) / 2
    const pt = (u: number, v: number): Pt => [u * cos(a) - v * sin(a), u * sin(a) + v * cos(a), 0]
    rotor.rod(pt(0, 0), pt(5.86, 0), 0.104, 0x643726)
    rotor.face([pt(1.4, 0.06), pt(5.76, 0.06), pt(5.76, 1.06), pt(1.4, 0.56)], 0xfff4ce)
    for (let i = 2; i <= 6; i++)
      rotor.rod(pt(i * 0.95, 0), pt(i * 0.95, 0.43 + i * 0.106), 0.033, 0xad6a3e)
  }
  const sails = rotor.finish()
  sails.position.set(mx, 7.82, -md - 3.61)
  // Two small sailing boats, set away from the main view.
  for (const [x, d, s] of [
    [29, 15, 1],
    [32, -8, 0.74],
  ]) {
    box(x, -0.13 * s, d, 1.076 * s, 0.53 * s, 3.48 * s, 0x954534)
    box(x, 0.397 * s, d, 1.146 * s, 0.158 * s, 3.706 * s, 0xfff6dc)
    rod([x, 0.304, d], [x, s * 5.42, d], 0.058, 0x653325)
    face(
      [
        [x, s * 5.22, d - 0.08],
        [x, s * 0.81, d - 1.777 * s],
        [x + 0.41, s * 0.743, d - 0.08],
      ],
      0xfff2cb,
    )
    face(
      [
        [x, s * 4.235, d + 0.087],
        [x + 0.411, s * 0.765, d + 0.138],
        [x, s * 0.968, d + s * 1.53],
      ],
      0xe4844e,
    )
  }
  return { landmarks: finish(), sails }
}
