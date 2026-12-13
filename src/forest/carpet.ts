import { Vector3 as V } from 'three'
import { Bed, polar, shift, tone } from './mesh'
import { felt, floor, offset, place, rng, shore, smooth, TAU, water } from './path'

const { sin, cos, abs, PI } = Math

// A soft layer over the existing terrain. Each cushion follows the bank rather
// than resting on a horizontal plane, with its perimeter buried beneath the soil.
export function carpet(b: Bed, shade: (p: V, r: number, dark?: number) => void) {
  const fibers = rng(1141)
  const random = rng(801)
  const r = (a: number, z: number) => a + (z - a) * random()
  const under = tone(0x1c3339),
    mist = tone(0x9fc783),
    chalk = tone(0xc7cfc4)
  function cushion(p: V, w: number, phase: number, wet = false) {
    const h = w * r(0.16, 0.36),
      skew = r(0.53, 0.98)
    const c = tone([0x398e78, 0x8ca85a, 0x46868c, 0x686993][Math.floor(random() * 4)])
    const surface = (t: number, a: number) => {
      const rad =
        w *
        t *
        (wet ? 1 : 1.21) *
        (0.91 + 0.12 * cos(a * 4 + phase) + 0.14 * sin(a * 3 - phase) + 0.063 * cos(a * 7))
      const q = polar(p, phase, rad * cos(a))
      q.x -= sin(phase) * rad * sin(a) * skew
      q.z += cos(phase) * rad * sin(a) * skew
      const height = h * (0.83 + 0.22 * felt(q.x * 2, q.z * 2) + 0.11 * sin(a * 6 + t * 4) * t)
      q.y = (wet ? water : floor(q.x, q.z)) + height * Math.sqrt(1 - t * t) - 0.047 * t ** 6
      return q
    }
    b.grid(w > 0.34 ? 10 : 6, w > 0.34 ? 26 : 15, true, (t, u) => {
      const q = surface(t, u * TAU)
      const pigment = under
        .clone()
        .lerp(c, smooth(1, 0.53, t))
        .lerp(mist, 0.22 * felt(q.x * 2, q.z * 2))
      b.vertex(q, pigment)
    })
    for (let k = 0; k < 60 * w; k++) {
      const q = surface(r(0.08, 0.83), r(0, TAU))
      const a = r(0, TAU)
      if (k % 7 === 0) {
        const rad = r(0.018, 0.061) * Math.sqrt(w)
        b.ball(q, rad, rad * r(0.77, 1.86), rad, c.clone().lerp(chalk, r(0.23, 0.77)), 0.08, 6)
      } else {
        const len = r(0.018, 0.094) * Math.sqrt(w)
        const tint = c.clone().lerp(chalk, r(0.18, 0.83))
        for (let j = 0; j < 3; j++) {
          const angle = a + j * 2.1,
            tip = polar(q, angle, len * 0.41, len * (0.8 + j * 0.1))
          const start = b.breeze.length
          b.vertex(polar(q, angle + 0.84, 0.013, -0.023), c)
          b.vertex(polar(q, angle - 0.84, 0.013, -0.023), c)
          b.vertex(tip, tint, 0.14)
          b.indices.push(start, start + 1, start + 2)
        }
      }
    }
    // Soft, short hairs on the lit crowns break the hard boundary between colonies.
    for (let i = 0; i < 139 * w; i++) {
      const a = fibers() * TAU,
        t = 0.13 + 0.76 * fibers()
      const q = surface(t, a)
      const len = Math.sqrt(w) * (0.029 + 0.062 * fibers())
      const j = b.breeze.length
      b.vertex(polar(q, a + 0.95, 0.007, -0.021), c)
      b.vertex(polar(q, a - 0.95, 0.007, -0.021), c)
      b.vertex(polar(q, a, len * 0.61, len), mist, 0.19)
      b.indices.push(j, j + 1, j + 2)
    }
    shade(p, w * 1.28, 0.55)
  }
  // A thick cord dives back into the carpet. Fine side branches share attachment points.
  function runner(start: V, angle: number, len: number, width: number, depth: number) {
    const phase = r(0, TAU),
      n = Math.max(5, Math.ceil(len / 0.084))
    const points = [depth === 2 ? shift(start, 0, -1.14 * width, 0) : start]
    for (let i = 1; i <= n; i++) {
      angle += 0.108 * cos(i * 0.61 + phase) + r(-0.14, 0.14)
      const q = polar(points[i - 1], angle, len / n)
      q.y =
        floor(q.x, q.z) +
        0.008 +
        width * (0.23 + 0.36 * sin((10 * i) / n + phase)) * (1 - i / n) -
        (0.048 + width * 0.45) * smooth(0.8, 1, i / n) -
        (depth === 2 ? width * (1 - smooth(0, 0.17, i / n)) : 0)
      points.push(q)
    }
    const pale = depth === 0 ? chalk : mist
    b.tube(
      points,
      width,
      width * 0.065,
      depth === 2 ? 8 : 4,
      depth === 2 ? under : tone(0x577375),
      pale,
      depth ? 0.035 : 0.13,
      0,
      0.08,
    )
    if (!depth) return
    for (let j = 1; j < n * 0.86; j += depth === 2 ? 3 : 4) {
      const q = points[j],
        a = points[j + 1]
      const turn = Math.atan2(a.z - q.z, a.x - q.x) + (j % 2 ? 1 : -1) * r(0.41, 1.31)
      runner(q, turn, len * r(0.18, 0.42), width * 0.28, depth - 1)
      if (depth === 2) shade(q, width * 2.6, 0.55)
    }
  }
  function fringe(p: V, scale: number) {
    const color = tone(random() < 0.25 ? 0xcfac9f : 0xb6cfc8)
    for (let j = 0; j < 9; j++) {
      const a = j * 2.4,
        pin = polar(p, a, r(0.014, 0.167) * scale)
      pin.y = floor(pin.x, pin.z) - 0.016
      const h = r(0.048, 0.188) * scale,
        w = r(0.008, 0.023) * scale
      const tip = polar(pin, a, h * 0.28, h)
      b.tube([pin, shift(pin, 0, h * 0.69, 0), tip], w, w * 0.4, 4, under, color, 0.1)
      b.ball(tip, w * 0.84, w * 1.68, w * 0.84, color, 0.34, 5)
    }
  }
  function sector(i: number) {
    for (let j = 0; j < 43; j++) {
      const d = i * 8 + r(0, 8),
        s = r(-2.16, 2.16)
      const p = place(d, s)
      const distance = shore(p.x, p.z)
      if (distance < 4.81) continue
      const lush = felt(p.x, p.z)
      if (lush < 0.26 && abs(s) < 0.85) continue
      const w = r(0.18, 0.54) * (0.7 + 0.57 * lush) * (0.74 + 0.37 * smooth(0, 1.31, abs(s)))
      const a = r(0, TAU)
      cushion(p, w, a)
      for (let k = 0; k < 3; k++) {
        const q = polar(p, a + 2.34 * k, w * r(0.56, 1.27))
        q.y = floor(q.x, q.z)
        if (k === 0) cushion(q, w * r(0.41, 0.73), a + k)
        else if (k === 1 && lush > 0.54) fringe(q, 0.5 + 0.52 * lush)
        else {
          const rad = w * r(0.078, 0.23)
          b.ball(q, rad, 0.74 * rad, rad * 0.81, tone(0x53696d), 0, 7)
        }
      }
    }
    for (let j = 0; j < 9; j++) {
      const d = i * 8 + r(0, 8),
        side = j % 2 ? 1 : -1
      const p = place(d, side * r(0.79, 2.17))
      if (shore(p.x, p.z) < 5.19) continue
      const a = PI / 2 - (d * TAU) / 80 + (side === 1 ? PI : 0) + r(-0.88, 0.88)
      runner(p, a, r(1.29, 3.58), r(0.035, 0.101), 2)
    }
  }
  function shoal() {
    for (let i = 0; i < 76; i++) {
      const a = r(0, TAU)
      const p = polar(place(36, 1.5), a, r(2.7, 4.7))
      if (shore(p.x, p.z) > 4.6 || abs(offset(p.x, p.z)) < 0.55) continue
      p.y = water
      cushion(p, r(0.19, 0.64), a, true)
    }
  }
  return { sector, shoal }
}
