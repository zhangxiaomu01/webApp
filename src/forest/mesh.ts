import * as T from 'three'
import { Vector3 as V } from 'three'
import { mix, TAU } from './path'

export function tone(hex: number, light = 1) {
  return new V((hex >> 16) / 255, ((hex >> 8) & 255) / 255, (hex & 255) / 255).multiplyScalar(light)
}
export const shift = (p: V, x: number, y: number, z: number) => new V(p.x + x, p.y + y, p.z + z)
export function polar(p: V, a: number, w: number, h = 0) {
  return shift(p, Math.cos(a) * w, h, Math.sin(a) * w)
}

// Batch nearby ribbons, stems and roots into a single indexed mesh per sector.
export class Bed {
  xyz: number[] = []
  colors: number[] = []
  breeze: number[] = []
  indices: number[] = []
  vertex(p: V, tint: V, glow = 0, flex = 0) {
    this.xyz.push(p.x, p.y, p.z)
    this.colors.push(tint.x, tint.y, tint.z, glow)
    this.breeze.push(flex)
  }
  grid(
    rows: number,
    cols: number,
    closed: boolean,
    fn: (u: number, v: number, i: number, j: number) => void,
  ) {
    const start = this.breeze.length,
      n = closed ? cols : cols + 1
    for (let i = 0; i <= rows; i++)
      for (let j = 0; j < n; j++) {
        fn(i / rows, j / cols, i, j)
        if (!i || (!closed && j === cols)) continue
        const a = start + (i - 1) * n + j,
          b = j === n - 1 ? a - j : a + 1
        this.indices.push(a, b, a + n, a + n, b, b + n)
      }
  }
  tube(
    points: V[],
    from: number,
    to: number,
    sides: number,
    c: V,
    end = c,
    fire = 0,
    flex = 0,
    grooves = 0,
  ) {
    let right = new V(1, 0, 0),
      last = points.length - 1
    this.grid(last, sides, true, (t, u, i, j) => {
      const a = u * TAU
      const axis = points[Math.min(i + 1, last)]
        .clone()
        .sub(points[Math.max(0, i - 1)])
        .normalize()
      if (!j) {
        if (Math.abs(axis.dot(right)) > 0.98) right.set(0, 0, 1)
        right.addScaledVector(axis, -right.dot(axis)).normalize()
      }
      const rib = Math.cos(a * 5 + t * 3.1) + 0.52 * Math.cos(a * 3 - t * 1.2)
      const r = mix(from, to, t) * (1 + grooves * rib)
      const p = points[i]
        .clone()
        .addScaledVector(right, r * Math.cos(a))
        .addScaledVector(new V().crossVectors(axis, right), r * Math.sin(a))
      this.vertex(
        p,
        c
          .clone()
          .lerp(end, t)
          .multiplyScalar(1 + grooves * rib * 1.55),
        fire,
        flex * t * t,
      )
    })
  }
  ball(p: V, x: number, y: number, z: number, c: V, fire = 0, n = 7, flex = 0) {
    this.grid(Math.max(3, Math.floor(n * 0.64)), n, true, (t, u) => {
      const a = u * TAU,
        r = Math.sin(t * Math.PI)
      this.vertex(
        shift(p, r * x * Math.cos(a), -Math.cos(t * Math.PI) * y, r * z * Math.sin(a)),
        c.clone().multiplyScalar(0.63 + 0.48 * t),
        fire,
        flex,
      )
    })
  }
  finish(scene: T.Object3D, material: T.Material) {
    const g = new T.BufferGeometry()
    g.setAttribute('position', new T.Float32BufferAttribute(this.xyz, 3))
    g.setAttribute('pigment', new T.Float32BufferAttribute(this.colors, 4))
    g.setAttribute('flex', new T.Float32BufferAttribute(this.breeze, 1))
    g.setIndex(this.indices)
    g.computeVertexNormals()
    scene.add(new T.Mesh(g, material))
    this.xyz = []
    this.colors = []
    this.breeze = []
    this.indices = []
    return g
  }
}
