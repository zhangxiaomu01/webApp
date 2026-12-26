import * as T from 'three'

// Density around a full turn of the horizon, sampled from the sea upwards.
// The third axis runs from the viewer into the bank. The field contains no
// baked lighting or colour, so the same forms work from sunrise to moonlight.
export function towerField() {
  const width = 1024,
    height = 96,
    depth = 80
  const data = new Uint8Array(width * height * depth)
  const turn = 2 * Math.PI
  const unit = width / turn
  let seed = 27743
  function sample() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return seed / 4294967296
  }
  function puff(x: number, y: number, z: number, rx: number, ry: number, rz: number) {
    const cx = x * unit,
      cy = y * unit,
      cz = z * depth
    const sx = rx * unit,
      sy = ry * unit,
      sz = rz * unit
    for (let k = Math.max(0, Math.floor(cz - sz)); k <= Math.min(depth - 1, cz + sz); k++) {
      for (let j = Math.max(0, Math.floor(cy - sy)); j <= Math.min(height - 1, cy + sy); j++) {
        const a = 1 - ((k - cz) / sz) ** 2 - ((j - cy) / sy) ** 2
        if (a <= 0) continue
        const row = (k * height + j) * width
        const half = sx * Math.sqrt(a)
        for (let i = Math.ceil(cx - half); i <= cx + half; i++) {
          const index = row + (((i % width) + width) % width)
          const mass = a - ((i - cx) / sx) ** 2
          data[index] = Math.max(data[index], Math.round(255 * mass))
        }
      }
    }
  }
  // Arrange independent updrafts along irregular, broken condensation lines.
  // Each line has its own floor, wind shear and off-centre region of lift.
  // Values are longitude, span, cloud base, potential rise and lateral drift.
  const fronts = [
    [-1.126, 0.47, 0.088, 0.206, -0.067],
    [-0.758, 0.205, 0.068, 0.063, 0.036],
    [-0.165, 0.49, 0.091, 0.138, -0.022],
    [0.169, 0.22, 0.068, 0.054, 0.017],
    [0.58, 0.43, 0.089, 0.216, 0.067],
    [1.03, 0.24, 0.155, 0.095, 0.031],
    [1.535, 0.61, 0.07, 0.168, -0.076],
    [2.03, 0.31, 0.106, 0.062, -0.029],
    [2.57, 0.41, 0.102, 0.216, -0.083],
    [3.16, 0.33, 0.069, 0.086, 0.042],
    [3.65, 0.545, 0.084, 0.153, 0.042],
    [4.18, 0.32, 0.117, 0.194, -0.059],
    [4.61, 0.25, 0.081, 0.074, 0.04],
  ]
  for (const [center, span, base, rise, lean] of fronts) {
    const peak = 0.25 + 0.5 * sample()
    const depthCenter = 0.44 + 0.17 * sample()
    const count = Math.ceil(span * (15 + sample() * 11))
    const spread = span / count
    for (let i = 0; i < count; i++) {
      const u = (i + 0.12 + 0.76 * sample()) / count
      const lift = Math.exp(-((u - peak) ** 2) / 0.066)
      const height = rise * (0.16 + 0.84 * lift) * (0.51 + 0.59 * sample())
      const foot = base + 0.023 * (sample() - 0.5)
      const x = center + span * (u - 0.5)
      const z = depthCenter + 0.38 * (sample() - 0.5)
      const width = spread * (0.73 + 0.54 * sample()) * (0.55 + 0.45 * Math.sin(Math.PI * u))
      // Air spreads in long thin shelves at the condensation level. Leave
      // some breaks at the foot and let weaker columns detach downwind.
      if (sample() > 0.27)
        puff(x, foot, z, width * 1.48, 0.014 + 0.021 * sample(), 0.052 + 0.08 * sample())
      const steps = Math.max(1, Math.ceil(height / 0.042))
      const tilt = lean * (height / rise) + 0.052 * (sample() - 0.5)
      let wander = 0
      for (let j = 0; j < steps; j++) {
        const t = (j + 0.62) / steps
        wander += 0.026 * (sample() - 0.5)
        const dx = x + tilt * t * t + wander
        const dy = foot + Math.min(height, width * 3.1) * t
        const dz = z + 0.09 * (sample() - 0.5)
        const r = Math.min(0.064, width * (0.68 + 0.52 * sample()))
        const ry = Math.min(0.034 + height * 0.123, r * (0.55 + 0.48 * sample()))
        puff(dx, dy, dz, r, ry, r * 1.95)
        // Irregular side branches: add several scales but never a uniform
        // necklace of spheres around each core.
        const branches = 2 + Math.floor(6 * sample())
        for (let b = 0; b < branches; b++) {
          const angle = turn * sample()
          const radius = r * (0.19 + 0.52 * sample())
          const offset = 0.62 + 0.65 * sample()
          const bx = dx + Math.cos(angle) * r * offset
          const by = dy + Math.sin(angle) * ry * offset
          const bz = dz + (sample() - 0.5) * r * 2.5
          puff(bx, by, bz, radius * 1.23, radius * 0.92, radius * 2.1)
          if (sample() > 0.43) {
            const small = radius * (0.31 + 0.31 * sample())
            puff(
              bx - radius * 0.92,
              by + small * (sample() - 0.4),
              bz,
              small * 1.6,
              small,
              small * 2,
            )
          }
        }
      }
    }
    // Low scraps carried away from the main updraft.
    for (let i = 0; i < 7; i++) {
      const r = 0.009 + sample() * 0.026
      puff(
        center - span * (0.25 + sample() * 0.36),
        base + 0.04 * (sample() - 0.45),
        0.2 + 0.55 * sample(),
        r * 1.35,
        r * 0.46,
        r * 1.8,
      )
    }
  }
  const tex = new T.Data3DTexture(data, width, height, depth)
  tex.format = T.RedFormat
  tex.wrapS = T.RepeatWrapping
  tex.magFilter = tex.minFilter = T.LinearFilter
  tex.needsUpdate = true
  return tex
}

// A periodic inverted Worley field. Splat each cell's feature point into the
// surrounding voxels once, so the shader can sample rounded lobes cheaply.
export function billowField() {
  const size = 64,
    cell = 8
  const field = new Uint8Array(size ** 3)
  let seed = 7949
  function jitter() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return (seed / 4294967296) * cell
  }
  for (let k = 0; k < size; k += cell)
    for (let j = 0; j < size; j += cell)
      for (let i = 0; i < size; i += cell) {
        const cx = i + jitter(),
          cy = j + jitter(),
          cz = k + jitter()
        for (let z = Math.ceil(cz - cell); z < cz + cell; z++)
          for (let y = Math.ceil(cy - cell); y < cy + cell; y++) {
            const row = ((z & (size - 1)) * size + (y & (size - 1))) * size
            const remain = cell * cell - (z - cz) ** 2 - (y - cy) ** 2
            if (remain <= 0) continue
            const half = Math.sqrt(remain)
            for (let x = Math.ceil(cx - half); x < cx + half; x++) {
              const index = row + (x & (size - 1))
              field[index] = Math.max(
                field[index],
                (255 * (remain - (x - cx) ** 2)) / (cell * cell),
              )
            }
          }
      }
  const tex = new T.Data3DTexture(field, size, size, size)
  tex.format = T.RedFormat
  tex.wrapS = tex.wrapT = tex.wrapR = T.RepeatWrapping
  tex.magFilter = tex.minFilter = T.LinearFilter
  tex.needsUpdate = true
  return tex
}
