import * as T from 'three'
import { rng, TAU } from './path'

// Seamless micro-relief. R = mycelial cords, G = nap, B = grains, A = shaded relief.
// Draw once in texel space, wrapping every stroke across both tile boundaries.
export function feltMap() {
  const n = 2048,
    mask = n - 1,
    pixels = new Uint8Array(n * n * 4),
    random = rng(9134)
  const { sin, cos, floor, max, min } = Math
  const index = (x: number, y: number) => ((y & mask) * n + (x & mask)) * 4
  function dab(x: number, y: number, r: number, c: number, value: number) {
    const inv = 1 / (r * r)
    for (let j = floor(y - r); j <= y + r; j++)
      for (let k = floor(x - r); k <= x + r; k++) {
        const d = ((k - x) ** 2 + (j - y) ** 2) * inv
        if (d >= 1) continue
        const i = index(k, j) + c
        pixels[i] = max(pixels[i], (1 - d) * value)
      }
  }
  // Local changes of direction form tufts, broken up by tiny seed clusters.
  for (let j = 0; j < 4500; j++) {
    const u = random() * n,
      v = random() * n,
      a = random() * TAU
    const dotted = j % 7 === 0
    for (let k = 0; k < 39; k++) {
      const x = u + 52 * (random() + random() - 1),
        y = v + 52 * (random() + random() - 1)
      if (dotted) {
        dab(x, y, 1.4 + random() ** 2 * 6, 2, 104 + random() * 150)
        continue
      }
      const angle = a + random() * 0.85 + 0.014 * (y - v),
        size = 4 + random() * 16
      const strength = 80 + random() * 168
      for (let i = 0; i < size; i++)
        dab(x + cos(angle) * i, y + sin(angle) * i, 1.74, 1, strength * (1 - i / size))
    }
  }
  function branch(x: number, y: number, angle: number, len: number, r: number, depth: number) {
    let turn = 0
    const fork = 0.24 + random() * 0.5
    for (let i = 0; i < len; i++) {
      const t = i / len
      turn = turn * 0.88 + (random() - 0.5) * 0.042
      angle += turn
      x += cos(angle)
      y += sin(angle)
      const w = r * (1 - t * 0.54)
      dab(x, y, 1.2 + w * 1.35, 0, depth ? 140 : 92)
      dab(x, y, 0.9 + w * 0.69, 0, depth ? 255 : 174)
      if (i % 5 === 0) dab(x + random() * 6 - 3, y + random() * 6 - 3, random() * 2.4, 2, 197)
      if (depth && (i === floor(len * fork) || i === floor(len * 0.92))) {
        branch(
          x,
          y,
          angle + (random() > 0.5 ? 1 : -1) * (0.37 + random() * 0.72),
          len * (0.42 + random() * 0.32),
          r * 0.63,
          depth - 1,
        )
      }
    }
  }
  for (let j = 0; j < 19; j++) {
    const x = random() * n,
      y = random() * n
    for (let i = 0; i < 6; i++)
      branch(x, y, i * 1.047 + random() * 0.7, 109 + random() * 211, 2.4 + random() * 4.1, 3)
  }
  function height(i: number) {
    return pixels[i] + pixels[i + 1] * 0.47 + pixels[i + 2] * 0.83
  }
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const slope = height(index(x + 1, y + 1)) - height(index(x - 1, y - 1))
      pixels[index(x, y) + 3] = min(255, max(0, 128 + slope * 0.57))
    }
  const tex = new T.DataTexture(pixels, n, n)
  tex.wrapS = tex.wrapT = T.RepeatWrapping
  tex.minFilter = T.LinearMipmapLinearFilter
  tex.magFilter = T.LinearFilter
  tex.generateMipmaps = true
  tex.anisotropy = 8
  tex.needsUpdate = true
  return tex
}
