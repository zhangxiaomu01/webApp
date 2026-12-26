import { Vector3 as V } from 'three'
import { Bed, tone, shift, polar } from './mesh'
import { TAU, crossings, crown, place, rng, smooth } from './path'
import { colonies } from './colonies'
import { growth } from './growth'

const { sin, cos, PI, abs } = Math
// Surface coordinates are shared with the terrain underneath. Fungal shelves and
// fringe roots grow from the actual high points, including the ends off the trail.
export function barriers(
  b: Bed,
  shade: (p: V, s: number, dark?: number) => void,
  halo: (p: V, c: V, w: number, i: number) => void,
) {
  const { pins, hair, head } = colonies(b, halo)
  const { fan } = growth(b, shade, halo)
  const random = rng(34059),
    range = (lo: number, hi: number) => lo + random() * (hi - lo)
  const root = tone(0x253638),
    rock = tone(0x283442),
    moss = tone(0x54a18c),
    lichen = tone(0xabc67a)
  for (const c of crossings) {
    // Grain bends around knots and breaks under patches of felt.
    const grain = (x: number, s: number) =>
      31 * x +
      2.1 * sin(1.9 * s + 3 * x + c.d) +
      1.27 * sin(5.6 * x - 0.86 * s) +
      0.46 * sin(6 * s + 7 * x)
    const surface = (x: number, s: number) => {
      const q = place(crown(c, s) + x * c.span, s)
      const edge = smooth(1.09, 0.91, abs(x)) * smooth(5.4, 4.55, abs(s))
      const fluting =
        cos(grain(x, s)) * (0.7 + 0.42 * sin(4.8 * s - 9 * x)) + 0.53 * sin(53 * x + s * 2.2)
      const slab = Math.sin(5.3 * s + 1.2 * x) * 0.051 + 0.038 * Math.cos(14 * x + 2.1 * s)
      q.y +=
        -0.19 +
        edge * (0.273 + (c.wood ? 0.044 * fluting : slab) + 0.065 * sin(s * 3.11 + c.d) ** 2)
      return q
    }
    b.grid(124, 116, false, (u, v) => {
      const s = 10.8 * (u - 0.5),
        x = (v - 0.5) * 2.18
      const p = surface(x, s)
      const stratum = c.wood ? sin(grain(x, s)) : sin(7.6 * p.y + s * 0.93)
      const color = (c.wood ? root : rock)
        .clone()
        .lerp(moss, smooth(1, 0.16, abs(x)) * 0.74)
        .multiplyScalar(0.92 + 0.21 * stratum)
      b.vertex(p, color)
    })
    for (let k = 0; k < 13; k++) {
      const x = range(-0.95, 0.96),
        phase = range(0, TAU),
        strand = []
      for (let j = 0; j <= 64; j++) {
        const s = j * 0.15 - 4.8
        const q = surface(x + 0.081 * sin(s * 1.75 + phase) + 0.034 * cos(s * 3 + 2 * phase), s)
        q.y -=
          0.034 +
          0.052 * sin(s * 2.24 + phase) +
          0.24 * (1 - smooth(0, 0.18, Math.min(j, 64 - j) / 64))
        strand.push(q)
      }
      b.tube(strand, c.wood ? range(0.055, 0.115) : 0.042, 0.018, 6, root, moss, 0, 0, 0.12)
    }
    // Lopsided masses frame the ascent, keeping the saddle and the descent open.
    for (const side of [-1, 1]) {
      const big = side === (c.tilt > 0 ? -1 : 1)
      const s = side * (big ? 2.26 : 2.64)
      const p = surface(-0.18, s)
      if (c.wood) {
        const tip = polar(p, side * 1.13, 1.11, big ? 2.16 : 1.05)
        const axis = [shift(p, 0, -1.24, 0), p, shift(p, 0.22, 0.64, -0.24), tip]
        b.tube(axis, 0.78, 0.103, 13, root, moss, 0, 0, 0.157)
        head(tip, 0.142)
        for (let k = 0; k < 5; k++)
          fan(axis[1].clone().lerp(axis[2], k / 5), 0.69 - 0.043 * k, k * 1.99, moss)
      } else {
        const h = big ? 1.82 : 0.91
        b.grid(11, 17, true, (t, u) => {
          const a = u * TAU
          const rad =
            (1.31 + 0.18 * cos(a * 3 + c.d) + 0.08 * sin(6 * a + t)) *
            smooth(1, 0.59 + 0.07 * cos(2 * a), t) *
            smooth(0, 0.34, t)
          const q = polar(
            p,
            a,
            rad,
            h * (t * 1.9 - 0.94) + 0.18 * sin(a * 2) * rad - 2.1 * smooth(0.49, 0, t),
          )
          q.x += 0.42 * t
          b.vertex(q, rock.clone().lerp(moss, smooth(0.66, 0.97, t)))
        })
      }
    }
    // Overlapping mats wrap the faces of the logs in uneven colonies.
    if (c.wood) {
      const spore = rng(Math.round(c.d * 131))
      for (let i = 0; i < 24; i++) {
        const base = spore() * 6 - 3,
          across = spore() * 1.7 - 0.85
        const tint = moss.clone().multiplyScalar(0.62 + spore() * 0.56)
        for (let j = 0; j < 11; j++) {
          const s = base + (spore() - 0.5) * 1.1,
            x = across + (spore() - 0.5) * 0.26
          const p = surface(x, s),
            r = 0.068 + spore() ** 2 * 0.19
          b.ball(p, r * 1.25, r * 0.59, r, tint, 0, 9)
          if (j % 4 === 0) pins(p, r * 1.37)
        }
      }
    }
    for (let j = 0; j < 111; j++) {
      const x = range(-0.93, 0.92),
        s = range(-4.3, 4.3)
      const p = surface(x, s)
      const size = range(0.07, 0.31) * (0.62 + 0.38 * smooth(0.25, 1.26, abs(s)))
      b.ball(
        p,
        size,
        size * 0.49,
        size * 0.83,
        moss.clone().multiplyScalar(range(0.74, 1.23)),
        0,
        9,
      )
      if (j % 6 === 1) pins(p, size * 1.62)
      if (abs(x) > 0.65 && j % 3 === 0) {
        const dir = surface(x + Math.sign(x) * 0.03, s).sub(p)
        fan(p, range(0.18, 0.44), Math.atan2(dir.z, dir.x), tone(0xd97a46))
      }
      for (let k = 0; k < 22; k++) {
        const ang = k * 2.4,
          pt = polar(p, ang, size * 0.63 * random(), size * 0.396)
        hair(
          pt,
          new V(0.26 * cos(ang), 1, 0.26 * sin(ang)),
          size * range(0.17, 0.51),
          0.014,
          lichen,
          0.12,
        )
      }
    }
  }
  // These fallen limbs rest above the ravines, letting the viewer pass underneath.
  for (const [d, h, radius] of [
    [20.9, 3.12, 0.94],
    [44.5, 3.37, 1.09],
    [75.2, 3.53, 1.18],
  ]) {
    function axis(s: number) {
      const p = place(d + 0.32 * s + 0.22 * sin(s * 1.19), s)
      p.y = h - 0.063 * s * s + 0.27 * sin(0.91 * s + d)
      return p
    }
    function skin(s: number, a: number) {
      const p = axis(s),
        dir = axis(s + 0.02)
          .sub(p)
          .normalize()
      const lateral = new V(dir.z, 0, -dir.x).normalize()
      const up = new V().crossVectors(dir, lateral)
      const w =
        radius * (1 + 0.115 * sin(a * 6 + s * 0.63) + 0.07 * cos(a * 11 - s) + 0.045 * sin(3 * s))
      return p.addScaledVector(up, w * cos(a)).addScaledVector(lateral, w * sin(a))
    }
    b.grid(85, 48, true, (u, v) => {
      const s = 12 * u - 6,
        a = v * TAU
      b.vertex(
        skin(s, a),
        root
          .clone()
          .lerp(moss, 0.14 + 0.71 * smooth(-0.6, 1, cos(a)))
          .multiplyScalar(0.85 + 0.17 * sin(a * 6 + s * 0.63)),
      )
    })
    for (let i = 0; i < 100; i++) {
      const s = range(-4.7, 4.7),
        a = range(-1.5, 1.5)
      const p = skin(s, a),
        w = range(0.12, 0.43)
      b.ball(p, w, w * 0.61, w * 0.86, moss, 0, 8)
      if (i % 9 === 0) head(shift(p, 0, w * 0.66, 0), w * 0.54)
      if (i % 4 === 0) {
        const start = skin(s, PI + range(-0.8, 0.8)),
          len = abs(s) < 1.44 ? 0.16 : range(0.24, 1.6)
        const end = shift(start, 0.045, -len, 0.12)
        b.tube(
          [start, shift(start, 0, -len * 0.38, 0.075), end],
          0.072,
          0.008,
          6,
          root,
          lichen,
          0.09,
        )
        b.ball(end, 0.021, 0.044, 0.021, lichen, 0.78, 7)
        halo(end, lichen, 0.4, 0.27)
      }
    }
    for (let k = 0; k < 9; k++) {
      const line = Array.from({ length: 52 }, (_, j) =>
        skin(-5.7 + 0.22 * j, k * 0.74 + 0.17 * sin(j * 0.48)),
      )
      b.tube(line, 0.071, 0.025, 6, root, moss, 0, 0, 0.09)
    }
    shade(axis(0), 3.04, 0.77)
  }
}
