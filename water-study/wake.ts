import * as T from 'three'

// The rails are straight. Solve one half of the water about their centreline.
// Coordinates are in metres. One texel is 16 cm, with the train 52 m from
// the trailing edge. Water stays in world space as the mesh follows the train.
const nx = 448,
  nz = 160,
  cell = 0.16,
  rear = 52
const tick = 1 / 45,
  c2 = ((1.82 * tick) / cell) ** 2
// The train advances along +X. Only the leading corners displace fresh water.
export const nose = 7.12 + 6.74

export function createWake() {
  let h = new Float32Array(nx * nz),
    old = new Float32Array(nx * nz)
  const damp = new Float32Array(nx * nz)
  const pixels = new Uint8ClampedArray(nx * nz * 4)
  const texture = new T.DataTexture(new Uint8Array(pixels.buffer), nx, nz)
  texture.minFilter = texture.magFilter = T.LinearFilter
  const transform = new T.Vector4(1 / (nx * cell), 1 / (nz * cell), 0, 0.5 / nz)
  // Absorb outgoing waves at the three open edges.
  for (let z = 0; z < nz; z++)
    for (let x = 0; x < nx; x++) {
      const border = Math.min(x, nx - 1 - x, nz - 1 - z)
      // Sleepers dissipate the inward lobe before it crosses the rails.
      // Without this loss it returns as a near-copy of the outer crest.
      const railLoss = 0.043 * Math.max(0, 1 - (z / 7) ** 2) ** 2
      damp[z * nx + x] = 0.9922 - railLoss - 0.36 * Math.max(0, 1 - border / 18) ** 2
    }
  let offset = 0,
    elapsed = 0,
    travel = 0,
    covered = 0,
    still = 0

  function advance(step: number) {
    offset += step
    covered += step
    // Shift whole cells only. Pass the fractional remainder to the shader.
    const shift = Math.floor(offset / cell)
    if (shift) {
      for (const field of [h, old]) {
        field.copyWithin(0, shift)
        for (let i = nx; i <= field.length; i += nx) {
          field[i - nx] = 0
          field.fill(0, i - shift, i)
        }
      }
      offset -= shift * cell
    }
    if (step > 0) {
      // Start just outside the body so the crest is visible at the nose.
      // Apply displacement to both time levels to avoid a net velocity bias.
      const x0 = (rear + nose + offset - 0.5 * step) / cell
      // Passing sleepers and rail joints send occasional stronger ripples
      // through the wake. Phase follows the track, not the frame rate.
      const track = covered + nose
      const pulse = Math.max(0, Math.cos(track * 1.43 + 0.82 * Math.sin(track * 0.54))) ** 4
      const power = step * (1.04 + 0.13 * Math.sin(track * 2.3) + 0.52 * pulse)
      for (let x = Math.floor(x0) - 5; x <= Math.ceil(x0) + 5; x++) {
        const a = power * Math.exp(-0.5 * ((x - x0) / 1.84) ** 2)
        for (let z = 2; z <= 17; z++) {
          const t = (z - 9.25) / 2
          const delta = a * t * Math.exp(-0.5 * t * t)
          h[z * nx + x] += delta
          old[z * nx + x] += delta
        }
      }
    }
    // Damped wave equation. Mirror the innermost row across the track.
    for (let z = 0; z < nz - 1; z++) {
      const back = z === 0 ? nx : -nx
      for (let i = z * nx + 1, end = (z + 1) * nx - 1; i < end; i++) {
        const lap = h[i - 1] + h[i + 1] + h[i + back] + h[i + nx] - 4 * h[i]
        old[i] = h[i] + (h[i] - old[i]) * damp[i] + c2 * lap
      }
    }
    const temp = h
    h = old
    old = temp
  }
  function publish() {
    for (let z = 0; z < nz - 1; z++) {
      for (let i = z * nx + 1, end = (z + 1) * nx - 1; i < end; i++) {
        pixels[i * 4] = 128 + 260 * (h[i + 1] - h[i - 1])
        pixels[i * 4 + 1] = 128 + 260 * (h[i + nx] - h[z ? i - nx : i + nx])
        pixels[i * 4 + 2] = 128 + 240 * h[i]
        pixels[i * 4 + 3] = Math.abs(h[i] - old[i]) * 1350
      }
    }
    texture.needsUpdate = true
  }
  function update(dt: number, distance: number) {
    if (distance > 0) still = 0
    else still += dt
    if (still > 14) {
      if (still - dt <= 14) {
        h.fill(0)
        old.fill(0)
        publish()
        elapsed = travel = 0
      }
      return
    }
    elapsed += dt
    travel += distance
    let changed = false
    while (elapsed + 1e-9 >= tick) {
      const step = travel * Math.min(1, tick / elapsed)
      advance(step)
      elapsed -= tick
      travel -= step
      changed = true
    }
    if (changed) publish()
    transform.z = ((rear + offset + travel) / cell + 0.5) / nx
  }
  // Start undisturbed so the first wave actually travels past both cars.
  update(0, 0)
  publish()
  return { texture, transform, update }
}
