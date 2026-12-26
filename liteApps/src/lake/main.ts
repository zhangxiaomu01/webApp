import { stops, distances, trailLength } from './trail'
import './style.css'
import { weather } from '../weather'
import { lakeside } from './scene'
import { railwayAudio } from '../audio'

const canvas = document.querySelector('canvas')!
const get = (id: string) => document.getElementById(id)!
const out = document.querySelector('output')!
let timer = 0
function notice(s: string) {
  out.textContent = s
  out.style.opacity = '1'
  clearTimeout(timer)
  timer = window.setTimeout(() => (out.style.opacity = '0'), 3300)
}
function init() {
  const lake = lakeside(canvas)
  const audio = railwayAudio()
  let paused = matchMedia('(prefers-reduced-motion: reduce)').matches
  let x = 0,
    y = 0,
    z = 1,
    last = performance.now(),
    dirty = true
  let progress = 0,
    walking = false,
    direction = 1,
    turnGoal = 0
  let presetChanged = false
  const updateWeather = weather(() => {
    presetChanged = true
    dirty = true
  })
  const slider = document.querySelector('input')!
  const pressed = new Set<string>()
  const buttons = stops.map((label, index) => {
    const button = document.createElement('button')
    button.textContent = label
    button.title = label + ' (' + (index + 1) + ')'
    button.onclick = () => jump(index)
    get('stops').append(button)
    return button
  })
  function updateTrack() {
    slider.value = String(progress)
    let closest = 0
    distances.forEach((d, i) => {
      if (Math.abs(d - progress) < Math.abs(distances[closest] - progress)) closest = i
    })
    slider.setAttribute('aria-valuetext', `${stops[closest]} · ${Math.round(progress * 100)}%`)
    buttons.forEach((b, i) => b.setAttribute('aria-current', String(i === closest)))
    dirty = true
  }
  function travel(on: boolean) {
    walking = on
    if (on) {
      paused = false
      sync()
    }
    get('travel').setAttribute('aria-pressed', String(on))
    get('travel').setAttribute('aria-label', on ? '停下漫游' : '开始漫游')
  }
  function jump(i: number) {
    travel(false)
    x = y = turnGoal = 0
    z = 1
    progress = distances[i]
    direction = i === distances.length - 1 ? -1 : 1
    updateTrack()
  }
  updateTrack()
  slider.oninput = () => {
    travel(false)
    progress = Number(slider.value)
    direction = progress >= 1 ? -1 : 1
    updateTrack()
  }
  get('travel').onclick = () => travel(!walking)
  get('turn').onclick = () => {
    turnGoal += Math.PI
    y = 0
  }
  function sync() {
    get('pause').setAttribute('aria-pressed', String(paused))
    get('pause').setAttribute('aria-label', paused ? '继续' : '暂停')
  }
  sync()
  get('pause').onclick = () => {
    paused = !paused
    if (paused) travel(false)
    sync()
  }
  get('sound').onclick = async () => {
    try {
      get('sound').setAttribute('aria-pressed', String(await audio.toggle()))
    } catch {
      notice('当前浏览器无法播放声音')
    }
  }
  get('reset').onclick = () => jump(0)
  get('hide').onclick = () => document.body.classList.toggle('clean')
  get('full').hidden = !document.fullscreenEnabled
  get('full').onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
    } catch {
      notice('当前窗口无法全屏')
    }
  }
  const keys: Record<string, string> = {
    Space: 'pause',
    KeyF: 'full',
    KeyH: 'hide',
    KeyR: 'reset',
    KeyM: 'sound',
    KeyG: 'travel',
    KeyT: 'turn',
  }
  window.onkeydown = (e) => {
    if (e.code === 'Escape') document.body.classList.remove('clean')
    if (e.altKey || e.ctrlKey || e.metaKey) return
    if (/^Digit[1-4]$/.test(e.code)) {
      jump(Number(e.code.slice(-1)) - 1)
      return
    }
    if (
      ['KeyW', 'KeyS', 'KeyA', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(
        e.code,
      )
    ) {
      if (e.target === slider && e.code.startsWith('Arrow')) return
      e.preventDefault()
      pressed.add(e.code)
      if (['KeyW', 'KeyS', 'ArrowUp', 'ArrowDown'].includes(e.code)) travel(false)
      return
    }
    if (e.repeat || !keys[e.code]) return
    if (
      e.code === 'Space' &&
      e.target instanceof HTMLButtonElement &&
      e.target.matches(':focus-visible')
    )
      return
    e.preventDefault()
    get(keys[e.code]).click()
  }
  window.onkeyup = (e) => pressed.delete(e.code)
  window.onblur = () => pressed.clear()
  const limit = (a: number, b: number, c: number) => Math.max(b, Math.min(c, a))
  let pointer = -1,
    u = 0,
    v = 0,
    moved = false
  canvas.onpointerdown = (e) => {
    if (pointer !== -1) return
    turnGoal = x
    pointer = e.pointerId
    canvas.setPointerCapture(pointer)
    u = e.clientX
    v = e.clientY
    moved = false
  }
  canvas.onpointermove = (e) => {
    if (e.pointerId !== pointer) return
    const scale = 2.25 / (canvas.clientWidth * z)
    moved ||= Math.abs(e.clientX - u) + Math.abs(e.clientY - v) > 2
    x += (u - e.clientX) * scale
    turnGoal = x
    y = limit(y + (e.clientY - v) * scale, -1.54, 1.3)
    u = e.clientX
    v = e.clientY
    dirty = true
  }
  canvas.onlostpointercapture = (e) => {
    if (e.pointerId === pointer) {
      pointer = -1
      if (!moved) document.body.classList.remove('clean')
    }
  }
  canvas.onwheel = (e) => {
    e.preventDefault()
    z = limit(z * Math.exp(-e.deltaY * 0.001), 1, 2.2)
    dirty = true
  }
  window.onresize = () => {
    lake.resize()
    dirty = true
  }
  document.onvisibilitychange = () => {
    last = performance.now()
    dirty = true
  }
  function frame(now: number) {
    const dt = Math.max(0, Math.min(0.1, (now - last) * 0.001))
    last = now
    const down = (key: string, arrow: string) => Number(pressed.has(key) || pressed.has(arrow))
    const step = down('KeyW', 'ArrowUp') - down('KeyS', 'ArrowDown')
    const spin = down('KeyD', 'ArrowRight') - down('KeyA', 'ArrowLeft')
    if (step) direction = step
    if (step || walking) {
      progress = limit(
        progress + (dt * (step ? step * 2.64 : direction * 1.18)) / trailLength,
        0,
        1,
      )
      if (progress === 1 || progress === 0) {
        direction = progress === 1 ? -1 : 1
        travel(false)
      }
      updateTrack()
    }
    if (spin) turnGoal += (spin * dt * 1.82) / z
    if (Math.abs(turnGoal - x) > 0.0001) {
      x += (turnGoal - x) * (1 - Math.exp(-dt * 8))
      dirty = true
    }
    const climate = updateWeather(paused ? 0 : dt, paused && presetChanged)
    presetChanged = false
    if (!paused || dirty) {
      lake.draw(paused ? 0 : dt, x, y, z, progress, climate)
      dirty = false
    }
    audio.update(
      0,
      false,
      1,
      0.36 * climate.wind,
      climate.rain,
      0.14 + 0.15 * Math.min(1, climate.wind) + 0.36 * climate.swell,
    )
    requestAnimationFrame(frame)
  }
  requestAnimationFrame(frame)
  notice('拖动环顾  ·  点播放漫游  ·  W / S 前后移动')
}
try {
  init()
} catch (e) {
  console.error(e)
  out.textContent = '湖畔场景需要支持 WebGL 2 的浏览器'
  out.style.opacity = '1'
}
