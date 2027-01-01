const test = require('node:test')
const assert = require('node:assert/strict')
const vm = require('node:vm')
const fs = require('node:fs')
const { create, act, intent, roll } = require('../../src/encounter.js')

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
  assert.equal(api.roll(100).success, false)
  assert.equal(api.roll(1, 1).success, true)
  assert.equal(draws, 2)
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

test('shared D100 rolls cover all 10,000 target/value pairs, with critical endpoints and clamped modifiers', () => {
  for (let target = 1; target <= 100; target++) {
    for (let value = 1; value <= 100; value++) {
      const success = value <= target && value !== 100
      const grade = value === 1 ? '大成功' : value === 100 ? '大失败' : success ? '成功' : '失败'
      assert.deepEqual(roll(target, value), { target, value, grade, success })
    }
  }
  assert.deepEqual(roll(135, 100), { target: 100, value: 100, grade: '大失败', success: false })
  assert.deepEqual(roll(-10, 1), { target: 1, value: 1, grade: '大成功', success: true })
  for (const bad of [0, 101, 1.2, null, '99', NaN]) assert.throws(() => roll(70, bad), RangeError)
  assert.throws(() => roll(NaN, 20), TypeError)
})

test('custom character and supplies survive serialization, without changing the source card', () => {
  const skills = { shoot: 70, dodge: 60, brawl: 55, insight: 35, observe: 45, aid: 35 }
  const options = { skills, hp: 7, san: 44, ammo: 3, bandage: 2, letter: 0, hasBat: false, hasHook: true }
  const s = create(options)
  for (const key of Object.keys(options)) assert.deepEqual(s[key], options[key])
  assert.notEqual(s.skills, skills)
  skills.dodge = 1
  const failed = act(s, 'insight', 36)
  assert.deepEqual([failed.phase, failed.roll.target, failed.san], ['pier', 35, 42])
  assert.equal(act(failed, 'hook').phase, 'safe')
  const combat = act(reload(failed), 'approach')
  assert.equal(act(combat, 'letter'), combat)
  const dodge = act(combat, 'dodge', 60)
  assert.deepEqual([dodge.hp, dodge.san, dodge.bonus, dodge.roll.target], [7, 42, 20, 60])
  const shot = act(reload(dodge), 'shoot', 90)
  assert.deepEqual([shot.foe, shot.ammo, shot.roll.target, shot.san, shot.bonus], [1, 2, 90, 37, 0])
  const recovered = act(shot, 'bandage')
  assert.deepEqual([recovered.hp, recovered.bandage], [10, 1])
  assert.deepEqual(recovered.skills, s.skills)
  assert.equal(act(recovered, 'shoot', 71).roll.grade, '失败')
  assert.equal(act(s, 'insight', 35).phase, 'safe')
})

test('bat bonus affects only brawl, bare fists hit for one, and a critical doubles both', () => {
  for (const hasBat of [false, true]) {
    const s = act(create({ hasBat, skills: { brawl: 42 } }), 'approach')
    const target = hasBat ? 57 : 42
    const hit = act(s, 'bat', target)
    assert.equal(hit.roll.target, target)
    assert.equal(hit.foe, hasBat ? 3 : 4)
    assert.ok(hit.log.some(entry => entry.includes(hasBat ? '球棒斗殴' : '徒手斗殴')))
    assert.equal(act(s, 'bat', target + 1).foe, 5)
    assert.equal(act(s, 'bat', 1).foe, hasBat ? 1 : 3)
    assert.equal(act(s, 'shoot', 36).foe, 5)
    const attack = act(act(s, 'dodge', 20), 'bat', target + 20)
    assert.deepEqual([attack.roll.target, attack.bonus, attack.skills.brawl], [target + 20, 0, 42])
    assert.equal(act(reload(attack), 'bat', target + 1).roll.grade, '失败')
  }
})

test('equipment and dodge cannot override critical failure at target 100', () => {
  const s = act(create({ skills: { brawl: 75, shoot: 95, insight: 100, dodge: 100 } }), 'approach')
  const dodge = act(s, 'dodge', 99)
  for (const action of ['bat', 'shoot']) {
    const miss = act(dodge, action, 100)
    assert.deepEqual(miss.roll, { target: 100, value: 100, grade: '大失败' })
    assert.deepEqual([miss.foe, miss.hp, miss.san, miss.bonus], [5, 9, 55, 0])
    assert.equal(act(dodge, action, 99).roll.grade, '成功')
  }
  assert.equal(act(s, 'dodge', 100).hp, 7)
  assert.equal(act(create({ skills: s.skills }), 'insight', 100).san, 55)
})

test('zero resources never refill on entry and exhausted characters cannot act', () => {
  const s = act(create({ hp: 2, san: 1, ammo: 0, bandage: 0, letter: 0 }), 'approach')
  for (const action of ['shoot', 'bandage', 'letter']) assert.equal(act(s, action, 1), s)
  for (const key of ['hp', 'san']) {
    const down = create({ [key]: 0 })
    assert.equal(down.phase, 'down')
    assert.equal(act(down, 'insight', 1), down)
  }
})

test('legacy saves without a skill card or equipment flag keep the original bat and targets', () => {
  const s = create()
  delete s.skills
  delete s.hasBat
  delete s.hasHook
  assert.equal(act(s, 'insight', 45).phase, 'safe')
  const combat = act(reload(s), 'approach')
  assert.equal(act(combat, 'shoot', 35).roll.target, 35)
  assert.equal(act(combat, 'dodge', 55).roll.target, 55)
  const hit = act(combat, 'bat', 65)
  assert.deepEqual([hit.foe, hit.roll.target], [3, 65])
})
