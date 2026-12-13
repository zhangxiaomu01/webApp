import * as T from 'three'
import { surfaceTexture } from './texture'
import { createWake, nose } from './wake'
import wakeShader from './wake.glsl?raw'
import vertexShader from './surface.vert?raw'
import fragmentShader from './surface.frag?raw'

export function installWake(
  ocean: T.Mesh<T.PlaneGeometry, T.ShaderMaterial>,
  uniforms: Record<string, T.IUniform>,
) {
  const original = ocean.material
  const trail = createWake()
  const water = new T.ShaderMaterial({
    side: T.DoubleSide,
    defines: { WAKE_NOSE: nose.toFixed(3) },
    vertexShader: wakeShader + '\n' + vertexShader,
    fragmentShader: wakeShader + '\n' + fragmentShader,
    uniforms: {
      ...uniforms,
      normals: { value: surfaceTexture() },
      wakeMap: { value: trail.texture },
      wakeUV: { value: trail.transform },
    },
  })
  ocean.material = water
  return { original, water, update: trail.update }
}
