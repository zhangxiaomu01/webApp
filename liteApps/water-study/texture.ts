import * as T from 'three'

// Periodic directional spectrum. Integrate integer harmonics once at startup.
// RG store signed slopes, B the surface height, A a broader low-frequency swell.
export function surfaceTexture() {
  const n = 256,
    count = n * n
  const fields = Array.from({ length: 4 }, () => new Float32Array(count))
  const sine = Float32Array.from({ length: n }, (_, i) => Math.sin((i * 2 * Math.PI) / n))
  let seed = 1949
  const rand = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296
  for (let k = 0; k < 86; k++) {
    const wide = k < 20
    const a = wide ? 1 + Math.floor(rand() * 4) : 5 + Math.floor(19 * rand() ** 1.6)
    const b = Math.round((rand() - 0.5) * (wide ? 6 : 3 + a * 0.68))
    const phase = Math.floor(rand() * n)
    const weight = (0.45 + 0.55 * rand()) / (wide ? 1 : a)
    for (let j = 0; j < n; j++) {
      let t = phase + b * j
      for (let i = j * n; i < (j + 1) * n; i++, t += a) {
        if (wide) fields[3][i] += weight * sine[t & 255]
        else {
          const slope = weight * sine[(t + 64) & 255]
          fields[0][i] += a * slope
          fields[1][i] += b * slope
          fields[2][i] += weight * sine[t & 255]
        }
      }
    }
  }
  const data = new Uint8ClampedArray(4 * count)
  fields.forEach((field, ch) => {
    const scale = 43 / Math.sqrt(field.reduce((s, x) => s + x * x, 0) / count)
    for (let i = 0; i < count; i++) data[4 * i + ch] = 128 + field[i] * scale
  })
  const tex = new T.DataTexture(new Uint8Array(data.buffer), n, n)
  tex.wrapS = tex.wrapT = T.RepeatWrapping
  tex.generateMipmaps = true
  tex.minFilter = T.LinearMipmapLinearFilter
  tex.magFilter = T.LinearFilter
  tex.anisotropy = 2
  tex.needsUpdate = true
  return tex
}
