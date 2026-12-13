import * as T from 'three'
import { Vector3 as V } from 'three'
import { Bed, tone, polar, shift } from './mesh'
import { place, TAU, rng, smooth, water } from './path'
import { bloomMotion, type LightKit } from './light'

// Each patch has a dominant cup and a few smaller, later-opening neighbours.
const patches = [
  [3.53, -1.04, 1.08, 0],
  [8.98, 1.13, 0.85, 2],
  [15.3, -1.26, 0.76, 1],
  [21.23, 0.97, 1.14, 1],
  [28.68, -1.33, 0.85, 2],
  [35.51, -2.07, 1.26, 1],
  [42.25, -1.18, 0.86, 1],
  [46.87, -1.28, 0.91, 2],
  [52.47, 1.14, 1.03, 0],
  [57.31, -1.46, 0.79, 2],
  [62.48, 1.29, 1.02, 0],
  [67.18, 1.06, 1.12, 2],
  [73.4, -1.07, 1.1, 0],
  [78.35, 1.36, 0.94, 1],
]
const palettes = [
  [0x661f44, 0xef5262, 0xffad74, 0xffdd9a],
  [0x382455, 0x9363de, 0xe9a3fc, 0xffddb9],
  [0x792446, 0xef8331, 0xffce61, 0xffefa9],
]
export function blossoms(scene: T.Scene, kit: LightKit, shade: (p: V, r: number) => void) {
  const b = new Bed(),
    rand = rng(18371),
    { cos, sin, PI } = Math
  const veins: number[] = [],
    anchors: number[] = [],
    positions: number[] = [],
    colors: number[] = [],
    seeds: number[] = []
  for (const [d, side, height, type] of patches) {
    const [dark, petal, lip, glow] = palettes[type].map((c) => tone(c))
    const siblings = type === 1 ? 5 : 3
    for (let j = 0; j < siblings; j++) {
      const q = place(d + (j ? cos(2.4 * j) * 0.61 : 0), side * (j ? 1 + rand() * 0.41 : 1))
      const h = height * (j ? 0.41 + 0.37 * rand() : 1),
        az = rand() * TAU
      const w = h * (type === 1 ? 0.252 : type === 0 ? 0.322 : 0.225)
      const phase = !anchors.length ? 3.1 : rand() * 5
      const start = b.breeze.length
      const foot = shift(q, 0, -0.29, 0)
      const mouth = polar(shift(q, 0, Math.max(0, water - q.y), 0), az, h * 0.116, h)
      const neck = shift(mouth, 0, -w * 0.63, 0)
      const line = new T.CatmullRomCurve3([
        foot,
        polar(q, az, -h * 0.07, h * 0.31),
        polar(neck, az, -h * 0.086, -h * 0.18),
        neck,
      ]).getPoints(12)
      b.tube(line, h * 0.063, h * 0.036, 9, tone(0x1e4340), dark, 0, 0, 0.12)
      shade(q, h * 0.47)
      // Ribbed seed chamber, a luminous throat, and two whorls of folded bracts.
      b.grid(14, 30, true, (t, u) => {
        const angle = u * TAU
        const r =
          w * (0.07 + 0.24 * sin(t * PI) + 0.125 * t) * (0.94 + 0.08 * cos(9 * angle + 2 * t))
        b.vertex(
          polar(neck, angle, r, t * w * 0.63),
          dark
            .clone()
            .lerp(petal, t)
            .lerp(glow, t ** 6),
          0.08 + 0.64 * t ** 4,
        )
      })
      b.ball(mouth, w * 0.17, w * 0.092, w * 0.17, glow, 0.89, 12)
      const count = [7, 5, 9][type]
      for (let k = 0; k < count * 2; k++) {
        const inner = k >= count
        const a = az + (TAU * (k + (inner ? 0.52 : 0))) / count
        const size = w * (0.79 + rand() * 0.41) * (inner ? 0.68 : 1)
        const curve = rand() * 0.32 + (inner ? 0.54 : 0.07) + (type === 2 ? 0.29 : 0)
        const breadth = [0.299, 0.285, 0.161][type]
        const curl = sin(a * 3.4 + d),
          arch = type === 1 ? 0.305 : type === 0 ? 0.43 : 0.35
        while (veins.length < b.breeze.length * 2) veins.push(0, 0)
        b.grid(13, 8, false, (t, v) => {
          const s = v * 2 - 1,
            ridge = sin(PI * t)
          const angle =
            a + (0.24 + 0.22 * type + 0.31 * curl) * t * t + 0.15 * sin(t * PI * 1.5 + a)
          const width =
            size * breadth * Math.max(0, ridge) ** 0.7 * (0.74 + t * 0.58 + 0.09 * sin(11 * t + a))
          const reach = size * (0.07 + t * (inner ? 0.66 : 1.08) - 0.19 * t ** 4)
          const rise =
            size *
            (arch * ridge +
              0.18 * t +
              curve * t * t +
              (0.21 * curl - 0.095) * t ** 4 +
              0.115 * s * s * ridge +
              0.035 * cos(s * 9) * ridge +
              0.16 * curl * s * ridge)
          const p = polar(polar(neck, angle, reach, rise + w * 0.14), angle + PI / 2, s * width)
          const c = dark
            .clone()
            .lerp(petal, smooth(0.02, 0.66, t))
            .lerp(lip, 0.77 * t ** 3 + 0.17 * s * s)
          if (Math.abs(s) < 0.01) c.lerp(glow, 0.26 * ridge)
          veins.push(t, s)
          b.vertex(p, c, 0.12 + 0.28 * t + 0.11 * s * s)
        })
        if (inner) {
          const tip = polar(mouth, a, size * 0.44, size * (0.58 + 0.82 * rand()))
          b.tube(
            [mouth, polar(mouth, a, size * 0.1, size * 0.39), tip],
            w * 0.017,
            w * 0.009,
            5,
            petal,
            glow,
            0.57,
          )
          b.ball(tip, w * 0.037, w * 0.075, w * 0.037, glow, 0.84, 8)
        }
      }
      for (let i = start; i < b.breeze.length; i++) {
        anchors.push(...mouth.toArray(), phase)
        b.breeze[i] = smooth(q.y, neck.y, b.xyz[i * 3 + 1])
      }
      for (let k = 0; k < (j ? 26 : 91); k++) {
        positions.push(...mouth.toArray())
        colors.push(...lip.clone().lerp(glow, rand()).toArray())
        seeds.push(phase, rand(), rand() * TAU, h)
      }
    }
  }
  while (veins.length < b.breeze.length * 2) veins.push(0, 0)
  const flowers = b.finish(scene, kit.paint('bloom'))
  flowers.setAttribute('vein', new T.Float32BufferAttribute(veins, 2))
  flowers.setAttribute('mouth', new T.Float32BufferAttribute(anchors, 4))
  const g = new T.BufferGeometry()
  g.setAttribute('position', new T.Float32BufferAttribute(positions, 3))
  g.setAttribute('seed', new T.Float32BufferAttribute(seeds, 4))
  g.setAttribute('tint', new T.Float32BufferAttribute(colors, 3))
  const material = new T.ShaderMaterial({
    uniforms: kit.uniforms,
    transparent: true,
    depthWrite: false,
    blending: T.AdditiveBlending,
    vertexShader: `
   uniform float clock,size,dusk;
   attribute vec4 seed;
   attribute vec3 tint;
   varying vec4 C;
   ${bloomMotion}
   void main(){
     float delay=.39*seed.y;
     float life=2.05+.68*cos(seed.z*4.);
     float age=cycle(clock-4.31-delay,seed.x);
     float t=clamp(age/life,0.,1.);
     float release=clock-age-delay;
     float a=seed.z+t*1.73+release*1.22;
     vec3 p=position+sway(position,clock-age,seed.x);
     float r=(.02+t*(.26+.68*seed.y))*seed.w;
     p.xz+=vec2(cos(a),sin(a))*r+vec2(.45+.24*sin(clock+position.z),-.22)*t*t;
     p.y+=seed.w*((1.-exp(-5.*t))*(.73+.55*seed.y+.16*sin(seed.z*5.+release))-.39*t*t);
     vec4 view=modelViewMatrix*vec4(p,1.);
     float dist=-view.z;
     float fade=smoothstep(0.,.054,t)*(1.-smoothstep(.32,1.,t))*smoothstep(.25,.96,dist)*(1.-smoothstep(6.,12.,dist));
     C=vec4(tint,fade*(.68+.25*cos(a*5.+clock*2.)+.08*dusk));
     gl_Position=projectionMatrix*view;
     gl_PointSize=clamp(size*(.023+.047*seed.y)*seed.w/max(.1,dist),1.,58.);
   }`,
    fragmentShader: `varying vec4 C;
   void main(){
     float r=length(gl_PointCoord-.5)*2.;
     gl_FragColor=vec4(C.rgb,C.a*(.38*pow(max(0.,1.-r),3.)+.93*(1.-smoothstep(.06,.24,r))));
   }`,
  })
  scene.add(new T.Points(g, material))
}
