import { Vector3 as V } from 'three'
export const TAU = Math.PI * 2,
  length = 80
export const stations = ['枝菌林', '绒菌廊', '暗水潭', '螺壳谷', '孢子巢']
export const wrap = (d: number) => ((d % length) + length) % length
export const mix = (a: number, b: number, t: number) => a + (b - a) * t
export function smooth(a: number, b: number, x: number) {
  const u = Math.max(0, Math.min(1, (x - a) / (b - a)))
  return u * u * (3 - 2 * u)
}
export function rng(seed: number) {
  return () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296
}
const { sin, cos, abs, hypot } = Math
const radius = (a: number) => 12.55 + 1.07 * sin(3 * a) + 0.48 * sin(5 * a + 0.25)
export function offset(x: number, z: number) {
  return hypot(x, z) - radius(Math.atan2(x, z))
}
export const ground = (a: number) => 0.26 * sin(2 * a + 0.3) + 0.11 * sin(5 * a - 1)
export const water = -0.15
const poolAngle = (TAU * 36) / length
export const pool = new V(
  sin(poolAngle) * (radius(poolAngle) + 1.5),
  water,
  cos(poolAngle) * (radius(poolAngle) + 1.5),
)
export const shore = (x: number, z: number) =>
  hypot(x - pool.x, z - pool.z) + 0.22 * sin(x * 1.7 + z * 0.69) + 0.2 * cos(z * 2.12)
// Keep the same breaks in the tree line so the seeded placement of the grove stays stable.
export const nurseries = [
  { d: 11.7, side: -7.95, size: 0.83, turn: -0.14, level: 0.94 },
  { d: 38.1, side: 9.8, size: 0.8, turn: 2.83, level: 0.88 },
  { d: 72, side: 8.9, size: 0.87, turn: 0.05, level: 0.8 },
].map((n) => {
  const angle = (n.d * TAU) / length,
    r = radius(angle) + n.side
  return {
    ...n,
    center: new V(r * sin(angle), n.level, r * cos(angle)),
    yaw: angle - Math.PI / 2 + n.turn,
  }
})
// Continuous colony field shared by the soil, cushion geometry and tuft distribution.
// There is no hard boundary at the camera track.
export function felt(x: number, z: number) {
  const bend = x + 0.32 * sin(z * 3.27) + 0.14 * sin(x * 3.31 - z * 4.2)
  return smooth(
    -0.82,
    0.97,
    0.61 * sin(bend * 2.12 + z * 1.11) +
      0.51 * cos(z * 2.69 - x * 0.72) +
      0.32 * sin(5.5 * x + 4.3 * z) +
      0.17 * cos(9 * x - 5 * z),
  )
}
// The ridge is continuous in route coordinates. Its crown cuts across the track
// at an angle, leaving a steeper face at each side and a saddle at the centre.
export const crossings = [
  { d: 6.15, h: 2.23, span: 1.79, tilt: 0.27, wood: false },
  { d: 14, h: 1.72, span: 1.19, tilt: -0.33, wood: true },
  { d: 27.6, h: 3.17, span: 2.48, tilt: 0.22, wood: false },
  { d: 55.82, h: 2.51, span: 1.66, tilt: 0.32, wood: true },
  { d: 69.54, h: 2.17, span: 1.87, tilt: -0.4, wood: false },
]
type Crossing = (typeof crossings)[number]
export function crown(c: Crossing, s: number) {
  return c.d + c.tilt * s + 0.13 * sin(s * 1.78 + c.d) - 0.13 * sin(c.d)
}
function relief(d: number, s: number) {
  if (abs(s) > 6.4) return 0
  let h = 0
  for (const c of crossings) {
    if (abs(d - c.d) > 7.4) continue
    const x = abs(d - crown(c, s)) / c.span
    if (x > 2.1) continue
    const ridge = c.wood
      ? Math.sqrt(Math.max(0, 1 - x * x))
      : smooth(1.12, 0.52, x) * (1 - 0.24 * x * x)
    const foot = smooth(2.1, 0, x) * 0.65
    const shoulder = smooth(0.46, 2.4, abs(s))
    const shape = (1 + shoulder * (0.29 + 0.17 * cos(s * 3 + c.d))) * smooth(6.4, 3.5, abs(s))
    h += c.h * shape * Math.max(ridge, foot)
  }
  // Short ravines below the arches open into wider pools of light.
  return (
    h -
    (0.52 * smooth(4, 0, abs(d - 20.5)) +
      0.63 * smooth(3.9, 0, abs(d - 45)) +
      0.45 * smooth(3.6, 0, abs(d - 75.5))) *
      smooth(4, 1, abs(s))
  )
}
export function floor(x: number, z: number) {
  const a = Math.atan2(x, z),
    r = hypot(x, z),
    d = abs(r - radius(a))
  const travel = wrap((a * length) / TAU)
  const rise = smooth(0.19, 4.1, d)
  const bank =
    0.83 + 0.48 * sin(x * 1.04 + z * 0.55) + 0.32 * cos(z * 1.76) + 0.22 * cos(x * 2.74 + z * 0.62)
  const h =
    ground(a) +
    rise * bank +
    0.043 * sin(x * 3.51 + z * 2.11) * cos(z * 2.4) +
    0.075 * cos(z * 1.4 - x) +
    0.127 * felt(x, z) +
    0.041 * sin(4.1 * x - 3.76 * z)
  // Keep the edge of the square water mesh buried below a rolling bank.
  const edge = shore(x, z)
  const rim = Math.max(h, water + 0.14)
  return (
    mix(water - 0.55, mix(rim, h, smooth(8.96, 10.4, edge)), smooth(3.6, 5.38, edge)) +
    relief(travel, r - radius(a)) * smooth(6.45, 7.9, edge)
  )
}
export function place(d: number, side = 0) {
  const a = (d / length) * TAU,
    r = radius(a) + side
  const x = r * sin(a),
    z = r * cos(a)
  return new V(x, floor(x, z), z)
}
export function eye(d: number) {
  const p = place(d)
  const u = wrap(d)
  let lift = 0
  for (const c of crossings) {
    const progress = Math.abs(u - c.d)
    lift += c.h * smooth(c.span + 2.73, 0.21, progress)
  }
  lift -=
    0.5 * smooth(4, 0, abs(u - 20.5)) +
    0.56 * smooth(3.9, 0, abs(u - 45)) +
    0.43 * smooth(3.6, 0, abs(u - 75.5))
  p.y =
    lift +
    ground((d / length) * TAU) +
    1.56 +
    0.16 * sin(((d * TAU) / length) * 3) +
    0.12 * smooth(5.5, 3, shore(p.x, p.z))
  return p
}
