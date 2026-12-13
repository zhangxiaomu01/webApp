import './style.css'
import { forest } from './scene'
import { AutoQuality } from './quality'
import { length, wrap, stations } from './path'
import { railwayAudio } from '../audio'

const $ = (id: string) => document.getElementById(id)!
const canvas = document.querySelector('canvas')!
const scrub = document.querySelector('input')!
const stats = document.querySelector('output')!
let running = !matchMedia('(prefers-reduced-motion:reduce)').matches
let d = 0,
  speed = 1,
  night = false,
  hint = 0
const sound = railwayAudio()
function say(text: string) {
  $('hint').textContent = text
  $('hint').style.opacity = '1'
  clearTimeout(hint)
  hint = window.setTimeout(() => ($('hint').style.opacity = '0'), 3600)
}
const mark = (id: string, value: boolean) => $(id).setAttribute('aria-pressed', String(value))
function play() {
  mark('go', !running)
  $('go').setAttribute('aria-label', running ? '暂停漫游' : '继续漫游')
}
play()
$('go').onclick = () => {
  running = !running
  play()
}
$('night').onclick = () => {
  night = !night
  mark('night', night)
}
$('speed').onclick = () => {
  speed = speed === 1 ? 1.5 : speed === 1.5 ? 0.5 : 1
  $('speed').textContent = speed + '×'
}
$('audio').onclick = async () => {
  try {
    mark('audio', await sound.toggle())
  } catch {
    say('当前浏览器无法播放声音')
  }
}
$('full').hidden = !document.fullscreenEnabled
$('full').onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  } catch {
    say('当前窗口不支持全屏')
  }
}
const clean = () => document.body.classList.toggle('clean')
$('hide').onclick = clean
let yaw = 0,
  pitch = 0,
  toYaw = 0,
  toPitch = 0
let pointer = -1,
  x = 0,
  y = 0,
  moved = false
canvas.onpointerdown = (e) => {
  if (pointer !== -1) return
  pointer = e.pointerId
  canvas.setPointerCapture(pointer)
  x = e.clientX
  y = e.clientY
  moved = false
}
canvas.onpointermove = (e) => {
  if (e.pointerId !== pointer) return
  const factor = 2 / canvas.clientHeight
  toYaw += (e.clientX - x) * factor
  toPitch = Math.max(-1.18, Math.min(1.18, toPitch + (e.clientY - y) * factor))
  moved ||= Math.abs(e.clientX - x) + Math.abs(e.clientY - y) > 1
  x = e.clientX
  y = e.clientY
}
canvas.onlostpointercapture = (e) => {
  if (e.pointerId !== pointer) return
  pointer = -1
  if (!moved && document.body.classList.contains('clean')) clean()
}
$('reset').onclick = () => {
  toYaw = Math.round(yaw / (Math.PI * 2)) * Math.PI * 2
  toPitch = 0
}
let index = -1
const buttons = stations.map((label, i) => {
  const b = document.createElement('button')
  b.textContent = label
  b.title = label + ' (' + (i + 1) + ')'
  b.onclick = () => {
    d = (i * length) / stations.length
    toYaw = toPitch = yaw = pitch = 0
    progress()
  }
  document.querySelector('nav')!.append(b)
  return b
})
function progress() {
  const k = Math.floor((d / length) * buttons.length)
  if (index !== k) {
    index = k
    buttons.forEach((b, i) => b.setAttribute('aria-current', String(k === i)))
  }
  scrub.value = String(d)
  scrub.style.setProperty('--value', (d / length) * 100 + '%')
}
let dragging = false
scrub.onpointerdown = () => (dragging = true)
window.addEventListener('pointerup', () => (dragging = false))
window.addEventListener('pointercancel', () => (dragging = false))
scrub.oninput = () => {
  d = Math.min(length - 0.001, Number(scrub.value))
  progress()
}
progress()
window.addEventListener('keydown', (e) => {
  if (e.altKey || e.ctrlKey || e.metaKey) return
  if (e.code === 'Escape') document.body.classList.remove('clean')
  if (e.code === 'ArrowLeft' || e.code === 'ArrowRight') {
    e.preventDefault()
    d = wrap(d + (e.code === 'ArrowRight' ? 0.55 : -0.55))
    progress()
  }
  if (e.repeat) return
  const actions: Record<string, string> = {
    Space: 'go',
    KeyR: 'reset',
    KeyH: 'hide',
    KeyF: 'full',
    KeyN: 'night',
    KeyM: 'audio',
    KeyQ: 'quality',
  }
  if (
    e.code === 'Space' &&
    e.target instanceof HTMLButtonElement &&
    e.target.matches(':focus-visible')
  )
    return
  if (actions[e.code]) {
    e.preventDefault()
    $(actions[e.code]).click()
  }
  if (/^Digit[1-5]$/.test(e.code)) buttons[Number(e.key) - 1]?.click()
  if (e.code === 'KeyP') stats.hidden = !stats.hidden
})
document.addEventListener('click', (e) => {
  if (e.detail > 0 && e.target instanceof Element) e.target.closest('button')?.blur()
})
async function start() {
  const view = await forest(canvas)
  let last = performance.now(),
    sample = last,
    frames = 0,
    locked = false
  const quality = new AutoQuality()
  function resetSamples() {
    last = sample = performance.now()
    frames = 0
    quality.resetSamples()
  }
  function resize() {
    view.resize(quality.scale, locked)
    resetSamples()
  }
  $('quality').onclick = () => {
    locked = !locked
    mark('quality', locked)
    resize()
    say(locked ? '高清已锁定 · 按 Q 恢复自动画质' : '已恢复自动画质')
  }
  window.addEventListener('resize', resize)
  document.addEventListener('visibilitychange', resetSamples)
  say('拖动环顾  ·  轻点路段跳转  ·  空格暂停')
  function frame(now: number) {
    const dt = Math.max(0, Math.min(0.16, (now - last) * 0.001))
    last = now
    if (running && !dragging) {
      d = wrap(d + (dt * speed * length) / 108)
      progress()
    }
    const f = 1 - Math.exp(-dt * 10)
    yaw += (toYaw - yaw) * f
    pitch += (toPitch - pitch) * f
    sound.update(0, false, 1, 0.39, 0.05, 0.18 * Math.exp(-(((d - 36) / 6) ** 2)))
    if (now - sample > 2200) {
      const fps = Math.round((1000 * frames) / (now - sample))
      if (!locked && !document.hidden && quality.sample(fps)) view.resize(quality.scale)
      stats.textContent =
        fps +
        ' FPS · ' +
        canvas.width +
        ' × ' +
        canvas.height +
        ' · ' +
        Math.round(view.info.render.triangles / 1000) +
        'k △'
      sample = now
      frames = 0
    }
    view.draw(dt, d, yaw, pitch, night)
    frames++
    requestAnimationFrame(frame)
  }
  requestAnimationFrame(frame)
}
start().catch((error) => {
  console.error(error)
  $('hint').textContent = '无法加载森林，请检查 WebGL 2 支持与模型文件'
})
