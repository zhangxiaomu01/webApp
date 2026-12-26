// A quiet wind bed and paired wheel impacts. All sources stay local to the page.
export function railwayAudio() {
  let context: AudioContext | undefined, master: GainNode, noise: AudioBuffer
  let enabled = false,
    rolling: GainNode,
    wind: GainNode,
    surf: GainNode,
    surfFilter: BiquadFilterNode,
    shower: GainNode,
    breezeFilter: BiquadFilterNode,
    rumble: OscillatorNode,
    last = -1
  function init() {
    const ctx = new AudioContext()
    context = ctx
    master = ctx.createGain()
    master.gain.value = 0
    master.connect(ctx.destination)
    noise = ctx.createBuffer(1, ctx.sampleRate * 5, ctx.sampleRate)
    const data = noise.getChannelData(0)
    for (let j = 0; j < data.length; j++) data[j] = Math.random() * 2 - 1
    const air = ctx.createBufferSource()
    air.buffer = noise
    air.loop = true
    breezeFilter = ctx.createBiquadFilter()
    breezeFilter.type = 'lowpass'
    wind = ctx.createGain()
    wind.gain.value = 0
    air.connect(breezeFilter).connect(wind).connect(master)
    air.start()
    const wash = ctx.createBufferSource()
    wash.buffer = noise
    wash.loop = true
    wash.playbackRate.value = 0.73
    surfFilter = ctx.createBiquadFilter()
    surfFilter.type = 'lowpass'
    surf = ctx.createGain()
    surf.gain.value = 0
    wash.connect(surfFilter).connect(surf).connect(master)
    wash.start(0, 3)
    const patter = ctx.createBufferSource()
    patter.loop = true
    patter.buffer = noise
    const hiss = ctx.createBiquadFilter()
    hiss.type = 'bandpass'
    hiss.frequency.value = 2700
    hiss.Q.value = 0.55
    shower = ctx.createGain()
    shower.gain.value = 0
    patter.connect(hiss).connect(shower).connect(master)
    patter.start(0, 1.6)
    rolling = ctx.createGain()
    rolling.gain.value = 0
    rumble = ctx.createOscillator()
    rumble.type = 'triangle'
    rumble.frequency.value = 58
    rumble.connect(rolling).connect(master)
    rumble.start()
  }
  function knock(ctx: AudioContext, at: number, freq: number) {
    const osc = ctx.createOscillator(),
      env = ctx.createGain()
    osc.type = 'triangle'
    osc.frequency.setValueAtTime(freq, at)
    osc.frequency.exponentialRampToValueAtTime(64, at + 0.12)
    env.gain.setValueAtTime(0.0001, at)
    env.gain.exponentialRampToValueAtTime(0.167, at + 0.005)
    env.gain.exponentialRampToValueAtTime(0.0001, at + 0.17)
    osc.connect(env).connect(master)
    osc.start(at)
    osc.stop(at + 0.18)
    const tap = ctx.createBufferSource(),
      filter = ctx.createBiquadFilter()
    tap.buffer = noise
    filter.type = 'bandpass'
    filter.frequency.value = 740
    tap.connect(filter).connect(env)
    tap.start(at, 1, 0.12)
  }
  async function toggle() {
    if (!context) init()
    const ctx = context!
    if (ctx.state === 'suspended') await ctx.resume()
    enabled = !enabled
    master.gain.setTargetAtTime(enabled ? 0.54 : 0, ctx.currentTime, 0.085)
    return enabled
  }
  document.addEventListener('visibilitychange', () => {
    if (!context || !enabled) return
    if (document.hidden) void context.suspend()
    else void context.resume()
  })
  return {
    toggle,
    update(
      distance: number,
      playing: boolean,
      speed: number,
      breeze: number,
      rain: number,
      waves = 0,
    ) {
      if (!context || !enabled) return
      const now = context.currentTime
      const surge =
        0.5 +
        0.33 * Math.sin(now * 0.87 + 0.53 * Math.sin(now * 0.31)) +
        0.17 * Math.sin(now * 1.67)
      surf.gain.setTargetAtTime(waves * (0.09 + 0.33 * surge), now, 0.24)
      surfFilter.frequency.setTargetAtTime(390 + 1280 * surge, now, 0.3)
      shower.gain.setTargetAtTime(0.115 * rain, now, 0.23)
      wind.gain.setTargetAtTime(0.19 * Math.sqrt(breeze), now, 0.15)
      breezeFilter.frequency.setTargetAtTime(300 + 220 * breeze, now, 0.2)
      rumble.frequency.setTargetAtTime(44 + speed * 19, now, 0.13)
      rolling.gain.setTargetAtTime(playing ? 0.052 : 0, now, 0.08)
      const joint = Math.floor(distance / 6)
      if (playing && joint !== last) {
        knock(context, now, 159)
        knock(context, now + 0.155 / speed, 121)
      }
      last = joint
    },
  }
}
