import type { carpentry } from './cabin'
import { random } from './palette'

export function furnishing(
  { box, rod }: Pick<ReturnType<typeof carpentry>, 'box' | 'rod'>,
  pot: (x: number, y: number, d: number, s: number) => void,
) {
  const rnd = random(431)
  const oak = 0xa56238,
    dark = 0x512d24,
    linen = 0xffdda2,
    green = 0x4e8068
  // Timber wainscot, ceiling beams and a woven rug.
  box(-13.207, 0.505, 29.23, 0.074, 0.68, 7.1, oak, 1)
  box(-7.587, 0.505, 27.153, 0.074, 0.68, 2.94, oak, 1)
  box(-7.587, 0.505, 31.232, 0.074, 0.68, 2.875, oak, 1)
  box(-10.4, 0.505, 32.731, 5.7, 0.79, 0.071, oak, 1)
  for (const d of [26.34, 28.39, 30.54, 32.61]) box(-10.4, 3.67, d, 5.79, 0.212, 0.168, dark)
  box(-10.21, 0.502, 28.41, 3.15, 0.014, 2.95, 0xad4331)
  for (const a of [-1, 1])
    for (const i of [0, 1, 2]) {
      box(
        -10.21,
        0.517,
        28.41 + a * (1.401 - i * 0.077),
        3.13,
        0.008,
        0.035,
        i === 1 ? green : linen,
      )
    }
  // Round dining table with three chairs and breakfast dishes.
  const tx = -10.12,
    tz = 28.39
  rod([tx, 0.524, tz], [tx, 0.64, tz], 0.4, dark, 0.215, 18)
  rod([tx, 0.64, tz], [tx, 1.29, tz], 0.164, oak, 0.098, 14)
  rod([tx, 1.29, tz], [tx, 1.394, tz], 0.905, oak, 0.919, 32)
  rod([tx, 1.394, tz], [tx, 1.416, tz], 0.926, linen, 0.925, 32)
  for (const [a, b] of [
    [-1, 0],
    [0, 1],
    [1, 0],
  ]) {
    const x = tx + a * 1.045,
      d = tz + b * 1.045
    box(x, 0.963, d, 0.51, 0.064, 0.51, green)
    for (const i of [-1, 1]) {
      for (const j of [-1, 1]) box(x + i * 0.213, 0.52, d + j * 0.213, 0.058, 0.46, 0.058, oak)
      box(
        x + a * 0.231 + b * i * 0.212,
        0.985,
        d + b * 0.231 + a * i * 0.212,
        0.049,
        0.649,
        0.049,
        oak,
      )
    }
    for (const h of [1.331, 1.508])
      box(
        x + a * 0.231,
        h,
        d + b * 0.231,
        0.5 - 0.43 * Math.abs(a),
        0.107,
        0.5 - 0.43 * Math.abs(b),
        green,
      )
    const u = tx + a * 0.656,
      v = tz + b * 0.656
    rod([u, 1.42, v], [u, 1.448, v], 0.136, linen, 0.187, 18)
    rod(
      [u + b * 0.238, 1.42, v + a * 0.238],
      [u + b * 0.238, 1.56, v + a * 0.238],
      0.058,
      0x91c7bc,
      0.079,
      12,
    )
  }
  pot(tx, 1.417, tz, 1.24)
  // Pendant and its luminous underside.
  rod([tx, 2.68, tz], [tx, 3.75, tz], 0.018, dark)
  rod([tx, 2.611, tz], [tx, 2.76, tz], 0.107, 0xbc7435, 0.051, 11)
  rod([tx, 2.388, tz], [tx, 2.64, tz], 0.392, 0xba4829, 0.106, 24)
  rod([tx, 2.372, tz], [tx, 2.402, tz], 0.402, 0xffbf55, 0.394, 24)
  box(tx, 2.27, tz, 0.176, 0.182, 0.176, 0xffeb94, 4)
  // A run of bookcases along the left wall, with uneven stacks and gaps.
  const colors = [0x92432e, 0x5a866f, 0x347396, 0xefa335, 0xc65b46, 0xf8d292]
  for (const d of [26.72, 28.09, 29.46]) {
    box(-13.189, 0.53, d, 0.066, 2.39, 1.36, dark)
    for (const sign of [-1, 1]) box(-12.974, 0.525, d + 0.646 * sign, 0.47, 2.41, 0.065, oak)
    for (let i = 0; i < 6; i++) {
      const h = 0.54 + i * 0.469
      box(-12.954, h, d, 0.496, 0.061, 1.37, oak)
      if (i === 5) break
      for (let k = 0; k < 12; k++) {
        if (k > 7 && rnd() < 0.42) break
        const y = 0.236 + rnd() * 0.151,
          z = d - 0.55 + k * 0.098
        box(-12.918, h + 0.061, z, 0.316, y, 0.093, colors[Math.floor(rnd() * 6)])
        box(-12.758, h + y * 0.77, z, 0.009, 0.019, 0.081, linen)
      }
    }
  }
  // Lake-blue sofa and a pair of cushions against the back wall.
  box(-11.147, 0.614, 32.102, 2.614, 0.421, 0.93, 0x266467)
  box(-11.147, 1.029, 32.431, 2.55, 0.672, 0.26, 0x46807b)
  for (const s of [-1, 1]) {
    box(-11.147 + 1.197 * s, 0.78, 32.06, 0.225, 0.592, 0.96, green)
    box(-11.147 + s * 0.555, 1.037, 31.995, 1.08, 0.147, 0.663, 0x86af8a)
    box(-11.147 + s * 0.747, 1.179, 32.17, 0.458, 0.446, 0.185, s === 1 ? 0xf3ab49 : 0xcd5542)
  }
  box(-11.147, 2.011, 32.62, 1.73, 1.038, 0.1, dark)
  box(-11.147, 2.076, 32.555, 1.61, 0.908, 0.043, linen)
  box(-11.147, 2.164, 32.526, 1.428, 0.732, 0.028, 0x7bbdcb)
  box(-11.147, 2.164, 32.502, 1.428, 0.237, 0.029, green)
  rod([-10.86, 2.645, 32.51], [-10.86, 2.645, 32.47], 0.147, 0xffc965, 0.147, 21)
  // Writing desk and reading lamp in the bay.
  box(-11.89, 1.189, 24.64, 2.34, 0.107, 0.681, oak, 2)
  for (const x of [-12.92, -10.87])
    for (const d of [24.38, 24.9]) box(x, 0.5, d, 0.09, 0.705, 0.09, dark)
  pot(-12.32, 1.296, 24.57, 1.32)
  for (const [x, y, z] of [
    [-11.3, 1.3, 24.64],
    [-12.22, 0.51, 30.91],
  ]) {
    rod([x, y, z], [x, y + 0.064, z], 0.159, oak, 0.115)
    const h = y + (y < 1 ? 1.58 : 0.591)
    rod([x, y, z], [x, h, z], 0.024, dark)
    rod([x, h - 0.073, z], [x, h + 0.211, z], 0.258, 0xffbb51, 0.13, 15)
  }
}
