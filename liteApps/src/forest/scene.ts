import { bakeOcclusion } from './canopy'
import * as T from 'three'
import { grove } from './grove'
import { lightKit } from './light'
import { eye, wrap } from './path'
import { renderScale } from './quality'

export async function forest(canvas: HTMLCanvasElement, preview = false) {
  const renderer = new T.WebGLRenderer({
    canvas,
    antialias: true,
    powerPreference: preview ? 'low-power' : 'high-performance',
  })
  const scene = new T.Scene()
  const camera = new T.PerspectiveCamera(64, 1, 0.045, 28)
  const light = lightKit()
  const sky = new T.Mesh(new T.SphereGeometry(26, 36, 20), light.background)
  sky.frustumCulled = false
  sky.renderOrder = 5
  await grove(scene, light)
  const blockers = bakeOcclusion(renderer, scene)
  light.uniforms.blockers.value = blockers.texture
  scene.add(sky)
  const size = new T.Vector2()
  function resize(quality = 1, locked = false) {
    const w = canvas.clientWidth,
      h = canvas.clientHeight
    if (!w || !h) return
    camera.aspect = w / h
    camera.fov = camera.aspect < 1 ? 76 : 63
    camera.updateProjectionMatrix()
    renderer.setDrawingBufferSize(
      w,
      h,
      renderScale(w, h, devicePixelRatio, preview, quality, locked),
    )
    light.uniforms.size.value = renderer.getDrawingBufferSize(size).y * 0.89
  }
  resize()
  const draw = (dt: number, d: number, yaw = 0, pitch = 0, night = false) => {
    light.uniforms.clock.value += dt
    const dusk = light.uniforms.dusk
    dusk.value += ((night ? 1 : 0) - dusk.value) * (1 - Math.exp(-dt * 1.65))
    const q = eye(d),
      next = eye(wrap(d + 3.85))
    const glance = Math.exp(-(((d - 48.9) / 3.28) ** 2))
    const angle =
      Math.atan2(next.x - q.x, next.z - q.z) +
      yaw +
      0.53 * glance -
      0.16 * Math.exp(-(((d - 33) / 4.25) ** 2))
    // Keep pitch changes gentle and look a little further down on the descent.
    const slope = (eye(wrap(d + 2.45)).y - eye(wrap(d - 0.45)).y) / 2.9
    const inclination = 0.44 * Math.atan(slope) + 0.055 * (next.y - q.y)
    camera.position.copy(q)
    camera.lookAt(
      q.x + Math.sin(angle),
      q.y + Math.tan(T.MathUtils.clamp(pitch - 0.128 + inclination, -1.44, 1.44)),
      q.z + Math.cos(angle),
    )
    renderer.render(scene, camera)
  }
  return { draw, resize, info: renderer.info }
}
