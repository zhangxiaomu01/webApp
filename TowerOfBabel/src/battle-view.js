// Render a settled turn. Timers only change presentation, never game state.
window.BattleView = (() => {
  'use strict'
  let finish
  function skip() {
    if (!finish) return false
    finish()
    return true
  }
  function node(parent, tag, cls, text) {
    const el = document.createElement(tag)
    el.className = cls
    if (text) el.textContent = text
    parent.append(el)
    return el
  }

  // Separate healing and self-inflicted damage from the enemy response.
  // The snapshot is deliberately small enough to keep on the save file.
  function results(f, before, id) {
    const hp = id === 'bandage' ? Math.min(10, before.hp + 3) : before.hp
    const san = id === 'letter' ? Math.min(60, before.san + 5) : before.san
    const stumble = before.phase === 'fight' && f.roll?.value === 100
    const mid = { hp: hp - Number(stumble), san, foe: f.foe }
    const counter = before.phase === 'fight' && id !== 'flee' && f.foe > 0 && mid.hp > 0
    const incoming = counter ? window.Encounter.intent(before).split(' · ')[0] : ''
    const wound = mid.hp - f.hp, shock = mid.san - f.san, damage = before.foe - f.foe
    const evaded = id === 'dodge' && f.roll && f.roll.value <= f.roll.target && f.roll.value !== 100
    const name = ({
      approach:'踏上浮桥', insight:'凝视水面', hook:'长钩取物', flee:'撤退', retreat:'原路返回',
      shoot:'射击', bat:f.hasBat?'挥棒':'徒手', dodge:'闪避', bandage:'包扎', letter:'读信'
    })[id]
    const gain = hp > before.hp ? '生命 +'+(hp-before.hp) : san > before.san ? '理智 +'+(san-before.san) : ''
    const cost = ({shoot:'子弹', bandage:'绷带', letter:'家书'})[id]
    const expense = cost ? cost+' −1' : ''
    const injury = wound ? '生命 −'+wound : shock ? '理智 −'+shock : ''
    const miss = (id === 'bat' || id === 'shoot') && !damage
    const self = [name, expense, gain, stumble?'失足 −1':''].filter(Boolean)
    if (evaded) self.push('下次攻击 +20')
    else if (miss) self.push('落空')
    else if (damage) self.push('命中')
    const contact = self.join(' · ')
    if (injury) self.push(injury)
    if (f.phase === 'safe') self.push('取回账袋')
    if (f.phase === 'escaped') self.push('放弃原件')
    const response = injury ? '命中' : evaded && incoming !== '收链' ? '被避开' : '停手'
    const hit = damage ? '受伤 −'+damage : ''
    const enemy = [hit, incoming, incoming ? response : '']
    if (!incoming) enemy.push(({ won:'消散', safe:'未察觉', escaped:'未追击', down:'停手' })[f.phase] || '现身')
    return { mid, incoming, evaded, damage, miss, gain, wound, shock, stumble, name, contact, hit,
      player:self.join(' · '), enemy:enemy.filter(Boolean).join(' · ') }
  }

  function render(root, f, previous, id) {
    skip()
    const before = previous || f.last || f
    const turn = id && results(f, before, id)
    const reduced = root.closest('#stage.reduced') || matchMedia('(prefers-reduced-motion: reduce)').matches
    const animate = previous && !reduced
    const cue = key => window.manorSound.battle(key)
    const hud = node(root,'div','meters')
    const playerStats = node(hud,'div','duel-stats')
    node(playerStats,'strong','','伊莱')
    const ghostStats = node(hud,'div','duel-stats enemy-stats')
    node(ghostStats,'strong','','溺影')
    const gauges = {}
    for (const [key, label, max] of [['hp','生命',10],['san','理智',60],['foe','敌意',5]]) {
      const stat = node(key === 'foe' ? ghostStats : playerStats,'div','gauge '+key)
      node(stat,'span','',label)
      const number = node(stat,'b','')
      const fill = node(node(stat,'div','track'),'i','')
      gauges[key] = value => {
        number.textContent = value+' / '+max
        fill.style.width = value / max * 100 + '%'
      }
    }
    function paint(values) {
      for (const key of Object.keys(gauges)) gauges[key](values[key])
    }
    const supply = node(hud,'div','supply')
    supply.textContent = '子弹 '+f.ammo+'　绷带 '+f.bandage+'　家书 '+f.letter
    const arena = node(root,'div','arena')
    const fighter = node(arena,'i','fighter')
    window.tourPlaces.sprite(fighter,'idle3',226)
    const ghost = node(arena,'i','ghost')
    const signal = node(arena,'div','duel-signal')
    function forecast(state, now) {
      const intent = window.Encounter.intent(state)
      signal.classList.toggle('incoming', !!intent && state.round % 3 !== 0)
      signal.textContent = intent
        ? (state.round % 3 ? '伊莱　⟵　' : '') + (now?'来袭':'预警')+' · '+intent
        : ({won:'溺影消散',safe:'绕过铁链',escaped:'安全撤离',down:'失去行动力',pier:'尚未交锋'})[state.phase]
    }
    const readout = node(root,'div','duel-summary')
    readout.setAttribute('aria-live','polite')
    const playerLine = node(readout,'div','')
    const enemyLine = node(readout,'div','')
    function summary(player, enemy) {
      const left = '伊莱　'+player, right = '溺影　'+(enemy || '等待')
      if (playerLine.textContent !== left) playerLine.textContent = left
      if (enemyLine.textContent !== right) enemyLine.textContent = right
    }
    function settled() {
      if (turn) summary(turn.player, turn.enemy)
      else summary(f.hasHook?'携带长钩':f.hasBat?'携带球棒':'徒手')
    }
    if (f.roll) {
      const die = node(arena,'div','dice')
      die.dataset.grade = f.roll.grade
      node(die,'b','',f.roll.grade)
      node(die,'span','','D100　'+f.roll.value+' / 目标 '+f.roll.target)
    }
    const skipButton = node(hud,'button','skip-battle','跳过演出')
    skipButton.dataset.skipBattle = ''
    skipButton.onclick = skip
    skipButton.hidden = !animate
    const effects = node(arena,'div','duel-fx')
    effects.setAttribute('aria-hidden','true')
    const timers = []
    function at(ms, fn) {
      timers.push(setTimeout(() => { if (root.isConnected) fn() }, ms))
    }
    function done() {
      timers.forEach(clearTimeout)
      arena.getAnimations({ subtree:true }).forEach(a => a.cancel())
      effects.replaceChildren()
      skipButton.hidden = true
      paint(f)
      settled()
      forecast(f, false)
      arena.dataset.phase = f.phase
      finish = null
    }
    if (!animate) {
      if (previous) {
        cue(f.roll?.value === 1 ? 'critical' : f.roll?.value === 100 ? 'fumble'
          : turn.evaded ? 'evade' : turn.miss ? 'miss' : turn.damage ? 'impact' : id)
      }
      done()
      return
    }
    finish = done
    paint(before)
    summary(turn.name)
    forecast(before, false)
    const motion = (el, duration, frames, delay = 0) =>
      el.animate(frames, { duration, delay, easing:'ease-in-out' })
    const move = (el, duration, transforms, delay) =>
      motion(el, duration, transforms.map(transform => ({ transform })), delay)
    function popup(side, label, type = '') {
      const card = node(effects,'b','duel-pop '+side+' '+type,label)
      motion(card, 680, [
        { transform:'translateY(20px) scale(.7)', opacity:0 },
        { transform:'scale(1.08)', opacity:1, offset:.18 },
        { transform:'translateY(-8px)', opacity:1, offset:.78 },
        { transform:'translateY(-22px)', opacity:0 }
      ])
    }
    function impact(target) {
      const right = target === ghost
      const spark = node(effects,'i','duel-spark '+(right?'enemy':'self'))
      motion(spark, 225, [{opacity:1,scale:'.4'},{opacity:1,scale:'1.15'},{opacity:0,scale:'1.5'}])
      const hit = { translate:(right?20:-20)+'px -3px', filter:'brightness(1.85) sepia(.65)' }
      motion(target, 320, [{translate:'0'}, {...hit,offset:.18}, {...hit,offset:.43}, {translate:'0'}])
      cue('impact')
    }
    if (f.roll?.value === 1) cue('critical')
    if (f.roll?.value === 100) cue('fumble')
    const contact = 335
    if (id === 'bat' || id === 'shoot') {
      const firing = id === 'shoot'
      const tool = node(fighter,'span',firing?'duel-gun':f.hasBat?'duel-bat':'duel-fist')
      const x = firing ? 10 : (f.hasBat ? 252 : 304) - (turn.miss ? 54 : 0)
      move(fighter, 695, ['none','translateX(-14px) rotate(-9deg)',
        'translateX('+x+'px) rotate(8deg)','translateX('+x+'px) rotate(8deg)','none'])
      motion(tool, 670, [
        {opacity:0,rotate:'-100deg'}, {opacity:1,rotate:firing?'-20deg':'-115deg',offset:.24},
        {opacity:1,rotate:'0deg',offset:.48}, {opacity:1,rotate:firing?'-18deg':'25deg',offset:.63},
        {opacity:0,rotate:'35deg'}
      ])
      if (firing) {
        const ray = node(effects,'i','duel-ray')
        if (turn.miss) ray.style.rotate = '-26deg'
        motion(ray,130,[{opacity:1,scale:'0 1'},{opacity:1,scale:'1 1'},{opacity:0}],280)
        at(280,()=>cue('shot'))
      } else at(170,()=>cue('swing'))
    } else if (id === 'flee' || id === 'retreat') {
      move(fighter,560,['none','translateX(22px)','translateX(-245px)'])
      cue('flee')
    } else if (id === 'approach') {
      motion(ghost,480,[{opacity:.25,translate:'40px 12px'},{opacity:1,translate:'0'}])
      cue('whisper')
    } else if (turn.gain || id === 'insight' || id === 'hook') {
      motion(fighter,620,[{filter:'none'},{filter:'brightness(1.6) drop-shadow(0 0 20px #7ae4c2)'},{filter:'none'}])
      cue(id)
    }
    at(contact,()=>{
      paint(turn.mid)
      summary(turn.contact, turn.hit)
      if (turn.damage) {
        popup('enemy','−'+turn.damage)
        impact(ghost)
        if (!f.foe) motion(ghost,480,[{opacity:1},{opacity:0,translate:'0 80px'}],200)
      }
      if (turn.miss) {
        popup('enemy','落空','missed')
        move(ghost,300,['none','translateX(42px)','none'])
        cue('miss')
      }
      if (turn.gain) popup('self',turn.gain,'heal')
      if (turn.stumble) popup('self','失足 −1')
      if (id === 'insight' && turn.shock) {
        popup('self','理智 −'+turn.shock)
        paint(f)
        settled()
      }
    })

    if (turn.incoming) {
      const chain = turn.incoming === '抽链', rest = turn.incoming === '收链'
      at(720,()=>{
        forecast(before, true)
        summary(turn.contact,[turn.hit,turn.incoming].filter(Boolean).join(' · '))
        if (rest) {
          move(ghost,360,['none','translateY(14px) rotate(-6deg)','none'])
          cue('reel')
          return
        }
        move(ghost,660,['none','rotate(10deg)','translateX(-24px) rotate(-8deg)','none'])
        const strike = node(effects,'i',chain?'duel-chain':'duel-wave')
        motion(strike,590,[
          {opacity:0,scale:'.12 1',rotate:'38deg'}, {opacity:1,scale:'.36 1',rotate:'27deg',offset:.36},
          {opacity:1,scale:'1 1',rotate:'0deg',offset:.62}, {opacity:0,scale:'.68 1',rotate:'-7deg'}
        ])
        cue(chain?'chain':'whisper')
      })
      if (turn.evaded) at(825,()=>{
        move(fighter,590,['none','translate(-58px,-20px) rotate(-12deg)','translateX(-54px)','none'])
        cue('evade')
      })
      at(1080,()=>{
        paint(f)
        settled()
        if (turn.wound || turn.shock) {
          impact(fighter)
          popup('self',turn.wound?'生命 −'+turn.wound:'理智 −'+turn.shock)
        } else if (turn.evaded && !rest) popup('self','避开','heal')
      })
    }
    at(turn.incoming ? 1790 : id==='flee'||id==='retreat' ? 560 : 1050,done)
  }
  return { render, skip }
})()
