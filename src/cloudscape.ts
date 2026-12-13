import { atmosphere, cloudNoise, cloudPass } from './sky'
import { towerField, billowField } from './towers'
import * as T from 'three'

export const noise = `
float hash(vec2 p){
  vec3 p3=fract(p.xyx*.1031);
  p3+=dot(p3,p3.yzx+33.33);
  return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p){
 vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
            mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}`

// The launcher has two renderers. Share the static CPU fields, never
// the viewport-dependent optical depth buffers or weather state.
function fields() {
  return { volume: cloudNoise(), towers: towerField(), billows: billowField() }
}
let cache: ReturnType<typeof fields> | undefined

export function hybridSky(renderer: T.WebGLRenderer, radius: number, atlas?: T.Texture) {
  const lakeside = !atlas
  const { volume, towers, billows } = (cache ??= fields())
  const cloudTarget = new T.WebGLRenderTarget(1, 1, { depthBuffer: false })
  const uniforms = {
    cloudAtlas: { value: atlas },
    volume: { value: volume },
    towers: { value: towers },
    billows: { value: billows },
    highDetail: { value: false },
    cloudMap: { value: cloudTarget.texture },
    sunUV: { value: new T.Vector2() },
    solarDirection: { value: new T.Vector3() },
    mirrored: { value: false },
    inverseProjection: { value: new T.Matrix4() },
    time: { value: 0 },
    cover: { value: 0 },
    rain: { value: 0 },
    gale: { value: 0 },
    swell: { value: 0 },
    cloudiness: { value: 0 },
    clock: { value: 0 },
    wind: { value: 1 },
    warmth: { value: 0 },
    night: { value: 0 },
    dawn: { value: 0 },
    horizon: { value: new T.Color() },
  }
  // The mirror camera flips both world Y and screen Y. Fold the lower
  // hemisphere upwards in the cloud pass, then reuse it in both views.
  const clouds = new T.Mesh(
    new T.PlaneGeometry(2, 2),
    new T.ShaderMaterial({
      uniforms,
      depthTest: false,
      depthWrite: false,
      vertexShader: `
      varying vec3 direction;
      uniform mat4 inverseProjection;
      void main(){
        gl_Position=vec4(position.xy,0.,1.);
        direction=(inverseProjection*gl_Position).xyz*mat3(viewMatrix);
      }`,
      defines: lakeside ? { LAKE_SKY: 1 } : {},
      fragmentShader: cloudPass,
    }),
  )
  clouds.frustumCulled = false
  const vertexShader = `
 varying vec3 pos;
 varying vec4 clip;
 void main(){
  pos=(modelMatrix*vec4(position,1.)).xyz;
  clip=projectionMatrix*viewMatrix*vec4(pos,1.);
  gl_Position=clip;
 }`
  const dome = new T.Mesh(
    new T.SphereGeometry(radius, 48, 32),
    new T.ShaderMaterial({
      uniforms,
      vertexShader,
      side: T.BackSide,
      depthWrite: false,
      defines: lakeside ? { LAKE_SKY: 1 } : {},
      fragmentShader: noise + atmosphere,
    }),
  )
  dome.renderOrder = -2

  const solarRay = new T.Vector3()
  function prepare(
    camera: T.PerspectiveCamera,
    x: number,
    y: number,
    fullClouds = false,
    limit = 1152,
  ) {
    dome.position.copy(camera.position)
    camera.updateMatrixWorld()
    if (uniforms.cloudiness.value > 0) {
      // The drawing buffer already reflects the quality setting. Scale once.
      const cloudScale = fullClouds ? 1 : Math.min(0.62, limit / (lakeside ? Math.max(x, y) : x))
      uniforms.highDetail.value = fullClouds
      solarRay.copy(uniforms.solarDirection.value).transformDirection(camera.matrixWorldInverse)
      if (solarRay.z < -0.001) {
        solarRay.applyMatrix4(camera.projectionMatrix)
        uniforms.sunUV.value.set(0.5 + 0.5 * solarRay.x, 0.5 + 0.5 * solarRay.y)
      } else uniforms.sunUV.value.set(-1, -1)
      cloudTarget.setSize(Math.ceil(x * cloudScale), Math.ceil(y * cloudScale))
      uniforms.inverseProjection.value.copy(camera.projectionMatrixInverse)
      renderer.setRenderTarget(cloudTarget)
      renderer.render(clouds, camera)
    }
  }
  return { uniforms, cloudTarget, dome, prepare }
}
