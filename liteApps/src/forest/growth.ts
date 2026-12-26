import { Vector3 as V } from 'three'
import { Bed, polar, shift, tone } from './mesh'
import { TAU, floor, rng, offset, place, shore, water } from './path'

const { sin, cos, PI } = Math
type Shade = (p: V, r: number, strength?: number) => void
type Halo = (p: V, c: V, w: number, intensity: number) => void

// Shared origins, branching angles and rim colours give each patch a family resemblance.
export function growth(b: Bed, shade: Shade, glow: Halo) {
  const rand = rng(3857)
  const r = (a: number, z: number) => a + (z - a) * rand()
  const dark = tone(0x1d333a)
  function branches(p: V, h: number, az: number) {
    const blush = tone(rand() < 0.5 ? 0xff9172 : 0xffd581)
    const web = tone(0x47968b)
    function fork(q: V, theta: number, len: number, width: number, depth: number) {
      const a = theta + r(-0.4, 0.4)
      const end = polar(q, a, len * r(0.22, 0.6), len)
      const mid = polar(q, a - 0.33, len * 0.086, len * 0.43)
      const startColor = dark.clone().lerp(web, 1 - depth / 4)
      const endColor = depth ? web : blush
      b.tube(
        [q, mid, end],
        width,
        width * 0.715,
        6,
        startColor,
        endColor,
        depth ? 0 : 0.245,
        0,
        0.065,
      )
      if (depth) b.ball(end, width * 0.75, width * 0.98, width * 0.75, web, 0, 6)
      if (!depth) {
        b.ball(end, width * 1.21, width * 1.61, width * 1.21, blush, 0.49, 10)
        return
      }
      for (let i = 0; i < 2; i++) {
        const angle = a + (i ? 1 : -1) * r(0.94, 2.47)
        fork(i === 0 && depth > 1 ? mid : end, angle, len * r(0.55, 0.84), width * 0.656, depth - 1)
      }
    }
    for (let i = 0; i < 5; i++) {
      const a = az + i * 2.4
      const start = polar(p, a, h * r(0.012, 0.11), -h * 0.08)
      fork(start, a, h * (i === 0 ? 0.48 : r(0.18, 0.4)), h * r(0.034, 0.059), i < 3 ? 3 : 2)
    }
    shade(p, 0.48 * h, 0.68)
  }
  // Pleurotoid fans have a pleated underside and a pale, scalloped growth margin.
  function fan(p: V, w: number, a: number, c: V) {
    const lip = tone(0xffe4a2)
    const arc = r(0.94, 1.87),
      wave = r(0, TAU)
    const profile = [0, 0.35, 0.73, 0.93, 1, 0.98, 0.87, 0.68, 0.43, 0.14, 0]
    b.grid(10, w > 0.56 ? 39 : 22, false, (t, u, i) => {
      const ang = (2 * u - 1) * arc
      const pleat = 0.58 * sin(ang * 7 + wave) + 0.21 * cos(ang * 12 + wave)
      const rad =
        profile[i] * (1 + 0.062 * pleat + 0.06 * cos(ang * 5 + wave)) * sin(PI * u) ** 0.46
      const y = 0.25 * rad - 0.105 * rad ** 3 + 0.067 * rad * pleat + 0.06 * sin(ang * 3) * rad
      const delta =
        i < 4
          ? -0.095 * (1 - profile[i]) + 0.011 * cos(u * TAU * 13) * rad
          : 0.084 * (1 - profile[i]) + 0.024 * sin(((i - 4) * PI) / 6)
      const col = dark.clone().lerp(c, 0.33 + 0.64 * rad)
      if (i < 4) col.multiplyScalar(0.55 + 0.175 * cos(u * TAU * 13))
      if (i === 4 || i === 5) col.lerp(lip, 0.88)
      if (i === 6) col.lerp(c, 0.8)
      if (i === 7 || i === 9) col.multiplyScalar(0.64)
      if (i === 8) col.lerp(lip, 0.24 + 0.12 * pleat)
      b.vertex(
        polar(p, a + ang, rad * w, (y + delta) * w),
        col,
        i === 4 ? 0.48 : i === 5 ? 0.31 : 0.055,
      )
    })
  }
  function shelves(p: V, s: number, a: number) {
    const c = tone(rand() < 0.54 ? 0xd37841 : 0x709e8b)
    const base = shift(p, 0, -0.065, 0)
    const top = polar(p, a + 0.83, 0.14 * s, 0.84 * s)
    b.tube([base, shift(p, 0, s * 0.48, 0), top], s * 0.158, s * 0.065, 9, dark, c, 0, 0, 0.122)
    for (let i = 0; i < 7; i++) {
      const t = (i + 1) / 7
      const u = base.clone().lerp(top, t)
      if (i === 6) b.ball(u, s * 0.071, s * 0.067, s * 0.071, c, 0.018, 9)
      fan(u, s * (0.92 - 0.52 * t) * r(0.67, 1.05), a + i * 2.17, c)
    }
    shade(p, s * 1.15)
  }
  function pipes(p: V, h: number, az: number) {
    const hue = tone(rand() < 0.64 ? 0x52bca9 : 0xa391d5)
    for (let k = 0; k < 8; k++) {
      const a = az + k * 2.4,
        l = h * (k === 0 ? 1 : r(0.21, 0.83)),
        w = l * r(0.098, 0.186)
      const start = polar(p, a, h * (k === 0 ? 0 : r(0.073, 0.29)), -0.075)
      start.y = Math.min(start.y, floor(start.x, start.z) - 0.04)
      const bend = r(0.09, 0.33)
      // Turn the wall inward at the lip so the hollow remains legible from above.
      const radius = [0.67, 0.56, 0.38, 0.42, 0.62, 0.94, 1, 0.89, 0.72, 0.35, 0.003]
      const rise = [0, 0.27, 0.53, 0.76, 0.88, 0.967, 1, 1, 0.94, 0.79, 0.71]
      b.grid(10, l > 0.94 ? 28 : 14, true, (_, u, i) => {
        const v = rise[i],
          angle = u * TAU
        const q = polar(start, a, l * bend * v ** 2, l * v)
        const fold = 0.61 * sin(4 * angle + az) + 0.31 * sin(3 * angle + v)
        const rad = w * radius[i] * (1 + 0.086 * fold)
        const color = dark.clone().lerp(hue, v * 0.98)
        if (i === 6 || i === 7) color.lerp(tone(0xbceddb), 0.72)
        if (i > 7) color.multiplyScalar((10.5 - i) * 0.26)
        b.vertex(
          polar(q, angle, rad, w * (0.18 * fold - 0.39 * cos(angle - a)) * v ** 5),
          color,
          i === 6 ? 0.38 : 0.028,
        )
      })
    }
    shade(p, h * 0.61)
  }
  function pods(p: V, h: number, az: number) {
    const c = tone(rand() < 0.55 ? 0xff775d : 0xffb54a)
    for (let j = 0; j < 5; j++) {
      const a = az + 2.4 * j,
        l = h * (j === 0 ? 1 : r(0.35, 0.85)),
        w = l * r(0.09, 0.164)
      const end = polar(p, a, 0.23 * l, 0.72 * l)
      b.tube(
        [shift(p, 0, -0.105, 0), polar(p, a, 0.09 * l, 0.48 * l), end],
        w * 0.4,
        w * 0.215,
        6,
        dark,
        tone(0x565269),
      )
      const heart = shift(end, 0, w * 0.78, 0)
      b.ball(heart, 0.58 * w, 0.89 * w, 0.58 * w, c, 0.41, 15)
      glow(heart, c, w * 5, 0.22)
      for (let k = 0; k < 6; k++) {
        b.grid(8, 4, false, (u, v) => {
          const angle =
            a +
            (TAU * k) / 6 +
            u * 0.54 +
            (v - 0.5) * (0.99 + 0.35 * cos(4 * u)) * (1 - 0.86 * u ** 6)
          const rad = w * (0.17 + 0.55 * sin(PI * u) + 0.38 * u ** 4) * (0.87 + 0.17 * sin(PI * v))
          const tint = dark
            .clone()
            .lerp(tone(0x86636d), u)
            .lerp(c, u ** 5 * 0.86)
          b.vertex(
            polar(
              end,
              angle,
              rad,
              w * (u * (1.81 + 0.27 * sin(2.4 * k + a)) + 0.13 * sin(v * PI) * u),
            ),
            tint,
            u ** 4 * 0.3,
          )
        })
      }
    }
    shade(p, h * 0.48)
  }
  const forms = [branches, shelves, pipes, pods]
  // The same types overlap at the ends of each habitat, instead of switching on a boundary.
  const habitats = [
    [0, 0, 1],
    [0, 1, 1],
    [1, 0, 2],
    [2, 2, 1],
    [2, 2, 0],
    [2, 1, 1],
    [1, 1, 3],
    [1, 3, 0],
    [3, 3, 0],
    [3, 0, 0],
  ]
  function sector(i: number) {
    const palette = habitats[i]
    for (let j = 0; j < 11; j++) {
      const d = i * 8 + r(0, 8),
        side = (j % 2 ? 1 : -1) * r(1.3, 4.6)
      if (d > 47 && d < 55 && side < 0) continue
      const anchor = place(d, side)
      if (shore(anchor.x, anchor.z) < 5.1) continue
      const form = forms[palette[Math.floor(3 * rand())]]
      const size = r(0.55, 1.8) * Math.min(1, Math.abs(side) - 0.52)
      form(anchor, size, r(0, TAU))
      const sibling = place(d + r(-0.55, 0.55), side * 0.84)
      if (shore(sibling.x, sibling.z) > 5.1) form(sibling, size * r(0.21, 0.51), r(0, TAU))
    }
  }
  function landmarks() {
    for (const [kind, d, side, h] of [
      [0, 3.92, -1.55, 1.93],
      [0, 5.25, 1.92, 2.52],
      [0, 6.35, -1.32, 1.16],
      [1, 12.11, 1.51, 1.46],
      [1, 19, -1.86, 1.27],
      [1, 25.5, 1.6, 1.4],
      [2, 30, -1.48, 1.88],
      [2, 42.6, 1.95, 2.16],
      [1, 50.85, 1.64, 1.68],
      [1, 53.33, -1.55, 1.04],
      [3, 67.76, 1.72, 2.22],
      [3, 69.4, -1.83, 2.51],
      [3, 71.3, 1.58, 1.54],
    ]) {
      forms[kind](place(d, side), h, r(0, TAU))
    }
    // Tubular fruiting bodies follow the shallows, breaking up the waterline.
    for (let i = 0; i < 19; i++) {
      const a = (i * TAU) / 19 + 0.074 * cos(i * 43)
      const p = polar(place(36, 1.5), a, r(3.53, 4.49))
      p.y = floor(p.x, p.z)
      const gap = Math.abs(offset(p.x, p.z))
      if (gap > 1.18 && i % 6 !== 3) pipes(p, r(0.73, 1.85) + Math.max(0, water - p.y), a)
    }
  }
  return { sector, landmarks, fan }
}
