(() => {
  'use strict'

  const roster = [
    { name: '桦镇教室', signer: '费恩', people: ['皮普'] },
    { name: '苇镇病房', signer: '露西', people: ['艾达', '艾达的女儿'] },
    { name: '渡工宿舍', signer: '康拉德', people: ['埃文', '格里'] }
  ]

  function rooms(s) {
    const bell = s.bell ?? 0
    // 摘条要等下一响才送回教室。费恩重接时，皮普已经离开。
    const rescued = bell >= 2 && s.rescue
    const evacuated = [rescued, s.clinic, s.crew]
    return roster.map(({ name, signer, people }, i) => {
      const removed = bell >= 3 && s.removed?.[i]
      const returned = bell >= 4 || removed
      const waitingForFinn = i === 0 && rescued && !(bell >= 3 && s.reconnect)
      return {
        name, signer,
        people: returned || evacuated[i] ? [] : [...people],
        here: bell > i && !returned && !waitingForFinn
      }
    })
  }

  function outcome(s) {
    // 以第三响后在场的房间核对靠岸资格，末响前撤条只阻止交换。
    const third = rooms({ ...s, bell: 3 })
    const docked = third.every(room => room.here)
    if (!docked || s.breakSeal) return { docked, lost: [], ending: 'release' }
    const lost = third.flatMap(room => room.people)
    return { docked, lost, ending: lost.length ? 'loss' : 'returning' }
  }

  const api = { rooms, outcome }
  if (typeof window !== 'undefined') window.Bells = api
  if (typeof module !== 'undefined' && module.exports) module.exports = api
})()
