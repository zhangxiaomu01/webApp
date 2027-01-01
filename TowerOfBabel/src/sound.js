// Short local sound effects. No downloads, audio tracks or microphone access.
window.manorSound = (() => {
  let ctx, master, room, noise, muted = false, outdoors = false
  function enable() {
    if (!window.AudioContext) return
    if (!ctx) {
      ctx = new AudioContext()
      master = ctx.createGain()
      master.gain.value = muted ? 0 : .52
      master.connect(ctx.destination)
      noise = ctx.createBuffer(1, ctx.sampleRate * 4, ctx.sampleRate)
      const data = noise.getChannelData(0)
      for (let i = 0; i < data.length; i++) data[i] = 2 * Math.random() - 1
      const breeze = ctx.createBufferSource()
      breeze.buffer = noise
      breeze.loop = true
      const filter = ctx.createBiquadFilter()
      filter.frequency.value = 550
      room = ctx.createGain()
      room.gain.value = outdoors ? .075 : .018
      breeze.connect(filter).connect(room).connect(master)
      breeze.start()
    }
    if (ctx.state === 'suspended') ctx.resume().catch(() => {})
  }
  function strike(freq, duration, volume, delay = 0, hiss = false) {
    if (!ctx || muted) return
    const t = ctx.currentTime + delay
    const g = ctx.createGain()
    const s = hiss ? ctx.createBufferSource() : ctx.createOscillator()
    if (hiss) {
      const f = ctx.createBiquadFilter()
      f.frequency.value = freq
      s.buffer = noise
      s.connect(f).connect(g)
    } else {
      s.frequency.value = freq
      s.connect(g)
    }
    g.gain.setValueAtTime(0, t)
    g.gain.linearRampToValueAtTime(volume, t + .009)
    g.gain.exponentialRampToValueAtTime(.0001, t + duration)
    g.connect(master)
    s.start(t)
    s.stop(t + duration + .02)
  }
  function bell(small = false) {
    const pitch = small ? 680 : 143
    ;[1, 2.034, 2.73, 4.17, 5.43, 6.8].forEach((k, i) =>
      strike(pitch * k, (small ? 1.2 : 6) / (1 + i * .31), .23 / (1 + i * .6)))
    strike(1700, .19, .16, 0, true)
  }
  // Short one-shot cues share the existing mute bus. Only the view schedules
  // the next animation beat, so skipping a turn cancels its pending sounds.
  function battle(cue) {
    if (!ctx || muted) return
    const burst = (hz, seconds, volume, delay = 0) => strike(hz, seconds, volume, delay, true)
    switch (cue) {
      case 'shot':
        burst(5900, .12, .60); burst(800, .47, .51); strike(85, .27, .32); break
      case 'impact':
        strike(110, .18, .30); burst(1040, .22, .64); break
      case 'chain':
      case 'reel':
        for (const t of [0, .07, .17, .26]) {
          burst(4800, .09, .13, t)
          strike(1290, .18, .045, t)
          strike(2334, .13, .025, t)
        }
        break
      case 'evade':
        burst(1200, .2, .25); burst(3500, .13, .17, .05); break
      case 'miss': burst(490, .37, .28); break
      case 'swing': burst(1900, .24, .26); break
      case 'critical':
        strike(1700, .34, .13); strike(2552, .35, .066); strike(4170, .47, .044); break
      case 'fumble':
        strike(69, .44, .3); strike(79, .41, .28); burst(330, .39, .38); break
      case 'flee': burst(560, .17, .25); burst(580, .18, .25, .13); break
      case 'hook': burst(2900, .12, .18); strike(890, .31, .11); break
      case 'letter':
      case 'bandage': burst(3400, .24, .12); burst(2100, .3, .12, .12); break
      case 'insight':
      case 'whisper': burst(680, .65, .34); burst(2500, .49, .12, .1); break
    }
  }
  return {
    enable, bell, battle,
    mute(flag) { muted = flag; if (master) master.gain.setTargetAtTime(flag ? 0 : .52, ctx.currentTime, .03) },
    outside(value) { outdoors = value; if (room) room.gain.setTargetAtTime(value ? .075 : .018,ctx.currentTime,.4) },
    step() { strike(outdoors ? 1050 : 340, .15, .13, 0, true) },
    click() { strike(1850, .075, .065, 0, true) },
    knock() { for (const t of [0,.31]) { strike(172, .18, .21,t); strike(810, .14, .26,t,true) } },
    scratch() { for (const t of [0,.17,.33,.56]) strike(3400, .15, .065,t,true) }
  }
})()
