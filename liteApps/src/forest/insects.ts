import * as T from 'three'
import { Vector3 as V } from 'three'
import { Bed, tone, shift } from './mesh'
import { floor, nurseries } from './path'
import type { LightKit } from './light'

const { sin, cos, PI } = Math
const curve = (points: V[], n = 9) => new T.CatmullRomCurve3(points).getPoints(n)
const ink = tone(0x0a1020),
  joint = tone(0x252339),
  steel = tone(0x3d657c)
const up = new V(0, 1, 0)
function group(parent: T.Object3D, x = 0, y = 0, z = 0) {
  const child = new T.Group()
  parent.add(child)
  child.position.set(x, y, z)
  return child
}
export function insects(scene: T.Scene, kit: LightKit) {
  const mat = kit.paint('carapace')
  const b = new Bed()
  const tick: Array<(t: number) => void> = []
  for (const [species, nest] of nurseries.entries()) {
    const root = group(scene)
    root.name = ['青脊巨甲', '泽行长角', '棘背节虫'][species]
    root.position.copy(nest.center)
    root.scale.setScalar(nest.size)
    root.rotation.y = nest.yaw
    const shell = tone([0x325d72, 0x5d7571, 0x304d66][species])
    const thorax = group(root, 0, 0.94)
    const head = group(thorax, 0, 0, 1.39)
    const liftBody = [1.03, 1.23, 0.82][species]
    thorax.scale.set([1, 0.73, 1.17][species], [1, 0.81, 1.19][species], 1)
    head.scale.setScalar(species === 2 ? 0.79 : 1)
    if (species === 1) {
      for (const s of [-1, 1]) {
        const horn = curve([
          new V(s * 0.3, 0.18, 0.91),
          new V(s * 0.54, 0.7, 0.67),
          new V(s * 0.68, 1.18, 0.1),
          new V(s * 0.36, 1.48, -0.71),
        ])
        b.tube(horn, 0.124, 0.008, 10, shell, tone(0xa69076))
        for (let i = 4; i < 9; i++) {
          b.tube([horn[i], shift(horn[i], s * 0.19, 0.21, -0.21)], 0.054, 0.001, 6, steel, ink)
        }
      }
    }
    // Profile the overlapping chitin plates from one scalloped lower edge to the other.
    function plate(p: V, w: number, h: number, len: number, base: V, peak: number) {
      b.grid(14, 38, false, (t, u) => {
        const angle = (u - 0.5) * PI * 1.23
        const middle = cos((t - 0.5) * PI)
        const cuff = 1 - 0.16 * (1 - middle) - 0.14 * Math.pow(1 - t, 14)
        const x = w * sin(angle) * cuff
        const crest = Math.exp(-angle * angle * 42)
        const y =
          h * cos(angle) * (0.79 + 0.21 * middle) +
          crest * peak * (1 - t) ** 2 +
          0.017 * sin(angle * 16 + t * 4) * middle
        const z =
          len * (t - 0.5) -
          0.26 * h * (1 - cos(angle)) -
          0.12 * crest * (1 - t) -
          0.044 * cos(angle * 5)
        const seam = t < 0.083 || t > 0.975 || u < 0.04 || u > 0.96
        const tint = seam ? ink : base.clone().multiplyScalar(0.88 + 0.12 * middle + crest * 0.19)
        b.vertex(shift(p, x, y, z), tint)
      })
    }
    b.ball(new V(0, -0.076, -0.37), 0.814, 0.62, 1.97, joint, 0, 31)
    const count = species === 2 ? 8 : 5
    for (let i = 0; i < count; i++) {
      const t = i / (count - 1)
      const r = species === 2 ? 0.91 + 0.21 * sin(t * 4) : 0.59 + 0.43 * sin(t * 2.6 + 0.06)
      const p = new V(0, -0.14 + 0.15 * t, -1.98 + 2.72 * t)
      plate(p, r, 0.93 * r, 2.72 / (count - 1) + 0.27, shell, 0.14)
      for (const side of [-1, 1]) {
        const start = shift(p, side * 0.69 * r, 0.47 * r, -0.07)
        const length = (species === 2 ? 0.48 : 0.235) * (0.86 + 0.38 * sin(i * 2 + 0.42))
        b.tube(
          curve(
            [
              start,
              shift(start, side * 0.118, 0.18, -0.09),
              shift(start, side * length * 0.62, length + 0.165, -0.26),
            ],
            6,
          ),
          0.128,
          0.003,
          9,
          shell,
          ink,
        )
        const jointCenter = shift(p, side * 0.95 * r, -0.214, -0.145)
        b.ball(jointCenter, 0.093, 0.138, 0.141, ink, 0, 9)
        b.ball(shift(jointCenter, side * 0.044, 0.004, 0), 0.063, 0.078, 0.08, steel, 0, 8)
      }
    }
    b.ball(new V(0, -0.05, -2.18), 0.455, 0.42, 0.45, shell, 0, 17)
    b.ball(new V(0, 0, 0.999), 0.79, 0.58, 0.64, ink, 0, 23)
    plate(new V(0, 0, 1.08), 0.83, 0.715, 0.89, shell, 0.36)
    b.finish(thorax, mat)
    b.ball(new V(0, -0.115, 0.25), 0.628, 0.495, 0.677, shell, 0, 26)
    for (let i = 0; i < 6; i++) {
      const y = -0.17 - i * 0.053
      const z = 0.921 - i * i * 0.004
      b.tube(
        curve(
          [
            new V(-0.27, y, 0.812),
            new V(-0.105, y - 0.029, z),
            new V(0, y - 0.052, z + 0.03),
            new V(0.105, y - 0.029, z),
            new V(0.27, y, 0.812),
          ],
          6,
        ),
        0.024,
        0.018,
        6,
        ink,
        ink,
      )
    }
    plate(new V(0, 0.01, 0.31), 0.639, 0.415, 0.873, shell, 0.098)
    // Pronotum extends into a hooked nasal horn.
    const nose = species === 1 ? 0.96 : 0.53
    b.tube(
      curve([new V(0, 0.15, 0.49), new V(0, 0.21, 0.78), new V(0, 0.26, 1), new V(0, nose, 1.18)]),
      0.178,
      0.009,
      12,
      steel,
      ink,
    )
    for (const sign of [-1, 1]) {
      const eye = new V(sign * 0.506, 0.056, 0.553)
      b.ball(eye, 0.245, 0.247, 0.213, ink, 0, 19)
      b.ball(shift(eye, sign * 0.046, 0.019, 0.041), 0.22, 0.218, 0.192, steel, 0, 19)
      const lens = shift(eye, sign * 0.089, 0.023, 0.087)
      b.ball(lens, 0.177, 0.18, 0.164, tone(species === 2 ? 0xd39687 : 0x72b8cd), 0.52, 21)
      b.ball(shift(lens, sign * 0.086, 0.086, 0.092), 0.044, 0.047, 0.039, tone(0xe1f2f5), 0.95, 10)
      for (let i = 0; i < 3; i++) {
        const dot = new V(sign * (0.41 - i * 0.068), -0.195 - i * 0.04, 0.729)
        b.ball(dot, 0.034, 0.036, 0.058, ink, 0, 7)
      }
    }
    b.finish(head, mat)
    for (const s of [-1, 1]) {
      const jaw = group(head, s * 0.32, -0.34, 0.58)
      const fang = curve([
        new V(),
        new V(s * 0.21, -0.065, 0.239),
        new V(s * 0.189, -0.105, 0.61),
        new V(-s * 0.148, 0.081, 0.859),
      ])
      b.tube(fang, 0.175, 0.004, 11, shell, ink)
      for (const k of [3, 5, 7])
        b.tube([fang[k], shift(fang[k], -s * 0.174, 0.01, 0.129)], 0.076, 0.002, 7, steel, ink)
      b.finish(jaw, mat)
      const feeler = group(head, s * 0.42, 0.239, 0.52)
      const tip = new V(s * 0.79, species === 1 ? 1.42 : 0.79, 1.23)
      b.tube(
        curve([new V(), new V(s * 0.216, 0.326, 0.41), new V(s * 0.6, 0.64, 0.82), tip], 17),
        0.048,
        0.012,
        7,
        ink,
        steel,
      )
      b.ball(tip, 0.024, 0.027, 0.043, tone(0x94c4cf), 0.48, 9)
      b.finish(feeler, mat)
      tick.push((t) => {
        jaw.rotation.y = s * (0.012 + 0.128 * sin(t * 1.43))
        feeler.rotation.y = s * 0.155 * sin(t * 0.93 + s)
        feeler.rotation.x = 0.14 * sin(t * 0.79 + species + s)
      })
    }
    // Two rigid links solve the supporting triangle against a fixed foothold.
    function link(radius: number, tip: number) {
      const parent = group(root)
      const spine = curve(
        [new V(), new V(radius * 0.29, 0.26, 0), new V(-radius * 0.2, 0.84, 0), new V(0, 1, 0)],
        8,
      )
      b.tube(spine, radius, tip, 10, shell, steel)
      b.ball(new V(), radius * 1.17, radius * 0.95, radius * 1.17, joint, 0, 11)
      for (const y of [0.19, 0.34, 0.49]) {
        b.tube(
          [new V(0, y, 0), new V(radius * 1.66, y - 0.102, 0)],
          radius * 0.36,
          0.002,
          6,
          steel,
          ink,
        )
      }
      b.finish(parent, mat)
      const axis = new V()
      return (a: V, z: V) => {
        parent.position.copy(a)
        axis.subVectors(z, a)
        parent.scale.y = axis.length()
        parent.quaternion.setFromUnitVectors(up, axis.normalize())
      }
    }
    const world = new V(),
      dir = new V(),
      bend = new V(),
      knee = new V(),
      hip = new V()
    for (let i = 0; i < 3; i++)
      for (const side of [-1, 1]) {
        const z = (i - 1) * 1.08
        const upper = link(0.13, 0.086),
          lower = link(0.096, 0.04)
        const foot = group(root, side * (i === 1 ? 1.77 : 1.45), 0, z * 1.57)
        b.tube(
          [new V(0, 0.073, 0), new V(side * 0.072, 0, 0.14), new V(side * 0.11, -0.042, 0.32)],
          0.078,
          0.009,
          6,
          joint,
          ink,
        )
        b.finish(foot, mat)
        const phase = PI * (i + (side > 0 ? 1 : 0)) + 0.37 * i
        tick.push((t) => {
          const cycle = 0.89 * t + phase
          const lift = Math.max(0, sin(cycle)) ** 5
          foot.position.z = z * 1.57 + 0.145 * cos(cycle)
          world
            .copy(foot.position)
            .multiplyScalar(nest.size)
            .applyAxisAngle(up, nest.yaw)
            .add(nest.center)
          foot.position.y = (floor(world.x, world.z) - nest.level) / nest.size + 0.03 + 0.169 * lift
          hip
            .set(side * 0.65, -0.12, z)
            .multiply(thorax.scale)
            .add(thorax.position)
          dir.subVectors(foot.position, hip)
          const length = dir.length()
          dir.normalize()
          bend.set(side * 0.59, 1, z * 0.26)
          bend.addScaledVector(dir, -dir.dot(bend)).normalize()
          knee
            .copy(hip)
            .lerp(foot.position, 0.46)
            .addScaledVector(bend, Math.sqrt(Math.max(0.1, 1.19 - 0.25 * length * length)))
          upper(hip, knee)
          lower(knee, foot.position)
        })
      }
    tick.unshift((t) => {
      thorax.position.y = liftBody + 0.044 * sin(t * 1.31 + species)
      thorax.position.z = 0.056 * sin(t * 0.89)
      head.rotation.y = 0.106 * sin(0.68 * t + species)
      head.rotation.x = 0.057 + 0.089 * cos(0.77 * t + species)
    })
  }
  return (t: number) => {
    for (const move of tick) move(t)
  }
}
