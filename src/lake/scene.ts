import { outcrop } from './rocks'
import { surroundings } from './glass'
import { viewpoint } from './trail'
import { valley } from './valley'
import { sunlight } from './sun'
import * as T from 'three'
import { uniforms } from './palette'
import { hybridSky } from '../cloudscape'
import { precipitation } from '../precipitation'
import type { Climate } from '../weather'
import { mountain } from './horizon'
import { banks } from './water'
import { cabin, float } from './cabin'
import { orchard, meadow } from './meadow'

export function lakeside(canvas: HTMLCanvasElement, preview = false) {
  const renderer = new T.WebGLRenderer({
    canvas,
    antialias: true,
    powerPreference: preview ? 'low-power' : 'high-performance',
  })
  const camera = new T.PerspectiveCamera(40, 1, 0.052, 670)
  const reflected = camera.clone()
  const scene = new T.Scene()
  const sky = hybridSky(renderer, 610)
  const ink = { ...uniforms(), ...sky.uniforms }
  ink.solarDirection.value.set(-0.73, 1, 0.48).normalize()
  const sunny = new T.Color(0xd4f2ff),
    storm = new T.Color(0x809bad)
  let breezeTime = 0
  const { lake, land, mirror, lakeUniforms } = banks(ink)
  const buoy = float(ink)
  const lawn = meadow(ink)
  const rocks = outcrop(ink)
  const ranges = mountain(ink)
  const trees = orchard(ink)
  const { landmarks, sails } = valley(ink)
  // Bake the windows after the sun map is ready. Keep the water reflection separate.
  const lodge = cabin(ink)
  const shade = sunlight(renderer, [lodge, ...trees, landmarks, rocks], preview)
  ink.shadowMapLake.value = shade.texture
  const probe = surroundings(renderer, [land, ...trees, landmarks, rocks, ranges])
  ink.viewOutside.value = probe.texture
  scene.add(sky.dome, ranges, rocks, land, lawn, lodge, ...trees, landmarks, sails, buoy, lake)
  // Only the sky and objects above the waterline belong in the reflection.
  for (const m of scene.children) if (m !== lake && m !== land && m !== lawn) m.layers.enable(1)
  reflected.layers.set(1)
  const rain = preview
    ? null
    : precipitation(scene, { ...ink, motion: { value: 0 }, travel: { value: 0 } }, 'cottage')
  let cx = 0,
    cy = 0,
    span = 1,
    aspect = 1
  function resize() {
    const w = canvas.clientWidth,
      h = canvas.clientHeight
    if (!w || !h) return
    const scale = Math.min(
      preview ? 1 : Math.max(devicePixelRatio, 1.25),
      Math.sqrt((preview ? 1500000 : 3500000) / (w * h)),
    )
    renderer.setDrawingBufferSize(w, h, scale)
    renderer.getDrawingBufferSize(lakeUniforms.resolution.value)
    mirror.setSize(Math.ceil(canvas.width * 0.66), Math.ceil(canvas.height * 0.66))
    aspect = w / h
    span = Math.min(1.32, Math.max(1.055, aspect * 1.14))
    cx = -0.082 * (1 - T.MathUtils.smoothstep(aspect, 0.86, 1.13))
    cy = Math.min(0.075, (span / aspect) * 0.141)
  }
  resize()
  function draw(dt: number, pan = 0, tilt = 0, zoom = 1, progress = 0, climate?: Climate) {
    ink.time.value += dt
    if (climate) {
      for (const key of ['wind', 'gale', 'swell', 'rain', 'clock'] as const)
        ink[key].value = climate[key]
    } else ink.clock.value += dt
    ink.cloudiness.value = climate?.cover ?? 0.26
    ink.cover.value = T.MathUtils.smoothstep(ink.cloudiness.value, 0.22, 1)
    ink.horizon.value.copy(sunny).lerp(storm, ink.cover.value)
    if (rain) rain.visible = ink.rain.value > 0.003
    breezeTime += dt * (0.18 + 0.82 * Math.sqrt(ink.wind.value))
    ink.breezeTime.value = breezeTime
    const t = breezeTime
    sails.rotation.z = 0.45 + ink.clock.value * 0.19
    const view = viewpoint(progress)
    const bob = 0.36 + 0.64 * Math.min(1, ink.wind.value)
    const roll = bob + 0.62 * ink.swell.value
    buoy.position.set(
      0.02 + 0.026 * Math.sin(0.88 * t),
      bob * (0.036 * Math.sin(1.58 * t + 0.4) + 0.014 * Math.sin(3 * t)) +
        ink.swell.value * 0.025 * Math.sin(2.85 * t - 0.32),
      -10.52 + 0.045 * Math.cos(0.85 * t),
    )
    buoy.rotation.set(
      roll * 0.094 * Math.sin(1.82 * t),
      0.057 * Math.sin(0.78 * t),
      roll * 0.078 * Math.cos(1.64 * t),
    )
    // Use a shifted lens so that the horizon stays level when framing the cottage.
    camera.aspect = aspect
    camera.fov = (2 * Math.atan(span / (2 * aspect * zoom)) * 180) / Math.PI
    camera.position.copy(view.position)
    const yaw = pan + view.yaw
    const pitch = T.MathUtils.clamp(tilt + view.pitch, -1.46, 1.31)
    camera.rotation.set(pitch, -yaw, 0, 'YXZ')
    camera.updateProjectionMatrix()
    const m = camera.projectionMatrix
    m.elements[8] = (2 * (cx * (1 - T.MathUtils.smoothstep(progress, 0, 0.6))) * zoom) / span
    m.elements[9] =
      (2 * (cy * (1 - T.MathUtils.smoothstep(progress, 0, 0.57))) * aspect * zoom) / span
    camera.projectionMatrixInverse.copy(m).invert()
    reflected.position.copy(view.position)
    reflected.position.y *= -1
    reflected.rotation.set(-pitch, -yaw, 0, 'YXZ')
    reflected.projectionMatrix.copy(m)
    reflected.projectionMatrix.elements[9] *= -1
    reflected.projectionMatrixInverse.copy(reflected.projectionMatrix).invert()

    sky.prepare(camera, canvas.width, canvas.height, false, preview ? 640 : 1100)
    sky.dome.position.copy(reflected.position)
    ink.mirrored.value = true
    renderer.setRenderTarget(mirror)
    renderer.render(scene, reflected)
    ink.mirrored.value = false
    sky.dome.position.copy(camera.position)
    renderer.setRenderTarget(null)
    renderer.render(scene, camera)
  }
  return { draw, resize }
}
