import { blossoms } from './blossoms'
import { barriers } from './crossings'
import * as T from 'three'
import { Vector3 as V } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import library from './understory.glb?url'
import { Bed, tone, shift, polar } from './mesh'
import { place, TAU, rng, floor, shore, pool, water, offset, smooth } from './path'
import { colonies } from './colonies'
import { carpet } from './carpet'
import { growth } from './growth'
import { nurseries, felt } from './path'
import { pollen, type LightKit } from './light'
const { cos, sin, abs, PI } = Math
const path = (points: V[], steps: number) => new T.CatmullRomCurve3(points).getPoints(steps)
export async function grove(scene: T.Scene, kit: LightKit) {
  const glb = await new GLTFLoader().loadAsync(library)
  populate(scene, kit, glb.scene)
}
export function populate(scene: T.Scene, kit: LightKit, assets: T.Object3D) {
  const mesh = (name: string) => (assets.getObjectByName(name) as T.Mesh).geometry
  const random = rng(422),
    r = (a: number, b: number) => a + (b - a) * random()
  const b = new Bed(),
    lights: number[] = [],
    ao = new Float32Array(384 * 384).fill(1)
  const reserved = (p: V, pad = 0) =>
    nurseries.some((n) => Math.hypot(p.x - n.center.x, p.z - n.center.z) < n.size * 3.35 + pad)
  const solid = kit.paint('solid'),
    caps = kit.paint('cap'),
    ridge = kit.paint('ridge')
  const glow = (p: V, color: V, size: number, intensity: number, flex = 0) =>
    lights.push(...p.toArray(), ...color.toArray(), size, intensity, flex)
  const { pins, crozier, bulb, head, hair } = colonies(b, glow)
  function shade(p: V, size: number, dark = 0.66) {
    const x = p.x * 8 + 192,
      z = p.z * 8 + 192,
      r = size * 8
    for (let i = Math.max(0, Math.floor(x - r)); i <= Math.min(383, x + r); i++)
      for (let j = Math.max(0, Math.floor(z - r)); j <= Math.min(383, z + r); j++) {
        const v = Math.max(0, 1 - ((x - i) ** 2 + (z - j) ** 2) / (r * r))
        ao[j * 384 + i] *= 1 - v * v * dark
      }
  }
  const mat = carpet(b, shade)
  const families = growth(b, shade, glow)
  function rock(p: V, s: number) {
    const c = tone(random() > 0.5 ? 0x476063 : 0x354a5f, r(0.65, 1.18))
    b.grid(9, 16, true, (t, u) => {
      const h = sin(t * PI) * s
      b.vertex(
        polar(
          p,
          u * TAU,
          h * (1 + 0.054 * sin(u * TAU * 3 + p.x + t * 3) + 0.03 * cos(u * TAU * 5 + p.z)),
          -cos(t * PI) * s * 0.63,
        ),
        c.clone().lerp(tone(0x779393), smooth(0.59, 0.96, t) * (0.6 + 0.19 * sin(u * TAU * 3))),
      )
    })
    shade(p, s * 1.6)
  }
  function silk(start: V, len: number, a: number, side: number) {
    const end = polar(start, a, side, -len)
    const beads = tone(0x91b3b6, r(0.66, 1.15))
    const chain = path(
      [
        start,
        polar(start, a, side * 0.62, -len * 0.32),
        polar(start, a, side * 0.7, -len * 0.71),
        end,
      ],
      8,
    )
    b.tube(chain, 0.014, 0.004, 4, tone(0x366465), beads, 0.055, 0.072)
    if (random() > 0.28) {
      b.ball(end, 0.026, 0.069, 0.026, beads, 0.96, 6, 0.072)
      glow(end, beads, 0.25, 0.16, 0.072)
    }
    if (random() > 0.42) b.ball(chain[5], 0.024, 0.033, 0.024, tone(0xa9cdd4), 1, 5, 0.028)
  }
  function trunk(p: V, size: number, near: boolean) {
    const a = r(0, TAU),
      h = r(12, 23),
      c = tone([0x206267, 0x283657, 0x3e6451, 0x335775][Math.floor(random() * 4)], r(0.63, 1.08))
    const top = polar(p, a, r(1.3, 4), h)
    const line = path(
      [shift(p, 0, -1, 0), shift(p, 0, 1.7, 0), polar(p, a, 1.1, h * 0.54), top],
      12,
    )
    // Swellings, folds and narrow waists carry mould from the roots up into the canopy.
    const core = new T.CatmullRomCurve3(line)
    const width = (t: number, u: number) =>
      size *
      (0.85 -
        0.41 * t +
        0.24 * Math.exp(-t * 18) +
        0.13 * cos(19 * t + a) +
        0.07 * cos(38 * t + u)) *
      (1 + 0.13 * cos(u * 4 + 6 * t) + 0.078 * sin(u * 7 - t * 8))
    const surface = (t: number, u: number) => polar(core.getPoint(t), u, width(t, u))
    b.grid(near ? 34 : 17, near ? 24 : 11, true, (t, u) => {
      const dark = 0.83 + 0.15 * cos(t * 32 + a) + 0.19 * sin(u * TAU * 5 + t * 10)
      b.vertex(surface(t, u * TAU), c.clone().multiplyScalar(dark))
    })
    shade(p, size * 2.2)
    for (let j = 0; j < 4; j++) {
      const angle = a + j * 2.37
      const fork = polar(line[8], angle, r(1, 3), r(1, 4))
      b.tube(
        path([line[6], polar(line[7], angle, 1.14, 0.5), fork, shift(fork, 0.5, 2, 1)], 7),
        size * 0.59,
        0.08,
        7,
        c,
        tone(0x315357),
      )
      b.ball(fork, 2.7, 1.55, 2.67, tone(0x214f4a), 0, 7)
      if (!near) continue
      const tip = polar(p, angle, size * r(1.9, 3.5))
      if (
        abs(offset(tip.x, tip.z)) < 1 ||
        reserved(tip, 0.15) ||
        reserved(p.clone().lerp(tip, 0.5))
      )
        continue
      tip.y = floor(tip.x, tip.z) - 0.17
      const knee = p.clone().lerp(tip, 0.54)
      knee.y += 0.57 * size
      b.tube(path([line[1], knee, tip], 7), size * 0.63, 0.076, 9, c, tone(0x54816a), 0, 0, 0.115)
      shade(knee, size)
    }
    if (!near) return
    // Fans colonise one face of the trunk in overlapping tiers.
    if (cos(p.z * 2 + p.x) > 0.08) {
      const face = Math.atan2(-p.z, -p.x) + (offset(p.x, p.z) < 0 ? PI : 0)
      for (let k = 0; k < 8; k++) {
        const angle = face + 0.45 * sin(k * 0.85 + a)
        const q = surface(0.083 + k * 0.017, angle)
        families.fan(
          polar(q, angle, -0.092),
          size * (0.53 + 0.22 * cos(k * 1.29)),
          angle,
          tone(0xdc7643),
        )
      }
    }
    for (let k = 0; k < 13; k++) {
      const t = r(0.07, 0.54),
        u = r(0, TAU),
        q = surface(t, u)
      const w = size * r(0.065, 0.22)
      const tint = tone(k % 4 ? 0x486977 : 0x718686)
      b.ball(q, w, r(0.77, 2) * w, w, tint, 0.015, 9)
      if (k % 4 === 2) head(polar(q, u, w * 1.12), w * 0.78, k === 2)
      if (k % 3 === 1) {
        const end = polar(q, u, w * 0.83, -w * r(2, 6))
        b.tube([q, polar(q, u, w * 0.56, -w), end], w * 0.64, 0.01, 6, tint, tone(0x4e676c))
      }
    }
    for (let j = 0; j < 8; j++) {
      const u = r(0, TAU),
        start = r(0.07, 0.39)
      for (let k = 0; k < 87; k++) {
        const a = u + r(-0.3, 0.3),
          t = start + r(-0.024, 0.024)
        hair(
          surface(t, a),
          new V(cos(a), -0.24, sin(a)),
          r(0.027, 0.082),
          0.022,
          tone(0x85aeb0),
          0.048,
        )
      }
    }
  }
  const spawns: { matrix: T.Matrix4; color: T.Color }[] = []
  function parasol(p: V, height: number) {
    const q = shift(p, 0, -0.13, 0),
      a = r(0, TAU)
    const size = height * r(0.86, 1.2)
    const mat = new T.Matrix4().compose(
      q,
      new T.Quaternion().setFromEuler(new T.Euler(r(-0.13, 0.13), a, r(-0.14, 0.14))),
      new V(size, height, size),
    )
    const tint = new T.Color(r(0.74, 1.09), r(0.85, 1.06), r(0.87, 1.1))
    spawns.push({ matrix: mat, color: tint })
    shade(q, height * 0.48)
  }
  function arch(d: number, h: number) {
    const points = []
    for (let k = 0; k <= 10; k++) {
      const a = (k * PI) / 10
      const p = place(d + 0.67 * sin(3 * a), -cos(a) * 4.22)
      p.y = h * sin(a) - 0.37
      points.push(p)
    }
    const arc = path(points, 30)
    b.tube(arc, 0.86, 0.54, 17, tone(0x253948), tone(0x406966), 0, 0, 0.153)
    for (let j = 0; j < 6; j++) {
      const trace = arc.map((p, k) => polar(p, k * 0.52 + j, 0.7, 0.48 * sin(k * 0.61 + j)))
      b.tube(trace, 0.08, 0.035, 5, tone(0x557666), tone(0x3c6a61))
    }
    for (let j = 4; j < 27; j++) {
      const top = arc[j],
        a = r(0, TAU)
      if (j % 2 === 0) silk(top, Math.min(r(1.5, 3.1), top.y - 2.65), a, 0.25)
      const w = r(0.085, 0.33),
        len = Math.max(0.5, Math.min(top.y - 2.9, r(0.62, 2.44)))
      const base = polar(top, a, 0.31, -0.38),
        tip = polar(base, a, 0.26, -len)
      b.tube(
        path([top, base, polar(base, a, 0.09, -len * 0.61), tip], 7),
        w,
        0.008,
        7,
        tone(0x294443),
        tone(0x557277),
        0,
        0,
        0.11,
      )
      if (j % 3 === 1) head(polar(top, a, 0.76, -0.29), r(0.095, 0.27), j % 2 === 0)
    }
  }
  // Very large forms frame the trail; the central lane stays open.
  for (let sector = 0; sector < 10; sector++) {
    const start = sector * 8
    for (let j = 0; j < 19; j++) {
      const d = start + r(0, 8),
        q = place(d, j < 6 ? -r(5.7, 10.6) : r(6, 20))
      if (!reserved(q, 0.53)) trunk(q, r(0.82, 1.94), false)
    }
    for (const side of [-1, 1]) {
      const p = place(start + r(1, 5), side * r(4.2, 5.35))
      if (start === 48 && side === -1) p.copy(place(51, -7.6))
      if (shore(p.x, p.z) > 5.6 && !reserved(p, 1)) trunk(p, r(1.08, 1.68), true)
      const pillar = place(start + r(5.6, 7.9), side * r(2.8, 3.85))
      if (!reserved(pillar, 0.78) && shore(pillar.x, pillar.z) > 5.3 && !(side < 0 && start === 48))
        trunk(pillar, r(0.71, 1.15), true)
      for (let j = 0; j < 10; j++) {
        const d = start + r(0, 8),
          sideways = side * r(1.7, 5.6)
        const u = place(d, sideways)
        if (shore(u.x, u.z) > 5.3 && !reserved(u))
          rock(u, r(0.26, 1.12) * (side === -1 && ((d > 47 && d < 55) || d < 5) ? 0.32 : 1))
      }
    }
    b.finish(scene, solid)
  }
  for (const [d, h] of [
    [10, 5.85],
    [19, 5.4],
    [23.3, 5.85],
    [46, 4.92],
    [61.5, 5.4],
    [76, 5.7],
  ])
    arch(d, h)
  b.finish(scene, solid)
  // A calcified spiral, half sunk in the bank and colonised by mould.
  const fossil = mesh('Whorl')
  const origin = place(54, -3.68)
  origin.y = 2.47
  const spiralMatrix = new T.Matrix4().compose(
    origin,
    new T.Quaternion().setFromEuler(new T.Euler(0.12, -0.3, -0.94)),
    new V(1.97, 1.97, 1.97),
  )
  const base = fossil.attributes.position,
    col = fossil.attributes.color
  for (let i = 0; i < base.count; i++) {
    const p = new V().fromBufferAttribute(base, i).applyMatrix4(spiralMatrix)
    const color = new V(col.getX(i) ** 0.455, col.getY(i) ** 0.455, col.getZ(i) ** 0.455)
    b.vertex(
      p,
      color.lerp(tone(0x627d85), 0.53).multiplyScalar(0.44 + 0.38 * smooth(0.2, 2.5, p.y)),
      0.04,
    )
  }
  for (let i = 0; i < fossil.index!.count; i++) b.indices.push(fossil.index!.getX(i))
  b.finish(scene, solid)
  for (let i = 0; i < 10; i++) {
    const start = i * 8
    for (let j = 0; j < 80; j++) {
      const d = start + r(0, 8),
        side = j % 2 ? 1 : -1,
        s = r(1.1, 5.89)
      const p = place(d, side * s)
      if (shore(p.x, p.z) < 5.01 || (side < 0 && d > 47 && d < 55)) continue
      if (reserved(p, 0.15)) {
        if (j % 6 === 0) pins(p, 0.28)
        continue
      }
      const w = Math.min(1, s - 0.62) * (j >= 16 ? 0.83 : 1) * (side < 0 && d < 5 ? 0.48 : 1)
      if (j < 16) {
        const h = r(1.28, 4.1) * w * (i === 2 || i === 3 ? 1 : 0.77)
        crozier(p, h, r(0, TAU), i === 2 ? 0 : j % 4)
        shade(p, h * 0.32)
      } else if (j < 45) {
        const rad = w * r(0.145, 0.58)
        bulb(p, rad, j % 6 === 0)
        shade(p, rad * 1.47)
      } else if (j < 61) {
        pins(p, r(0.28, 0.97), j % 5 === 0)
        shade(p, 0.34)
      } else if (j === 62) {
        parasol(p, 0.82 * w)
      } else {
        const h = w * r(0.19, 1.21)
        crozier(p, h, r(0, TAU), j % 5 === 0 ? 2 : 0)
        shade(p, h * 0.34)
      }
    }
    b.finish(scene, solid)
  }
  // Clusters on the outside of a bend silhouette against gaps in the trunks.
  for (const [d, side, h] of [
    [18.8, 1.76, 2.83],
    [20.4, 2.06, 1.62],
    [21.11, 1.55, 0.96],
    [22.31, -2.36, 3.06],
    [2.83, 1.84, 1.58],
    [8.77, 2.08, 2.7],
    [43, 1.8, 3.6],
    [58.5, -1.54, 1.93],
    [66, -1.79, 2.33],
    [75.5, -2.1, 2.53],
  ]) {
    const p = place(d, side)
    const a = (-TAU * d) / 80 + (side > 0 ? -PI / 2 : PI / 2)
    crozier(p, h, a, 0, true)
    crozier(place(d - 0.51, side + 0.03), h * 0.49, a + 0.35, 0, true)
    shade(p, h * 0.23)
  }
  b.finish(scene, solid)
  for (let k = 0; k < spawns.length; k += 5) {
    const group = spawns.slice(k, k + 5)
    const field = new T.InstancedMesh(mesh('Parasol'), caps, group.length)
    group.forEach(({ matrix, color }, i) => {
      field.setMatrixAt(i, matrix)
      field.setColorAt(i, color)
    })
    scene.add(field)
  }
  for (let sector = 0; sector < 10; sector++) {
    families.sector(sector)
    b.finish(scene, solid)
    mat.sector(sector)
    if (b.xyz.length) b.finish(scene, ridge)
  }
  mat.shoal()
  families.landmarks()
  b.finish(scene, solid)
  blossoms(scene, kit, shade)
  barriers(b, shade, glow)
  b.finish(scene, ridge)
  // Ground pigment includes contact occlusion painted by every plant above.
  const soil = kit.paint('bank')
  // Match normals on duplicated tile edges, including corners shared by four tiles.
  const seams = new Map<
    number,
    { normal: T.BufferAttribute | T.InterleavedBufferAttribute; index: number }[]
  >()
  for (let row = 0; row < 384; row += 64)
    for (let col = 0; col < 384; col += 64) {
      b.grid(64, 64, false, (t, u, i, j) => {
        i += row
        j += col
        const x = (j - 192) / 8,
          z = (i - 192) / 8,
          y = floor(x, z)
        const lush = felt(x, z)
        const edge = smooth(
          0.03,
          2.8,
          abs(offset(x, z)) + 0.47 * sin(x * 2 + z * 1.8) + 0.52 * cos(z * 2.12),
        )
        const color = tone(0x397471).lerp(tone(0x85af70), lush)
        color.lerp(tone(0x224663), edge * 0.43)
        color.multiplyScalar(
          (ao[Math.min(i, 383) * 384 + Math.min(j, 383)] * 0.82 + 0.18) *
            (0.99 + 0.045 * cos(i * 52.89 + j * 71.08)),
        )
        b.vertex(new V(x, y, z), color)
      })
      const normal = b.finish(scene, soil).attributes.normal
      for (let i = 0; i <= 64; i++)
        for (let j = 0; j <= 64; j++) {
          if (i !== 0 && i !== 64 && j !== 0 && j !== 64) continue
          const key = (row + i) * 385 + col + j
          if (!seams.has(key)) seams.set(key, [])
          seams.get(key)!.push({ normal, index: i * 65 + j })
        }
    }
  for (const shared of seams.values()) {
    if (shared.length < 2) continue
    const n = new V()
    for (const { normal, index } of shared) n.add(new V().fromBufferAttribute(normal, index))
    n.normalize()
    for (const { normal, index } of shared) normal.setXYZ(index, n.x, n.y, n.z)
  }
  kit.uniforms.pool.value.copy(pool)
  b.grid(1, 1, false, (u, v) => b.vertex(shift(pool, u * 12 - 6, 0, v * 12 - 6), tone(0x65d9bf)))
  b.finish(scene, kit.paint('water'))
  pollen(scene, kit, lights)
}
