const test = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const { create, camera } = require('../../src/field-walk.js')

function field(config = {}, onMove) {
  const w = create({ onMove })
  w.reset({ x: 100, y: 100, paths: [[40, 100, 100, 700, 100]], ...config })
  return w
}

test('browser script and follow camera clamp both axes at all four corners', () => {
  const window = {}
  vm.runInNewContext(fs.readFileSync(require.resolve('../../src/field-walk.js'), 'utf8'), { window })
  assert.equal(typeof window.FieldWalk.create, 'function')
  for (const x of [0, 1536]) {
    for (const y of [0, 1024]) {
      assert.deepEqual(camera({ x, y }, 720, 480), { x: x ? 816 : 0, y: y ? 544 : 0 })
    }
  }
  assert.deepEqual(camera({ x: 789, y: 606 }, 720, 480), { x: 429, y: 366 })
  assert.deepEqual(camera({ x: 0, y: 0 }, 1600, 1100), { x: 0, y: 0 })
})

test('round caps, polyline elbows, disks, rectangles and accurate off-road projection', () => {
  const w = field({
    paths: [[40, 100, 100, 500, 100, 500, 400], [25, 490, 446]],
    blocks: [[200, 90, 240, 110]]
  })
  assert.ok(w.contains(60, 100))
  assert.ok(!w.contains(60, 99))
  assert.ok(w.contains(525, 80))
  assert.ok(!w.contains(535, 65))
  assert.ok(w.contains(462, 335))
  assert.ok(w.contains(490, 471))
  assert.ok(!w.contains(200, 90))
  assert.ok(!w.contains(240, 110))
  assert.deepEqual(w.nearest(355.5, 300), { x: 460, y: 300 })
  assert.deepEqual(w.nearest(330.7, 12), { x: 330.7, y: 60 })
  const hit = w.nearest(220, 95)
  assert.ok(hit.y < 90 && hit.y > 89.99 && Math.abs(hit.x - 220) < 0.01)
})

test('reachable exact sub-grid goal, linear speed, callback after final pose and stop', () => {
  const frames = []
  const w = field({}, p => frames.push(p))
  let arrivals = 0
  w.go(400.25, 100, () => {
    arrivals++
    assert.equal(frames.at(-1).face, 'up')
    assert.equal(frames.at(-1).walking, false)
  }, 'up')
  w.update(0.275)
  assert.equal(w.pose().phase, 0.5)
  assert.equal(w.pose().face, 'right')
  assert.equal(w.pose().x, 141.25)
  w.update(3)
  w.update(1)
  assert.equal(frames.length, 3)
  assert.equal(w.pose().x, 400.25)
  assert.equal(arrivals, 1)
  w.go(400.25, 100, () => arrivals++)
  w.update(1 / 60)
  assert.equal(arrivals, 2)
})

test('A* negotiates two opposite turns and obstacles with straight stretches', () => {
  const w = field({
    paths: [[28, 100, 100, 580, 100, 580, 600, 1120, 600]],
    blocks: [[245, 60, 300, 107], [560, 210, 630, 450], [700, 582, 740, 650]]
  })
  let arrived = false
  w.go(1120, 600, () => { arrived = true })
  let length = 0
  for (let i = 0; i < 2500 && !arrived; i++) {
    const previous = w.pose()
    w.update(0.005)
    const p = w.pose()
    const d = Math.hypot(p.x - previous.x, p.y - previous.y)
    assert.ok(d <= 0.750001)
    length += d
    assert.ok(w.contains(p.x, p.y))
  }
  assert.ok(arrived && length < 1580)
  assert.equal(w.pose().x, 1120)
})

test('sub-grid fences and disconnected islands cannot be crossed by manual or automatic travel', () => {
  const w = field({ blocks: [[202.1, 50, 202.2, 160]] })
  assert.ok(w.contains(603, 100))
  const expected = w.nearest(603, 100)
  assert.ok(expected.x < 202.1 && expected.x > 202.09)
  w.go(603, 100)
  w.update(3)
  assert.equal(w.pose().x, expected.x)
  w.update(5, 1, 0)
  assert.ok(w.pose().x < 202.1)
  w.reset({ x: 202.25, y: 100, paths: [[40, 100, 100, 700, 100]], blocks: [[202.1, 50, 202.2, 160]] })
  assert.equal(w.pose().x, 202.25)
  assert.ok(w.nearest(100, 100).x > 202.2)
})

test('holding a cardinal direction slides continuously on both diagonal slopes', () => {
  for (const sign of [-1, 1]) {
    const w = field({ y: 500, paths: [[18, 100, 500, 500, 500 + sign * 400]] })
    for (let i = 0; i < 180; i++) {
      const before = w.pose()
      w.update(1 / 60, 1, 0)
      const p = w.pose()
      assert.ok(p.x > before.x && w.contains(p.x, p.y))
    }
    assert.ok(sign * (w.pose().y - 500) > 190)
  }
})

test('manual movement cancels pending callbacks, custom speed and reset are respected', () => {
  const stale = () => assert.fail('cancelled arrival')
  const w = field({ speed: 80 })
  w.go(600, 100, stale)
  w.update(0.5, 1, 0)
  w.update(10)
  assert.equal(w.pose().x, 140)
  w.go(600, 100, stale)
  w.update(1)
  w.stop()
  w.update(10)
  assert.equal(w.pose().x, 220)
  assert.equal(w.pose().walking, false)
  w.go(600, 100, stale)
  w.reset({ x: 120, y: 120, paths: [[20, 80, 120]] })
  w.update(10)
  assert.deepEqual(w.pose(), { x: 100, y: 120, walking: false, phase: 0, face: 'down' })
})
