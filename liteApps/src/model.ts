import * as T from 'three'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'

const up = new T.Vector3(0, 1, 0)
export const light = new T.MeshBasicMaterial({ vertexColors: true })
export const cabinNight = { value: 0 }
export const windowGlass = new T.MeshBasicMaterial({
  color: '#809fba',
  transparent: true,
  opacity: 0.19,
  depthWrite: false,
  side: T.FrontSide,
})
const cabin = new T.MeshLambertMaterial({ vertexColors: true })
cabin.onBeforeCompile = (shader) => {
  shader.uniforms.night = cabinNight
  shader.vertexShader =
    'varying vec3 localPos;\n' +
    shader.vertexShader.replace(
      '#include <begin_vertex>',
      '#include <begin_vertex>\n localPos=position;',
    )
  shader.fragmentShader =
    'varying vec3 localPos; uniform float night;\n' +
    shader.fragmentShader.replace(
      '#include <opaque_fragment>',
      `
      float beam=fract((localPos.x-localPos.z*.69)/1.21);
      float mask=smoothstep(.1,.18,beam)*(1.-smoothstep(.85,.92,beam));
      float height=abs(localPos.z)*.64+localPos.y;
      float floorLight=mask*(1.-smoothstep(1.74,2.54,height));
      outgoingLight*=.8+.4*floorLight;
      outgoingLight+=diffuseColor.rgb*vec3(1.,.65,.28)*(.16*floorLight+night*.73);
      #include <opaque_fragment>
   `,
    )
}
const paint = new T.MeshLambertMaterial({ vertexColors: true, flatShading: true })
export class Kit {
  parts: T.BufferGeometry[] = []
  add(g: T.BufferGeometry, c: string, x: number, y: number, z: number) {
    const geo = g.index ? g.toNonIndexed() : g
    geo.deleteAttribute('uv')
    const color = new T.Color(c)
    const values = new Float32Array(geo.attributes.position.count * 3)
    for (let i = 0; i < values.length; i += 3) color.toArray(values, i)
    geo.setAttribute('color', new T.BufferAttribute(values, 3))
    this.parts.push(geo.translate(x, y, z))
  }
  box(x: number, y: number, z: number, w: number, h: number, d: number, c: string, r = 0) {
    this.add(r ? new RoundedBoxGeometry(w, h, d, 2, r) : new T.BoxGeometry(w, h, d), c, x, y, z)
  }
  rod(a: number[], b: number[], r: number, c: string, rTop = r, n = 10) {
    const p = new T.Vector3(...a),
      q = new T.Vector3(...b),
      v = q.clone().sub(p)
    const g = new T.CylinderGeometry(rTop, r, v.length(), n)
    g.applyQuaternion(new T.Quaternion().setFromUnitVectors(up, v.normalize()))
    p.lerp(q, 0.5)
    this.add(g, c, p.x, p.y, p.z)
  }
  finish(mat: T.Material = paint) {
    const mesh = new T.Mesh(mergeGeometries(this.parts), mat)
    this.parts = []
    return mesh
  }
}
const dark = '#253441',
  body = '#0b625e',
  cream = '#fff0c9',
  gold = '#edb556',
  red = '#be4934'
export function train() {
  const group = new T.Group()
  const k = new Kit(),
    bulb = new Kit()
  const box = k.box.bind(k),
    rod = k.rod.bind(k)
  box(0, 0.91, 0, 13.45, 0.44, 2.58, dark, 0.09)
  for (const s of [-1, 1]) {
    box(0, 1.43, s * 1.365, 13.65, 0.89, 0.16, body, 0.068)
    box(0, 1.83, s * 1.425, 13.67, 0.07, 0.06, gold, 0.021)
    box(0, 1.92, s * 1.365, 13.66, 0.11, 0.17, cream, 0.043)
    box(s * 6.74, 1.43, 0, 0.17, 0.89, 2.76, body, 0.064)
    box(s * 6.785, 1.83, 0, 0.1, 0.07, 2.77, gold)
    box(s * 6.74, 1.92, 0, 0.18, 0.11, 2.77, cream)
  }
  box(0, 3.66, 0, 13.65, 0.43, 2.89, cream, 0.1)
  box(0, 3.855, 0, 13.8, 0.105, 3.03, body, 0.045)
  box(0, 3.995, 0, 13.74, 0.32, 2.96, '#485667', 0.15)
  box(0, 4.085, 0, 13.6, 0.26, 2.64, '#626c70', 0.13)
  for (const x of [-4.7, -2.6, -0.5, 1.6, 3.7, 5.5]) {
    box(x, 4.26, 0, 0.88, 0.16, 1.33, '#475460', 0.07)
    box(x, 4.36, 0, 0.75, 0.08, 1.18, '#849093', 0.04)
  }
  for (const s of [-1, 1]) {
    for (let j = 0; j <= 8; j++) {
      const x = (j - 4) * 1.21
      box(x, 2.72, s * 1.387, 0.19, 1.62, 0.115, cream)
      if (j < 8) {
        box(x + 0.605, 3.09, s * 1.394, 1.08, 0.043, 0.08, '#9d8567')
        box(x + 0.605, 3.42, s * 1.387, 1.07, 0.11, 0.125, cream)
        box(x + 0.605, 2, s * 1.415, 1.07, 0.064, 0.1, '#967357')
      }
    }
    for (const t of [-1, 1]) {
      box(t * 6.49, 2.71, s * 1.38, 0.6, 1.64, 0.12, cream)
      box(t * 5.55, 1.62, s * 1.45, 1.19, 1.22, 0.065, red)
      box(t * 5.55, 3.41, s * 1.45, 1.19, 0.26, 0.065, red)
      for (const h of [-1, 1]) {
        box(t * 5.55 + h * 0.54, 2.71, s * 1.45, 0.118, 1.37, 0.066, red)
        box(t * 5.55 + h * 0.65, 2.19, s * 1.46, 0.036, 2.34, 0.04, dark)
        box(t * 5.55 + h * 0.78, 1.93, s * 1.51, 0.037, 1.19, 0.055, gold)
      }
      box(t * 5.55, 1.84, s * 1.49, 1.19, 0.058, 0.036, gold)
      box(t * 5.55, 0.93, s * 1.4, 1.46, 0.095, 0.32, '#56616a')
      box(t * 4.38, 0.63, s * 1.06, 3.45, 0.33, 0.36, dark)
      for (const x of [t * 3.49, t * 5.24]) {
        rod([x, 0.565, s * 0.72], [x, 0.565, s * 1.03], 0.409, '#182735', 0.409, 20)
        rod([x, 0.565, s * 1.03], [x, 0.565, s * 1.29], 0.17, '#55636a')
      }
      box(t * 6.74, 2.72, s * 1.265, 0.16, 1.66, 0.32, cream)
      box(t * 6.77, 2.72, s * 0.405, 0.11, 1.66, 0.104, cream)
      rod([t * 6.8, 1.57, s * 1.03], [t * 6.91, 1.57, s * 1.03], 0.16, dark)
      bulb.rod(
        [t * 6.91, 1.57, s * 1.03],
        [t * 6.94, 1.57, s * 1.03],
        0.121,
        t > 0 ? '#fff6ba' : '#ff4833',
      )
      rod([t * 6.84, 2.08, s * 0.48], [t * 6.84, 2.47, s * 0.96], 0.019, dark)
    }
    box(s * 6.84, 3.59, 0, 0.1, 0.331, 1.29, dark, 0.04)
    box(s * 6.88, 1.42, 0, 0.16, 0.59, 0.59, gold, 0.08)
    box(s * 6.97, 1.42, 0, 0.05, 0.46, 0.46, body, 0.02)
    for (const t of [-1, 1]) rod([s * 7.01, 1.35, 0], [s * 7.01, 1.49, t * 0.17], 0.028, cream)
    box(s * 6.68, 0.875, 0, 0.45, 0.187, 2.85, '#243240', 0.04)
    box(s * 6.86, 0.59, 0, 0.43, 0.24, 2.45, '#485660', 0.04)
    box(s * 6.98, 0.72, 0, 0.44, 0.26, 0.36, dark)
    box(0, 0.58, s * 0.7, 3.5, 0.55, 0.89, '#374454')
    box(0, 1.43, s * 1.452, 0.78, 0.32, 0.04, gold)
    box(0, 1.43, s * 1.48, 0.69, 0.244, 0.035, body)
  }
  for (const z of [-0.59, 0.59]) {
    rod([-4.45, 4.25, z], [-3.38, 4.98, z], 0.035, dark)
    rod([-3.38, 4.98, z], [-4.55, 5.66, z], 0.034, dark)
  }
  box(-4.55, 5.663, 0, 0.164, 0.064, 2.17, dark)
  const shell = k.finish()
  // Interior trim is built in carriage coordinates so the passenger view shares the exterior geometry.
  const walnut = '#805341',
    brass = '#cda875'
  for (let i = -8; i <= 8; i++)
    box(0, 1.16, i * 0.153, 13.34, 0.05, 0.149, i % 2 ? '#8b5c40' : '#996946')
  box(0, 3.49, 0, 13.49, 0.094, 2.71, '#f1d7ae')
  for (let i = -6; i <= 6; i++) box(i, 3.421, 0, 0.052, 0.068, 2.74, walnut)
  for (const s of [-1, 1]) {
    box(0, 1.96, s * 1.285, 9.84, 0.097, 0.21, walnut, 0.025)
    box(0, 3.315, s * 1.33, 13.37, 0.127, 0.1, walnut)
    box(0, 1.61, s * 1.22, 9.61, 0.55, 0.235, '#943d31', 0.07)
    box(0, 1.364, s * 0.96, 9.64, 0.326, 0.735, walnut, 0.045)
    for (let i = -4; i < 4; i++) {
      box((i + 0.5) * 1.194, 1.578, s * 0.947, 1.185, 0.167, 0.69, '#b8533d', 0.057)
      box((i + 0.5) * 1.194, 1.817, s * 1.216, 1.185, 0.38, 0.199, '#ab4836', 0.055)
      box((i + 0.5) * 1.21, 3.173, s * 1.366, 1.053, 0.198, 0.053, '#d5b17c')
    }
    for (let i = -4; i <= 4; i++) {
      box(i * 1.21, 2.631, s * 1.31, 0.128, 1.37, 0.07, walnut)
    }
    for (const x of [-4.8, 0, 4.8]) {
      rod([x, 1.19, s * 0.574], [x, 3.48, s * 0.574], 0.024, brass)
      rod([x, 3.02, s * 0.574], [x, 3.02, s * 1.33], 0.026, brass)
    }
    rod([-4.82, 3.014, s * 0.574], [4.82, 3.014, s * 0.574], 0.026, brass)
    for (let i = -5; i < 5; i++) {
      const x = (i + 0.5) * 0.953
      box(x, 2.91, s * 0.574, 0.033, 0.233, 0.032, walnut)
      k.add(new T.TorusGeometry(0.079, 0.014, 6, 18), cream, x, 2.723, s * 0.574)
    }
    box(s * 6.585, 1.84, 0, 0.21, 1.28, 2.58, walnut)
    for (const z of [-0.91, 0.91]) box(s * 6.614, 2.47, z, 0.16, 2.46, 0.1, walnut)
    for (const x of [-5.54, 5.54]) {
      box(x, 2.295, s * 1.34, 1.18, 2.21, 0.042, walnut)
      box(x, 2.661, s * 1.309, 0.94, 1.011, 0.035, '#4e7b84')
      box(x, 2.01, s * 1.266, 0.48, 0.043, 0.049, brass)
    }
  }
  for (const x of [-5.5, -3.5, -1.5, 1.5, 3.5, 5.5]) {
    box(x, 3.407, 0, 1.15, 0.077, 0.363, brass, 0.026)
    bulb.box(x, 3.356, 0, 1.058, 0.069, 0.277, '#fff4c8', 0.034)
  }
  const car = new T.Group()
  car.add(shell, k.finish(cabin), bulb.finish(light))
  const glass = windowGlass
  for (const s of [-1, 1]) {
    const pane = new T.Mesh(new T.PlaneGeometry(13.4, 1.55), glass)
    if (s < 0) pane.rotation.y = Math.PI
    pane.position.set(0, 2.727, s * 1.38)
    const end = new T.Mesh(new T.PlaneGeometry(2.6, 1.55), glass)
    end.rotation.y = (s * Math.PI) / 2
    end.position.set(s * 6.75, 2.727, 0)
    car.add(pane, end)
  }
  const board = document.createElement('canvas')
  board.width = 512
  board.height = 128
  const ctx = board.getContext('2d')!
  ctx.fillStyle = '#212c33'
  ctx.fillRect(0, 0, 512, 128)
  ctx.fillStyle = '#fff0bc'
  ctx.textAlign = 'center'
  ctx.font = 'bold 94px sans-serif'
  ctx.fillText('潮 見 港', 256, 95)
  const texture = new T.CanvasTexture(board)
  texture.colorSpace = T.SRGBColorSpace
  for (const s of [-1, 1]) {
    const sign = new T.Mesh(
      new T.PlaneGeometry(1.2, 0.3),
      new T.MeshBasicMaterial({ map: texture }),
    )
    sign.rotation.y = (s * Math.PI) / 2
    sign.position.set(s * 6.9, 3.59, 0)
    car.add(sign)
  }
  const tail = car.clone()
  car.position.x = 7.12
  tail.position.x = -7.12
  box(0, 2.15, 0, 0.74, 2.84, 2.2, dark, 0.14)
  group.add(car, tail, k.finish())
  return group
}

export function track() {
  const root = new T.Group(),
    k = new Kit(),
    ties = new T.Group()
  for (const s of [-1, 1]) {
    k.box(0, 0.083, s * 0.8, 590, 0.17, 0.11, '#65494a')
    k.box(0, 0.163, s * 0.8, 590, 0.034, 0.139, '#ae9684')
  }
  root.add(k.finish())
  for (let i = 0; i < 36; i++) k.box(i - 0.5, -0.008, 0, 0.29, 0.104, 2.61, '#59453b')
  const segment = k.finish()
  for (let i = -8; i < 8; i++) {
    const part = segment.clone()
    part.position.x = i * 36
    ties.add(part)
  }
  root.add(ties)
  const poles = new T.Group()
  k.rod([0, -0.06, -3.66], [0, 7.82, -3.66], 0.137, '#50444a', 0.082)
  k.box(0, 0.58, -3.66, 0.36, 1.24, 0.36, '#635e58')
  for (const y of [6.95, 7.48]) {
    k.box(0, y, -3.66, 0.133, 0.118, 2.68, '#584347')
    for (const z of [-4.82, -4.2, -3.12, -2.5]) {
      k.box(0, y + 0.129, z, 0.1, 0.193, 0.1, '#c2c2ae')
    }
  }
  for (const z of [-4.82, -3.12, -2.5, 0]) {
    const y = z === 0 ? 5.7 : 7.635
    for (let i = 0; i < 10; i++) {
      const point = (f: number) => [f * 36, y - (z === 0 ? 0 : 2.17) * f * (1 - f), z]
      k.rod(point(i / 10), point((i + 1) / 10), 0.018, '#414256', 0.018, 5)
    }
  }
  k.rod([0, 5.8, -3.66], [0, 5.8, 0.72], 0.05, dark)
  k.rod([0, 6.94, -3.66], [0, 5.8, -0.33], 0.035, dark)
  const pole = k.finish()
  for (let i = -8; i < 8; i++) {
    const part = pole.clone()
    part.position.x = i * 36
    poles.add(part)
  }
  root.add(poles)
  return {
    root,
    move(d: number) {
      ties.position.x = -(d % 36)
      poles.position.x = 17 - (d % 36)
    },
  }
}
