const test = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const { create } = require('../../src/tour-state.js')

const slot = 'babel.manor.tour.1'
const scenes = ['manor', 'shore', 'clinic', 'pier']
const choices = [['帮忙', '谢谢。'], ['欺骗', '我不信你。'], ['造成损害', '别过来。']]
const cast = [
  { id: 'a', places: ['manor', 'shore', 'pier'], choices },
  { id: 'b', places: ['shore', 'clinic', 'pier'], choices },
  { id: 'c', places: ['clinic', 'manor', 'pier'], choices: [] }
]

function storage() {
  const entries = new Map()
  return {
    getItem: key => entries.get(key) ?? null,
    setItem: (key, value) => entries.set(key, value)
  }
}

test('four sites, three periods, presence and location always agree', () => {
  const tour = create(cast, scenes, null)
  assert.deepEqual(tour.get(), {
    place: 'manor', time: 0, visited: ['manor'], met: [], memory: {}, persistent: false
  })
  for (const t of [0, 1, 2, 1, 0]) {
    tour.setTime(t)
    for (const site of scenes) {
      tour.go(site)
      assert.deepEqual(tour.here(), cast.filter(p => p.places[t] === site))
      for (const p of cast) assert.equal(tour.find(p.id), p.places[t])
    }
  }
  assert.equal(tour.find('missing'), undefined)
  assert.deepEqual(tour.get().visited, scenes)
  assert.deepEqual(tour.get().met, [])
})

test('unavailable people, empty responses and invalid input cannot change progress', () => {
  const tour = create(cast, scenes, null)
  const initial = tour.get()
  tour.go('unknown')
  for (const bad of [-1, 3, 1.5, '0', undefined, null, NaN]) {
    tour.setTime(bad)
    tour.choose('a', bad)
  }
  for (const id of ['b', 'missing']) {
    tour.meet(id)
    tour.choose(id, 0)
  }
  assert.deepEqual(tour.get(), initial)
  tour.go('clinic')
  tour.choose('c', 0)
  assert.deepEqual(tour.get().met, [])
  tour.meet('c')
  tour.meet('c')
  assert.deepEqual(tour.get().met, ['c'])
  assert.deepEqual(tour.get().memory, {})
})

test('each choice counts as meeting, persists once and survives reloads and rewinds', () => {
  for (const index of [0, 1, 2]) {
    const disk = storage()
    const tour = create(cast, scenes, disk)
    tour.choose('a', index)
    assert.deepEqual(tour.get().met, ['a'])
    tour.choose('a', (index + 1) % 3)
    tour.setTime(2)
    tour.go('pier')
    tour.meet('b')
    tour.choose('b', 2)
    tour.meet('c')
    const restored = create(cast, scenes, disk)
    assert.deepEqual(restored.get(), tour.get())
    restored.choose('a', (index + 2) % 3)
    restored.setTime(0)
    restored.go('manor')
    restored.choose('a', (index + 1) % 3)
    assert.deepEqual(restored.get().memory, { a: index, b: 2 })
    assert.deepEqual(restored.get().met, ['a', 'b', 'c'])
    assert.deepEqual(restored.get().visited, ['manor', 'pier'])
  }
})

test('snapshots are detached and a reset only clears this tour', () => {
  const disk = storage()
  disk.setItem('babel.manor.demo.1', 'old game')
  const tour = create(cast, scenes, disk)
  const fresh = tour.get()
  tour.choose('a', 0)
  tour.go('pier')
  tour.setTime(2)
  const state = tour.get()
  state.memory.a = 2
  state.met.push('b')
  state.visited.pop()
  assert.deepEqual(tour.get(), create(cast, scenes, disk).get())
  tour.reset()
  assert.deepEqual(tour.get(), fresh)
  assert.deepEqual(create(cast, scenes, disk).get(), fresh)
  assert.equal(disk.getItem('babel.manor.demo.1'), 'old game')
})

test('recovers from invalid JSON and filters stale IDs, locations and choices', () => {
  const disk = storage()
  disk.setItem(slot, '{oops')
  const tour = create(cast, scenes, disk)
  assert.equal(tour.get().place, 'manor')
  assert.equal(tour.get().persistent, true)
  tour.choose('a', 1)
  assert.equal(create(cast, scenes, disk).get().memory.a, 1)
  disk.setItem(slot, JSON.stringify({
    place: 'shore', time: 4, visited: ['unknown', 'clinic', 'clinic'],
    met: ['b', 'b', 'unknown'], memory: { a: 0, b: 9, c: 1, unknown: 0 }
  }))
  assert.deepEqual(create(cast, scenes, disk).get(), {
    place: 'shore', time: 0, visited: ['manor', 'clinic', 'shore'],
    met: ['b', 'a'], memory: { a: 0 }, persistent: true
  })
})

test('browser global uses its own localStorage, with in-memory fallback when blocked', () => {
  const window = { localStorage: storage() }
  vm.runInNewContext(fs.readFileSync(require.resolve('../../src/tour-state.js'), 'utf8'), { window })
  const browserTour = () => window.TourState.create(cast, scenes)
  browserTour().go('pier')
  assert.equal(browserTour().get().place, 'pier')
  Object.defineProperty(window, 'localStorage', { get() { throw Error('denied') } })
  const denied = browserTour()
  assert.equal(denied.get().persistent, false)
  denied.choose('a', 2)
  assert.equal(denied.get().memory.a, 2)
})

test('read or write failure keeps the tour playable, including a mid-tour quota error', () => {
  const fail = () => { throw Error('denied') }
  const blocked = create(cast, scenes, { getItem: fail, setItem: fail })
  assert.equal(blocked.get().persistent, false)
  const disk = storage()
  const tour = create(cast, scenes, disk)
  tour.choose('a', 1)
  disk.setItem = fail
  tour.go('shore')
  tour.choose('b', 2)
  assert.equal(tour.get().persistent, false)
  assert.deepEqual(tour.get().memory, { a: 1, b: 2 })
  tour.reset()
  assert.deepEqual(tour.get().memory, {})
})
