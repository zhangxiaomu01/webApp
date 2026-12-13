import './style.css'
import { installWake } from '../water-study/material'
import { weather } from './weather'
import { precipitation, wetWindows } from './rain'
import { railwayAudio } from './audio'
import * as T from 'three'
import { cameras } from './cameras'
import { route } from './route'
import { train, track, cabinNight, windowGlass } from './model'
import { makeSea } from './sea'
const $ = (id: string) => document.getElementById(id)!
const canvas = $('view') as HTMLCanvasElement
const scene = new T.Scene()
const renderer = new T.WebGLRenderer({
  canvas,
  antialias: true,
  powerPreference: 'high-performance',
})
const camera = new T.PerspectiveCamera(46, 1, 0.055, 1800)
const scenery = route(scene)
const panel = $('destinations')
function togglePanel(open: boolean) {
  panel.hidden = !open
  $('scenery').setAttribute('aria-expanded', String(open))
}
$('scenery').onclick = () => togglePanel(panel.hidden)
document.addEventListener('pointerdown', (e) => {
  if (e.target instanceof Element && !e.target.closest('#scenery,#destinations')) togglePanel(false)
})
function showScenery(show: boolean) {
  scenery.group.visible = show
  $('empty').textContent = show ? '只看海面' : '恢复沿线风景'
  togglePanel(false)
}
$('empty').onclick = () => {
  showScenery(!scenery.group.visible)
  message(scenery.group.visible ? '已恢复沿线风景' : '仅保留海天与列车')
}
function visit(road: boolean) {
  showScenery(true)
  message(scenery.advance(road))
  cameraRig.frameScenery()
}
$('lane').onclick = () => visit(true)
$('random').onclick = () => visit(false)
const fog = new T.FogExp2(0xc9efff, 0.0067)
scene.fog = fog
const sun = new T.DirectionalLight('#fff0d9', 1.74)
sun.position.set(6, 8, 4)
const ambient = new T.HemisphereLight('#fffaff', '#bcdcec', 2.25)
const cars = train(),
  rail = track()
scene.add(ambient, sun, rail.root, cars)
const sea = makeSea(scene, renderer)
const uni = sea.uniforms
const updateWater =
  import.meta.env.MODE === 'study' ? undefined : installWake(sea.ocean, uni).update
if (!['study', 'snapshot'].includes(import.meta.env.MODE)) {
  const back = document.createElement('a')
  back.href = location.protocol === 'file:' ? './index.html' : './'
  back.className = 'home-link'
  back.title = '返回首页'
  back.setAttribute('aria-label', back.title)
  back.innerHTML = '<svg viewBox="0 0 24 24"><path d="M20 12H4m7-7-7 7 7 7"/></svg>'
  document.querySelector('.brand')!.prepend(back)
}
const updateWeather = weather()
const rain = precipitation(scene, uni)
const beads = wetWindows(cars, uni)
camera.layers.enable(1)
let elapsed = 0,
  distance = 0,
  speed = 1,
  playing = true
let pendingSize = false
let quality = 1
let locked = false
function resize() {
  camera.aspect = innerWidth / innerHeight
  camera.updateProjectionMatrix()
  const limit = Math.min(devicePixelRatio, 1.6, 1920 / innerWidth, 1440 / innerHeight)
  renderer.setPixelRatio(Math.min(limit, Math.max(1, quality * limit)))
  renderer.setSize(innerWidth, innerHeight, false)
}
resize()
window.addEventListener('resize', resize)

const times = [
  [
    '晨曦',
    '<path d="M2 17h20M5 21h14M7 14a5 5 0 0 1 10 0M12 2v4M4 7l2 2M20 7l-2 2"/>',
    0.55,
    0,
    1,
    '#ffe5da',
  ],
  [
    '晴昼',
    '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
    0,
    0,
    0,
    '#c5ecf6',
  ],
  [
    '黄昏',
    '<path d="M2 16h20M4 20h16M6 16a6 6 0 0 1 12 0M12 2v5M9 4l3 3 3-3"/>',
    1,
    0,
    0,
    '#ffdbad',
  ],
  ['星夜', '<path d="M10 3a9 9 0 1 0 11 11A8 8 0 0 1 10 3ZM18 2v6m-3-3h6"/>', 0.3, 1, 0, '#526993'],
] as const
let phase = 1,
  automatic = false,
  phaseTime = 0
const audio = railwayAudio()
$('sound').onclick = async () => {
  try {
    const enabled = await audio.toggle()
    $('sound').setAttribute('aria-pressed', String(enabled))
    message(enabled ? '环境音已开启' : '环境音已关闭')
  } catch {
    message('此浏览器无法播放环境音')
  }
}
function setAuto(value: boolean) {
  automatic = value
  phaseTime = 0
  $('auto').setAttribute('aria-pressed', String(automatic))
}
$('auto').onclick = () => {
  setAuto(!automatic)
  message(automatic ? '自动昼夜  ·  每轮约两分钟' : '已固定当前时段')
}
const buttons = times.map(([name, path], i) => {
  const btn = document.createElement('button')
  btn.innerHTML = '<svg viewBox="0 0 24 24">' + path + '</svg>' + name
  btn.onclick = () => {
    setAuto(false)
    selectTime(i)
  }
  $('times').append(btn)
  return btn
})
function selectTime(i: number) {
  phase = i
  buttons.forEach((btn, j) => btn.setAttribute('aria-pressed', String(i === j)))
}
selectTime(phase)
const hue = new T.Color(),
  cloudTint = new T.Color()
function lighting(dt: number) {
  if (automatic && playing) {
    phaseTime += dt
    if (phaseTime >= 30) {
      selectTime((phase + 1) % 4)
      phaseTime -= 30
    }
  }
  const time = times[phase],
    f = 1 - Math.exp(-dt * (automatic ? 0.32 : 2.9))
  uni.warmth.value += (time[2] - uni.warmth.value) * f
  uni.night.value += (time[3] - uni.night.value) * f
  uni.dawn.value += (time[4] - uni.dawn.value) * f
  const cover = uni.cover.value,
    precipitation = uni.rain.value
  const obscured = cover * (0.9 + 0.1 * Math.sin(uni.clock.value * 0.76))
  fog.density = 0.0067 + 0.003 * cover + 0.009 * precipitation
  cloudTint.set('#91aebc').lerp(hue.set('#223451'), uni.night.value)
  fog.color.lerp(hue.set(time[5]).lerp(cloudTint, cover), Math.max(f, 1 - Math.exp(-dt * 2)))
  uni.horizon.value.copy(fog.color)
  const w = uni.warmth.value,
    n = uni.night.value
  cabinNight.value = n + (1 - n) * cover * 0.55
  windowGlass.color.set('#809fba').lerp(hue.set('#ffbf60'), n)
  windowGlass.opacity = 0.16 + n * 0.23
  ambient.intensity = (2.26 - 1.65 * n) * (1 - 0.23 * obscured)
  sun.intensity = (1.87 - 1.38 * n) * (1 - 0.88 * obscured)
  sun.color.set('#fff3d8').lerp(hue.set('#ff9b61'), w).lerp(hue.set('#a2cfff'), n)
  ambient.color
    .set('#fffbf8')
    .lerp(hue.set('#ffcfc9'), w)
    .lerp(hue.set('#7192eb'), n)
    .lerp(hue.set('#b4d0e6'), cover * 0.75 * (1 - n))
  ambient.groundColor.set('#c0ddeb').lerp(hue.set('#4e6ea4'), n)
}
function playLabel() {
  $('play').innerHTML =
    '<svg viewBox="0 0 24 24"><path d="' +
    (playing ? 'M6 4h4v16H6zM14 4h4v16h-4z' : 'M6 3v18l15-9z') +
    '"/></svg>'
  $('play').setAttribute('aria-label', playing ? '暂停' : '行驶')
}
playLabel()
$('play').onclick = () => {
  playing = !playing
  playLabel()
}
$('speed').onclick = () => {
  speed = speed === 1 ? 1.5 : speed === 1.5 ? 0.5 : 1
  $('speed').textContent = speed + '×'
}
$('full').onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  } catch {
    message('当前窗口不支持全屏')
  }
}
document.addEventListener('fullscreenchange', () =>
  $('full').setAttribute('aria-label', document.fullscreenElement ? '退出全屏' : '全屏'),
)
let reveal = 0,
  notice = 0
function message(label: string) {
  $('message').textContent = label
  $('message').style.opacity = '1'
  clearTimeout(notice)
  notice = window.setTimeout(() => ($('message').style.opacity = '0'), 2700)
}
$('show').onclick = $('hide').onclick = () => {
  if (document.body.classList.toggle('clean')) message('轻触画面或按 H 恢复界面')
  document.body.classList.remove('reveal')
}
canvas.addEventListener('pointerdown', () => {
  if (document.body.classList.contains('clean')) {
    document.body.classList.add('reveal')
    clearTimeout(reveal)
    reveal = window.setTimeout(() => document.body.classList.remove('reveal'), 3000)
  }
})
window.addEventListener('keydown', (e) => {
  if (e.repeat || e.ctrlKey || e.metaKey || e.altKey) return
  if (e.code === 'KeyM') $('sound').click()
  if (e.code === 'KeyJ') visit(true)
  if (e.code === 'KeyN') visit(false)
  if (e.code === 'Escape' || e.code === 'KeyH') togglePanel(false)
  if (e.code === 'KeyP') $('fps').hidden = !$('fps').hidden
  if (e.code === 'KeyQ') $('quality').click()
  if (e.code === 'KeyH') $('hide').click()
  if (e.code === 'KeyF') $('full').click()
  if (
    e.code === 'Space' &&
    !(e.target instanceof HTMLButtonElement && e.target.matches(':focus-visible'))
  ) {
    e.preventDefault()
    $('play').click()
  }
})
document.addEventListener('click', (e) => {
  if (e.detail > 0 && e.target instanceof Element) e.target.closest('button')?.blur()
})
const cameraRig = cameras(camera, canvas, message)
let prev = performance.now(),
  count = 0,
  start = prev,
  slow = 0,
  fast = 0
function resetSample() {
  start = prev = performance.now()
  count = slow = fast = 0
}
$('quality').onclick = () => {
  locked = !locked
  $('quality').setAttribute('aria-pressed', String(locked))
  quality = 1
  pendingSize = true
  resetSample()
  message(locked ? '已锁定高清' : '已恢复自动画质')
}
document.addEventListener('visibilitychange', resetSample)
renderer.setAnimationLoop((now) => {
  const weatherDt = Math.min(0.5, Math.max(0, (now - prev) * 0.001))
  const dt = Math.min(0.085, weatherDt)
  prev = now
  const step = playing ? dt * speed * 7 : 0
  if (playing) {
    elapsed += dt
    distance = (distance + step) % 36000
  }
  const climate = updateWeather(weatherDt)
  for (const key of ['wind', 'clock', 'time', 'rain', 'swell', 'gale'] as const) {
    uni[key].value = climate[key]
  }
  uni.cloudiness.value = climate.cover
  // Thin, scattered clouds leave the sunlit train and turquoise sea bright.
  uni.cover.value = T.MathUtils.smoothstep(climate.cover, 0.22, 1)
  rain.visible = climate.rain > 0.003
  beads.visible = rain.visible && document.body.dataset.view === '2'
  uni.motion.value += ((playing ? speed : 0) - uni.motion.value) * (1 - Math.exp(-dt * 2))
  uni.travel.value = distance
  rail.move(distance)
  cars.position.y = 0.009 * Math.sin(distance * 2)
  scenery.update(step, elapsed, uni.coast.value, uni.shelter.value)
  cameraRig.update(dt, playing, distance)
  lighting(weatherDt)
  audio.update(distance, playing, speed, climate.wind, climate.rain)
  updateWater?.(playing ? dt : weatherDt, step)
  if (pendingSize) {
    resize()
    pendingSize = false
  }
  sea.render(camera, quality, locked)
  count++
  if (now - start > 1500) {
    const fps = Math.round((1000 * count) / (now - start))
    const { width, height } = sea.cloudTarget
    const clouds = climate.cover > 0 ? ' · 云体 ' + width + ' × ' + height : ''
    $('fps').textContent = fps + ' FPS · ' + canvas.width + ' × ' + canvas.height + clouds
    count = 0
    start = now
    if (locked || document.hidden) return
    slow = fps < 34 ? slow + 1 : 0
    fast = fps > 55 ? fast + 1 : 0
    if ((slow >= 2 && quality > 0.7) || (fast >= 5 && quality < 1)) {
      quality = T.MathUtils.clamp(quality + (slow ? -0.15 : 0.15), 0.7, 1)
      pendingSize = true
      slow = fast = 0
    }
  }
})
