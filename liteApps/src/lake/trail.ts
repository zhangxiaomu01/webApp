import { CatmullRomCurve3, Vector3, MathUtils } from 'three'

export const stops = ['观湖台', '花径', '庭院', '廊下']
export const distances = [0, 0.39, 0.62, 1]
const trail = new CatmullRomCurve3(
  [
    [0, 1.65, 0],
    [-3.755, 1.7, 0],
    [-5.56, 1.815, 0.29],
    [-6.26, 1.87, 3.67],
    [-7.37, 1.874, 8.95],
    [-7.25, 1.86, 13],
    [-6.42, 1.88, 16.7],
    [-6.35, 1.876, 19.42],
    [-4.52, 1.88, 21.25],
    [-2.68, 1.89, 23.8],
    [-2.32, 1.9, 26.1],
    [-2.59, 1.92, 28.74],
  ].map(([x, y, d]) => new Vector3(x, y, -d)),
)
export const trailLength = trail.getLength()
export function viewpoint(progress: number) {
  const t = MathUtils.clamp(progress, 0, 1)
  const k = MathUtils.smoothstep(t, 0.31, 0.746)
  const end = MathUtils.smoothstep(t, 0.755, 1)
  return {
    position: trail.getPointAt(t),
    yaw: 0.092 * MathUtils.smoothstep(t, 0, 0.31) - 0.526 * k - 1.63 * end,
    pitch: 0.167 * k - 0.281 * end,
  }
}
export function lane(d: number) {
  return -6.29 - 0.99 * Math.exp(-(((d - 10.5) / 4.9) ** 2)) + 0.275 * Math.min(0, d - 1) ** 2
}
