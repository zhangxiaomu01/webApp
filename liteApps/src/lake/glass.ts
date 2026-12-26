import * as T from 'three'
import type { Pt } from './cabin'
import { meshData, shared, type Paint } from './palette'

// Capture the actual surroundings once, without the building, sky or water mirror.
// The clear part of the probe is filled with sky tint at the current cloud cover.
export function surroundings(renderer: T.WebGLRenderer, objects: T.Mesh[]) {
  const target = new T.WebGLCubeRenderTarget(192, {
    generateMipmaps: true,
    minFilter: T.LinearMipmapLinearFilter,
  })
  const probe = new T.CubeCamera(0.15, 575, target)
  probe.position.set(-7.28, 2.13, -25.32)
  const scene = new T.Scene()
  for (const obj of objects) scene.add(new T.Mesh(obj.geometry, obj.material))
  const surface = new T.Mesh(
    new T.PlaneGeometry(196, 196),
    new T.ShaderMaterial({
      vertexShader: `void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
      fragmentShader: `void main(){gl_FragColor=vec4(.17,.49,.75,1.);}`,
    }),
  )
  surface.rotation.x = -Math.PI * 0.5
  scene.add(surface)
  const alpha = renderer.getClearAlpha()
  renderer.setClearAlpha(0)
  probe.update(renderer, scene)
  renderer.setClearAlpha(alpha)
  surface.geometry.dispose()
  surface.material.dispose()
  return target
}

export function glazing(ink: Paint) {
  const xyz: number[] = [],
    indices: number[] = []
  function pane(points: Pt[]) {
    const k = xyz.length / 3
    for (const [x, y, d] of points) xyz.push(x, y, -d)
    for (let j = 2; j < points.length; j++) indices.push(k, k + j - 1, k + j)
  }
  function finish() {
    const geo = meshData({ position: [xyz, 3] }, indices)
    geo.computeVertexNormals()
    const mat = new T.ShaderMaterial({
      uniforms: ink,
      transparent: true,
      depthWrite: false,
      side: T.DoubleSide,
      forceSinglePass: true,
      vertexShader: `varying vec3 p,n;
       void main(){p=position;n=normal;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader:
        shared +
        `
       uniform samplerCube viewOutside;
       varying vec3 p,n;
       void main(){
         vec3 eye=normalize(cameraPosition-p);
         vec3 dir=reflect(-eye,n);
         vec4 outside=textureCube(viewOutside,dir);
         vec3 sky=mix(vec3(.85,.961,1.),vec3(.175,.605,.95),smoothstep(.01,.67,dir.y));
         vec3 reflection=daylight(outside.rgb+(1.-outside.a)*sky,p);
         float gloss=pow(1.-abs(dot(eye,n)),3.);
         float haze=wash(vec2(p.x+p.z,p.y)*7.);
         vec3 c=mix(reflection,vec3(.21,.626,.761),.164);
         gl_FragColor=vec4(c+paper(),.315+.535*gloss+.049*haze+.065*rain);
       }`,
    })
    const windows = new T.Mesh(geo, mat)
    windows.name = 'Window glass'
    windows.layers.enable(1)
    return windows
  }
  return { pane, finish }
}
