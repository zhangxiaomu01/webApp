import * as T from 'three'
import { rng, smooth } from './path'

// Seamless material for close silhouettes. R stores pigment, GB the two
// tangent-space slopes and A the exposed margins of flakes and pores.
export function surfaceMap() {
  const size = 1024,
    mask = size - 1
  const seed = rng(21574)
  const pixels = new Uint8Array(size * size * 4)
  const heights = new Float32Array(size * size)
  const random = new Float32Array(256 * 256)
  for (let i = 0; i < random.length; i++) random[i] = seed() - 0.5
  const { floor, abs, min, max } = Math
  const idx = (x: number, y: number) => (y & mask) * size + (x & mask)
  const byte = (x: number) => min(255, max(0, Math.round(x)))
  // Each octave spans a power-of-two lattice and wraps before interpolation.
  function noise(u: number, v: number, w: number, h: number) {
    const x = u * w,
      y = v * h,
      i = floor(x),
      j = floor(y)
    const a = x - i,
      b = y - j,
      s = a * a * (3 - 2 * a),
      t = b * b * (3 - 2 * b)
    const left = i & (w - 1),
      right = (i + 1) & (w - 1),
      top = (j & (h - 1)) * 256,
      bottom = ((j + 1) & (h - 1)) * 256
    return (
      (random[top + left] * (1 - s) + random[top + right] * s) * (1 - t) +
      (random[bottom + left] * (1 - s) + random[bottom + right] * s) * t
    )
  }
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      const i = idx(x, y),
        u = x / size,
        v = y / size
      const bend = 0.039 * noise(u, v, 8, 8) + 0.007 * noise(u, v, 32, 32)
      const a = u + bend,
        b = v + 0.033 * noise(u + 0.41, v, 8, 8)
      const fold = noise(a, b, 32, 16) + 0.36 * noise(a, b, 64, 32) + 0.13 * noise(a, b, 128, 128)
      const chips = noise(a, b, 64, 64) + 0.34 * noise(a, b, 128, 128)
      const grain = noise(a, b, 256, 64)
      const fleck = noise(u, v, 256, 256)
      const crack = 1 - smooth(0.012, 0.081, abs(fold))
      const exposed = smooth(0.032, 0.08, fold) * (1 - smooth(0.08, 0.145, fold))
      const lobe = smooth(0.045, 0.105, chips)
      const high = exposed * (0.58 + 0.64 * chips) + 0.23 * lobe
      const relief =
        0.32 * fold + 0.22 * chips - 0.235 * crack + 0.13 * high + 0.105 * grain + 0.081 * fleck
      heights[i] = relief
      pixels[i * 4] = byte(126 + relief * 218 + grain * 43 + fleck * 38)
      pixels[i * 4 + 3] = byte(208 * high)
    }
  // Local packets of small dark pits, each with a raised collar.
  for (let k = 0; k < 350; k++) {
    const cx = seed() * size,
      cy = seed() * size
    for (let j = 0; j < 12; j++) {
      const x0 = cx + (seed() + seed() - 1) * 32,
        y0 = cy + (seed() + seed() - 1) * 38
      const r = 1.6 + seed() ** 3 * 6,
        h = r * (1 + seed() * 0.62)
      for (let y = floor(y0 - h * 1.4); y <= y0 + h * 1.4; y++)
        for (let x = floor(x0 - r * 1.4); x <= x0 + r * 1.4; x++) {
          const i = idx(x, y),
            d = ((x - x0) / r) ** 2 + ((y - y0) / h) ** 2
          const lip = 1 - smooth(0, 0.58, abs(d - 0.96)),
            hole = 1 - smooth(0.21, 0.84, d)
          heights[i] += 0.14 * lip - 0.29 * hole
          pixels[4 * i] = byte(pixels[4 * i] + lip * 39 - hole * 81)
          pixels[4 * i + 3] = max(pixels[4 * i + 3], lip * 171)
        }
    }
  }
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      const p = idx(x, y) * 4
      pixels[p + 1] = byte(128 + 286 * (heights[idx(x - 1, y)] - heights[idx(x + 1, y)]))
      pixels[p + 2] = byte(128 + 286 * (heights[idx(x, y - 1)] - heights[idx(x, y + 1)]))
    }
  const tex = new T.DataTexture(pixels, size, size)
  tex.wrapS = tex.wrapT = T.RepeatWrapping
  tex.magFilter = T.LinearFilter
  tex.minFilter = T.LinearMipmapLinearFilter
  tex.generateMipmaps = true
  tex.anisotropy = 4
  tex.needsUpdate = true
  return tex
}
