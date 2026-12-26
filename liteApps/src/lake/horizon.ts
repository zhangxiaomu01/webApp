import * as T from 'three'
import { meshData, random, shared, type Paint } from './palette'

// Profile of the crags above the village, in milliradians. Each pair of
// positions describes the crest and the lower shoulder of a descending spur.
// The last value favours snow in a chute and exposed rock on a buttress.
const ridge = [
  [26, 34, 18, 15, 0],
  [92, 64, 62, 27, 0],
  [121, 73, 90, 48, -9],
  [142, 94, 121, 55, -3],
  [159, 101, 136, 47, 9],
  [183, 129, 151, 78, -4],
  [194, 123, 175, 58, 15],
  [205, 132, 192, 63, 4],
  [211, 129, 208, 84, -16],
  [226, 112, 218, 53, 18],
  [241, 123, 231, 49, 14],
  [255, 141, 236, 83, -18],
  [270, 145, 252, 69, 15],
  [284, 159, 263, 92, -7],
  [296, 157, 274, 75, 21],
  [315, 172, 285, 93, 9],
  [323, 171, 303, 119, -5],
  [337, 178, 310, 110, -14],
  [345, 174, 333, 96, -4],
  [355, 166, 364, 88, 16],
  [363, 159, 385, 112, -19],
  [372, 151, 399, 93, 1],
  [380, 141, 415, 73, 16],
  [391, 134, 429, 81, -14],
  [410, 149, 441, 91, 6],
  [422, 146, 460, 96, -11],
  [429, 133, 469, 82, 6],
  [451, 119, 486, 59, 16],
  [479, 124, 501, 86, -12],
  [497, 108, 527, 62, 0],
  [524, 97, 551, 48, 0],
  [576, 73, 602, 38, 0],
  [655, 26, 664, 7, 0],
]

// Four continuous rings around the lake, plus the detailed massif to the north.
// Keep the IDs stable for the mountain, woodland, meadow and high pass materials.
export function mountain(ink: Paint) {
  const rnd = random(905)
  const { sin, cos, PI, abs, floor } = Math
  const pos: number[] = [],
    index: number[] = [],
    ranges: number[] = [],
    drift: number[] = []
  for (const [layer, radius, steps] of [
    [0, 508, 25],
    [1, 251, 19],
    [2, 148, 14],
    [3, 302, 16],
  ]) {
    const highPass = layer === 3
    const count = layer === 0 || highPass ? 1344 : 1536
    const levels = [17, 47, 107, 239, 533, 1061].map((n) =>
      Array.from({ length: n }, () => rnd() - 0.5),
    )
    const sample = (a: number, k: number) => {
      const g = levels[k],
        x = (a / (PI * 2) + 2) * g.length
      const i = floor(x),
        u = x - i
      return g[i % g.length] * (1 - u) + g[(i + 1) % g.length] * u
    }
    for (let j = 0; j <= steps; j++)
      for (let i = 0; i < count; i++) {
        const angle = (2 * PI * i) / count
        const t = j / steps
        const a =
          angle +
          (1 - t) *
            ((layer === 0 ? -0.06 : 0) +
              0.07 * sin(angle * 24 + (highPass ? 1 : layer)) +
              0.056 * sin(angle * 12) +
              0.011 * sin(t * 10 + angle * 46))
        const peak = (center: number, w: number, h: number) =>
          h * Math.max(0, 1 - abs(2 * sin((a - center) / 2)) / w)
        const signal =
          sample(a, 0) +
          sample(a, 1) * 0.55 +
          sample(a, 2) * 0.27 +
          sample(a, 3) * 0.16 +
          sample(a, 4) * 0.087 +
          sample(a, 5) * 0.045
        const summit = Math.max(
          peak(-0.85, 0.4, 0.06),
          peak(2.06, 0.37, 0.086),
          peak(-2.7, 0.47, 0.064),
        )
        const height = highPass
          ? 0.066 + 0.018 * cos(a * 16 - 1.48) + 0.011 * sin(a * 28 + 1.1) + 0.035 * signal
          : layer === 0
            ? 0.053 + summit + 0.053 * signal
            : layer === 1
              ? 0.049 + 0.021 * sin(a * 10 + 0.47) + 0.042 * signal + 0.006 * sin(a * 32)
              : 0.025 + 0.014 * cos(a * 14 + 0.5) + 0.011 * sin(a * 5) + 0.019 * signal
        const r = highPass
          ? radius * (0.854 + 0.146 * t + 0.012 * sin(a * 27))
          : radius * (0.697 + 0.303 * t + 0.024 * cos(11 * angle) + 0.016 * sin(23 * a))
        const y =
          radius *
          ((height + 0.025) * Math.pow(t, 1.32) -
            0.025 +
            0.006 * sin(t * 11 + angle * 20) * t * (1 - t))
        const k = pos.length / 3
        pos.push(r * sin(angle), y, -r * cos(angle))
        ranges.push(layer)
        drift.push(0)
        // Share the wraparound edge so its normals match from both sides.
        if (j) {
          const next = i + 1 === count ? k + 1 - count : k + 1
          index.push(k - count, next - count, next, k - count, next, k)
        }
      }
  }
  // Spend the finer samples only on the massif visible from the path.
  // Sweep each ridge down along its own fall line so the gullies converge
  // in the valleys instead of projecting the skyline straight down the face.
  const samples: number[][] = []
  for (let i = 1; i < ridge.length; i++) {
    const start = ridge[i - 1],
      end = ridge[i]
    const count = Math.ceil(Math.max(end[0] - start[0], end[2] - start[2]) / 1.6)
    for (let j = 0; j < count; j++)
      samples.push(start.map((v, k) => v + ((end[k] - v) * j) / count))
  }
  samples.push(ridge[ridge.length - 1])
  const cols = samples.length
  for (let j = 0; j <= 52; j++) {
    const t = j / 52
    const foot = Math.max(0, (t - 0.44) / 0.56)
    const down = Math.min(t / 0.44, 1)
    for (let i = 0; i < cols; i++) {
      const [az, h, shoulder, shelf, deposit] = samples[i]
      const u = az * 0.001
      const f =
        0.52 * sin(u * 81 + 4 * t) +
        0.24 * sin(189 * u - 10 * t) +
        0.14 * sin(388 * u + 14 * t) +
        0.1 * sin(797 * u - 16 * t)
      const bend = 0.004 * sin(13 * t + u * 35) + 0.0013 * sin(31 * t + u * 65)
      const a =
        0.327 +
        ((az + (shoulder - az) * down) * 0.001 - 0.327) * 1.12 +
        bend * sin(t * PI) +
        t * 0.119 * sin(shoulder * 0.009 - 2.93)
      const crags =
        0.0067 * sin(u * 137 + t * 19) +
        0.0055 * f +
        0.0021 * sin(u * 415 + 36 * t) +
        0.00064 * sin(u * 1052 - 75 * t)
      const relief = (h + (shelf - h) * down) * 0.001 * (1 - foot) - 0.023 * foot
      const r = 432 - t * 113 + 8 * sin(a * 20) + 4 * cos(a * 41)
      const altitude =
        0.91 * relief + crags * (0.73 - 0.37 * t) + 0.011 * sin(u * 73 + t * 7) * sin(t * PI)
      const k = pos.length / 3
      pos.push(r * sin(a), r * altitude, -r * cos(a))
      ranges.push(0)
      drift.push(deposit * 0.00102 + 0.009 * f)
      if (i && j) index.push(k - cols - 1, k - 1, k, k - cols - 1, k, k - cols)
    }
  }
  const g = meshData({ position: [pos, 3], range: [ranges, 1], drift: [drift, 1] }, index)
  g.computeVertexNormals()
  return new T.Mesh(
    g,
    new T.ShaderMaterial({
      uniforms: ink,
      side: T.DoubleSide,
      vertexShader: `attribute float range,drift;varying vec3 p,n;varying float band,snowPocket;
   void main(){snowPocket=drift;band=range;p=position;n=normal;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
      fragmentShader:
        shared +
        `
   varying vec3 p,n;varying float band,snowPocket;
   void main(){
     vec3 N=normalize(n);
     float radius=length(p.xz);
     float h=p.y/radius;
     vec2 dir=p.xz/radius;
     // Unroll the snow faces along the ridge. Fold the coordinate in the two low
     // saddles so it is continuous around the lake, including the rear horizon.
     float along=(acos(clamp(dot(dir,vec2(-sin(.66),-cos(.66))),-1.,1.))-.66)*475.;
     // A concentric texture chart decouples hill colour from the depth of the
     // slope. Latitude follows elevation, even when looking down the X axis.
     float ring=band<1.5?251.:(band<2.5?148.:302.);
     vec2 uv=band<.5?vec2(along,p.y-.089*along):dir*(ring+p.y);
     float mark=wash(uv*vec2(.31,.21))-.5;
     float fine=wash(uv*1.21)-.5;
     float sun=dot(N,normalize(vec3(-.92,.54,.27)))+.65*mark+.31*fine;
     float lit=.32*smoothstep(-.27,.18,sun)+.43*smoothstep(.33,.46,sun)+.25*smoothstep(.53,.86,sun);
     vec3 c;
     if(band<.5){
       // Steep ribs shed snow. Long sheltered runnels retain it well below the crest.
       float stain=wash(uv*vec2(.6,.162)+mark*.55)-.5;
       float chisel=wash(uv*vec2(.13,.325)+stain*.45)-.5;
       // The grain of the stone changes direction across the divide.
       float slope=mix(.81,-.76,smoothstep(.289,.362,p.x/length(p.xz)));
       vec2 rock=vec2(along-p.y*slope,p.y+.39*along);
       float rib=wash(rock*vec2(.095,.032)+chisel*.22)-.5;
       float ledge=wash(rock*vec2(.341,.081)+.36*rib+.26*mark)-.5;
       float pack=h+snowPocket+.021*(N.y-.69)+.041*stain+.044*chisel+.017*fine+.094*rib+.049*ledge;
       lit=mix(.48,lit,smoothstep(.045,.138,h)*.91);
       lit=clamp(lit+.19*chisel+.07*stain+.68*rib+.26*ledge,0.,1.);
       float snow=smoothstep(.104,.11,pack);
       vec3 crag=mix(vec3(.28,.398,.64),vec3(.644,.764,.88),lit);
       vec3 ice=mix(vec3(.59,.722,.927),vec3(1.,.987,.917),lit);
       c=mix(crag,ice,snow);
       c+=vec3(.084,.082,.066)*smoothstep(.14,.188,ledge+rib*.39)*smoothstep(.072,.11,h)*(1.-snow);
       float air=1.-smoothstep(.032,.12,h+.023*mark);
       c=mix(c,vec3(.858,.906,.981),.69*air);
     }else{
       // Keep the passes quiet. Suggest trees with small, low-contrast dabs
       // only on the nearer hills, leaving the snow as the brightest accent.
       float slopeLight=smoothstep(-.26,.85,dot(N,normalize(vec3(-.74,.59,.33))));
       float grove=wash(uv*.126+mark*.21)-.5;
       float hill=.46+.29*(slopeLight-.5)+.47*grove+.13*mark;
       if(band>2.5){
         c=mix(vec3(.32,.451,.633),vec3(.51,.669,.796),hill);
       }else{
         float foliage=wash(uv*1.92)-.5;
         float dots=smoothstep(-.09,.18,foliage+.62*grove+.45*mark);
         hill+=.14*(dots-.5)+.13*foliage;
         c=band<1.5?mix(vec3(.285,.485,.624),vec3(.538,.728,.786),hill):mix(vec3(.184,.467,.493),vec3(.597,.764,.527),hill);
       }
       float haze=1.-smoothstep(-.004,.084,h+.011*mark);
       c=mix(c,vec3(.81,.919,.961),.50*haze);
     }
     float brush=(.051*mark+.033*fine)*(band<.5?1.:.46);
     gl_FragColor=vec4(daylight(c+brush,p)+paper(),1.);
   }`,
    }),
  )
}
