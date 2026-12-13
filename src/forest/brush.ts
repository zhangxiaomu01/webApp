import * as T from 'three'
import { rng } from './path'

// A tile of gouache marks. Wide overlapping washes, dragged bristles and
// small clusters of contrasting flecks are sampled in the object's rest pose.
export function brushMap() {
  const n = 512
  const pixels = new Uint8Array(n * n * 4)
  const random = rng(32417)
  function stroke(
    cx: number,
    cy: number,
    length: number,
    width: number,
    a: number,
    channel: number,
    value: number,
  ) {
    const dx = Math.cos(a),
      dy = Math.sin(a)
    const bend = (random() - 0.5) * width
    const extentX = Math.ceil(Math.abs(dx * length) + width * 1.5)
    const extentY = Math.ceil(Math.abs(dy * length) + width * 1.5)
    for (let j = -extentY; j <= extentY; j++)
      for (let i = -extentX; i <= extentX; i++) {
        const u = (dx * i + dy * j) / length
        if (Math.abs(u) > 1) continue
        const v = (-dy * i + dx * j + bend * u * u) / width
        const coverage = Math.min(1, (1 - u * u - v * v + 0.19 * u) * 5)
        if (coverage <= 0) continue
        const k =
          4 * (((Math.floor(cy) + j) & (n - 1)) * n + ((Math.floor(cx) + i) & (n - 1))) + channel
        pixels[k] += coverage * (value - pixels[k])
      }
  }
  for (let i = 0; i < 640; i++) {
    const x = random() * n,
      y = random() * n,
      a = random() * 1.2 - 0.6
    const value = 35 + random() * 203
    const len = 10 + random() * 31
    for (let j = 0; j < 4; j++) {
      stroke(
        x + random() * 12,
        y + random() * 14,
        len * (0.65 + random() * 0.35),
        3 + random() * 8,
        a,
        0,
        value,
      )
    }
    for (let j = 0; j < 5; j++) {
      stroke(
        x + random() * 18,
        y + random() * 16,
        len * (0.18 + random() * 0.41),
        0.8 + random() * 2,
        a + 0.12 * random(),
        1,
        90 + random() * 165,
      )
    }
    if (i % 3 === 0)
      for (let j = 0; j < 6; j++) {
        stroke(
          x + random() * 28,
          y + random() * 19,
          2 + random() * 5,
          1.1 + random() * 2,
          a + 0.25,
          2,
          130 + random() * 125,
        )
      }
  }
  const map = new T.DataTexture(pixels, n, n)
  map.wrapS = map.wrapT = T.RepeatWrapping
  map.magFilter = T.LinearFilter
  map.minFilter = T.LinearMipmapLinearFilter
  map.generateMipmaps = true
  map.anisotropy = 4
  map.needsUpdate = true
  return map
}
