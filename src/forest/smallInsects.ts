import * as T from 'three'
import { Vector3 as V } from 'three'
import { Bed, tone, shift, polar } from './mesh'
import { TAU, length, place, rng, smooth } from './path'
import type { LightKit } from './light'

const { sin, cos, PI } = Math
const ink = tone(0x101426),
  eye = tone(0xffda96)
type Motion = (t: number) => void

// Mossy, partly buried ends of fallen limbs. Both feet and bark sample the same surface.
const colonies = [
  [23.05, -0.97, 4],
  [52.1, -0.91, 3],
].map(([d, side, count]) => {
  const origin = place(d, side)
  const angle = (d * TAU) / length
  function surface(x: number, z: number) {
    const h =
      0.58 - 0.49 * x * x - 0.21 * z * z + 0.019 * cos(12 * x + 2 * z) + 0.012 * sin(7 * z - 3 * x)
    return shift(origin, sin(angle) * x + cos(angle) * z, h, cos(angle) * x - sin(angle) * z)
  }
  return { surface, count }
})
export function barkBeds(b: Bed, shade: (p: V, r: number) => void) {
  const rand = rng(3298)
  for (const { surface } of colonies) {
    const bark = tone(0x1b2c35),
      moss = tone(0x729589)
    b.grid(23, 60, true, (v, u) => {
      const a = TAU * u,
        r = v * (1 + 0.058 * sin(4 * a) + 0.043 * cos(7 * a))
      const p = surface(0.66 * r * cos(a), 1.12 * r * sin(a))
      p.y -= 0.88 * v ** 7
      b.vertex(
        p,
        moss
          .clone()
          .lerp(bark, smooth(0.37, 0.97, v))
          .multiplyScalar(0.85 + 0.16 * cos(14 * a + v)),
      )
    })
    shade(surface(0, 0), 1.22)
    for (let k = 0; k < 68; k++) {
      const a = k * 2.4,
        r = 0.62 + rand() * 0.15
      const p = surface(0.66 * r * cos(a), 1.12 * r * sin(a))
      const w = 0.042 + rand() * 0.1
      p.y -= 0.035
      b.ball(p, w, w * 0.56, w * 1.38, moss.clone().multiplyScalar(0.58 + rand() * 0.59), 0, 8)
      if (k % 4 === 0) {
        const tip = polar(p, a, 0.041, 0.09 + rand() * 0.12)
        b.tube([p, tip], 0.014, 0.007, 5, bark, moss)
        b.ball(tip, 0.016, 0.027, 0.016, tone(0xadcaba), 0.3, 7)
      }
    }
  }
}

function colonyBeetles(scene: T.Scene, mat: T.Material, tick: Motion[], contacts: V[]) {
  let slot = 0
  const b = new Bed(),
    up = new V(0, 1, 0)
  for (const [patch, { surface, count }] of colonies.entries()) {
    for (let j = 0; j < count; j++) {
      const bug = new T.Group()
      bug.name = '斑背甲'
      scene.add(bug)
      const tint = tone([0x2f6b70, 0x365973, 0x486c61, 0x64537d][(j + patch) % 4])
      const size = [1, 0.78, 0.91, 0.72][j]
      bug.scale.setScalar(size)
      // A dark central suture splits the two convex wing cases.
      b.ball(new V(0, 0.066, -0.018), 0.074, 0.052, 0.113, ink, 0, 13)
      b.ball(new V(0, 0.079, 0.076), 0.072, 0.058, 0.055, tint, 0, 16)
      b.ball(new V(0, 0.071, 0.118), 0.056, 0.044, 0.041, ink, 0, 13)
      for (const s of [-1, 1]) {
        b.grid(13, 13, false, (t, u) => {
          const a = u * PI * 0.58,
            rad = sin(PI * t) ** 0.64
          const p = new V(
            s * (0.002 + 0.096 * rad * sin(a)),
            0.065 + 0.098 * rad * cos(a),
            -0.154 + 0.214 * t,
          )
          const spot =
            Math.hypot((t - 0.52) * 1.36, u - 0.46) < 0.118 ||
            Math.hypot(t - 0.73, u - 0.64) < 0.078
          b.vertex(
            p,
            spot
              ? eye
              : u < 0.03 || u > 0.96
                ? ink
                : tint.clone().multiplyScalar(0.95 + 0.15 * cos(23 * a)),
            spot ? 0.5 : 0.064,
          )
        })
        b.ball(new V(s * 0.041, 0.085, 0.138), 0.015, 0.016, 0.013, eye, 0.56, 9)
        b.tube(
          [
            new V(s * 0.027, 0.078, 0.145),
            new V(s * 0.054, 0.128, 0.166),
            new V(s * 0.081, 0.116, 0.202),
          ],
          0.005,
          0.002,
          5,
          ink,
          eye,
        )
      }
      b.finish(bug, mat)
      const tripods = [new T.Group(), new T.Group()]
      for (const [k, set] of tripods.entries()) {
        for (let i = 0; i < 3; i++) {
          const s = (i + k) % 2 ? 1 : -1,
            z = (i - 1) * 0.069
          const knee = new V(s * 0.109, 0.09, z * 1.45)
          const foot = new V(s * 0.139, -0.006, z * 1.84)
          b.tube(
            [new V(s * 0.048, 0.066, z), knee, foot, shift(foot, s * 0.027, 0.001, 0.009)],
            0.011,
            0.003,
            6,
            ink,
            tint,
          )
        }
        b.finish(set, mat)
        bug.add(set)
      }
      const contact = contacts[slot++]
      const phase = (j * TAU) / count + patch * 0.64
      // Small feeding excursions around separate resting sites, with intermittent pauses.
      const cx = 0.206 * cos(phase),
        cz = 0.362 * sin(phase)
      function at(a: number) {
        return surface(cx + 0.044 * cos(a), cz + 0.073 * sin(a))
      }
      const tangent = new V(),
        normal = new V(),
        right = new V(),
        basis = new T.Matrix4()
      tick.push((t) => {
        const time = t * (0.71 + 0.09 * j) + phase
        const a = (time - 0.92 * sin(time)) * (j % 2 ? 1 : -1) + phase
        const pace = 1 - 0.92 * cos(time)
        bug.position.copy(at(a))
        contact.copy(bug.position)
        const x = cx + 0.044 * cos(a),
          z = cz + 0.073 * sin(a)
        normal
          .subVectors(surface(x + 0.01, z), bug.position)
          .cross(surface(x, z + 0.01).sub(bug.position))
          .normalize()
        if (normal.dot(up) < 0) normal.negate()
        tangent
          .subVectors(at(a + 0.01), at(a - 0.01))
          .normalize()
          .multiplyScalar(j % 2 ? 1 : -1)
        right.crossVectors(normal, tangent).normalize()
        tangent.crossVectors(right, normal)
        bug.quaternion.setFromRotationMatrix(basis.makeBasis(right, normal, tangent))
        for (const [k, set] of tripods.entries()) {
          const stride = a * 9 + k * PI
          set.position.set(
            0,
            0.018 * Math.max(0, sin(stride)) * Math.min(1, pace),
            0.021 * cos(stride),
          )
        }
      })
    }
  }
}

// Each side carries three staggered layers of flexible, translucent membranes.
function wings(root: T.Group, kit: LightKit, phase: number) {
  const g = new T.BufferGeometry(),
    positions: number[] = [],
    uv: number[] = [],
    indices: number[] = []
  for (const side of [-1, 1])
    for (let pair = 0; pair < 3; pair++) {
      const start = positions.length / 3
      for (let i = 0; i <= 16; i++) {
        const u = i / 16
        for (let j = 0; j <= 6; j++) {
          const v = j / 6
          positions.push(
            side * (0.018 + (0.298 - 0.029 * pair) * u),
            pair,
            0.105 -
              0.105 * pair +
              (0.083 - 0.124 * pair) * u +
              0.114 * (v - 0.5) * sin(PI * u) ** 0.58,
          )
          uv.push(u, v)
          if (i && j) {
            const k = start + i * 7 + j
            indices.push(k - 8, k - 1, k, k - 8, k, k - 7)
          }
        }
      }
    }
  g.setAttribute('position', new T.Float32BufferAttribute(positions, 3))
  g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2))
  g.setIndex(indices)
  g.boundingSphere = new T.Sphere(new V(), 0.5)
  const mat = new T.ShaderMaterial({
    uniforms: { clock: kit.uniforms.clock, dusk: kit.uniforms.dusk, phase: { value: phase } },
    side: T.DoubleSide,
    transparent: true,
    depthWrite: false,
    vertexShader: `
   uniform float clock,phase;
   varying vec2 st;
   varying float glint;
   void main(){
     st=uv;
     float beat=clock*(36.+phase)+phase-.68*position.y-.47*uv.x;
     float a=.22+.89*sin(beat)*(.72+.26*cos(clock*3.+phase));
     float flex=.036*sin(beat-1.)*uv.x*uv.x;
     vec3 p=vec3(position.x*cos(a),abs(position.x)*sin(a)+flex,position.z+.013*sin(beat)*uv.y);
     glint=.72+.21*cos(a*2.);
     gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
   }`,
    fragmentShader: `
   uniform float dusk;
   varying vec2 st;
   varying float glint;
   void main(){
     float rim=smoothstep(.38,.49,abs(st.y-.5));
     float veins=pow(abs(cos(23.*st.x+2.7*st.y)),12.);
     vec3 tint=mix(vec3(.39,.67,.72),vec3(.96,.91,.76),st.x);
     gl_FragColor=vec4(tint*glint*(1.-.38*dusk),.48+.32*rim+.15*veins);
   }`,
  })
  root.add(new T.Mesh(g, mat))
}

function skimmers(scene: T.Scene, kit: LightKit, mat: T.Material, tick: Motion[]) {
  const b = new Bed()
  // In front of the first ridge, low over the pool, and in the hollow after the second log.
  const flights = [
    [4.25, 2.32, 0.79, 0.27, 0.72, 0.19],
    [36.65, 0.59, 2.42, 1.13, 1.04, 1.64],
    [59.72, 3.21, 1.08, 0.42, 0.85, 3.5],
  ]
  for (const [i, [d, y, width, depth, scale, phase]] of flights.entries()) {
    const root = new T.Group()
    root.name = '六翅游虫'
    root.scale.setScalar(scale)
    scene.add(root)
    const coral = tone([0xf56a50, 0xe58b53, 0xcf5b67][i])
    const glimmer = tone(0x9bffe4)
    b.ball(new V(0, 0, 0.018), 0.049, 0.047, 0.157, ink, 0, 17)
    for (let j = 0; j < 9; j++) {
      const w = 0.044 - 0.0034 * j
      b.ball(new V(0, 0.013 + 0.003 * j, -0.049 * j + 0.097), w, w * 0.84, 0.035, coral, 0.31, 12)
    }
    b.ball(new V(0, 0.007, 0.16), 0.052, 0.048, 0.056, coral, 0.12, 14)
    for (const s of [-1, 1]) {
      b.ball(new V(s * 0.037, 0.014, 0.177), 0.025, 0.027, 0.023, ink, 0, 12)
      b.ball(new V(s * 0.043, 0.021, 0.19), 0.016, 0.019, 0.014, glimmer, 0.81, 10)
      for (let j = 0; j < 3; j++) {
        const z = 0.085 - 0.062 * j
        b.tube(
          [
            new V(0, 0, z),
            new V(s * 0.042, -0.054, z + 0.028),
            new V(s * 0.054, -0.088, z - 0.046),
          ],
          0.006,
          0.002,
          5,
          ink,
          ink,
        )
      }
    }
    const tip = new V(0, 0.117, 0.363)
    b.tube([new V(0, 0.02, 0.195), new V(0, 0.082, 0.267), tip], 0.005, 0.0025, 5, ink, ink)
    b.ball(tip, 0.013, 0.013, 0.013, glimmer, 1, 9)
    b.finish(root, mat)
    wings(root, kit, phase)
    const origin = place(d, i === 1 ? 1.34 : 0),
      angle = (d * TAU) / length
    function fly(t: number) {
      const a = t * (0.81 - 0.11 * i) + phase + 0.18 * sin(t * 1.65 + phase)
      const x = width * sin(a)
      const z = depth * (cos(a) + 0.12 * sin(a * 2))
      return new V(
        origin.x + sin(angle) * x + cos(angle) * z,
        y + (i === 0 ? 0.67 * z : 0) + 0.13 * sin(t * 1.98 + phase) + 0.039 * cos(t * 3.64),
        origin.z + cos(angle) * x - sin(angle) * z,
      )
    }
    tick.push((t) => {
      root.position.copy(fly(t))
      const dir = fly(t + 0.08).sub(fly(t - 0.08))
      dir.y *= 0.28
      root.lookAt(dir.add(root.position))
      root.rotateZ(-0.21 + 0.13 * sin(t * 1.65 + phase))
    })
  }
}

export function smallInsects(scene: T.Scene, kit: LightKit) {
  const tick: Motion[] = []
  const mat = kit.paint('jewel')
  colonyBeetles(scene, mat, tick, kit.uniforms.contacts.value)
  skimmers(scene, kit, mat, tick)
  return (t: number) => {
    for (const move of tick) move(t)
  }
}
