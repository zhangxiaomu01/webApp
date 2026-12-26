import * as T from 'three'
import { track, train } from '../model'
import { makeSea } from '../sea'
import { installWake } from '../../water-study/material'

// The launcher has a single fixed route and its own slow travelling shot.
export function railway(canvas: HTMLCanvasElement, setPoster: (tile: HTMLCanvasElement) => void) {
  const scene = new T.Scene()
  const renderer = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'low-power' })
  const camera = new T.PerspectiveCamera(46, 1, 0.055, 1800)
  const line = track()
  const sun = new T.DirectionalLight('#fff2d9', 2.05)
  sun.position.set(7, 8, 4)
  scene.fog = new T.FogExp2(0xc9efff, 0.008)
  scene.add(train(), line.root, sun, new T.HemisphereLight('#fffaff', '#bcdcec', 2.2))
  const sea = makeSea(scene, renderer)
  const uni = sea.uniforms
  const wake = installWake(sea.ocean, uni)
  uni.cloudiness.value = 0.41
  const resize = () => {
    const w = canvas.clientWidth,
      h = canvas.clientHeight
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1664 / w, 1152 / h))
    renderer.setSize(w, h, false)
    camera.setViewOffset(w, h, w > h ? -w * 0.123 : 0, 0, w, h)
  }
  resize()
  let thumb = false,
    elapsed = 0
  function draw(dt: number) {
    elapsed += Math.min(0.12, dt)
    const a = camera.aspect,
      portrait = a <= 1
    const s = portrait ? 1.01 / a : Math.max(0.85, 1.72 / a)
    const wave = Math.sin(elapsed * 0.22)
    camera.position.set(
      (24 + wave * 2) * s,
      (4.2 + Math.sin(elapsed * 0.18) * 0.85) * s,
      (19 - wave) * s,
    )
    camera.lookAt(0, 2.4 + (portrait ? 3.15 * s : 0.45 * s), 0)
    camera.layers.enable(1)
    uni.time.value = elapsed
    uni.clock.value = elapsed * 1.4
    const step = Math.min(0.12, dt) * 5.4
    uni.travel.value = (uni.travel.value + step) % 36000
    line.move(uni.travel.value)
    wake.update(Math.min(0.12, dt), step)
    sea.render(camera, 0.78, false)
    if (!thumb && uni.cloudAtlas.value?.image) {
      const w = canvas.width,
        h = canvas.height
      const width = Math.min(w, 1.18 * h * s)
      const height = Math.min(h, 0.64 * width)
      const tile = document.createElement('canvas')
      tile.width = 420
      tile.height = 240
      tile
        .getContext('2d')!
        .drawImage(
          canvas,
          Math.min(w - width, w * (portrait ? 0.5 : 0.68) - width / 2),
          Math.min(h - height, h * (portrait ? 0.6 : 0.49) - height / 2),
          width,
          height,
          0,
          0,
          420,
          240,
        )
      setPoster(tile)
      thumb = true
    }
  }
  window.addEventListener('resize', () => {
    resize()
    draw(0)
  })
  draw(0)
  // Draw once after the atlas decodes, even with autoplay off.
  T.DefaultLoadingManager.onLoad = () => draw(0)
  return draw
}
