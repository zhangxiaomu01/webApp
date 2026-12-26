import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { Matrix4, Scene, Vector3 } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { createServer } from 'vite'

const vite = await createServer({
  server: { middlewareMode: true, hmr: false },
  optimizeDeps: { noDiscovery: true },
  appType: 'custom',
})
try {
  const { renderScale, AutoQuality } = await vite.ssrLoadModule('/src/forest/quality.ts')
  const auto = new AutoQuality()
  assert.equal(renderScale(1280, 720, 1, false, auto.scale, false), 1.5)
  assert.equal(renderScale(2560, 1440, 1, false, auto.scale, false), 1)
  assert.equal(renderScale(2160, 3840, 2, false, auto.scale, false), 2 / 3)
  assert.equal(renderScale(1920, 1080, 1, true, auto.scale, false), 0.625)
  for (let i = 0; i < 8; i++) auto.sample(19)
  assert.equal(auto.scale, 0.53)
  assert.equal(renderScale(3840, 2160, 1, false, auto.scale, true), 1)
  assert.equal(renderScale(1280, 720, 1, false, auto.scale, true), 1.75)
  for (const fps of [60, 60, 32, 60, 60]) assert.equal(auto.sample(fps), false)
  assert.equal(auto.sample(60), true)
  assert.equal(auto.scale, 0.62)
  for (let i = 0; i < 9; i++) auto.sample(50)
  assert.equal(auto.scale, 1)
  const { eye, length, wrap, pool, floor, shore, water, offset, TAU, stations, crossings } =
    await vite.ssrLoadModule('/src/forest/path.ts')
  assert.equal(stations.length, 5)
  assert.equal(wrap(-1), length - 1)
  assert.ok(eye(0).distanceTo(eye(length)) < 1e-6)
  const before = eye(0)
    .sub(eye(length - 0.001))
    .normalize()
  const after = eye(0.001).sub(eye(0)).normalize()
  assert.ok(before.dot(after) > 0.99999, 'heading discontinuity')
  let low = Infinity,
    high = -Infinity,
    gap = Infinity,
    arc = 0
  for (let i = 0; i < 1600; i++) {
    const q = eye((i * length) / 1600)
    const step = q.distanceTo(eye(((i + 1) * length) / 1600))
    assert.ok(step < 0.105, 'abrupt step along the camera path')
    arc += step
    low = Math.min(low, q.y)
    high = Math.max(high, q.y)
    gap = Math.min(gap, q.y - Math.max(shore(q.x, q.z) < 6.5 ? water : -Infinity, floor(q.x, q.z)))
  }
  for (const c of crossings) {
    assert.ok(eye(c.d).y - eye(c.d - 3.9).y > 1.1, 'missing ascent at ' + c.d)
    assert.ok(eye(c.d).y - eye(c.d + 3.9).y > 1.1, 'missing descent at ' + c.d)
  }
  console.log({ low, high, gap, arc })
  assert.ok(high - low > 3 && gap > 1.05, 'camera too flat or below bank')
  assert.ok(arc > 81 && arc < 96)
  for (let i = -120; i <= 120; i++) {
    for (const edge of [-6, 6]) {
      assert.ok(floor(pool.x + i / 20, pool.z + edge) > water + 0.04)
      assert.ok(floor(pool.x + edge, pool.z + i / 20) > water + 0.04)
    }
  }
  const bytes = readFileSync('src/forest/understory.glb')
  const assets = (await new GLTFLoader().parseAsync(Uint8Array.from(bytes).buffer, '')).scene
  for (const name of ['Parasol', 'Whorl']) {
    const { attributes } = assets.getObjectByName(name).geometry
    assert.ok(attributes.position.count > 300)
    assert.equal(attributes.position.count, attributes.color.count)
  }
  const { populate } = await vite.ssrLoadModule('/src/forest/grove.ts')
  const { lightKit } = await vite.ssrLoadModule('/src/forest/light.ts')
  const scene = new Scene()
  const light = lightKit()
  populate(scene, light, assets)
  const cups = scene.children.find((o) => o.geometry.attributes.mouth).geometry.attributes
  const spores = scene.children.find((o) => o.geometry.attributes.seed).geometry.attributes
  const sources = new Set()
  for (const [name, size] of [
    ['brush', 512],
    ['felt', 2048],
    ['surface', 1024],
    ['cultures', 1024],
  ]) {
    const map = light.uniforms[name].value
    assert.ok(map.image.width >= size && map.image.height >= size, name)
    assert.ok(map.generateMipmaps && map.anisotropy >= 4, name)
  }
  const relief = light.uniforms.surface.value.image.data
  for (const channel of [1, 2]) {
    assert.ok(relief.some((v, i) => i % 4 === channel && v < 90))
    assert.ok(relief.some((v, i) => i % 4 === channel && v > 166))
  }
  for (let i = 0; i < cups.mouth.count; i++) {
    const a = cups.mouth
    sources.add([a.getX(i), a.getY(i), a.getZ(i), a.getW(i)].join())
  }
  assert.ok(sources.size >= 14)
  for (let i = 0; i < spores.position.count; i++) {
    const p = spores.position
    assert.ok(
      sources.has([p.getX(i), p.getY(i), p.getZ(i), spores.seed.getX(i)].join()),
      'spore detached from its bloom',
    )
  }
  const edges = new Map()
  for (const obj of scene.children) {
    const { position, normal, ...attrs } = obj.geometry.attributes
    for (const attr of Object.values(attrs)) assert.equal(attr.count, position.count)
    if (obj.material.defines?.BANK !== 1) continue
    for (let i = 0; i < position.count; i++) {
      const x = position.getX(i),
        z = position.getZ(i)
      if (x % 8 !== 0 && z % 8 !== 0) continue
      const key = x + ',' + z
      const n = new Vector3().fromBufferAttribute(normal, i)
      if (edges.has(key)) assert.ok(n.distanceTo(edges.get(key)) < 1e-6, 'tile shading seam')
      edges.set(key, n)
    }
  }
  assert.ok(edges.size > 0)
  console.log(
    sources.size,
    'blooms,',
    spores.position.count,
    'spores,',
    edges.size,
    'tile edge samples',
  )
  // The launcher preview and full page share the same environment.
  assert.ok(scene.children.every((obj) => !obj.material.defines?.ROOST))
  scene.updateMatrixWorld()
  const matrix = new Matrix4(),
    p = new Vector3()
  const covered = new Set()
  let nearest = Infinity,
    vertices = 0
  scene.traverse((obj) => {
    if (!obj.isMesh) return
    const pos = obj.geometry.attributes.position
    for (let i = 0; i < (obj.isInstancedMesh ? obj.count : 1); i++) {
      if (obj.isInstancedMesh) obj.getMatrixAt(i, matrix)
      else matrix.identity()
      matrix.premultiply(obj.matrixWorld)
      for (let j = 0; j < pos.count; j++) {
        p.fromBufferAttribute(pos, j).applyMatrix4(matrix)
        assert.ok(Number.isFinite(p.x + p.y + p.z))
        vertices++
        if (Math.abs(offset(p.x, p.z)) < 0.42 && shore(p.x, p.z) > 5.3) {
          const above = p.y - floor(p.x, p.z)
          if (above > 0.035 && above < 0.26)
            covered.add(Math.floor(wrap((Math.atan2(p.x, p.z) * length) / TAU)))
        }
        if (p.y < low - 0.65 || p.y > high + 0.65 || Math.abs(offset(p.x, p.z)) > 0.85) continue
        const d = (Math.atan2(p.x, p.z) * length) / TAU
        // On steep climbs the nearest point can lie ahead of or behind the radial match.
        if (p.distanceToSquared(eye(d)) < 1.21) {
          for (let step = -5; step <= 5; step++)
            nearest = Math.min(nearest, p.distanceTo(eye(d + 0.08 * step)))
        }
      }
    }
  })
  console.log(
    'Forest loop',
    arc.toFixed(2),
    'm,',
    vertices,
    'vertices, nearest sampled vertex',
    nearest.toFixed(3),
    'm',
  )
  console.log('Trail metres with low growth near centre', covered.size)
  assert.ok(covered.size >= 40, 'too little surface growth on the trail')
  assert.ok(vertices > 100000 && Number.isFinite(nearest) && nearest > 0.26)
} finally {
  await vite.close()
}
