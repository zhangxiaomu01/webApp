import type { carpentry, Pt } from './cabin'
import { furnishing } from './interior'
import { random } from './palette'
type Tools = ReturnType<typeof carpentry>

export function cottage({ box, rod, face }: Tools, pane: (polygon: Pt[]) => void) {
  const rnd = random(937),
    oak = 0x815038,
    walnut = 0x522f29,
    ivory = 0xffe6b2,
    sage = 0x417568,
    teal = 0x255455,
    iron = 0x354051
  const { sin, cos, PI } = Math
  const wall = 0xffe2af
  const pick = (colors: number[]) => colors[Math.floor(rnd() * colors.length)]
  function timber(a: Pt, b: Pt, w = 0.063, c = oak) {
    rod(a, b, w, c, w, 8)
  }
  function pot(x: number, y: number, d: number, s: number) {
    rod([x, y, d], [x, y + 0.27 * s, d], 0.112 * s, 0xc85532, 0.164 * s, 11)
    rod([x, y + 0.218 * s, d], [x, y + 0.275 * s, d], 0.18 * s, 0xe68149, 0.18 * s, 12)
    for (let j = 0; j < 12; j++) {
      const angle = j * 2.4,
        a = x + 0.163 * s * sin(angle),
        b = d + 0.163 * s * cos(angle),
        h = y + s * (0.34 + 0.225 * rnd())
      rod(
        [x, y + 0.258 * s, d],
        [a, h, b],
        0.049 * s,
        pick([0x37754a, 0x819935, 0x527c2d]),
        0.012 * s,
        5,
      )
      if (j % 3 !== 1) {
        const c = pick([0xea4843, 0xff9a74, 0xfff2b2])
        for (let k = 0; k < 5; k++) {
          const t = angle + k * PI * 0.4
          rod(
            [a, h, b],
            [a + cos(t) * 0.064 * s, h + 0.022 * s, b + sin(t) * 0.064 * s],
            0.017 * s,
            c,
            0.029 * s,
            5,
          )
        }
        rod([a, h, b], [a, h + 0.046 * s, b], 0.023 * s, 0xffc746)
      }
    }
  }
  // Panelled timber deck, stone plinth and steps
  box(-9, 0.03, 28.5, 9.96, 0.41, 11.85, 0x835335, 2)
  for (let j = 0; j < 46; j++)
    box(-9, 0.439, 22.697 + 0.259 * j, 10, 0.062, 0.252, pick([0xbd8150, 0xca8d5c, 0xc18b57]), 5)
  for (let i = 0; i < 2; i++)
    box(-8.81, 0.262 + i * 0.1, 22.018 + 0.333 * i, 2.32, 0.121, 0.36, 0xbd8759, 2)
  // The lower courses overlap the next row and project beyond the fascia.
  function roof(cx: number, d: number, width: number, length: number, eave: number, top: number) {
    const run = width * 0.5 + 0.45,
      y0 = top + 0.16,
      y1 = eave - 0.235
    const front = d - 0.49,
      back = d + length + 0.44
    const rows = Math.ceil(Math.hypot(run, y0 - y1) / 0.264),
      tiles = Math.ceil((back - front) / 0.246)
    for (const side of [-1, 1]) {
      function pt(t: number, z: number, raise = 0): Pt {
        return [cx + run * side * t, y0 + (y1 - y0) * t + raise, z]
      }
      face([pt(0, front), pt(1, front), pt(1, back), pt(0, back)], 0x6a2c25)
      for (let j = 0; j < rows; j++)
        for (let i = 0; i < tiles; i++) {
          const a = j / rows,
            b = (j + 1) / rows
          const z = front + ((back - front) * i) / tiles,
            end = front + ((back - front) * (i + 1)) / tiles
          const h = 0.065 + 0.018 * rnd(),
            tone = pick([0xd35b36, 0xc94d2e, 0xd25b3b, 0xb9462a, 0xcf5634, 0xe17042])
          const light = side === 1 ? 0.88 : 1.13
          face([pt(a, z, 0.021), pt(b, z, h), pt(b, end, h), pt(a, end, 0.021)], tone, light, 2)
          face([pt(b, z, h), pt(b, end, h), pt(b, end, 0.003), pt(b, z, 0.003)], tone, light * 0.65)
        }
      for (const z of [front, back]) {
        timber(pt(0, z), pt(1, z), 0.125, walnut)
        timber(pt(0, z, 0.108), pt(1, z, 0.108), 0.055, 0xffb26d)
      }
      box(cx + side * run, y1 - 0.165, (front + back) * 0.5, 0.147, 0.19, back - front, walnut)
      for (let i = 0; i < length / 0.51; i++)
        box(cx + side * (run - 0.25), y1 - 0.27, d + i * 0.51, 0.52, 0.177, 0.1, oak)
    }
    timber([cx, y0 + 0.082, front], [cx, y0 + 0.082, back], 0.132, 0xc04c32)
  }
  // Build wall sections around the openings so the jambs have real depth.
  function facade(
    side: boolean,
    plane: number,
    left: number,
    right: number,
    base: number,
    top: number,
    openings: number[][],
  ) {
    const fill = (a: number, b: number, lo: number, hi: number) => {
      if (b <= a || hi <= lo) return
      if (side) box(plane - 0.095, lo, (a + b) / 2, 0.19, hi - lo, b - a, wall, 3)
      else box((a + b) / 2, lo, plane + 0.095, b - a, hi - lo, 0.19, wall, 3)
    }
    let start = left
    for (const [center, y, w, height] of openings) {
      const a = center - w / 2,
        b = center + w / 2
      fill(start, a, base, top)
      fill(a, b, base, y)
      fill(a, b, y + height, top)
      start = b
    }
    fill(start, right, base, top)
  }
  const front = -8.887,
    doorWidth = 1.32
  facade(false, 25.48, -13.44, -7.36, 0.5, 4.18, [
    [-11.912, 0.5, 2.54, 2.29],
    [front, 0.5, doorWidth, 2.46],
  ])
  facade(true, -7.36, 25.48, 32.97, 0.5, 4.18, [
    [26.965, 1.413, 1.13, 1.422],
    [29.218, 0.5, 1.092, 2.46],
    [31.432, 1.413, 1.13, 1.422],
  ])
  box(-13.345, 0.5, 29.225, 0.19, 3.68, 7.49, wall, 3)
  box(-10.4, 0.5, 32.875, 6.08, 3.68, 0.19, wall, 3)
  facade(false, 23.91, -13.361, -10.463, 0.5, 2.98, [[-11.917, 1.354, 1.64, 1.191]])
  for (const x of [-13.28, -10.544]) box(x, 0.5, 24.77, 0.162, 2.48, 1.702, wall, 3)
  box(-11.912, 2.853, 24.78, 2.7, 0.122, 1.69, walnut)
  box(-10.4, 3.845, 29.225, 6.07, 0.165, 7.49, oak, 2)
  function attic() {
    const cx = -10.4,
      z = 25.48
    const half = (y: number) => (3.04 * (6.87 - y)) / 2.69
    const band = (a: number, b: number, hole: number) => {
      for (const side of [-1, 1])
        face(
          [
            [cx + side * hole, a, z],
            [cx + side * half(a), a, z],
            [cx + side * half(b), b, z],
            [cx + side * hole, b, z],
          ],
          wall,
          1,
          3,
        )
    }
    band(4.18, 4.367, 0)
    band(4.367, 5.636, 0.6485)
    band(5.636, 5.75, 0)
    band(5.75, 6.384, 0.317)
    band(6.384, 6.87, 0)
    const ring: Pt[] = []
    function point(j: number, square: boolean, depth: number): Pt {
      const a = (j * PI) / 16,
        r = square ? 0.317 / Math.max(Math.abs(cos(a)), Math.abs(sin(a))) : 0.25
      return [cx + r * cos(a), 6.067 + r * sin(a), depth]
    }
    for (let j = 0; j < 32; j++) {
      const inner = point(j, false, z),
        next = point(j + 1, false, z)
      ring.push(inner)
      face([inner, next, point(j + 1, true, z), point(j, true, z)], wall)
      timber(point(j, false, z - 0.028), point(j + 1, false, z - 0.028), 0.045, walnut)
    }
    pane(ring)
    box(cx, 5.817, 25.428, 0.035, 0.5, 0.044, ivory)
    box(cx, 6.05, 25.428, 0.5, 0.035, 0.044, ivory)
  }
  attic()
  function gable(
    cx: number,
    d: number,
    w: number,
    len: number,
    h: number,
    rise: number,
    main: boolean,
  ) {
    for (const z of main ? [d, d + len] : [d]) {
      const hasAttic = main && z === d
      if (!hasAttic)
        face(
          [
            [cx - w / 2, h, z],
            [cx + w / 2, h, z],
            [cx, h + rise, z],
          ],
          wall,
          1,
          3,
        )
      box(cx, h - 0.153, z, w + 0.05, 0.145, 0.125, oak)
      for (const f of [-1, 1]) {
        box(cx + f * (w / 2 - 0.052), 0.48, z, 0.148, h - 0.45, 0.151, oak, 1)
        if (!hasAttic) timber([cx + (f * w) / 2, h - 0.124, z], [cx, h + rise - 0.044, z], 0.08)
      }
    }
    roof(cx, d, w, len, h, h + rise)
  }
  gable(-10.4, 25.48, 6.08, 7.49, 4.18, 2.69, true)
  gable(-11.912, 23.91, 2.898, 1.17, 2.98, 1.1, false)
  // Red brick chimney, ceramic caps and a second small flue.
  for (let j = 0; j < 18; j++) {
    box(-10.99, 5.05 + 0.154 * j, 28.41, 0.76, 0.149, 0.847, j % 3 === 0 ? 0xa24c35 : 0xbf6543, 2)
    box(-11.27 + (j % 3) * 0.21, 5.062 + 0.154 * j, 27.983, 0.162, 0.123, 0.028, 0xe68b56)
  }
  box(-10.99, 7.812, 28.41, 0.99, 0.143, 1.07, 0x713e35)
  for (const d of [28.2, 28.64])
    rod([-10.99, 7.929, d], [-10.99, 8.241, d], 0.166, 0x99573e, 0.21, 13)
  // Dormer on the lake slope
  facade(true, -7.947, 28.05, 30.15, 4.78, 5.803, [[29.1, 5.049, 1.13, 0.651]])
  for (const d of [28.052, 30.148]) box(-8.86, 4.78, d, 1.82, 1.023, 0.082, wall, 3)
  face(
    [
      [-7.946, 5.79, 28.05],
      [-7.946, 5.79, 30.15],
      [-7.946, 6.59, 29.1],
    ],
    ivory,
  )
  for (const side of [-1, 1]) {
    face(
      [
        [-7.75, 6.609, 29.1],
        [-7.75, 5.655, 29.1 + side * 1.37],
        [-10.04, 5.655, 29.1 + side * 1.37],
        [-10.04, 6.609, 29.1],
      ],
      0xa04430,
    )
    timber([-7.75, 6.61, 29.1], [-7.75, 5.655, 29.1 + side * 1.37])
  }
  // Painted window frames, crossbars, slatted shutters and flower boxes.
  function windowAt(
    x: number,
    y: number,
    d: number,
    w: number,
    h: number,
    side = false,
    flowers = false,
  ) {
    const panel = (
      u: number,
      v: number,
      z: number,
      width: number,
      height: number,
      depth: number,
      c: number,
      m = 0,
    ) => {
      if (side) box(x + z, y + v, d + u, depth, height, width, c, m)
      else box(x + u, y + v, d - z, width, height, depth, c, m)
    }
    const glassPoint = (u: number, v: number): Pt =>
      side ? [x - 0.052, y + v, d + u] : [x + u, y + v, d + 0.052]
    pane([glassPoint(-w / 2, 0), glassPoint(w / 2, 0), glassPoint(w / 2, h), glassPoint(-w / 2, h)])
    for (const a of [-1, 1]) {
      panel(a * (w / 2 + 0.057), -0.096, 0, 0.114, h + 0.192, 0.19, walnut)
      panel(0, a < 0 ? -0.096 : h, 0, w, 0.096, 0.184, walnut)
      panel(a * (w / 2 + 0.014), -0.035, 0.018, 0.06, h + 0.07, 0.105, ivory)
      panel(0, a < 0 ? -0.039 : h - 0.015, 0.018, w, 0.054, 0.105, ivory)
      // Tied-back folds sit inside the house, behind the glass.
      if (flowers)
        for (let i = 0; i < 4; i++) {
          const u = a * (w * 0.5 - 0.023 - i * 0.042)
          panel(u, 0.011, -0.196 - 0.012 * (i % 2), 0.044, h, 0.027, i % 2 ? 0xffdf9e : 0xffefc9)
        }
      if (!flowers) continue
      const s = a * (w * 0.5 + 0.234)
      panel(s, -0.025, 0.087, 0.305, h + 0.064, 0.092, teal)
      for (let j = 0; j < 10; j++)
        panel(s, 0.02 + j * h * 0.099, 0.14, 0.268, 0.081 * h, 0.031, sage)
    }
    for (let i = 1; i < 4; i++) panel(((i - 2) * w) / 4, 0, 0.007, 0.033, h, 0.055, ivory)
    for (const t of [0.31, 0.7]) panel(0, h * t, 0.009, w, 0.038, 0.062, ivory)
    panel(0, -0.121, 0.14, w + 0.315, 0.096, 0.339, oak)
    if (flowers) {
      panel(0, -0.246, 0.26, w + 0.13, 0.196, 0.252, sage)
      for (let i = -2; i <= 2; i++)
        pot(x + (side ? 0.246 : i * w * 0.19), y - 0.224, d + (side ? i * w * 0.19 : -0.246), 0.655)
    }
  }
  windowAt(-11.917, 1.354, 23.91, 1.64, 1.191, false, true)
  windowAt(-10.4, 4.367, 25.478, 1.297, 1.269, false, true)
  windowAt(-7.947, 5.049, 29.1, 1.13, 0.651, true)
  for (const d of [26.965, 31.432]) windowAt(-7.36, 1.413, d, 1.13, 1.422, true, true)
  for (const a of [-1, 1]) {
    box(-10.4 + a * 1.37, 4.099, 25.445, 0.099, 1.497, 0.122, oak)
    timber([-10.4 + a * 1.4, 4.314, 25.39], [-10.4 + a * 2.16, 4.027, 25.39], 0.053)
  }
  function doorway(x: number, d: number, side: boolean) {
    const w = side ? 1.092 : doorWidth
    const angle = side ? 0 : 0.82
    const hinge = w * 0.5
    // Local u runs along the leaf, z points outwards. Rotate around the right jamb.
    function point(u: number, y: number, z: number): Pt {
      const a = hinge + (u - hinge) * cos(angle) - z * sin(angle)
      const b = (u - hinge) * sin(angle) + z * cos(angle)
      return side ? [x + b, y, d + a] : [x + a, y, d - b]
    }
    function board(
      u: number,
      y: number,
      z: number,
      width: number,
      h: number,
      depth: number,
      c: number,
    ) {
      const a = u - width / 2,
        b = u + width / 2,
        f = z + depth / 2,
        g = z - depth / 2
      const section = (v: number) => [
        point(a, v, f),
        point(b, v, f),
        point(b, v, g),
        point(a, v, g),
      ]
      const low = section(y),
        high = section(y + h)
      face(low, c, 0.61)
      face(high, c, 1.12)
      for (let i = 0; i < 4; i++) {
        const j = (i + 1) % 4
        face([low[i], low[j], high[j], high[i]], c, i === 0 ? 1 : 0.72)
      }
    }
    for (const sign of [-1, 1]) {
      if (side) box(x, 0.502, d + sign * (hinge + 0.06), 0.33, 2.536, 0.126, walnut)
      else box(x + sign * (hinge + 0.06), 0.502, d, 0.126, 2.536, 0.33, walnut)
    }
    if (side) box(x, 2.96, d, 0.32, 0.137, w + 0.28, walnut)
    else box(x, 2.96, d, w + 0.28, 0.137, 0.32, walnut)
    board(0, 0.51, 0, w, 1.43, 0.082, teal)
    for (let i = -1; i <= 1; i++) board(i * w * 0.303, 0.652, 0.05, w * 0.263, 1.113, 0.033, sage)
    const half = hinge - 0.119
    for (const sign of [-1, 1]) board(sign * (hinge - 0.0595), 1.94, 0, 0.119, 1.02, 0.082, teal)
    board(0, 2.812, 0, w - 0.238, 0.148, 0.082, teal)
    pane([
      point(-half, 1.94, 0),
      point(half, 1.94, 0),
      point(half, 2.812, 0),
      point(-half, 2.812, 0),
    ])
    for (let i = -1; i <= 1; i++) board((i * half) / 2, 1.94, 0.014, 0.036, 0.872, 0.047, teal)
    board(0, 2.366, 0.015, w - 0.238, 0.042, 0.053, teal)
    board(0.124 - hinge, 1.388, 0.063, 0.081, 0.183, 0.029, walnut)
    rod(
      point(0.124 - hinge, 1.5, 0.063),
      point(0.124 - hinge, 1.5, 0.14),
      0.028,
      0xd4853a,
      0.059,
      10,
    )
    rod(
      point(0.124 - hinge, 1.5, 0.14),
      point(0.124 - hinge, 1.5, 0.174),
      0.059,
      0xffce68,
      0.037,
      10,
    )
  }
  doorway(front, 25.48, false)
  doorway(-7.36, 29.218, true)
  furnishing({ box, rod }, pot)
  // Wraparound porch and a copper lantern next to the front door.
  // Both slopes meet at one diagonal hip. Stop each standing seam at that hip.
  const corner: Pt = [-4.16, 3.13, 23.24],
    joint: Pt = [-7.38, 3.94, 25.48]
  face([[-10.55, 3.13, 23.24], corner, joint, [-10.55, 3.94, 25.48]], 0x456371, 1, 2)
  face([corner, [-4.16, 3.13, 33.34], [-7.38, 3.94, 33.34], joint], 0x445d66, 1, 2)
  for (let i = 1; i < 19; i++) {
    const x = -4.16 - i * 0.338,
      t = Math.min(1, (i * 0.338) / 3.22)
    timber([x, 3.13, 23.24], [x, 3.13 + t * 0.81, 23.24 + t * 2.24], 0.024, 0x739392)
  }
  for (let i = 1; i < 24; i++) {
    const d = 23.24 + i * 0.419,
      t = Math.min(1, (i * 0.419) / 2.24)
    timber([-4.16, 3.13, d], [-4.16 - t * 3.22, 3.13 + t * 0.81, d], 0.026, 0x698689)
  }
  timber(corner, joint, 0.066, 0x88a19a)
  box(-7.355, 2.953, 23.24, 6.44, 0.18, 0.155, oak)
  box(-4.16, 2.953, 28.29, 0.15, 0.18, 10.1, oak)
  for (const [x, d] of [
    [-10.027, 23.33],
    [-7.232, 23.33],
    [-4.24, 23.32],
    [-4.24, 25.32],
    [-4.281, 30.47],
    [-4.281, 33.17],
  ]) {
    box(x, 0.49, d, 0.166, 2.53, 0.166, oak, 1)
    box(x, 0.493, d, 0.243, 0.307, 0.245, 0x686564)
    box(x, 2.742, d, 0.244, 0.239, 0.243, walnut)
    timber([x, 2.362, d], [x - 0.552, 3.022, d], 0.057)
  }
  for (const [a, b] of [
    [23.32, 25.32],
    [30.47, 33.17],
  ]) {
    for (const y of [0.613, 1.294]) box(-4.281, y, (a + b) / 2, 0.122, 0.082, b - a, oak)
    for (let j = 1; j < 10; j++)
      box(-4.281, 0.654, a + ((b - a) * j) / 10, 0.048, 0.691, 0.048, ivory)
  }
  box(-8.002, 2.774, 25.249, 0.072, 0.082, 0.476, iron)
  box(-8.002, 2.272, 25.087, 0.205, 0.353, 0.212, 0xffcb58)
  for (const y of [2.242, 2.601]) box(-8.002, y, 25.087, 0.288, 0.076, 0.281, iron)
  for (const x of [-9.905, -7.456, -5.06]) pot(x, 0.501, 22.986, 1.32)
  // Porch table, two chairs and a small tea service.
  rod([-5.75, 0.5, 25.859], [-5.75, 1.217, 25.859], 0.082, walnut)
  rod([-5.75, 1.217, 25.859], [-5.75, 1.297, 25.859], 0.58, 0xd49155, 0.58, 21)
  for (const sign of [-1, 1]) {
    const d = 25.859 + sign * 0.979
    box(-5.75, 0.944, d, 0.54, 0.063, 0.504, sage)
    for (const a of [-1, 1])
      for (const b of [-1, 1])
        box(-5.75 + 0.221 * a, 0.49, d + 0.21 * b, 0.06, b === sign ? 1.01 : 0.48, 0.06, teal)
    for (const y of [1.179, 1.339]) box(-5.75, y, d + 0.217 * sign, 0.52, 0.094, 0.055, sage)
    rod(
      [-5.73, 1.296, 25.859 + sign * 0.35],
      [-5.73, 1.417, 25.859 + sign * 0.35],
      0.052,
      ivory,
      0.069,
      12,
    )
    const cup = 25.859 + sign * 0.35
    rod([-5.73, 1.417, cup], [-5.73, 1.419, cup], 0.057, 0x602911, 0.057, 15)
    rod([-5.73, 1.297, cup], [-5.73, 1.31, cup], 0.105, 0xeee6bf, 0.115, 17)
    const handle = (t: number): Pt => [
      -5.73,
      1.36 + 0.039 * cos(t),
      cup + sign * (0.059 + 0.041 * sin(t)),
    ]
    for (let i = 0; i < 7; i++) rod(handle((i * PI) / 7), handle(((i + 1) * PI) / 7), 0.008, ivory)
    for (const a of [-1, 1]) box(-5.75 + a * 0.221, 0.662, d, 0.04, 0.04, 0.42, teal)
  }
  pot(-5.617, 1.3, 25.826, 0.69)
  // Stacked firewood in the sheltered end of the gallery.
  for (let j = 0; j < 5; j++)
    for (let k = 0; k < 7 - j; k++) {
      const d = 31.42 + k * 0.22 + j * 0.105
      const y = 0.61 + j * 0.182,
        x = -6.43 + rnd() * 0.11
      rod([-7.17, y, d], [x, y, d], 0.107, walnut, 0.101, 10)
      rod([x, y, d], [x + 0.006, y, d], 0.085, 0xc3844a, 0.085, 10)
      rod([x + 0.006, y, d], [x + 0.009, y, d], 0.037, 0xab663e)
    }
}
