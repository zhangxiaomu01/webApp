import * as T from 'three'

const skies = [
  { name: '无云', cover: 0, rain: 0 },
  { name: '少云', cover: 0.26, rain: 0 },
  { name: '多云', cover: 0.6, rain: 0 },
  { name: '小雨', cover: 0.82, rain: 0.34 },
  { name: '暴雨', cover: 1, rain: 1 },
]
const winds = ['无风', '微风', '大风']
const progression = [
  [1, 1],
  [2, 1],
  [3, 1],
  [4, 2],
  [3, 2],
  [2, 1],
  [0, 0],
]
const $ = (id: string) => document.getElementById(id)!

export type Climate = ReturnType<ReturnType<typeof weather>>
export function weather(onChange?: () => void) {
  const panel = $('weather'),
    button = $('wind')
  let sky = 1,
    wind = 1,
    automatic = false,
    step = 0,
    timer = 0
  const state = { cover: skies[sky].cover, rain: 0, wind: 1, gale: 0, swell: 0, clock: 0, time: 0 }
  function expand(open: boolean) {
    panel.hidden = !open
    button.setAttribute('aria-expanded', String(open))
  }
  button.onclick = () => {
    const destinations = document.getElementById('destinations')
    if (destinations && !destinations.hidden) $('scenery').click()
    expand(panel.hidden)
  }
  document.addEventListener('pointerdown', (e) => {
    if (e.target instanceof Element && !e.target.closest('#weather,#wind')) expand(false)
  })
  function options(parent: string, labels: string[], change: (i: number) => void) {
    return labels.map((name, i) => {
      const b = document.createElement('button')
      b.textContent = name
      b.onclick = () => {
        automatic = false
        change(i)
        refresh()
      }
      $(parent).append(b)
      return b
    })
  }
  const cloudBtns = options(
    'skies',
    skies.map((s) => s.name),
    (i) => {
      sky = i
    },
  )
  const windBtns = options('winds', winds, (i) => {
    wind = i
  })
  function refresh() {
    cloudBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === sky)))
    windBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(i === wind)))
    $('weather-cycle').setAttribute('aria-pressed', String(automatic))
    const label = skies[sky].name + ' · ' + winds[wind]
    button.querySelector('span')!.textContent = label
    button.setAttribute('aria-label', '天气与风力 · ' + label)
    onChange?.()
  }
  $('weather-cycle').onclick = () => {
    automatic = !automatic
    timer = 0
    step = progression.findIndex(([i]) => i === sky)
    refresh()
  }
  refresh()
  window.addEventListener('keydown', (e) => {
    if (e.repeat || e.altKey || e.metaKey || e.ctrlKey) return
    if (e.code === 'KeyB') windBtns[(wind + 1) % winds.length].click()
    if (e.code === 'KeyC') cloudBtns[(sky + 1) % skies.length].click()
    if (['Escape', 'KeyH', 'KeyJ', 'KeyN'].includes(e.code)) expand(false)
  })
  return (dt: number, immediate = false) => {
    if (automatic && (timer += dt) >= 45) {
      timer -= 45
      step = (step + 1) % progression.length
      ;[sky, wind] = progression[step]
      refresh()
    }
    const damp = (x: number, y: number, k: number) =>
      immediate ? y : T.MathUtils.damp(x, y, k, dt)
    state.time += dt
    const preset = skies[sky]
    // The cloud front precedes the rain. Swells outlast a passing gust.
    state.gale = damp(state.gale, wind === 2 ? 1 : 0, 0.78)
    state.cover = damp(state.cover, preset.cover, 0.55)
    if (preset.cover === 0 && state.cover < 0.008) state.cover = 0
    const ready = T.MathUtils.smoothstep(state.cover, 0.52, 0.8)
    state.rain = damp(state.rain, preset.rain * ready, 1.12)
    state.swell = damp(state.swell, state.gale, state.gale > state.swell ? 0.65 : 0.32)
    const t = state.time
    const gust = 1 + 0.18 * Math.sin(0.81 * t) + 0.11 * Math.sin(1.73 * t + 0.8)
    state.wind = damp(state.wind, [0, 1, 3.1][wind] * gust, 1.55)
    state.clock += dt * (state.wind < 0.002 ? 0 : state.wind)
    return state
  }
}
