import { glazing } from './glass'
import { cottage } from './cottage'
import * as T from 'three'
import { meshData, random, rgb, shared, type Paint } from './palette'
export type Pt = [number, number, number]
// Batch the painted faces without flattening the actual building or rails.
export function carpentry(ink: Paint) {
  const pos: number[] = [],
    colors: number[] = [],
    modes: number[] = [],
    indices: number[] = []
  const rand = random(521)
  function face(points: Pt[], color: number, light = 1, material = 0) {
    const k = pos.length / 3
    for (const [x, y, d] of points) {
      pos.push(x, y, -d)
      colors.push(...rgb(color, light))
      modes.push(material)
    }
    for (let i = 2; i < points.length; i++) indices.push(k, k + i - 1, k + i)
  }
  function box(
    x: number,
    y: number,
    d: number,
    w: number,
    h: number,
    l: number,
    c: number,
    mat = 0,
  ) {
    const a = x - w / 2,
      b = x + w / 2,
      f = d - l / 2,
      g = d + l / 2
    const base: Pt[] = [
      [a, y, f],
      [b, y, f],
      [b, y, g],
      [a, y, g],
    ]
    const top = base.map(([u, , z]): Pt => [u, y + h, z])
    face(top, c, 1.15, mat)
    face(base, c, 0.36, mat)
    for (let i = 0; i < 4; i++) {
      const j = (i + 1) % 4
      face([base[i], base[j], top[j], top[i]], c, [1, 0.78, 0.74, 0.97][i], mat)
    }
  }
  function rod(a: Pt, b: Pt, r: number, color: number, r2 = r, n = 7) {
    const A = new T.Vector3(...a),
      B = new T.Vector3(...b)
    const axis = B.clone().sub(A).normalize()
    const u = new T.Vector3(0, 0, 1)
    if (Math.abs(axis.z) > 0.88) u.set(1, 0, 0)
    const v = u.clone().cross(axis).normalize()
    u.crossVectors(axis, v)
    const ring = (i: number, p: T.Vector3, size: number): Pt => {
      const angle = (i * 2 * Math.PI) / n
      return p
        .clone()
        .addScaledVector(u, size * Math.cos(angle))
        .addScaledVector(v, size * Math.sin(angle))
        .toArray()
    }
    const cap: Pt[] = []
    for (let i = 0; i < n; i++) {
      const theta = ((i + 0.5) * 2 * Math.PI) / n
      const lum =
        Math.cos(theta) * (-u.x + 0.6 * u.y - 0.45 * u.z) +
        Math.sin(theta) * (-v.x + 0.6 * v.y - 0.45 * v.z)
      face(
        [ring(i, A, r), ring(i + 1, A, r), ring(i + 1, B, r2), ring(i, B, r2)],
        color,
        0.56 + 0.51 * Math.max(0, lum) + 0.05 * rand(),
        2,
      )
      cap.push(ring(i, B, r2))
    }
    face(cap, color, 1.16)
  }
  function finish() {
    return new T.Mesh(
      meshData({ position: [pos, 3], pigment: [colors, 3], kind: [modes, 1] }, indices),
      new T.ShaderMaterial({
        side: T.DoubleSide,
        uniforms: ink,
        vertexShader: `uniform float breezeTime,wind;attribute vec3 pigment;attribute float kind; varying vec3 tint,p;varying float type;
     void main(){tint=pigment;type=kind;p=(modelMatrix*vec4(position,1.)).xyz;if(kind>5.5&&kind<6.5){float flap=sin(breezeTime*1.65+p.x*2.)+.27*sin(breezeTime*3.7+p.x*5.);
       float peg=p.x>60.?2.06:2.32;
       p.z+=sqrt(wind)*flap*max(0.,peg-p.y)*.164;}
     gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
        fragmentShader:
          shared +
          `
     varying vec3 p,tint;varying float type;
     void main(){
       vec3 c=tint;
       if(type>6.5){
         // Small village surfaces. Fade the tile joints before they become
         // subpixel lines in the wide view and in the water reflection.
         if(type<7.5){
           vec2 tile=vec2(p.z*3.18,p.y*4.2);
           float visible=1.-smoothstep(.46,1.35,max(fwidth(tile.x),fwidth(tile.y)));
           tile.x+=.5*mod(floor(tile.y),2.);
           float slip=noiseAt(floor(tile))-.5;
           float seam=1.-smoothstep(.0,.22,fract(tile.y));
           c*=1.+visible*(.19*slip-.135*seam)+.085*(wash(p.zy*1.7)-.5);
         }else if(type<8.5){
           float plaster=wash(vec2(p.x+p.z,p.y)*2.4);
           c*=.97+.06*plaster-.13*(1.-smoothstep(.31,.77,p.y));
         }
       }else if(type>.5&&type<1.5){
         float u=p.x+p.z*.91;
         float board=floor(u*6.);
         float g=wash(vec2(u*21.,p.y*1.8));
         c*=.776+.164*noiseAt(vec2(board,3.))+.307*g;
         c*=.85+.15*smoothstep(.0,.065,fract(u*6.));
       }else if(type>2.5&&type<3.5){
        vec2 wall=vec2(p.x+p.z,p.y);
        float dab=wash(wall*2.8)+.28*wash(wall*24.);
        c*=.91+.115*dab+.046*smoothstep(.62,.684,dab);
       }else if(type>5.5){
        c*=.974+.043*wash(p.xy*27.);
       }else if(type>4.5){
        // Soft ambient contact under the porch furniture, even out of direct sunlight.
        vec2 q=abs(p.xz+vec2(5.75,25.859));
        vec2 legs=abs(vec2(q.x,q.y-.979))-vec2(.221,.21);
        float ao=.25*(1.-smoothstep(.12,.81,length(q)));
        ao+=.36*(1.-smoothstep(.0,.134,length(legs)));
        ao+=.21*(1.-smoothstep(.13,.525,length(vec2(q.x,q.y-.979))));
        ao+=.45*(1.-smoothstep(0.,.215,q.x+q.y));
        float edge=min(p.x+7.36,-p.z-25.48);
        if(edge>0.)ao+=.28*(1.-smoothstep(0.,.37,edge));
        c*=1.-min(.78,ao);
        c*=.89+.22*wash(p.xz*vec2(2.9,83.));
       }else if(type>3.5){
        c=tint;
       }else if(type>1.5)c*=.891+.209*wash((p.xy+p.z)*vec2(17.,6.));
       float shade=shadeAt(p);
       c=mix(c,c*vec3(.63,.678,.825)+vec3(.045,.04,.067),shade*(type>3.5&&type<4.5?.24:1.));
       c=mix(c,vec3(.75,.85,.98),smoothstep(20.,102.,distance(cameraPosition,p))*(type>6.5?.475:.653));
       vec3 lit=daylight(c,p);
       float warm=smoothstep(.81,.94,tint.r)*smoothstep(.61,.76,tint.g)*(1.-smoothstep(.5,.58,tint.b));
       lit+=warm*vec3(.32,.187,.063)*cover;
       // Warm interior bounce and light from the enamel pendant.
       if(p.x< -7.554 && p.x> -13.24 && p.z< -25.673 && p.z> -32.68 && p.y<3.86){
         float falloff=1.-smoothstep(.15,3.9,distance(p,vec3(-10.12,2.48,-28.39)));
         lit=mix(lit,tint*vec3(.64,.455,.38),.48)+tint*vec3(.53,.32,.128)*falloff;
         if(type>3.5 && type<4.5)lit=tint;
       }
       gl_FragColor=vec4(lit+paper(),1.);
     }`,
      }),
    )
  }
  return { box, rod, face, finish }
}
export function cabin(ink: Paint) {
  const build = carpentry(ink)
  const { box, rod, finish } = build
  const windows = glazing(ink)
  cottage(build, windows.pane)
  // Lakeside lamp and weathered jetty
  rod([-13.22, 0.12, 21.45], [-13.22, 5.35, 21.45], 0.087, 0x677fab, 0.056)
  rod([-13.22, 5.29, 21.45], [-12.07, 5.29, 21.45], 0.058, 0x8da4c3)
  rod([-13.22, 4.68, 21.45], [-12.62, 5.29, 21.45], 0.045, 0xb4c1ce)
  box(-12.39, 5.21, 21.45, 0.56, 0.091, 0.23, 0x93a8be)
  box(5.24, 0.037, 30.23, 6.32, 0.103, 1.64, 0x473d4b)
  for (let i = 0; i < 29; i++)
    box(2.24 + i * 0.214, 0.14, 30.22, 0.211, 0.067, 1.81, i % 3 ? 0x8e8285 : 0x776772, 2)
  for (const x of [2.5, 5.12, 7.97])
    for (const d of [29.39, 31.1]) box(x, -0.3, d, 0.223, 0.716, 0.23, 0x594f54, 2)
  // Observation platform and the short boardwalk back to land.
  for (let i = 0; i < 34; i++) {
    const x = 1.09 - i * 0.205
    box(
      x,
      0.143,
      0,
      0.201,
      0.085,
      i < 12 ? 2.22 : 1.72,
      [0xb6784a, 0xb97949, 0xc28b5d, 0xc58552][i % 4],
      2,
    )
    for (const a of [-1, 1]) rod([x, 0.218, a * 0.69], [x, 0.232, a * 0.69], 0.012, 0x433243)
  }
  for (const a of [-1, 1]) {
    box(-2.33, 0.034, a * 0.69, 7, 0.12, 0.145, 0x794332)
    for (const x of [1.1, -1.23, -3.7]) {
      const d = a * (x > 0 ? 1.036 : 0.85)
      rod([x, -0.52, d], [x, 0.524, d], 0.103, 0x714335, 0.097, 10)
      for (let j = 0; j < 3; j++)
        rod([x, 0.366 + j * 0.03, d], [x, 0.39 + j * 0.03, d], 0.11, 0xd4aa68, 0.11, 10)
    }
  }
  const lodge = finish()
  lodge.add(windows.finish())
  return lodge
}
export function float(ink: Paint) {
  const { face, rod, finish } = carpentry(ink)
  const tip: Pt = [-0.22, 0.311, 0],
    end: Pt = [0.56, 0.047, 0.02],
    base: Pt = [-0.48, -0.07, -0.26],
    back: Pt = [-0.24, -0.099, 0.28]
  face([tip, base, [0.51, -0.09, -0.14], end], 0xb88725)
  face([tip, base, back], 0xffce49)
  face([tip, base, [-0.17, -0.09, -0.32]], 0xe5bf50)
  face([tip, back, end], 0xc66217)
  rod(tip, end, 0.021, 0xc36216)
  return finish()
}
