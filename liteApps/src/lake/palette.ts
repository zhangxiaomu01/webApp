import * as T from 'three'

export function random(seed: number) {
  return () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296
}
export function rgb(color: number, light = 1) {
  return [
    ((color >> 16) * light) / 255,
    (((color >> 8) & 255) * light) / 255,
    ((color & 255) * light) / 255,
  ]
}
export function uniforms() {
  const rand = random(23091)
  const texture = new T.DataTexture(
    Uint8Array.from({ length: 256 * 256 }, () => rand() * 256),
    256,
    256,
    T.RedFormat,
  )
  texture.wrapS = texture.wrapT = T.RepeatWrapping
  texture.magFilter = texture.minFilter = T.LinearFilter
  texture.needsUpdate = true
  return {
    time: { value: 0 },
    breezeTime: { value: 0 },
    grain: { value: texture },
    viewOutside: { value: null as T.CubeTexture | null },
    shadowMapLake: { value: null as T.Texture | null },
  }
}
export type Paint = ReturnType<typeof uniforms>
export const lightSpace = `
 vec2 lightUV(vec3 p){return (p.xz-p.y*vec2(-.73,.48)+vec2(6.,12.))/60.+.5;}
`
export const shared = `
 ${lightSpace}
 uniform float cover,rain,swell,wind,clock,breezeTime;
 uniform sampler2D shadowMapLake;
 float shadeAt(vec3 p){
   vec2 s=lightUV(p);
   vec2 fade=smoothstep(vec2(.0),vec2(.055),min(s,1.-s));
   vec2 sampleZ=texture2D(shadowMapLake,s).rg;
   float high=sampleZ.r*20./max(.001,sampleZ.g)-2.;
   return smoothstep(.057,.17,high-p.y)*fade.x*fade.y*sampleZ.g*(1.-.82*cover);
 }
 float lane(float d){float q=(d-10.5)/4.9;return -6.29-.99*exp(-q*q)+.275*pow(max(0.,1.-d),2.);}

 uniform float time;
 uniform sampler2D grain;
 float noiseAt(vec2 st){return texture2D(grain,(st+.5)/256.).r;}
 float wash(vec2 u){return .5*noiseAt(u)+.28*noiseAt(u*2.17)+.15*noiseAt(u*4.5)+.07*noiseAt(u*9.3);}
 // Reduce contrast under diffuse sky light and veil distant surfaces in rain.
 vec3 daylight(vec3 c,vec3 world){
   float dist=distance(world,cameraPosition);
   float mist=(.21*cover+.38*rain)*smoothstep(4.,95.,dist);
   float passing=wash(world.xz*.029+clock*vec2(.049,.011));
   float shadow=smoothstep(.53,.71,passing)*smoothstep(.01,.32,cover)*(1.-cover);
   float luma=dot(c,vec3(.27,.59,.14));
   c=mix(c,vec3(luma),cover*.31);
   c*=mix(vec3(1.),vec3(.52,.62,.74),cover);
   c+=vec3(.043,.058,.088)*cover;
   c*=1.-shadow*.29;
   return mix(c,vec3(.463,.566,.659),mist);
 }
 float paper(){return .018*(noiseAt(gl_FragCoord.xy)-.5);}
`
// Coordinates in metres, with depth measured away from the observation point.
export function shore(d: number) {
  if (d < 0) return -3.35 - 0.37 * d + 1.23 * Math.sin(0.28 * d)
  return (
    -5.85 +
    9.2 / (1 + Math.exp((17.7 - d) * 0.31)) -
    0.095 * (d - 30) +
    0.65 * Math.sin(d * 0.39) -
    0.35 * Math.cos(d * 0.71) -
    0.012 * Math.max(0, d - 32) ** 2
  )
}
export function inland(x: number, d: number) {
  return Math.max(
    (shore(d) - x) * 0.82,
    d - 65,
    -d - 39,
    x - 57 - 5 * Math.sin(d * 0.121) - 2.5 * Math.sin(d * 0.36),
  )
}
export function ground(x: number, d: number) {
  const k = inland(x, d)
  return (
    Math.min(0.31, k * 0.19, 0.15 + 0.037 * k) +
    0.014 * Math.sin(3 * x + d * 2) +
    0.022 * Math.cos(x - 1.4 * d)
  )
}
export function meshData(attrs: Record<string, [number[], number]>, indices?: number[]) {
  const data = new T.BufferGeometry()
  for (const [key, [values, size]] of Object.entries(attrs))
    data.setAttribute(key, new T.Float32BufferAttribute(values, size))
  if (indices) data.setIndex(indices)
  return data
}
