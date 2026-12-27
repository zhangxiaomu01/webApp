const test = require('node:test')
const assert = require('node:assert/strict')
const vm = require('node:vm')
const fs = require('node:fs')
const { create, act, intent } = require('../../src/encounter.js')

const fight = () => act(create(), 'approach')
const reload = s => JSON.parse(JSON.stringify(s))

test('browser global works offline, draws once per check and never on invalid actions', () => {
  const window = {}
  let draws = 0
  const math = Object.create(Math)
  math.random = () => { draws++; return 0.999999 }
  vm.runInNewContext(fs.readFileSync(require.resolve('../../src/encounter.js'), 'utf8'), { window, Math: math })
  const api = window.Encounter
  const failed = api.act(api.create(), 'insight')
  assert.equal(failed.roll.value, 100)
  assert.equal(api.act(failed, 'insight'), failed)
  assert.equal(api.act(failed, 'retreat').phase, 'escaped')
  assert.equal(draws, 1)
})

test('fresh sessions, immutable input and lost-action guards', () => {
  const s = create()
  assert.notEqual(s.log, create().log)
  Object.freeze(s.log)
  Object.freeze(s)
  for (const key of ['bat', 'dodge', 'hook', 'flee', 'unknown']) assert.equal(act(s, key), s)
  for (const invalid of [0, -1, 101, 3.5, NaN, '1', null]) assert.equal(act(s, 'insight', invalid), s)
  const next = act(s, 'approach')
  assert.notEqual(next, s)
  assert.equal(next.phase, 'fight')
  assert.deepEqual(s, create())
  assert.equal(next.roll, null)
  for (const key of ['approach', 'retreat', 'hook', 'insight']) assert.equal(act(next, key), next)
})

test('all 400 D100 results use inclusive thresholds with critical endpoints', () => {
  for (const [action, target] of [['insight', 45], ['shoot', 35], ['bat', 65], ['dodge', 55]]) {
    const s = action === 'insight' ? create() : fight()
    for (let value = 1; value <= 100; value++) {
      const grade = value === 1 ? '大成功' : value === 100 ? '大失败' : value <= target ? '成功' : '失败'
      const result = act(s, action, value)
      assert.deepEqual(result.roll, { value, target, grade })
      assert.ok(result.log.some(entry => entry.includes('D100 ' + value + ' / ' + target + ' · ' + grade)))
    }
  }
})

test('pier can be resolved with hook, insight or retreat without retaliation', () => {
  assert.equal(act(create(), 'insight', 45).phase, 'safe')
  const s = act(create(), 'insight', 46)
  assert.equal(s.phase, 'pier')
  assert.equal(s.san, 58)
  assert.equal(s.tried, true)
  const saved = reload(s)
  assert.equal(act(saved, 'insight', 1), saved)
  assert.equal(act(saved, 'retreat').phase, 'escaped')
  assert.equal(act(saved, 'approach').phase, 'fight')
  const hooked = act({ ...saved, hasHook: true }, 'hook')
  assert.equal(hooked.phase, 'safe')
  assert.equal(hooked.hasHook, true)
  assert.equal(hooked.roll, null)
  assert.equal(hooked.hp, 10)
  assert.equal(hooked.san, 58)
  assert.equal(act(create(), 'insight', 100).san, 55)
  assert.equal(act({ ...create(), san: 1 }, 'insight', 100).phase, 'down')
})

test('predictable cycle and exact ammo cost even on missed shots', () => {
  let s = fight()
  assert.match(intent(s), /抽链.*2/)
  s = act(s, 'shoot', 36)
  assert.deepEqual([s.foe, s.ammo, s.hp, s.round], [5, 1, 8, 2])
  assert.match(intent(s), /低语.*5/)
  s = act(reload(s), 'shoot', 35)
  assert.deepEqual([s.foe, s.ammo, s.san, s.round], [1, 0, 55, 3])
  assert.match(intent(s), /收链.*停手/)
  assert.equal(act(s, 'shoot', 1), s)
  s = act(s, 'bat', 66)
  assert.deepEqual([s.foe, s.hp, s.san, s.round], [1, 8, 55, 4])
  assert.equal(intent(s), intent(fight()))
  s = act(s, 'bat', 65)
  assert.deepEqual([s.phase, s.foe, s.hp, s.round], ['won', 0, 8, 4])
})

test('dodge protects and grants a single non-stacking bonus until an attack', () => {
  let s = act(fight(), 'dodge', 55)
  assert.deepEqual([s.bonus, s.hp, s.round], [20, 10, 2])
  s = act(reload(s), 'dodge', 1)
  assert.deepEqual([s.bonus, s.foe, s.san], [20, 4, 60])
  const shot = act(s, 'shoot', 55)
  assert.deepEqual([shot.roll.target, shot.bonus, shot.phase], [55, 0, 'won'])
  const miss = act(s, 'bat', 86)
  assert.deepEqual([miss.roll.target, miss.bonus, miss.foe], [85, 0, 4])
  assert.equal(act(miss, 'bat', 85).roll.target, 65)
  assert.equal(act(fight(), 'dodge', 56).hp, 8)
})

test('critical hits, fumbles, HP and SAN knockouts, no enemy action after a knockout', () => {
  const win = act(fight(), 'shoot', 1)
  assert.deepEqual([win.phase, win.foe, win.hp, win.ammo], ['won', 0, 10, 1])
  assert.equal(act(fight(), 'bat', 1).foe, 1)
  assert.equal(act(fight(), 'dodge', 100).hp, 7)
  const down = act({ ...fight(), hp: 1, round: 2 }, 'bat', 100)
  assert.deepEqual([down.phase, down.hp, down.san], ['down', 0, 60])
  assert.equal(act({ ...fight(), hp: 1 }, 'bat', 66).phase, 'down')
  const afraid = act({ ...fight(), san: 3, round: 2 }, 'bat', 66)
  assert.deepEqual([afraid.phase, afraid.san], ['down', 0])
})

test('items consume a turn, cap actual recovery, never consume at max or duplicate on reload', () => {
  const s = fight()
  for (const item of ['bandage', 'letter']) assert.equal(act(s, item), s)
  const healed = act({ ...s, hp: 9, bonus: 20 }, 'bandage')
  assert.deepEqual([healed.hp, healed.round, healed.bandage, healed.bonus], [8, 2, 0, 20])
  const saved = reload(healed)
  assert.equal(act(saved, 'bandage'), saved)
  const read = act({ ...saved, san: 59 }, 'letter')
  assert.deepEqual([read.san, read.letter, read.round, read.roll], [55, 0, 3, null])
  assert.equal(act(read, 'letter'), read)
  assert.equal(act({ ...s, hp: 4, round: 3 }, 'bandage').hp, 7)
  assert.equal(act({ ...s, san: 20, round: 3 }, 'letter').san, 25)
})

test('escaping is unconditional and all terminal phases are final after reload', () => {
  const fled = act({ ...fight(), hp: 1 }, 'flee')
  assert.deepEqual([fled.phase, fled.hp, fled.round], ['escaped', 1, 1])
  for (const phase of ['escaped', 'won', 'safe', 'down']) {
    const saved = reload({ ...fled, phase })
    assert.equal(intent(saved), '')
    for (const action of ['shoot', 'bat', 'dodge', 'bandage', 'approach', 'insight', 'hook', 'flee']) {
      assert.equal(act(saved, action, 1), saved)
    }
  }
})
