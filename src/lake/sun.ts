import * as T from 'three'
import { lightSpace } from './palette'

// One orthographic pass stores the height of the foremost caster along the sun ray.
export function sunlight(renderer: T.WebGLRenderer, objects: T.Mesh[], preview: boolean) {
  const size = preview ? 1024 : 2048
  const target = new T.WebGLRenderTarget(size, size, {
    generateMipmaps: false,
    minFilter: T.LinearFilter,
  })
  const depth = new T.ShaderMaterial({
    vertexShader:
      lightSpace +
      `
    varying float height;
    void main(){
     vec3 p=(modelMatrix*vec4(position,1.)).xyz;
     height=(p.y+2.)/20.;
     gl_Position=vec4(2.*lightUV(p)-1.,1.-2.*height,1.);
    }`,
    fragmentShader: `varying float height;
   void main(){gl_FragColor=vec4(height,1.,0.,1.);}`,
    side: T.DoubleSide,
  })
  const scene = new T.Scene()
  for (const caster of objects) {
    const proxy = new T.Mesh(caster.geometry, depth)
    proxy.frustumCulled = false
    scene.add(proxy)
  }
  renderer.setRenderTarget(target)
  renderer.render(scene, new T.Camera())
  renderer.setRenderTarget(null)
  depth.dispose()
  return target
}
