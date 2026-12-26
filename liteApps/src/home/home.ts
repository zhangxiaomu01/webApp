import './home.css'
import { landscape } from './landscape'
import { railwayAudio } from '../audio'

const apps = [
  {
    title: '海上列车',
    english: 'Tidal Railway',
    text: '乘上列车，驶向海天相接的远方。',
    start: '开始漫游',
    url: './train.html',
    icon: '<rect x="5" y="3" width="14" height="15" rx="3"/><path d="M5 11h14M12 3v8M8 15h1m6 0h1M8 18l-3 3m11-3 3 3"/>',
  },
  {
    title: '菌海幽林',
    english: 'Mycelial Grove',
    text: '顺着菌毯上的微光，走进层层绒菌深处。',
    start: '进入森林',
    url: './forest.html',
    icon: '<path d="M2 12a10 9 0 0 1 20 0Q12 15 2 12ZM10 14l-1 6q3 2 6 0l-1-6M9 7h.5M15 9h.5"/>',
  },
  {
    title: '晴湖小屋',
    english: 'Lakeside Cottage',
    text: '沿着开满野花的湖岸，看云影在水面散开。',
    start: '来到湖畔',
    url: './lake.html',
    icon: '<path d="M3 11 12 4l9 7M6 9v6h12V9M4 19q2-2 4 0t4 0 4 0 4 0"/><circle cx="12" cy="10" r="1.5"/>',
  },
  {
    title: '落日电台',
    english: 'Sunset Radio',
    text: '调和海浪与细雨，听一场海边的日落。',
    start: '进入电台',
    url: '?app=radio',
    icon: '<path d="M3 14v-4m4-3v10m5-14v18m5-14v10m4-7v4"/>',
  },
  {
    title: '星夜时钟',
    english: 'Starry Clock',
    text: '在群山与星河之间，看时间静静流淌。',
    start: '打开时钟',
    url: '?app=clock',
    icon: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/>',
  },
]
const $ = (id: string) => document.getElementById(id)!
const canvases = Array.from(document.querySelectorAll<HTMLCanvasElement>('.scenes canvas'))
const query = new URLSearchParams(location.search).get('app')
const radio = query === 'radio',
  clock = query === 'clock',
  inside = radio || clock
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
let selected = inside ? apps.findIndex((app) => app.url === '?app=' + query) : 0
let paused = reduced.matches,
  elapsed = 0,
  last = performance.now()
const duration = 18
let sound = false,
  busy = false
const audio = railwayAudio()
const number = (n: number) => String(n).padStart(2, '0')
function toggle(id: string, on: boolean, label: string) {
  const el = $(id)
  el.setAttribute('aria-pressed', String(on))
  el.setAttribute('aria-label', label)
  el.title = label
}
function notify(text: string) {
  $('notice').textContent = text
  window.setTimeout(() => ($('notice').textContent = ''), 3000)
}
$('sound').hidden = inside
const levels = document.querySelectorAll<HTMLInputElement>('.mixer input')
levels.forEach((el) => {
  const show = () => (el.nextElementSibling!.textContent = el.value + '%')
  el.oninput = show
  show()
})
async function listen() {
  if (busy) return
  busy = true
  try {
    sound = await audio.toggle()
    toggle('sound', sound, sound ? '关闭环境音' : '开启环境音')
    $('listen').textContent = sound ? '暂停播放' : '开始播放'
  } catch {
    notify('此浏览器无法播放环境音')
  } finally {
    busy = false
  }
}
$('sound').onclick = $('listen').onclick = listen
$('expand').hidden = !document.fullscreenEnabled
$('expand').onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  } catch {
    notify('此窗口不支持全屏')
  }
}
document.addEventListener('fullscreenchange', () =>
  toggle('expand', !!document.fullscreenElement, document.fullscreenElement ? '退出全屏' : '全屏'),
)
const movies: Array<((dt: number) => void) | undefined> = []
const cards: HTMLButtonElement[] = []
let railStarted = false
let forestStarted = false
let lakeStarted = false
function setPoster(index: number, tile: HTMLCanvasElement) {
  // A static preview survives the browser discarding an idle canvas.
  cards[index].querySelector('img')!.src = tile.toDataURL()
}
function prepare(i: number) {
  if (i === 0 && !railStarted) {
    railStarted = true
    import('./rail')
      .then(({ railway }) => {
        movies[0] = railway(canvases[0], (tile) => setPoster(0, tile))
        last = performance.now()
      })
      .catch(() => {
        document.body.classList.add('fallback')
        if (selected === 0) notify('列车预览需要支持 WebGL 2 的浏览器')
      })
  } else if (i === 1 && !forestStarted) {
    forestStarted = true
    import('../forest/scene')
      .then(async ({ forest }) => {
        const screen = canvases[i]
        const view = await forest(screen, true)
        let t = 0
        // Ease the viewpoint back through the canopy for a seamless preview loop.
        movies[i] = (dt) => {
          t += Math.min(dt, 0.12)
          view.draw(
            dt,
            0.05 + 1.65 * (1 - Math.cos((t * Math.PI) / 18)),
            0.06 * Math.sin(t * 0.27),
            -0.01,
          )
        }
        movies[i](0)
        window.addEventListener('resize', () => {
          view.resize()
          movies[i]!(0)
        })
      })
      .catch(() => {
        if (selected === 1) notify('森林预览需要支持 WebGL 2 的浏览器')
      })
  } else if (i === 2 && !lakeStarted) {
    lakeStarted = true
    import('../lake/scene')
      .then(({ lakeside }) => {
        const screen = canvases[i]
        const view = lakeside(screen, true)
        movies[i] = (dt) => view.draw(Math.min(dt, 0.12))
        movies[i](0)
        const tile = document.createElement('canvas')
        tile.width = 420
        tile.height = 240
        const ratio = Math.min(screen.width / 420, screen.height / 240)
        tile
          .getContext('2d')!
          .drawImage(
            screen,
            (screen.width - 420 * ratio) / 2,
            (screen.height - 240 * ratio) / 2,
            420 * ratio,
            240 * ratio,
            0,
            0,
            420,
            240,
          )
        setPoster(i, tile)
        window.addEventListener('resize', () => {
          view.resize()
          movies[i]!(0)
        })
      })
      .catch(() => {
        if (selected === i) notify('湖畔预览需要支持 WebGL 2 的浏览器')
      })
  } else if (i > 2 && !movies[i]) {
    const render = landscape(canvases[i], i === 4)
    let age = 0
    movies[i] = (dt) => render((age += dt))
  }
}
function select(i: number) {
  selected = (i + apps.length) % apps.length
  const app = apps[selected]
  elapsed = 0
  prepare(selected)
  canvases.forEach((c, k) => c.classList.toggle('front', k === selected))
  if (inside) return
  cards.forEach((c, k) => c.setAttribute('aria-pressed', String(k === selected)))
  $('english').textContent = app.english.toUpperCase()
  document.querySelector('#copy h1')!.textContent = app.title
  document.querySelector('#copy p')!.textContent = app.text
  $('current').textContent = number(selected + 1)
  const link = $('launch') as HTMLAnchorElement
  link.href = app.url
  link.querySelector('span')!.textContent = app.start
  if (!reduced.matches && !inside)
    $('copy').animate(
      [
        { opacity: 0.2, transform: 'translateY(8px)' },
        { opacity: 1, transform: 'none' },
      ],
      { duration: 550, easing: 'ease-out' },
    )
}
if (inside) {
  document.body.classList.add('inside')
  $('home').hidden = true
  document.querySelector<HTMLElement>('.workspace')!.hidden = false
  $(query).hidden = false
  document.title = apps[selected].title + ' · 漫游集'
  if (clock) {
    let short = false,
      seconds = true
    function tick() {
      const d = new Date(),
        h = d.getHours()
      const time = document.querySelector('time')!
      time.dateTime = d.toISOString()
      time.textContent =
        number(short ? h % 12 || 12 : h) +
        ':' +
        number(d.getMinutes()) +
        (seconds ? ':' + number(d.getSeconds()) : '')
      $('date').textContent =
        (short ? (h >= 12 ? '下午  ·  ' : '上午  ·  ') : '') +
        d.toLocaleDateString('zh-CN', {
          year: 'numeric',
          month: 'long',
          day: 'numeric',
          weekday: 'long',
        })
      $('hours').textContent = short ? '切换至 24 小时制' : '切换至 12 小时制'
    }
    tick()
    window.setInterval(tick, 1000)
    $('hours').onclick = () => {
      short = !short
      tick()
    }
    $('seconds').onclick = () => {
      seconds = !seconds
      $('seconds').setAttribute('aria-pressed', String(seconds))
      tick()
    }
  }
} else {
  $('total').textContent = number(apps.length)
  apps.forEach((app, i) => {
    const b = document.createElement('button')
    b.className = 'card'
    b.innerHTML =
      '<img alt=""><span><svg viewBox="0 0 24 24">' + app.icon + '</svg>' + app.title + '</span>'
    $('apps').append(b)
    cards.push(b)
    if (i === 1 || i === 2) {
      const tile = b.querySelector('img')!
      tile.src =
        i === 1
          ? new URL('../forest/cover.svg', import.meta.url).href
          : new URL('../lake/cover.svg', import.meta.url).href
    } else if (i > 1) {
      const tile = document.createElement('canvas')
      landscape(tile, i === 4, true)
      setPoster(i, tile)
    }
    b.onclick = () => select(i)
  })
  $('prev').onclick = () => select(selected - 1)
  $('next').onclick = () => select(selected + 1)
  const playState = () => toggle('pause', paused, paused ? '继续轮播' : '暂停轮播')
  playState()
  $('pause').onclick = () => {
    paused = !paused
    playState()
  }
  window.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return
    if (e.key === 'ArrowLeft') select(selected - 1)
    if (e.key === 'ArrowRight') select(selected + 1)
  })
}
select(selected)
const progress = document.querySelector<HTMLElement>('.bar i')!
let distance = 0,
  renderTime = 0
document.addEventListener('visibilitychange', () => (last = performance.now()))
function animate(now: number) {
  requestAnimationFrame(animate)
  if (document.hidden) return
  const dt = Math.max(0, Math.min(0.5, (now - last) / 1000))
  last = now
  if (!inside && !paused && !$('launch').matches(':hover,:focus-visible')) {
    elapsed += dt
    if (elapsed >= duration) select(selected + 1)
  }
  if (!inside) progress.style.transform = 'scaleX(' + elapsed / duration + ')'
  renderTime += dt
  const playing = inside ? !reduced.matches : !paused
  if (playing && renderTime >= 1 / 30 && movies[selected]) {
    movies[selected]!(renderTime)
    renderTime = 0
  }
  if (sound) {
    distance += dt * 6
    if (radio)
      audio.update(
        distance,
        false,
        1,
        Number(levels[1].value) / 100,
        Number(levels[2].value) / 100,
        Number(levels[0].value) / 100,
      )
    else
      audio.update(
        distance,
        selected === 0 && playing,
        0.85,
        selected === 4 ? 0.26 : 0.72,
        0,
        selected === 3 ? 0.75 : selected === 2 ? 0.28 : 0,
      )
  }
}
requestAnimationFrame(animate)
