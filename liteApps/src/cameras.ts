import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
const icons = [
  ['电影', 'M3 5h18v14H3zM3 9h18M3 15h18M7 5v4m5-4v4m5-4v4M7 15v4m5-4v4m5-4v4'],
  ['跟随', 'M3 17q-3-5 9-10t9 1-9 9-9 0M14 12a2 2 0 1 0-4 0 2 2 0 0 0 4 0M5 12l-3 1 1-4'],
  ['乘客', 'M4 5q0-2 2-2h12q2 0 2 2v14q0 2-2 2H6q-2 0-2-2ZM4 15h16M12 3v12'],
  ['自由', 'M3 10L21 3l-7 18-3-8z'],
]
export function cameras(
  camera: T.PerspectiveCamera,
  canvas: HTMLElement,
  notice: (label: string) => void,
) {
  const controls = new OrbitControls(camera, canvas)
  controls.enablePan = false
  controls.enableDamping = true
  controls.maxPolarAngle = Math.PI * 0.498
  controls.minDistance = 6
  controls.zoomToCursor = false
  let mode = 1,
    yaw = 0,
    pitch = 0,
    elapsed = 0,
    touch = -1,
    x = 0,
    y = 0
  const keys = new Set<string>()
  const adjust = () => Math.max(1, 1.34 / camera.aspect)
  let framing = adjust()
  window.addEventListener('resize', () => {
    const next = adjust()
    if (mode === 1) {
      camera.position
        .sub(controls.target)
        .multiplyScalar(next / framing)
        .add(controls.target)
      controls.maxDistance = Math.max(84, next * 40)
      controls.update()
    }
    framing = next
  })
  function reset() {
    const s = adjust()
    controls.maxDistance = Math.max(84, s * 40)
    controls.enabled = mode === 1
    camera.fov = mode === 2 ? 68 : mode === 3 ? 62 : 46
    camera.updateProjectionMatrix()
    elapsed = 0
    if (mode === 1) {
      camera.position.set(23 * s, 4.25 * s, 23 * s)
      controls.target.set(3, 2.5, 0)
      controls.update()
    } else if (mode === 2) {
      yaw = -0.88
      pitch = -0.074
      camera.position.set(5.29, 2.38, 0.51)
    } else if (mode === 3) {
      yaw = 0.63
      pitch = -0.12
      camera.position.set(19, 5.9, 17)
    }
  }
  const btns = icons.map(([name, d], i) => {
    const btn = document.createElement('button')
    btn.innerHTML = '<svg viewBox="0 0 24 24"><path d="' + d + '"/></svg>' + name
    btn.title = name + '视角 (' + (i + 1) + ')'
    btn.onclick = () => select(i)
    document.getElementById('views')!.append(btn)
    return btn
  })
  function select(i: number) {
    mode = i
    document.body.dataset.view = String(i)
    keys.clear()
    btns.forEach((b, j) => b.setAttribute('aria-pressed', String(j === i)))
    reset()
    notice(
      [
        '自动运镜  ·  空格暂停',
        '拖动环绕  ·  滚轮缩放  ·  R 复位',
        '拖动看窗外  ·  W / S 沿过道移动',
        '拖动转向  ·  WASD 移动  ·  Q / E 升降',
      ][i],
    )
  }
  select(1)
  canvas.addEventListener('pointerdown', (e) => {
    if (mode < 2 || touch !== -1) return
    canvas.setPointerCapture(e.pointerId)
    touch = e.pointerId
    x = e.clientX
    y = e.clientY
  })
  canvas.addEventListener('pointermove', (e) => {
    if (e.pointerId !== touch || mode < 2) return
    yaw -= (e.clientX - x) * 0.004
    pitch = T.MathUtils.clamp(pitch - (e.clientY - y) * 0.004, -1.44, 1.44)
    x = e.clientX
    y = e.clientY
  })
  canvas.addEventListener('lostpointercapture', (e) => {
    if (e.pointerId === touch) touch = -1
  })
  window.addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return
    keys.add(e.code)
    if (e.repeat) return
    if (e.code === 'KeyR') reset()
    if (/^Digit[1-4]$/.test(e.code)) select(Number(e.code[5]) - 1)
  })
  window.addEventListener('keyup', (e) => keys.delete(e.code))
  window.addEventListener('blur', () => keys.clear())
  document.querySelectorAll<HTMLButtonElement>('#pad button').forEach((b) => {
    const code = 'Key' + b.dataset.key
    b.onpointerdown = (e) => {
      b.setPointerCapture(e.pointerId)
      keys.add(code)
    }
    b.onlostpointercapture = () => keys.delete(code)
  })
  const val = (a: string, b: string) => Number(keys.has('Key' + a)) - Number(keys.has('Key' + b))
  function frameScenery() {
    if (mode !== 1) return
    const s = adjust()
    camera.position.set(14 * s, 15 * s, 28 * s)
    controls.target.set(2, 1, -4)
    controls.update()
  }
  function update(dt: number, running: boolean, distance: number) {
    if (mode === 0) {
      if (running) elapsed += dt
      const a = elapsed * 0.093,
        s = Math.max(1, 1.65 / camera.aspect)
      camera.position.set(
        (6 + 25 * Math.cos(a)) * s,
        (5.7 + 3.1 * Math.sin(a * 1.5)) * s,
        (22 - 7 * Math.cos(a * 2)) * s,
      )
      camera.lookAt(3 * Math.cos(a), 2.18, 0)
    } else if (mode === 1) {
      controls.update()
      if (
        Math.abs(camera.position.z) < 1.7 &&
        Math.abs(camera.position.x) < 14.38 &&
        camera.position.y < 4.48
      ) {
        camera.position.y = 4.49
      }
    } else {
      const p = camera.position
      camera.rotation.set(pitch, yaw, 0, 'YXZ')
      if (mode === 2) {
        p.x = T.MathUtils.clamp(p.x + val('W', 'S') * dt * 1.56, 1.01, 13.34)
        p.y = 2.38 + Math.sin(distance * 2) * 0.009
        p.z = 0.32
      } else {
        const step = dt * (keys.has('ShiftLeft') ? 19 : 7)
        const front = val('W', 'S') * step,
          side = val('D', 'A') * step
        p.x = T.MathUtils.clamp(p.x + side * Math.cos(yaw) - front * Math.sin(yaw), -68, 68)
        p.z = T.MathUtils.clamp(p.z - side * Math.sin(yaw) - front * Math.cos(yaw), -68, 68)
        p.y = T.MathUtils.clamp(p.y + step * val('E', 'Q'), 0.4, 47)
      }
    }
  }
  return { update, frameScenery }
}
