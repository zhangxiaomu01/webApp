import { Vector3 as V, CatmullRomCurve3 } from 'three'
import { Bed, polar, tone, shift } from './mesh'
import { TAU, rng, floor } from './path'

const { sin, cos, sqrt } = Math
export function colonies(b: Bed, glow: (p: V, c: V, w: number, k: number, flex?: number) => void) {
  const random = rng(518)
  const r = (a: number, c: number) => a + random() * (c - a)
  const stem = tone(0x35525b),
    ash = tone(0xb5d1d0),
    pine = tone(0x172730)
  // Individual tapering fibres are visible in silhouette even when viewed from below.
  function hair(q: V, dir: V, len: number, w: number, color: V, lit: number) {
    const tangent = new V(r(-1, 1), r(-1, 1), r(-1, 1)).cross(dir).normalize()
    w *= 0.51
    const i = b.breeze.length
    b.vertex(q.clone().addScaledVector(tangent, w), color.clone().multiplyScalar(0.87), lit * 0.84)
    b.vertex(q.clone().addScaledVector(tangent, -w), color.clone().multiplyScalar(0.87), lit * 0.84)
    b.vertex(
      q
        .clone()
        .addScaledVector(dir, len)
        .addScaledVector(tangent, len * 0.18),
      color,
      lit,
    )
    b.indices.push(i, i + 1, i + 2)
  }
  function head(q: V, s: number, thorn = false, pink = false, flex = 0) {
    const tint = thorn ? tone(0x462e2b) : pink ? tone(0xffa993) : tone(0xb2d4d9)
    const tip = thorn ? tone(0xb39383) : pink ? tone(0xffebdf) : tone(0xe6f1e9)
    b.ball(q, s * 0.89, s * 0.91, s * 0.89, tint, thorn ? 0 : 0.32, 15)
    const count = thorn ? 67 : Math.floor(206 + 790 * s)
    for (let j = 0; j < count; j++) {
      const y = (2 * (j + 0.5)) / count - 1,
        rad = sqrt(1 - y * y)
      const a = j * 2.4 + r(-0.1, 0.1)
      const normal = new V(cos(a) * rad, y, sin(a) * rad)
      const base = q.clone().addScaledVector(normal, s * 0.46)
      if (thorn) {
        const end = q.clone().addScaledVector(normal, r(1.22, 1.66) * s)
        b.tube([base, end], s * 0.131, s * 0.046, 4, pine, tint)
        if (j % 5 === 0) b.ball(end, s * 0.06, s * 0.06, s * 0.06, tip, 0.32, 5)
      } else {
        hair(
          base,
          normal,
          s * r(0.48, 0.68),
          s * 0.102,
          tint.clone().lerp(tip, random()),
          0.17 + 0.26 * random(),
        )
      }
    }
    if (!thorn) glow(q, tint, s * 4.6, 0.21, flex)
  }
  // Hooked, felted croziers and thinner stalks with radiating fruiting bodies.
  function crozier(p: V, h: number, a: number, kind: number, frost = false) {
    const start = b.breeze.length
    const curled = kind === 0,
      w = h * (curled ? r(0.047, 0.085) : r(0.012, 0.027))
    const point = (x: number, y: number) => polar(p, a, x * h, y * h)
    const spine = new CatmullRomCurve3(
      curled
        ? [
            point(0, -0.095),
            point(0.013, 0.19),
            point(-0.047, 0.62),
            point(-0.01, 0.854),
            point(0.105, 0.974),
            point(0.225, 0.946),
            point(0.274, 0.82),
            point(0.248, 0.74),
          ]
        : [point(0, -0.133), point(0.035, 0.33), point(-0.047, 0.81), point(-0.1, 1)],
    )
    const line = spine.getPoints(curled ? 23 : 12)
    const hue = frost ? tone(0xb7ecd4) : kind === 2 ? tone(0x534139) : tone(0x87cbc1, r(0.74, 1.14))
    const dir = new V(cos(a), 0, sin(a))
    const right = new V(-sin(a), 0, cos(a))
    function surface(t: number, u: number) {
      const q = spine.getPoint(t),
        along = spine.getTangent(t)
      const out = dir
        .clone()
        .multiplyScalar(along.y)
        .add(new V(0, -along.dot(dir), 0))
        .multiplyScalar(cos(u))
        .addScaledVector(right, sin(u))
      const rad =
        w *
        (1 + 0.23 * cos(t * 7 + 1) + 0.047 * cos(u * 6 + t * 6)) *
        (curled ? 1 - 0.99 * Math.pow(t, 28) : 1 - t * 0.36)
      return { q: q.addScaledVector(out, rad), out }
    }
    if (curled) {
      b.grid(30, 16, true, (t, u) => {
        const { q } = surface(t, u * TAU)
        const tint = stem.clone().lerp(hue, 0.17 + t * 0.82)
        // A pale, curling crown follows the bend instead of a flat end cap.
        const tuft = Math.max(0, Math.min(1, (t - 0.69) * 3 + 0.12 * cos(u * TAU * 6 + t * 4)))
        tint.lerp(tone(0xffedc6), tuft * (frost ? 0.76 : 0.38))
        b.vertex(q, tint, (frost ? 0.11 + 0.24 * t : 0.13 * t) + 0.15 * tuft)
      })
      for (let j = 0; j < (frost ? 2400 : Math.min(1550, 390 * h)); j++) {
        const t = r(0.04, 1),
          { q, out } = surface(t, r(0, TAU))
        hair(
          q,
          out,
          w * r(0.045, 0.205),
          w * (frost ? 0.085 : 0.114),
          ash
            .clone()
            .lerp(tone(0xffefcc), Math.max(0, t - 0.7) * 2.7)
            .multiplyScalar(r(0.75, 1.04)),
          frost ? 0.28 + 0.33 * t : 0.07 + 0.21 * t,
        )
      }
    } else {
      b.tube(line, w * 1.6, w * 0.69, 7, pine, hue, 0, 0, 0.06)
      head(line.at(-1)!, h * r(0.086, 0.147), kind === 2, kind === 3, h * 0.061)
    }
    // All fibres and tips on a stem share its rooted bending profile.
    for (let i = start; i < b.breeze.length; i++) {
      const t = Math.max(0, Math.min(1, (b.xyz[3 * i + 1] - p.y) / h))
      b.breeze[i] = h * (curled ? 0.036 : 0.061) * t * t
    }
  }
  function bulb(p: V, s: number, slender: boolean) {
    const color = tone(slender ? 0x4d9a92 : 0x6f6894, r(0.65, 1.17))
    const a = r(0, TAU),
      h = s * (slender ? r(1.8, 3.2) : r(0.6, 1.31))
    function surface(t: number, u: number) {
      const rad =
        s *
        (0.92 + 0.09 * sin(u * 5 + t * 6) + 0.06 * cos(u * 3 - t * 4)) *
        Math.pow(Math.max(0, 1 - t * t), 0.49) *
        (1 - 0.32 * t)
      return polar(polar(p, a, s * 0.19 * t * t, h * t), u, rad)
    }
    b.grid(9, 13, true, (t, u) => {
      const v = t * 1.38 - 0.38
      b.vertex(surface(v, u * TAU), pine.clone().lerp(color, t))
    })
    for (let i = 0; i < Math.floor(s * 13); i++) {
      const t = r(0.53, 0.97),
        a = r(0, TAU),
        q = surface(t, a)
      const tip = polar(q, a, s * r(0.041, 0.23), s * r(0.09, 0.34))
      b.tube(
        [shift(q, 0, -s * 0.09, 0), q.clone().lerp(tip, 0.48), tip],
        s * 0.021,
        s * 0.014,
        4,
        stem,
        ash,
      )
      b.ball(tip, 0.031 * s, 0.071 * s, 0.031 * s, ash, 0.63, 5)
    }
    for (let i = 0; i < 130 * s; i++) {
      const a = r(0, TAU),
        t = r(0.66, 1)
      hair(
        surface(t, a),
        new V(cos(a) * 0.51, 0.9, sin(a) * 0.51),
        s * r(0.044, 0.116),
        s * 0.018,
        ash,
        0.12,
      )
    }
  }
  function pins(p: V, s: number, warm = false) {
    const color = tone(warm ? 0xffc685 : 0xc2dae1)
    const a = r(0, TAU)
    for (let j = 0; j < 7; j++) {
      const start = polar(p, a + j * 2.4, s * r(0.01, 0.33))
      start.y = floor(start.x, start.z) - 0.049
      const h = r(0.21, 0.92) * s
      const end = polar(start, a + j * 2.4, h * 0.19, h)
      b.tube(
        new CatmullRomCurve3([start, shift(start, 0, h * 0.56, 0), end]).getPoints(5),
        0.026 * s,
        0.009 * s,
        5,
        pine,
        color,
        0.065,
      )
      b.ball(end, 0.043 * s, 0.061 * s, 0.043 * s, color, r(0.41, 0.84), 9)
      if (j % 3 === 0) glow(end, color, 0.45 * s, 0.23)
    }
  }
  return { head, bulb, pins, crozier, hair }
}
