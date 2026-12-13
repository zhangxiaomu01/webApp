import * as T from 'three'
import { Kit } from './model'
import { coast } from './coast'

// Two banks of a tidal creek. The gap between them uses the actual sea shader.
export function country(golden: boolean) {
  const k = new Kit()
  const box = k.box.bind(k),
    rod = k.rod.bind(k)
  const grass = golden ? '#a4b447' : '#87b644'
  const crops = golden
    ? ['#deb744', '#edc764', '#bbbc48', '#d59e37']
    : ['#98bc32', '#bed547', '#65ab4a', '#acd846']
  const timber = '#865d43'
  const { ground, road, front, height, bend, stones } = coast(Math.random() * Math.PI * 2, golden)
  // Connect successive cross sections. Winding is kept consistent for flat shading.
  function strip(start: number, end: number, point: (x: number) => number[][], color: string) {
    const vertices: number[] = []
    let last = point(start)
    const count = Math.ceil((end - start) / 1.3)
    for (let i = 1; i <= count; i++) {
      const next = point(start + ((end - start) * i) / count)
      vertices.push(...last[0], ...last[1], ...next[0], ...last[1], ...next[1], ...next[0])
      last = next
    }
    const geo = new T.BufferGeometry()
    geo.setAttribute('position', new T.Float32BufferAttribute(vertices, 3))
    geo.computeVertexNormals()
    k.add(geo, color, 0, 0, 0)
  }
  for (const side of [-1, 1]) {
    const start = side < 0 ? -95 : 3,
      end = side < 0 ? -3 : 95
    const width = (x: number) => 1 - 0.58 * T.MathUtils.smoothstep(Math.abs(x), 70, 93)
    const band = (left: number, right: number, y: number, color: string) =>
      strip(
        start,
        end,
        (x) => [
          [x, y, road(x) + left * width(x)],
          [x, y, road(x) + right * width(x)],
        ],
        color,
      )
    band(-2.3, 2.3, 0.75, '#c29e61')
    band(-2.08, 2.08, 0.775, '#e8c889')
    for (const s of [-1, 1]) band(s * 0.91 - 0.2, s * 0.91 + 0.2, 0.788, '#d9b676')
    // Stepped patchwork fields with narrow grassy margins and planted rows.
    for (let i = 0; i < 7; i++) {
      const a = 7.5 + i * 11.1,
        b = a + 10.57
      const lo = side < 0 ? -b : a,
        hi = side < 0 ? -a : b
      for (let j = 0; j < 3; j++) {
        const c = crops[Math.floor(Math.random() * crops.length)]
        const depth = (x: number, t: number) =>
          T.MathUtils.lerp(road(x) - 3.4, -54 + 2.2 * Math.sin(x * 0.16), t)
        const y = 0.749 + 0.014 * j
        strip(
          lo,
          hi,
          (x) => [
            [x, y, depth(x, (j + 0.968) / 3)],
            [x, y, depth(x, j / 3)],
          ],
          c,
        )
        for (let row = 0; row < 8; row++) {
          const offset = (j + 0.04 + row * 0.115) / 3
          strip(
            lo,
            hi,
            (x) => [
              [x, y + 0.013, depth(x, offset + 0.004)],
              [x, y + 0.013, depth(x, offset)],
            ],
            grass,
          )
        }
      }
    }
    for (let i = 0; i < 154; i++) {
      const x = side * (4.2 + Math.random() * 98)
      const z = front(x) - 3.65 - Math.random() * 1.35
      if (height(x, z) < 0.68 || z < road(x) + 2.87) continue
      const h = 0.13 + Math.random() * 0.33
      k.add(
        new T.IcosahedronGeometry(1).scale(0.63, h, 0.45),
        i % 3 === 0 ? '#568541' : '#82a836',
        x,
        0.74,
        z,
      )
      if (i % 3 === 0) {
        for (let j = 0; j < 4; j++) {
          const bloom = new T.IcosahedronGeometry(0.075 + Math.random() * 0.068)
          k.add(
            bloom,
            j === 0 ? '#fffad4' : '#ffce33',
            x + Math.random() * 0.55,
            0.77 + h,
            z + Math.random() * 0.21,
          )
        }
      }
    }
    for (let i = 0; i < 11; i++) {
      const x = side * (4 + i * 3.2),
        z = road(x) + 2.5
      rod([x, 0.71, z], [x, 1.5, z], 0.075, '#eee7d6')
      if (i < 10)
        rod([x, 1.38, z], [x + side * 3.2, 1.38, road(x + side * 3.2) + 2.5], 0.048, '#f8f0db')
    }
  }
  // A small wooden road bridge and a footpath turning inland along the canal.
  for (let i = 0; i < 25; i++) {
    const x = (i - 12) * 0.25
    box(x, 0.68, road(x), 0.24, 0.25, 5.09, i % 2 ? timber : '#a47e56')
    if (i % 6 === 0)
      for (const s of [-1, 1]) {
        const z = road(x) + s * 2.4
        box(x, 0.82, z, 0.14, 1.64, 0.14, timber)
        if (i < 24) rod([x, 1.54, z], [x + 1.5, 1.54, road(x + 1.5) + s * 2.4], 0.075, timber)
      }
  }
  for (const [x, h, z] of stones) {
    const r = 0.14 + Math.random() * 0.48
    const rock = new T.DodecahedronGeometry(r).scale(1, 0.67, 0.83)
    k.add(rock, Math.random() < 0.5 ? '#847e68' : '#a79578', x, h, z)
  }
  // A smaller trail follows the creek and disappears into the meadow.
  strip(
    -58,
    road(5),
    (z) => {
      const w = 0.94 * T.MathUtils.smoothstep(z, -58, -42)
      const x = 5 + 0.65 * Math.sin(0.2 * z)
      return [
        [x + w, 0.768, z],
        [x - w, 0.768, z],
      ]
    },
    '#d8b77b',
  )
  const sign = road(-11) - 2.7
  rod([-11, 0.7, sign], [-11, 3.1, sign], 0.072, '#59584e')
  box(-11, 2.8, sign, 1.56, 0.61, 0.12, '#326886')
  for (const s of [-1, 1])
    rod([-11.48, 2.8, sign + 0.08], [-11.23, 2.8 + s * 0.18, sign + 0.08], 0.037, '#f7ead3')
  box(-10.91, 2.8, sign + 0.08, 1.12, 0.063, 0.05, '#f7ead3')
  // Small roadside bus stop with a bench.
  const x = 42,
    z = road(x) - 2.78
  rod([x, 0.7, z], [x, 3.32, z], 0.055, timber)
  rod([x, 3.14, z], [x, 3.14, z + 0.12], 0.41, '#d8653e', 0.41, 22)
  box(x, 3.14, z + 0.13, 0.66, 0.12, 0.03, '#fff0c7')
  box(x, 2.35, z, 0.53, 0.77, 0.09, '#fff2d8')
  box(x - 2, 1.24, z, 2.6, 0.14, 0.67, timber)
  for (const s of [-1, 1]) box(x - 2 + s, 1, z, 0.14, 0.62, 0.47, '#46484a')
  const details = k.finish()
  const pos = details.geometry.getAttribute('position')
  for (let i = 0; i < pos.count; i++) pos.setX(i, bend(pos.getX(i), pos.getZ(i)))
  details.geometry.computeVertexNormals()
  const group = new T.Group()
  group.add(ground, details)
  return group
}
