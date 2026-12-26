import * as T from 'three'

const { smoothstep, lerp } = T.MathUtils
const { sin, cos, abs, max, min } = Math
const terrainMaterial = new T.MeshLambertMaterial({ vertexColors: true })
const shallowsMaterial = new T.MeshLambertMaterial({
  vertexColors: true,
  transparent: true,
  depthWrite: false,
  polygonOffset: true,
  polygonOffsetFactor: -1,
  polygonOffsetUnits: -1,
})

// Round the joins of the four boundaries instead of intersecting straight edges.
function blend(a: number, b: number, r: number) {
  const h = max(0, r - abs(a - b)) / r
  return min(a, b) - r * h * h * 0.25
}

export function coast(phase: number, golden: boolean) {
  const lane = (x: number) => -13.8 + 2.15 * sin(x * 0.077 + phase) + 1.1 * cos(x * 0.143)
  const road = (x: number) => lane(x) - 0.063 * max(0, abs(x) - 69) ** 2
  const front = (x: number) =>
    min(-4.4, lane(x) + 7.6 + 1.05 * sin(x * 0.23 + phase) + 0.44 * sin(x * 0.53))
  // Bend the creek behind the bridge. The same mapping is applied to the field edges.
  const bend = (x: number, z: number) =>
    x +
    (1 - smoothstep(abs(x), 6, 30)) *
      smoothstep(-z, 19, 47) *
      (4.3 * sin(z * 0.12 + phase) + 1.6 * cos(z * 0.21))

  function shore(x: number, z: number) {
    const u = abs(x),
      v = -z
    const headland =
      109 + 4.4 * sin(v * 0.125 + phase + x * 0.019) + 2.4 * sin(v * 0.249 + x * 0.011)
    const back = 98 + 4.7 * cos(x * 0.097 + phase) + 2.1 * sin(x * 0.235)
    const mouth = 1.38 + smoothstep(v, 22, 84) * (1.6 + 0.85 * sin(v * 0.22 + phase))
    const cross = blend(front(x) - z, back - v, 12)
    const outer = blend(cross, headland - u, 39)
    const inner = (u - mouth) * 2.95
    return blend(outer, inner, 6)
  }

  function height(x: number, z: number, d = shore(x, z)) {
    const u = abs(x),
      v = -z
    const width = 3.6 + 0.62 * sin(x * 0.16 + z * 0.27 + phase)
    // Retain a level shoulder at the bridge even when a cove curves towards the lane.
    const shoulder =
      smoothstep(u, 1.7, 2.9) *
      (1 - smoothstep(u, 89, 94)) *
      (1 - smoothstep(abs(z - road(x)), 2.72, 4.4))
    const bank = lerp(-0.39, 0.72, max(shoulder, smoothstep(d, -1.65, width)))
    const inland = smoothstep(d, 4, 21)
    const ridge =
      10 +
      3.4 * sin(x * 0.099 + phase) +
      2.55 * cos(x * 0.2 - phase) +
      0.54 * sin(x * 0.5 + v * 0.12)
    const spine = 76 + 4 * sin(x * 0.148 + phase)
    const peak = Math.exp(-(((v - spine) / 11) ** 2))
    const foothill = Math.exp(-(((v - 59 - 3 * cos(x * 0.22)) / 9) ** 2))
    const hills =
      (ridge * peak + (4 + 1.6 * cos(x * 0.23 + phase)) * foothill) * smoothstep(v, 43, 57)
    const bluff =
      (2.3 + 0.8 * sin(z * 0.23 + x * 0.26)) * smoothstep(u, 86, 98) * smoothstep(v, 17, 37)
    return bank + inland * (hills * smoothstep(u, 7, 21) + bluff)
  }

  // A continuous surface from below sea level through the beach and up to the ridges.
  // Plane rows run from the rear coast towards the rail, with upward-facing normals.
  const mesh = new T.PlaneGeometry(248, 112, 496, 224).rotateX(-Math.PI / 2)
  const vertices = mesh.getAttribute('position')
  const colors = new Float32Array(vertices.count * 3)
  const waterColors = new Float32Array(vertices.count * 4)
  const turquoise = new T.Color('#4bc8c6')
  const lightSand = new T.Color('#e5dfa9')
  const wet = new T.Color('#bba275'),
    sand = new T.Color('#efd69a')
  const verge = new T.Color('#94ab48'),
    meadow = new T.Color(golden ? '#acb946' : '#87b644')
  const hill = new T.Color('#548754'),
    mountain = new T.Color('#395f68')
  const c = new T.Color()
  const stones: number[][] = []
  for (let i = 0; i < vertices.count; i++) {
    const x = vertices.getX(i),
      z = vertices.getZ(i) - 56
    const d = shore(x, z),
      h = height(x, z, d)
    const worldX = bend(x, z)
    vertices.setXYZ(i, worldX, h, z)
    const fleck = 0.5 * sin(0.83 * x + z * 0.37) + 0.35 * cos(z * 0.86 - x * 0.59)
    // Preserve reflected cloud detail in the shallows, fading out completely in deep water.
    c.copy(turquoise)
      .lerp(lightSand, smoothstep(d, -0.95, 0.57))
      .toArray(waterColors, i * 4)
    waterColors[i * 4 + 3] =
      smoothstep(d, -2.9 + 0.45 * fleck, 0.64) * (0.36 + 0.24 * smoothstep(d, -0.27, 0.66))
    c.copy(wet)
      .lerp(sand, smoothstep(h, -0.05, 0.21))
      .lerp(verge, smoothstep(h + fleck * 0.08, 0.2, 0.52))
      .lerp(meadow, smoothstep(h, 0.48, 0.72))
      .lerp(hill, smoothstep(h, 0.78, 3.9))
      .lerp(mountain, smoothstep(h + fleck * 0.38, 3, 13))
      .multiplyScalar(1 + fleck * 0.065)
      .toArray(colors, i * 3)
    if (h > -0.16 && h < 0.22 && Math.random() < 0.042) stones.push([x, h, z])
  }
  mesh.setAttribute('color', new T.BufferAttribute(colors, 3))
  mesh.computeVertexNormals()
  // Only submit the narrow strip of triangles that touches the waterline.
  const border = new T.BufferGeometry()
  const points: number[] = [],
    tint: number[] = []
  const index = mesh.index!.array
  for (let i = 0; i < index.length; i += 3) {
    const a = index[i],
      b = index[i + 1],
      c = index[i + 2]
    if (min(vertices.getY(a), vertices.getY(b), vertices.getY(c)) > 0.01) continue
    if (max(waterColors[a * 4 + 3], waterColors[b * 4 + 3], waterColors[c * 4 + 3]) === 0) continue
    for (const v of [a, b, c]) {
      points.push(vertices.getX(v), 0.003, vertices.getZ(v))
      tint.push(
        waterColors[4 * v],
        waterColors[4 * v + 1],
        waterColors[4 * v + 2],
        waterColors[4 * v + 3],
      )
    }
  }
  border.setAttribute('position', new T.Float32BufferAttribute(points, 3))
  border.setAttribute('color', new T.Float32BufferAttribute(tint, 4))
  border.computeVertexNormals()
  const ground = new T.Mesh(mesh, terrainMaterial)
  ground.add(new T.Mesh(border, shallowsMaterial))
  return { ground, road, front, height, bend, stones }
}
