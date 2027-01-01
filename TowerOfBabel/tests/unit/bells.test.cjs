const test = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const { rooms, outcome } = require('../../src/bells.js')

const pip = ['皮普'], patients = ['艾达', '艾达的女儿'], crew = ['埃文', '格里']
const everyone = [...pip, ...patients, ...crew]

test('standalone browser script and CommonJS expose the same three named rooms', () => {
  const window = {}
  vm.runInNewContext(fs.readFileSync(require.resolve('../../src/bells.js'), 'utf8'), { window })
  const initial = [
    { name: '桦镇教室', signer: '费恩', people: pip, here: false },
    { name: '苇镇病房', signer: '露西', people: patients, here: false },
    { name: '渡工宿舍', signer: '康拉德', people: crew, here: false }
  ]
  assert.deepEqual(rooms({ bell: 0 }), initial)
  assert.deepEqual(JSON.parse(JSON.stringify(window.Bells.rooms({}))), initial)
  assert.deepEqual(JSON.parse(JSON.stringify(window.Bells.outcome({}))),
    { docked: true, lost: everyone, ending: 'loss' })
})

test('rescue waits for bell two, reconnection is empty and removal takes precedence', () => {
  const s = { rescue: true, reconnect: true }
  const state = bell => rooms({ ...s, bell }).map(r => [r.here, r.people])
  assert.deepEqual(state(1), [[true, pip], [false, patients], [false, crew]])
  assert.deepEqual(state(2), [[false, []], [true, patients], [false, crew]])
  assert.deepEqual(state(3), [[true, []], [true, patients], [true, crew]])
  assert.deepEqual(state(4), [[false, []], [false, []], [false, []]])
  assert.deepEqual(outcome(s), { docked: true, lost: [...patients, ...crew], ending: 'loss' })
  assert.deepEqual(outcome({ ...s, removed: [true, false, false] }),
    { docked: false, lost: [], ending: 'release' })
})

test('immutable inputs, fresh lists and a final withdrawal without undoing docking', () => {
  const s = Object.freeze({ bell: 3, removed: Object.freeze([false, false, false]), breakSeal: true })
  const first = rooms(s)
  first[0].people.pop()
  first[1].here = false
  assert.ok(rooms(s).every(r => r.here))
  assert.deepEqual(rooms(s).flatMap(r => r.people), everyone)
  assert.deepEqual(outcome(s), { docked: true, lost: [], ending: 'release' })
  const last = { ...s, bell: 4, breakSeal: false }
  outcome(last).lost.length = 0
  assert.deepEqual(outcome(last), { docked: true, lost: everyone, ending: 'loss' })
})

test('all 256 decision combinations at each of five bell states', () => {
  const endings = { release: 0, returning: 0, loss: 0 }
  for (let mask = 0; mask < 256; mask++) {
    const bit = n => Boolean(mask & (1 << n))
    const s = {
      rescue: bit(0), clinic: bit(1), crew: bit(2), reconnect: bit(3),
      removed: [bit(4), bit(5), bit(6)], breakSeal: bit(7)
    }
    const docked = !s.removed.includes(true) && (!s.rescue || s.reconnect)
    const exchange = docked && !s.breakSeal
    const lost = exchange ? everyone.filter((_, i) => i === 0 ? !s.rescue : i < 3 ? !s.clinic : !s.crew) : []
    const ending = !exchange ? 'release' : lost.length ? 'loss' : 'returning'
    endings[ending]++

    const expected = [
      [false, false, false],
      [true, false, false],
      [!s.rescue, true, false],
      [(!s.rescue || s.reconnect) && !bit(4), !bit(5), !bit(6)],
      [false, false, false]
    ]
    for (let bell = 0; bell <= 4; bell++) {
      const state = { ...s, bell }
      const label = JSON.stringify(state)
      const current = rooms(state)
      assert.deepEqual(current.map(r => r.here), expected[bell], label)
      const occupants = [bell < 2 || !s.rescue ? pip : [], s.clinic ? [] : patients, s.crew ? [] : crew]
      assert.deepEqual(current.map(r => r.people), occupants.map((list, i) =>
        bell < 3 || expected[bell][i] ? list : []), label)
      assert.deepEqual(outcome(state), { docked, lost, ending }, label)
    }
  }
  assert.deepEqual(endings, { release: 244, returning: 1, loss: 11 })
})
