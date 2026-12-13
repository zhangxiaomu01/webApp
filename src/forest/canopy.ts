import * as T from 'three'
import { place, rng, smooth } from './path'

// Projection onto the horizontal plane along the slant of the skylight.
const slope = new T.Vector2(-0.46, 0.29)
const extent = 48
export const lightProjection = `vec2 lightUV(vec3 p){
 return (p.xz-p.y*vec2(${slope.x},${slope.y}))/${extent}.+.5;
}`

// The high canopy admits light through clusters of ragged gaps. Lower branches
// and fruiting bodies can still interrupt each beam at any height.
export const openings = [
  [3.2, 0.48, 1.48],
  [6.4, -0.37, 1.24],
  [11.2, -1.1, 0.91],
  [15, 0.35, 1.28],
  [18.7, -0.4, 0.82],
  [23.8, 0.16, 1.49],
  [28.7, 0.2, 1.03],
  [34.9, 1.55, 1.89],
  [39.4, -0.77, 1.21],
  [47.4, 0.71, 1.05],
  [51.6, -1.1, 1.38],
  [56.7, 0.41, 1.29],
  [63.1, 1.5, 0.86],
  [67.9, -0.54, 1.55],
  [72.6, -0.4, 0.88],
  [78.8, 0.25, 1.08],
]
export function gaps() {
  const size = 768,
    scale = size / extent
  const values = new Uint8Array(size * size),
    rand = rng(5271)
  for (const [d, side, r] of openings) {
    const p = place(d, side)
    const x0 = (p.x - slope.x * p.y) * scale + size * 0.5,
      z0 = (p.z - slope.y * p.y) * scale + size * 0.5
    for (let i = 0; i < 23; i++) {
      const rad = r * scale * (i === 0 ? 0.73 : i === 1 ? 1.7 : 0.083 + 0.38 * rand())
      const a = rand() * 6.283,
        w = rad * (0.41 + rand() * 0.56)
      const x = x0 + (i < 2 ? 0 : (rand() - 0.5) * 2.52 * r * scale),
        z = z0 + (i < 2 ? 0 : (rand() - 0.5) * 2.52 * r * scale)
      const c = Math.cos(a),
        s = Math.sin(a)
      for (let j = Math.floor(z - rad * 1.25); j <= z + rad * 1.25; j++)
        for (let k = Math.floor(x - rad * 1.25); k <= x + rad * 1.25; k++) {
          const u = ((k - x) * c + (j - z) * s) / rad,
            v = ((j - z) * c - (k - x) * s) / w
          const distance =
            Math.sqrt(u * u + v * v) + 0.064 * Math.sin(11 * v + 3 * u) * Math.cos(7 * u + v)
          const idx = j * size + k
          values[idx] = Math.max(
            values[idx],
            (i === 1 ? 66 : i === 0 ? 224 : 241) * smooth(1.15, i === 1 ? 0 : 0.48, distance),
          )
        }
    }
  }
  const tex = new T.DataTexture(values, size, size, T.RedFormat)
  tex.magFilter = T.LinearFilter
  tex.minFilter = T.LinearMipmapLinearFilter
  tex.generateMipmaps = true
  tex.needsUpdate = true
  return tex
}

// Draw the static understorey once. R stores
// the uppermost surface height, G the coverage for filtering silhouettes.
export function bakeOcclusion(renderer: T.WebGLRenderer, scene: T.Scene) {
  const target = new T.WebGLRenderTarget(1536, 1536, {
    generateMipmaps: true,
    minFilter: T.LinearMipmapLinearFilter,
  })
  const pass = new T.ShaderMaterial({
    side: T.DoubleSide,
    vertexShader:
      lightProjection +
      `
    varying float y;
    void main(){
      vec3 p=position;
      #ifdef USE_INSTANCING
        p=(instanceMatrix*vec4(p,1.)).xyz;
      #endif
      y=p.y;
      gl_Position=vec4(lightUV(p)*2.-1.,.78-y*.2,1.);
    }`,
    fragmentShader: `
    varying float y;
    void main(){gl_FragColor=vec4((y+1.)*.1,1.,0.,1.);}`,
  })
  const camera = new T.OrthographicCamera(-42, 42, 42, -42, 0.1, 90)
  camera.position.y = 32
  camera.up.set(0, 0, -1)
  camera.lookAt(0, 0, 0)
  const old = renderer.getRenderTarget()
  const clear = renderer.getClearColor(new T.Color()),
    alpha = renderer.getClearAlpha()
  const exclude = scene.children.filter((o) => o instanceof T.Points && o.visible)
  try {
    exclude.forEach((o) => (o.visible = false))
    scene.overrideMaterial = pass
    renderer.setRenderTarget(target)
    renderer.setClearColor(0, 0)
    renderer.render(scene, camera)
  } finally {
    scene.overrideMaterial = null
    exclude.forEach((o) => (o.visible = true))
    renderer.setRenderTarget(old)
    renderer.setClearColor(clear, alpha)
    pass.dispose()
  }
  return target
}
