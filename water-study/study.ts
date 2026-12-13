import * as T from 'three'
import { installWake } from './material'
import './study.css'

export function study(
  ocean: T.Mesh<T.PlaneGeometry, T.ShaderMaterial>,
  uniforms: Record<string, T.IUniform>,
) {
  const { original, water, update } = installWake(ocean, uniforms)
  const nav = document.createElement('nav')
  nav.id = 'water-study'
  nav.setAttribute('aria-label', '海面对比')
  nav.innerHTML =
    '<div class="pill"><button>流光海面</button><button>第十四版</button><kbd>V</kbd></div><button class="demo" title="微风、大风、无风，约 26 秒">试风</button><button class="demo" id="tail-view" title="从斜后方观察列车尾波">看车尾</button>'
  document.querySelector('.brand')!.replaceWith(nav)
  const [next, prev, demo] = Array.from(nav.querySelectorAll('button'))
  function select(useNew: boolean) {
    ocean.material = useNew ? water : original
    next.setAttribute('aria-pressed', String(useNew))
    prev.setAttribute('aria-pressed', String(!useNew))
  }
  next.onclick = () => select(true)
  prev.onclick = () => select(false)
  select(true)
  window.addEventListener('keydown', (e) => {
    if (e.code === 'KeyV' && !e.repeat && !e.altKey && !e.ctrlKey && !e.metaKey)
      select(ocean.material !== water)
  })

  // Drive the actual weather controls, then restore the previous manual wind.
  // The water clock keeps moving when the user pauses the train.
  const play = document.getElementById('play')!
  const cycle = document.getElementById('weather-cycle')!
  const active = (b: Element) => b.getAttribute('aria-pressed') === 'true'
  let driving = false,
    start = -1,
    stage = 0,
    previousWind = 1,
    resume = false,
    automatic = false
  const winds = () => Array.from(document.querySelectorAll<HTMLButtonElement>('#winds button'))
  function stop(restore = true) {
    if (start < 0) return
    start = -1
    if (restore) {
      winds()[previousWind].click()
      if (automatic && !active(cycle)) cycle.click()
    }
    if (resume) play.click()
    demo.textContent = '试风'
    demo.setAttribute('aria-pressed', 'false')
  }
  demo.onclick = () => {
    if (start >= 0) {
      stop()
      return
    }
    previousWind = winds().findIndex(active)
    automatic = active(cycle)
    resume = play.getAttribute('aria-label') === '暂停'
    if (resume) play.click()
    winds()[1].click()
    stage = 0
    start = uniforms.time.value
    demo.setAttribute('aria-pressed', 'true')
  }
  document.addEventListener('click', (e) => {
    if (driving || start < 0 || !(e.target instanceof Element)) return
    if (e.target.closest('#play')) resume = false
    if (e.target.closest('#weather-cycle,#winds button,#skies button')) stop(false)
  })
  return (dt: number, distance: number) => {
    update(dt, distance)
    if (start < 0) return
    const elapsed = uniforms.time.value - start
    const step = elapsed < 5 ? 0 : elapsed < 16 ? 1 : 2
    if (elapsed >= 26) {
      stop()
      return
    }
    if (stage !== step) {
      stage = step
      // Programmatic changes must not cancel the test.
      driving = true
      winds()[stage === 1 ? 2 : 0].click()
      driving = false
    }
    const label = '停止 · ' + Math.ceil(26 - elapsed)
    if (label !== demo.textContent) demo.textContent = label
  }
}
