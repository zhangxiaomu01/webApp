const test = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const { create } = require('../../src/field-walk.js')

const window = {}
vm.runInNewContext(fs.readFileSync(require.resolve('../../src/fields.js'), 'utf8'), { window })
const maps = window.Fields

function destinations(map) {
  const points = []
  for (const [key, [x, y, rx, ry]] of Object.entries(map.exits)) {
    points.push(['exit.' + key, x, y], ['return.' + key, rx, ry])
  }
  for (const group of ['locals', 'walks']) {
    for (const [key, [x, y]] of Object.entries(map[group])) {
      points.push([group + '.' + key, x, y])
    }
  }
  for (const [, , x, y, label] of map.details) points.push(['detail.' + label, x, y])
  return points
}

test('all four outdoor maps are present', () => {
  assert.deepEqual(Object.keys(maps).sort(), ['birch', 'manor', 'reed', 'stone'])
})

for (const [id, map] of Object.entries(maps)) {
  test(id + ' · round trips from spawn to every interaction point', t => {
    const walker = create()
    const [sx, sy] = map.start
    walker.reset({ x: sx, y: sy, paths: map.paths, blocks: map.blocks })
    const points = destinations(map)
    const issues = []
    let max = 0, worst = 'start'

    function check(label, x, y) {
      const p = walker.pose()
      const offset = Math.hypot(p.x - x, p.y - y)
      if (offset > max) { max = offset; worst = label }
      if (offset > 6) issues.push(
        `${id}.${label} (${x},${y}) -> (${p.x.toFixed(2)},${p.y.toFixed(2)}) Δ${offset.toFixed(2)}px`)
    }

    function walk(label, x, y) {
      assert.ok(Number.isFinite(x) && Number.isFinite(y), label + ' has invalid coordinates')
      let arrived = false
      walker.go(x, y, () => { arrived = true })
      for (let i = 0; !arrived && i < 1800; i++) {
        walker.update(1 / 30)
        const p = walker.pose()
        assert.ok(walker.contains(p.x, p.y), label + ' crossed an obstacle')
      }
      assert.ok(arrived, label + ' did not arrive in 60 seconds')
      check(label, x, y)
    }

    check('start', sx, sy)
    for (const [label, x, y] of points) {
      walk(label, x, y)
      walk('start from ' + label, sx, sy)
    }
    t.diagnostic(`${map.name} · ${points.length} round trips · max Δ${max.toFixed(3)}px (${worst})`)
    assert.equal(issues.length, 0, issues.join('\n'))
  })
}

// P08 checks the shape of the roads independently of the configured destinations.
// A click on blocked terrain can trigger arrival at a nearby point, so verify
// the requested coordinates as well as the callback and every step in between.
function terrain(map) {
  const walker = create()
  const [x, y] = map.start
  walker.reset({ x, y, paths: map.paths, blocks: map.blocks })
  function reach(x, y, onStep) {
    const label = `${map.name} (${x},${y})`
    assert.ok(walker.contains(x, y), label + ' is not on the road')
    let arrived = false
    walker.go(x, y, () => { arrived = true })
    for (let i = 0; !arrived && i < 1800; i++) {
      walker.update(1 / 30)
      const p = walker.pose()
      assert.ok(walker.contains(p.x, p.y), label + ' crossed an obstacle')
      onStep?.(p)
    }
    const p = walker.pose()
    assert.ok(arrived && Math.hypot(p.x - x, p.y - y) < 0.01, label + ' is disconnected')
  }
  function closed(x, y) {
    const label = `${map.name} (${x},${y})`
    assert.equal(walker.contains(x, y), false, label + ' should be closed')
    const p = walker.nearest(x, y)
    assert.ok(Math.hypot(p.x - x, p.y - y) > 0, label + ' must snap onto the road')
  }
  return { reach, closed, contains: walker.contains }
}

test('the four maps have no walkable outer edges away from exits', () => {
  for (const map of Object.values(maps)) {
    const { contains } = terrain(map)
    const exits = Object.values(map.exits)
    function edge(x, y) {
      if (!contains(x, y)) return
      assert.ok(exits.some(([a, b]) => Math.hypot(a - x, b - y) <= 80),
        `${map.name} (${x},${y}) opens onto a non-exit edge`)
    }
    for (let x = 0; x <= 1536; x++) { edge(x, 0); edge(x, 1024) }
    for (let y = 1; y < 1024; y++) { edge(0, y); edge(1536, y) }
  }
})

test('stone · reach the north gate but not the road beyond it or the east cutoffs', () => {
  const road = terrain(maps.stone)
  road.reach(780, 125)
  for (const [x, y] of [[775, 75], [1460, 190], [1450, 467], [1420, 663]]) {
    road.closed(x, y)
  }
})

test('reed · the boardwalk ends before the old water crossing', () => {
  const road = terrain(maps.reed)
  road.reach(850, 922)
  road.closed(724, 988)
})

test('birch · shore entrance is on the western sand and the pier remains a separate walk', () => {
  const road = terrain(maps.birch)
  const [x, y, rx, ry] = maps.birch.exits.shore
  assert.ok(x < 725 && y >= 750 && y < 850, 'shore exit belongs on sand west of the pier')
  function sand(p) {
    assert.ok(p.y >= 730 && p.y < 850, `left beach at (${p.x},${p.y})`)
  }
  road.reach(520, 803)
  road.reach(x, y, sand)
  road.reach(rx, ry, sand)
  road.reach(1230, 810, sand)
  road.reach(520, 803, sand)
  road.reach(767, 887)
  road.reach(...maps.birch.start)
})
