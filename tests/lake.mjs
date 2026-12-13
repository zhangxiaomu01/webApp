import assert from 'node:assert/strict'
import { createServer } from 'vite'
const vite = await createServer({
  server: { middlewareMode: true, hmr: false },
  optimizeDeps: { noDiscovery: true },
  appType: 'custom',
})
try {
  const load = (name) => vite.ssrLoadModule('/src/lake/' + name + '.ts')
  const { shore, ground, uniforms } = await load('palette')
  const { banks } = await load('water')
  const { cabin, float } = await load('cabin')
  const { meadow, orchard } = await load('meadow')
  const { mountain } = await load('horizon')
  const { valley } = await load('valley')
  const { viewpoint, distances, trailLength } = await load('trail')
  assert.equal(distances.length, 4)
  assert.ok(trailLength > 30 && trailLength < 40)
  let prev = viewpoint(0)
  for (let i = 1; i <= 500; i++) {
    const view = viewpoint(i / 500)
    const { x, y, z } = view.position
    assert.ok(view.position.distanceTo(prev.position) < 0.09)
    assert.ok(Math.abs(prev.yaw - view.yaw) < 0.04 && Math.abs(prev.pitch - view.pitch) < 0.01)
    const landHeight = ground(x, -z)
    if (landHeight < 0.1) assert.ok(Math.abs(z) < 0.8 && x >= -5.76 && x <= 1.1)
    assert.ok(y - Math.max(landHeight, 0.228) > 1.32)
    if (-z > 22.4) assert.ok(x > -3.96)
    prev = view
  }
  const ink = uniforms()
  const { landmarks, sails } = valley(ink)
  const ranges = mountain(ink)
  const { position: terrain, range } = ranges.geometry.attributes
  assert.deepEqual(new Set(range.array), new Set([0, 1, 2, 3]))
  // Check the silhouette in angular space, independent of tessellation and lake radius.
  let left = 0,
    summit = 0,
    right = 0,
    bearing = 0
  for (let i = 0; i < terrain.count; i++) {
    if (range.getX(i) !== 0) continue
    const x = terrain.getX(i),
      z = terrain.getZ(i)
    const az = Math.atan2(x, -z)
    const height = terrain.getY(i) / Math.hypot(x, z)
    if (az > 0.13 && az < 0.21) left = Math.max(left, height)
    if (az > 0.397 && az < 0.46) right = Math.max(right, height)
    if (height > summit) {
      summit = height
      bearing = az
    }
  }
  assert.ok(bearing > 0.3 && bearing < 0.37 && summit > 0.14 && summit < 0.19)
  assert.ok(left > 0.1 && right > 0.1 && Math.max(left, right) < summit - 0.01)
  const { lake, land, mirror } = banks(ink)
  assert.equal(lake.geometry, land.geometry)
  const { position, beach } = lake.geometry.attributes
  for (let i = 0; i < position.count; i++) assert.equal(position.getY(i), beach.getX(i))
  // A full wave cycle has dry land and submerged sand on opposite sides.
  for (let d = 5; d < 63; d += 0.1) {
    const x = shore(d)
    assert.ok(ground(x - 0.85, d) > 0.07 && ground(x + 0.85, d) < -0.07)
    assert.ok(Math.abs(ground(x, d)) < 0.04)
  }
  const lodge = cabin(ink),
    trees = orchard(ink),
    buoy = float(ink)
  const { outcrop } = await load('rocks')
  const rocks = outcrop(ink)
  const { Vector3, Raycaster } = await import('three')
  const windows = lodge.getObjectByName('Window glass')
  assert.ok(windows.material.transparent && !windows.material.depthWrite)
  const ray = new Raycaster()
  // Sample open cells of the sashes. The membrane is recessed and leads to
  // room space, not opaque backing. Coordinates use Three's negative Z.
  for (const [x, y, z, side] of [
    [-11.75, 1.95, -23.91, false],
    [-10.25, 5.04, -25.48, false],
    [-10.31, 6.16, -25.48, false],
    [-7.36, 2.1, -27.073, true],
    [-7.36, 2.15, -31.57, true],
    [-7.947, 5.38, -29.21, true],
  ]) {
    const axis = side ? new Vector3(-1, 0, 0) : new Vector3(0, 0, -1)
    ray.set(new Vector3(x, y, z).addScaledVector(axis, -0.22), axis)
    const panel = ray.intersectObject(windows, false)[0]
    assert.ok(
      panel && panel.distance >= 0.21 && panel.distance < 0.29,
      `missing pane at ${x},${y},${z}`,
    )
    const opaque = ray.intersectObject(lodge, false)[0]
    assert.ok(opaque && opaque.distance > panel.distance + 0.16, `blocked window at ${x},${y},${z}`)
  }
  ray.set(new Vector3(-9.346, 1.619, -25), new Vector3(0, 0, -1))
  assert.ok(ray.intersectObject(lodge, true)[0].distance > 1.6, 'front entrance must be open')
  ray.set(new Vector3(-8.51, 1.619, -25), new Vector3(0, 0, -1))
  const doorHit = ray.intersectObject(lodge, false)[0].distance
  assert.ok(doorHit > 0.5 && doorHit < 1.35, 'inward swinging door')
  // Keep the landmarks in the same part of the 1320 x 550 frame.
  lodge.geometry.computeBoundingBox()
  const roof = lodge.geometry.boundingBox.max.y
  assert.ok(roof > 7.7 && roof < 8.4)
  buoy.geometry.computeBoundingBox()
  assert.ok(buoy.geometry.boundingBox.min.y < 0 && buoy.geometry.boundingBox.max.y > 0.25)
  assert.ok(trees[1].geometry.attributes.drift.array.some((x) => x > 0))
  for (const mesh of [
    rocks,
    windows,
    land,
    lodge,
    buoy,
    ...trees,
    meadow(ink),
    ranges,
    landmarks,
    sails,
  ]) {
    const geo = mesh.geometry
    for (const attr of Object.values(geo.attributes)) {
      assert.equal(attr.count, geo.attributes.position.count)
      assert.ok(attr.array.every(Number.isFinite))
    }
    assert.ok(geo.index.array.every((i) => i < geo.attributes.position.count))
  }
  mirror.dispose()
  console.log('Lake walk, scenery, bank elevations and wind attributes passed.')
} finally {
  await vite.close()
}
