(() => {
  'use strict'

  const moves = [
    { name: '抽链', hp: 2, san: 0 },
    { name: '低语', hp: 0, san: 5 },
    { name: '收链', hp: 0, san: 0 }
  ]
  const limits = { hp: 10, san: 60 }
  const defaults = { shoot: 35, dodge: 55, brawl: 50, insight: 45, observe: 50, aid: 65 }
  const skillValue = n => Math.max(1, Math.min(100, Math.trunc(n)))
  const count = (n, fallback) => Number.isFinite(n) ? Math.max(0, Math.trunc(n)) : fallback

  function create(options = {}) {
    const skills = { ...defaults }
    for (const key of Object.keys(skills)) {
      const value = options.skills?.[key]
      if (Number.isFinite(value)) skills[key] = skillValue(value)
    }
    const hp = Math.min(limits.hp, count(options.hp, limits.hp))
    const san = Math.min(limits.san, count(options.san, limits.san))
    return {
      phase: hp && san ? 'pier' : 'down', hp, san, skills, foe: 5,
      ammo: count(options.ammo, 2), bandage: count(options.bandage, 1), letter: count(options.letter, 1),
      hasBat: options.hasBat ?? true, hasHook: options.hasHook ?? false, round: 1, bonus: 0,
      tried: false, roll: null, log: ['浮桥上亮着三盏灯。你听见第四双靴子踩上木板。']
    }
  }

  function enemyMove(s) {
    return moves[(s.round - 1) % moves.length]
  }

  function intent(s) {
    if (s.phase !== 'fight') return ''
    const move = enemyMove(s)
    if (move.hp) return move.name + ' · 生命 −' + move.hp
    if (move.san) return move.name + ' · SAN −' + move.san
    return move.name + ' · 本轮停手'
  }

  function roll(target, value = 1 + Math.floor(Math.random() * 100)) {
    if (!Number.isFinite(target)) throw new TypeError('D100 target must be a number')
    if (!Number.isInteger(value) || value < 1 || value > 100) throw new RangeError('Invalid D100 roll')
    target = skillValue(target)
    const grade = value === 1 ? '大成功' : value === 100 ? '大失败'
      : value <= target ? '成功' : '失败'
    return { value, target, grade, success: grade === '成功' || grade === '大成功' }
  }

  function check(s, name, ability, dice) {
    const { value, target, grade, success } = roll(ability, dice)
    s.roll = { value, target, grade }
    s.log.push(name + ' · D100 ' + value + ' / ' + target + ' · ' + grade)
    return success
  }

  function harm(s, hp, san, source) {
    const lost = []
    if (hp) lost.push('生命 −' + Math.min(hp, s.hp))
    if (san) lost.push('SAN −' + Math.min(san, s.san))
    s.hp = Math.max(0, s.hp - hp)
    s.san = Math.max(0, s.san - san)
    s.log.push(source + '，' + lost.join('，') + '。')
    if (!s.hp || !s.san) {
      s.phase = 'down'
      s.log.push('你撑不住了。同伴将你拖回岸上。')
    }
  }

  function hit(s, damage) {
    s.log.push('渡工受到 ' + Math.min(s.foe, damage) + ' 点伤害。')
    s.foe = Math.max(0, s.foe - damage)
    if (!s.foe) {
      s.phase = 'won'
      s.log.push('渡工散作一摊水。你捡起了账袋。')
    }
  }

  function useItem(s, item, stat, amount, label) {
    const gain = Math.min(amount, limits[stat] - s[stat])
    s[stat] += gain
    s[item]--
    s.log.push(label + ' +' + gain + '。')
  }

  function pier(s, action, value) {
    switch (action) {
      case 'insight':
        if (s.tried) return false
        s.tried = true
        if (check(s, '灵感', s.skills?.insight ?? defaults.insight, value)) {
          s.phase = 'safe'
          s.log.push('水下的船窗照出一排旧桥桩。你绕开铁链，取回账袋。')
        } else {
          harm(s, 0, s.roll.value === 100 ? 5 : 2, '倒影里的渡工喊出了你的小名')
        }
        break
      case 'hook':
        if (!s.hasHook) return false
        s.phase = 'safe'
        s.log.push('长钩勾住了牵引绳。你站在岸上拉回账袋。')
        break
      case 'approach':
        s.phase = 'fight'
        s.log.push('你踏上浮桥。浑身滴水的渡工扬起铁链。')
        break
      case 'retreat':
        s.phase = 'escaped'
        s.log.push('你退回岸边。庄园书房还有一份抄本。')
        break
      default:
        return false
    }
    return true
  }

  function fight(s, action, value) {
    let dodged = false
    switch (action) {
      case 'bat':
      case 'shoot': {
        const shooting = action === 'shoot'
        if (shooting && !s.ammo) return false
        if (shooting) s.ammo--
        // Older pier saves predate both character cards and the bat flag.
        const bat = s.hasBat ?? true
        const base = shooting ? (s.skills?.shoot ?? defaults.shoot) : (s.skills?.brawl ?? defaults.brawl)
        const target = base + (!shooting && bat ? 15 : 0) + s.bonus
        const name = shooting ? '射击' : bat ? '球棒斗殴' : '徒手斗殴'
        const damage = shooting ? 4 : bat ? 2 : 1
        s.bonus = 0
        if (check(s, name, target, value)) {
          hit(s, damage * (s.roll.value === 1 ? 2 : 1))
        }
        break
      }
      case 'dodge':
        dodged = check(s, '闪避', s.skills?.dodge ?? defaults.dodge, value)
        if (dodged) {
          s.bonus = 20
          s.log.push('你绕到了渡工身侧，下次攻击 +20。')
          if (s.roll.value === 1) hit(s, 1)
        }
        break
      case 'bandage':
        if (!s.bandage || s.hp >= limits.hp) return false
        useItem(s, 'bandage', 'hp', 3, '包扎伤口，生命')
        break
      case 'letter':
        if (!s.letter || s.san >= limits.san) return false
        useItem(s, 'letter', 'san', 5, '读完家书，SAN')
        break
      case 'flee':
        s.phase = 'escaped'
        s.log.push('你趁铁链落地跑回岸上。庄园书房还有抄本。')
        return true
      default:
        return false
    }

    if (s.roll?.value === 100) harm(s, 1, 0, '踩空一步')
    if (s.phase !== 'fight') return true
    const move = enemyMove(s)
    if (!move.hp && !move.san) s.log.push('渡工俯身收链，本轮停手。')
    else if (dodged) s.log.push('你避开了渡工的' + move.name + '。')
    else harm(s, move.hp, move.san, '渡工' + move.name)
    if (s.phase === 'fight') s.round++
    return true
  }

  // Roll injection keeps replay and tests deterministic. Only legal dice
  // actions call check, and the caller can persist the whole result at once.
  function act(state, action, roll) {
    if (roll !== undefined && (!Number.isInteger(roll) || roll < 1 || roll > 100)) return state
    const resolve = state.phase === 'pier' ? pier : state.phase === 'fight' ? fight : null
    if (!resolve) return state
    const next = { ...state, roll: null, log: [...state.log] }
    return resolve(next, action, roll) ? next : state
  }

  const api = { create, act, intent, roll }
  if (typeof window !== 'undefined') window.Encounter = api
  if (typeof module !== 'undefined' && module.exports) module.exports = api
})()
