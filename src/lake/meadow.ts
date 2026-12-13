import * as T from 'three'
import { lane } from './trail'
import { carpentry } from './cabin'
import { ground, inland, meshData, random, rgb, shared, shore, type Paint } from './palette'

const { sin, cos, sqrt, PI } = Math
export function orchard(ink: Paint) {
  const rand = random(743188)
  const { rod, finish } = carpentry(ink)
  const p: number[] = [],
    pigment: number[] = [],
    movement: number[] = [],
    indices: number[] = []
  function tuft(
    x: number,
    y: number,
    d: number,
    r: number,
    h: number,
    shade: number,
    foreground: boolean,
  ) {
    const tint = rand(),
      seed = rand() * 7
    const tone = (v: number) => {
      const dark = foreground
        ? [0x00372c, 0x064b36, 0x136044, 0x578348, 0x90b65d]
        : [0x013b32, 0x05573e, 0x18784c, 0x43a54e, 0x79cc54]
      return rgb(
        dark[v < -0.46 ? 0 : v < -0.13 ? 1 : v < 0.23 ? 2 : v < 0.54 ? 3 : 4],
        (0.93 + 0.13 * tint + rand() * 0.09) * shade,
      )
    }
    function vertex(a: number, b: number, c: number, color: number[]) {
      p.push(x + a * r, y + b * h, -d + c * r)
      pigment.push(...color)
      movement.push(0.016 * r * (1.17 + b), seed)
    }
    // A solid scalloped core supports overlapping leaf clusters in three dimensions.
    const lobes = (a: number, b: number, c: number) =>
      1 +
      0.075 * sin(a * 6 + b * 4 + seed) +
      0.047 * sin(c * 8 - b * 7) +
      0.038 * cos(a * 13 + c * 5)
    const core = p.length / 3
    for (let j = 0; j <= 12; j++)
      for (let i = 0; i <= 18; i++) {
        const angle = (i * PI) / 9,
          b = cos((j * PI) / 12),
          a = cos(angle) * sin((j * PI) / 12),
          c = sin(angle) * sin((j * PI) / 12)
        const scale = lobes(a, b, c) * 0.922
        vertex(a * scale, b * scale, c * scale, tone(b * 0.85 - a * 0.48 - c * 0.19 - 0.16))
        const k = core + j * 19 + i
        if (j && i) indices.push(k - 20, k - 19, k, k - 20, k, k - 1)
      }
    const count = foreground ? 1130 : Math.hypot(d, x) > 62 ? 137 : 481
    for (let j = 0; j < count; j++) {
      const b = rand() * 2 - 1,
        t = 2 * PI * rand(),
        a = cos(t) * sqrt(1 - b * b),
        c = sin(t) * sqrt(1 - b * b)
      const size = lobes(a, b, c) * (0.91 + 0.132 * rand()),
        angle = 0.84 * a + rand() * 0.95 - 0.475
      const ax = sin(angle),
        ay = cos(angle)
      const w = 0.031 + 0.065 * rand(),
        l = w * (foreground ? 1.96 : 1.33)
      const col = tone(
        0.83 * b - 0.52 * a - 0.14 * c + 0.22 * (rand() - 0.5) + 0.1 * sin(13 * a + 8 * b + seed),
      )
      const k = p.length / 3
      for (const [u, v] of [
        [0, -1],
        [0.87, -0.42],
        [0.7, 0.43],
        [0.03, 1],
        [-0.81, 0.38],
        [-0.65, -0.63],
      ]) {
        vertex(
          a * size + (ay * u * w + ax * v * l) * cos(t * 0.7),
          b * size + ay * v * l - ax * u * w,
          c * size + 0.04 * v + (ay * u * w + ax * v * l) * sin(t * 0.7),
          col,
        )
      }
      indices.push(k, k + 1, k + 2, k, k + 2, k + 3, k, k + 3, k + 4, k, k + 4, k + 5)
    }
  }
  function tree(x: number, d: number, h: number, w: number, shade = 1, front = false) {
    const y = 0.26,
      lean = (rand() - 0.5) * 0.24 * h
    const crown = y + h - w * 0.89
    rod([x, y - 0.31, d], [x + lean, crown, d], h * 0.024, 0x724324, h * 0.009)
    for (let j = 0; j < 4; j++) {
      const dir = j * 2.4,
        dx = w * 0.46 * sin(dir),
        dz = w * 0.42 * cos(dir)
      rod(
        [x + lean * 0.63, y + (crown - y) * 0.58, d],
        [x + lean + dx, crown, d + dz],
        h * 0.014,
        0x69422a,
        h * 0.007,
      )
      tuft(
        x + lean + dx,
        crown + (rand() - 0.66) * w * 0.45,
        d + dz,
        w * 0.62,
        w * 0.664,
        shade,
        front,
      )
    }
    tuft(x + lean, crown + 0.235 * w, d, w * 0.735, w * 0.76, shade, front)
  }
  for (const [x, d, h, w] of [
    [-11.4, 15.7, 10.62, 2.87],
    [-12.2, 20, 9.1, 2.25],
    [-11.92, 14.8, 6.48, 1.84],
    [-11.94, 13.5, 5.39, 1.92],
  ])
    tree(x, d, h, w, 0.83, true)
  for (const [x, d, h, w] of [
    [-13, 57, 10, 3.25],
    [-9.7, 53, 7.5, 3.55],
    [-11.34, 46, 6.44, 2.6],
    [-7.75, 48, 5.61, 2.5],
    [-9.56, 46, 8.21, 2.65],
    [-8, 51, 5.3, 2.8],
    [-6.63, 73, 5.56, 2.12],
    [-5, 66, 4.88, 1.73],
    [-2.42, 68, 5.6, 1.86],
    [-0.66, 76, 5.04, 2.29],
    [5.14, 110, 3.66, 1.15],
  ])
    tree(x, d, h, w)
  for (let j = 0; j < 21; j++)
    tree(-16 - rand() * 42, 38 + rand() * 41, 4 + rand() * 8, 2 + rand() * 2.4)
  tuft(-11.47, 1.99, 14.6, 1.28, 1.16, 0.76, true)
  tuft(-11.52, 3.18, 14.7, 1.16, 1.49, 0.87, true)
  // Trees enclose the meadow and provide a backdrop on the return walk.
  for (const [x, d, h, w] of [
    [-15, -3, 9.6, 3.8],
    [-8, -8, 7, 2.31],
    [-11, -11, 9.5, 3.64],
    [-19, 6, 8, 3.2],
    [-12.4, 5.4, 7.89, 2.83],
    [-20, 23, 9, 3.3],
    [-16.4, 31, 8, 2.89],
    [-2, -17, 9, 3.35],
    [3.6, -25.6, 6, 2.4],
    [46, -44, 7.4, 3.1],
  ])
    tree(x, d, h, w)
  for (let j = 0; j < 54; j++) {
    const a = ((j + 0.38 * rand()) * PI) / 27
    const x = 76 * sin(a),
      d = 79 * cos(a)
    if (inland(x, d) > 1 && (x < 1 || d < 62)) tree(x, d, 4 + rand() * 5, 1.9 + rand() * 2)
  }
  // Smaller fruit trees interrupt the repeated roofline across the lake.
  for (const [x, d] of [
    [40, 99],
    [48, 96],
    [57, 98],
    [64, 10],
    [66, 18],
    [70, 14],
    [64, 33],
    [69, 39],
    [77, 9],
    [28, -52],
    [18, -48],
    [-32, 1],
    [-36, 8],
    [-28, 12],
    [-18, -27],
    [-9, -34],
  ]) {
    const s = 3.42 + rand() * 1.98
    tree(x, d, s, s * 0.447)
    tuft(x - 1.33, 1.026, d + 1, 2.6, 1.29, 0.91, false)
  }
  // Low hedges at the cottage corners. Leave the doorways and paths clear.
  for (const [x, d, r] of [
    [70.24, 3.76, 0.61],
    [70.32, 4.25, 0.44],
    [70.52, 6.88, 0.73],
    [70.84, 7.52, 0.51],
    [71.16, 9.02, 0.67],
    [69.9, -0.54, 0.53],
    [65.12, 26.38, 0.81],
    [64.66, 26.96, 0.45],
    [65.28, 30.04, 0.63],
    [66.45, 37.65, 0.86],
    [66.27, 38.38, 0.58],
    [71.3, 37.81, 0.78],
    [44.1, 98.56, 0.73],
    [44.72, 98.44, 0.46],
    [46.62, 98.88, 0.69],
    [54.12, 99.17, 0.81],
    [54.98, 99.13, 0.51],
    [-15.02, 85.95, 0.74],
  ])
    tuft(x, ground(x, d) + r * 0.29, d, r, r * 0.83, 0.85, false)
  const foliage = new T.Mesh(
    meshData({ position: [p, 3], tint: [pigment, 3], drift: [movement, 2] }, indices),
    new T.ShaderMaterial({
      uniforms: ink,
      side: T.DoubleSide,
      vertexShader: `attribute vec3 tint;attribute vec2 drift;uniform float breezeTime,wind;varying vec3 colorAt,world;
   void main(){vec3 p=position;
   float bend=sqrt(wind);
   p.x+=drift.x*bend*(sin(breezeTime*1.75+p.z*.58+p.y)+.44*sin(breezeTime*3.3+drift.y+p.x*2.4)-.55*wind);
   p.y+=drift.x*.32*bend*cos(breezeTime*2.52+p.x*4.);
   world=p;
   colorAt=mix(tint,vec3(.69,.847,.933),smoothstep(27.,111.,distance(p,cameraPosition))*.76);
   gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader:
        shared +
        `varying vec3 colorAt,world;
    void main(){gl_FragColor=vec4(daylight(colorAt,world)+paper(),1.);}`,
    }),
  )
  return [finish(), foliage]
}
export function meadow(ink: Paint) {
  const rand = random(17331)
  const pos: number[] = [],
    color: number[] = [],
    info: number[] = [],
    indices: number[] = []
  function plant(
    x: number,
    d: number,
    h: number,
    w: number,
    c: number,
    lit: number,
    flower = false,
  ) {
    if (d > -0.3 && d < 22.5 && Math.abs(x - lane(d)) < 0.625 + 0.094 * sin(x * 5 + d * 2.5)) return
    const y = ground(x, d) - 0.022,
      k = pos.length / 3
    const lean = (rand() - 0.42) * h * 0.46
    const bottom = flower ? h * 0.73 : 0
    const tint = rgb(c, lit)
    for (const [u, v] of [
      [-1, 0],
      [1, 0],
      [1, 1],
      [-1, 1],
    ]) {
      const t = bottom + (h - bottom) * v
      const a = flower ? 0 : sin(d * 173 + x * 35) * 1.48
      pos.push(x + w * u * cos(a) + (lean * t) / h, y + t, -d + w * u * sin(a))
      color.push(...tint)
      info.push(u, v, t, flower ? w : 0)
    }
    indices.push(k, k + 1, k + 2, k, k + 2, k + 3)
    if (flower && d < 50) {
      for (const [u, v] of [
        [-1, 0],
        [1, 0],
        [1, 1],
        [-1, 1],
      ]) {
        const t = 0.875 * h * v
        pos.push(x + 0.006 * u + (lean * t) / h, y + t, -d)
        color.push(0.18, 0.51, 0.209)
        info.push(u * 0.3, v * 0.6, t, 0)
      }
      indices.push(k + 4, k + 5, k + 6, k + 4, k + 6, k + 7)
    }
  }
  // Most strokes live near the path. At distance they merge into flower drifts.
  for (let i = 0; i < 96000; i++) {
    const d = 6 + Math.pow(rand(), 1.43) * 42,
      x = shore(d) - rand() * Math.min(27, d * 0.85 + 5)
    if (
      inland(x, d) < 0.53 + 0.19 * cos(x * 9 + d) ||
      x < -0.81 * d ||
      (x < -2.46 && d > 21.5 && d < 35.3)
    )
      continue
    const lush =
      0.45 * sin(x * 1.94 + d * 0.51) + 0.25 * cos(d * 3.85 + x) + 0.3 * sin(2 * x - 1.5 * d)
    const h = (0.04 + 0.103 * rand()) * (0.94 + 0.27 * lush) * Math.min(1, inland(x, d) * 0.89)
    const c = rand() > 0.52 ? 0.5 + lush * 0.15 : 0.19
    plant(
      x,
      d,
      h,
      0.009 + 0.03 * rand(),
      c > 0.54 ? 0xaadd6d : c > 0.3 ? 0x85ce65 : 0x51aa56,
      0.86 + 0.28 * rand(),
    )
  }
  for (let i = 0; i < 1500; i++) {
    const dist = rand() < 0.126 ? 10 + rand() * 37 : 66 + rand() * 23
    const cx = dist < 65 ? shore(dist) - rand() * 18 : (rand() - 0.5) * dist * 1.75
    const colors =
      dist < 65
        ? [0xfffdec, 0xfffdf1, 0xfff9ed, 0xffb796, 0xbddeff]
        : [0xffefcb, 0xffffff, 0x779bff, 0xeee2fa, 0xff744d]
    const c = colors[Math.floor(rand() * colors.length)]
    for (let j = 0; j < (dist < 65 ? 9 : 19); j++) {
      const x = cx + (rand() - rand()) * (dist < 65 ? 1.7 : 4.2),
        d = dist + (rand() - rand()) * 2.13
      if (inland(x, d) < 1.14 || x < -0.86 * d || (x < -2.46 && d > 21.5 && d < 35.3)) continue
      const h = (dist < 65 ? 0.123 : 0.17) + rand() * 0.127
      if (dist > 65) plant(x, d, h * 0.79, 0.17, 0x62c872, 0.85 + 0.19 * rand())
      plant(x, d, h, (0.014 + rand() * 0.032) * (d > 50 ? 1.93 : 1), c, 0.89 + 0.2 * rand(), true)
    }
  }
  for (let i = 0; i < 51000; i++) {
    const x = -25 + rand() * 37,
      d = -21 + rand() * 44
    if (inland(x, d) < 0.76 || (d > 6 && x > -0.81 * d) || (d > 21.5 && x < -2.46)) continue
    const h = 0.053 + rand() * 0.169
    plant(x, d, h, 0.02 + rand() * 0.038, rand() > 0.51 ? 0x68ba56 : 0x97c85a, 0.82 + rand() * 0.24)
    if (i % 13 === 0)
      plant(x, d, h * 1.26, 0.025 + rand() * 0.034, i % 3 === 0 ? 0xffc152 : 0xfff8d9, 0.99, true)
  }
  return new T.Mesh(
    meshData({ position: [pos, 3], tint: [color, 3], detail: [info, 4] }, indices),
    new T.ShaderMaterial({
      uniforms: ink,
      side: T.DoubleSide,
      vertexShader: `uniform float breezeTime,wind;
   attribute vec3 tint;attribute vec4 detail;
   varying vec3 col,blade,world;
   void main(){
    vec3 p=position;
    if(detail.w>0.)p+=detail.x*detail.w*(vec3(viewMatrix[0].x,viewMatrix[1].x,viewMatrix[2].x)-vec3(1.,0.,0.));
    float gust=sqrt(wind)*(sin(p.x*.83-p.z*1.1+breezeTime*2.)+.52*sin(p.x*3.21+p.z*1.33+breezeTime*3.1));
    p.x+=detail.z*(-.19*wind+.21*gust);
    blade=vec3(detail.xy,step(.001,detail.w));
    world=p;
    col=tint*(.74+.26*max(detail.y,blade.z)+.079*gust);

    col=mix(col,vec3(.68,.87,.976),smoothstep(26.,131.,distance(cameraPosition,p))*.59);
    gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
   }`,
      fragmentShader:
        shared +
        `varying vec3 col,blade,world;
   void main(){
    vec2 q=vec2(blade.x,blade.y*2.-1.);
    if(blade.z>.5){
      if(length(q)>.827+.16*cos(5.*atan(q.y,q.x)))discard;
    }else if(abs(blade.x)>.97-.88*blade.y*blade.y)discard;
    vec3 c=mix(col,col*vec3(.36,.53,.72)+vec3(.01,.035,.072),shadeAt(world));
    if(blade.z>.5&&dot(q,q)<.078)c*=vec3(1.,.72,.24);
    gl_FragColor=vec4(daylight(c,world)+paper(),1.);
   }`,
    }),
  )
}
