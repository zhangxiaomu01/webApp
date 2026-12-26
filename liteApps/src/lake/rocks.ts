import * as T from 'three'
import { ground, random, meshData, shared, type Paint } from './palette'

// A jointed outcrop with a common bedding direction, then smaller broken slabs
// at the waterline. The cap is planar, but each edge chips at a different depth.
export function outcrop(ink: Paint) {
  const rand = random(822)
  const vertices: number[] = [],
    indices: number[] = [],
    tones: number[] = []
  const { sin, cos, PI } = Math
  function slab(x: number, d: number, rx: number, rz: number, top: number, angle: number) {
    const n = 6 + Math.floor(rand() * 3),
      start = vertices.length / 3
    const tilt = -0.092 + 0.314 * rand(),
      slope = -0.154 + 0.29 * rand(),
      tone = 0.88 + 0.25 * rand()
    for (let j = 0; j < n; j++) {
      const a = ((j + 0.43 * rand()) * 2 * PI) / n
      const r = 0.88 + 0.19 * rand()
      const u = rx * r * Math.sign(cos(a)) * Math.abs(cos(a)) ** 0.66
      const v = rz * r * Math.sign(sin(a)) * Math.abs(sin(a)) ** 0.66
      const dx = cos(angle) * u - sin(angle) * v,
        dz = sin(angle) * u + cos(angle) * v
      const chip = 0.06 + 0.22 * rand()
      for (const [scale, cut] of [
        [1.08, -1],
        [1, 0.16 + 0.41 * rand()],
        [1 - chip, 0.0],
      ]) {
        const y = cut < 0 ? -0.27 : top + scale * (tilt * dx + slope * dz) - cut * top
        vertices.push(x + dx * scale, y, -d + dz * scale)
        tones.push(tone)
      }
      const k = start + j * 3,
        next = start + ((j + 1) % n) * 3
      for (let l = 0; l < 2; l++)
        indices.push(k + l, k + l + 1, next + l, next + l, k + l + 1, next + l + 1)
      if (j > 0 && j < n - 1) indices.push(start + 2, next + 2, k + 2)
    }
  }
  for (const [x, d, rx, rz, h, a] of [
    [-4.95, 9.79, 1.26, 0.616, 0.47, -0.23],
    [-5.89, 10.66, 0.69, 0.51, 0.53, -0.27],
    [-4.64, 10.98, 1.05, 0.72, 0.682, -0.34],
    [-5.65, 11.85, 0.74, 0.5, 0.451, 0.19],
    [-3.66, 11.56, 0.67, 0.41, 0.31, -0.49],
    [-3.68, 9.97, 0.62, 0.39, 0.23, -0.22],
    [-5.82, 9.18, 0.45, 0.32, 0.357, 0.41],
    [-4.34, 9.07, 0.63, 0.37, 0.215, -0.18],
    [-3.47, 10.56, 0.41, 0.29, 0.114, 0.26],
    [-4.19, 12, 0.515, 0.312, 0.26, 0.32],
  ])
    slab(x, d, rx, rz, h, a)
  for (let i = 0; i < 36; i++) {
    const x = -5.97 + rand() * 3,
      d = 8.62 + rand() * 3.96,
      w = 0.066 + 0.187 * rand()
    slab(x, d, w, w * (0.44 + 0.4 * rand()), Math.max(0.002, ground(x, d)) + w * 0.53, rand() - 0.5)
  }
  return new T.Mesh(
    meshData({ position: [vertices, 3], tone: [tones, 1] }, indices),
    new T.ShaderMaterial({
      uniforms: ink,
      side: T.DoubleSide,
      vertexShader: `attribute float tone; varying vec3 p; varying float value;
    void main(){p=position;value=tone;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader:
        shared +
        `
    varying vec3 p; varying float value;
    void main(){
      vec3 n=normalize(cross(dFdx(p),dFdy(p)));
      float light=dot(n,normalize(vec3(-.73,1.,.48)));
      vec2 uv=vec2(p.x+.39*p.z,p.y-.13*p.x+.27*p.z);
      float grain=wash(uv*57.);
      float dab=wash(uv*vec2(5.,12.));
      float vein=wash(uv*vec2(4.,41.))+.1*grain;
      vec3 c=mix(vec3(.15,.236,.284),vec3(.526,.654,.704),
       clamp(.27+.49*light+.24*n.y,0.,1.));
      c*=value*(.8+.24*dab+.16*grain);
      c+=.062*smoothstep(.79,.846,vein)-.056*(1.-smoothstep(.19,.28,vein));
      // Silica seams follow the bedding. Shorter cross fractures fade into it.
      vec2 bed=vec2(p.x+.24*p.z,p.z*.61+p.y*1.7-.33*p.x);
      float s=bed.y+.16*wash(bed*3.)+.035*grain;
      float fissure=abs(fract(2.41*s)-.5);
      float seam=abs(fract(.94*bed.x-.21*s+dab*.074)-.5);
      c*=1.-.32*(1.-smoothstep(.005,.033,fissure))*smoothstep(.46,.68,dab);
      c+=.117*(1.-smoothstep(.002,.018,seam))*smoothstep(.29,.54,vein);
      c*=.95+.068*smoothstep(.38,.425,dab);
      float moss=wash(p.xz*4.+p.y*6.)+.17*grain+.11*dab;
      float fringe=1.-smoothstep(.06,.3,p.y+.19*(.6-dab));
      c=mix(c,mix(vec3(.109,.207,.098),vec3(.51,.623,.204),grain*.72+.38*n.y),
        smoothstep(.59,.716,moss)*fringe);
      c*=.68+.32*smoothstep(.025,.145,p.y+.043*dab);
      c*=1.-.34*shadeAt(p);
      gl_FragColor=vec4(daylight(c,p)+paper(),1.);
    }`,
    }),
  )
}
