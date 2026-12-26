import * as T from 'three'
import { Kit, light } from './model'
import { country } from './country'

const wood = '#785341',
  roof = '#95453c',
  stone = '#836960',
  cream = '#ffe7b7'
function island(style: number) {
  const group = new T.Group()
  const k = new Kit(),
    glow = new Kit()
  const box = k.box.bind(k),
    rod = k.rod.bind(k)
  let seed = style + 21
  function rand() {
    seed = (seed * 16807) % 2147483647
    return seed / 2147483647
  }
  function tree(x: number, z: number, h: number) {
    rod([x, 0.67, z], [x, h * 0.86, z], h * 0.043, wood, h * 0.021)
    for (let i = 0; i < 10; i++) {
      const f = i / 10,
        rad = h * (0.17 + 0.07 * rand())
      const leaf = new T.DodecahedronGeometry(rad, 0)
      leaf.scale(1, 1.24, 1).rotateY(i)
      k.add(
        leaf,
        ['#215652', '#32705d', '#568751', '#94a949'][Math.floor(f * 4)],
        x + Math.sin(i * 2.32) * rad * 0.79,
        h * (0.59 + 0.4 * f),
        z + Math.cos(i * 2.32) * rad * 0.79,
      )
    }
  }
  function cottage(x: number, z: number, tiles = roof, walls = cream) {
    box(x, 2.25, z, 5.6, 3.33, 4, walls)
    for (const s of [-1, 1]) {
      k.add(new T.BoxGeometry(6.34, 0.23, 2.88).rotateX(s * 0.5), tiles, x, 4.31, z + s * 1.21)
      box(x + s * 2.83, 2.42, z, 0.09, 1.3, 1.38, wood)
      glow.box(x + s * 2.89, 2.42, z, 0.06, 1.08, 1.16, '#ffe6ac')
      box(x + s * 2.95, 2.42, z, 0.08, 1.12, 0.08, wood)
      box(x + s * 2.82, 3.86, z, 0.16, 0.67, 2.98, wood)
      box(x + s * 2.82, 4.33, z, 0.16, 0.54, 1.54, wood)
      box(x + s * 1.73, 2.27, z + 2.03, 1.41, 1.49, 0.12, wood)
      glow.box(x + s * 1.73, 2.27, z + 2.1, 1.21, 1.28, 0.08, '#ffe297')
      box(x + s * 1.73, 2.27, z + 2.17, 0.08, 1.36, 0.09, wood)
      for (const side of [-1, 1]) {
        box(x + s * 2.72, 2.18, z + side * 1.98, 0.2, 3.26, 0.19, wood)
      }
    }
    box(x, 1.84, z + 2.03, 1.21, 2.35, 0.12, wood)
    box(x, 3.19, z + 2.4, 2.05, 0.14, 0.95, tiles)
    box(x, 5.04, z, 6.47, 0.15, 0.19, tiles)
    box(x + 1.97, 4.82, z - 0.6, 0.55, 1.51, 0.56, stone)
  }
  if (style === 2) {
    box(0, 0.76, 0, 33, 0.37, 4.1, '#8e6851')
    for (let x = -16; x <= 16; x += 2) {
      for (const s of [-1, 1]) rod([x, -0.2, s * 1.79], [x, 1.05, s * 1.79], 0.125, wood)
      box(x, 0.966, 1.85, 1.85, 0.034, 0.22, '#ffbe54')
    }
    for (const x of [-6, 0, 6]) {
      box(x, 2.66, -1, 0.19, 3.6, 0.19, wood)
      box(x, 4.29, 0, 0.16, 0.16, 4, wood)
      box(x, 1.37, -0.31, 3.7, 0.18, 0.7, wood)
      for (const s of [-1, 1]) box(x + s * 1.35, 1.11, -0.31, 0.24, 0.44, 0.52, '#374355')
    }
    box(0, 4.56, 0, 14.9, 0.29, 4.4, '#41555a')
    glow.box(0, 4.25, 0.53, 12.33, 0.094, 0.21, '#ffdfa3')
    for (const x of [-12, 12]) {
      rod([x, 0.8, 0], [x, 4.58, 0], 0.072, '#34454f')
      glow.rod([x, 4.55, 0], [x, 5.16, 0], 0.26, '#fff4bf', 0.36)
      rod([x, 5.16, 0], [x, 5.38, 0], 0.44, '#34454f', 0.019)
    }
    box(-9, 2.64, 0, 3.17, 1.12, 0.14, cream)
    box(-9, 2.4, 0, 3.21, 0.16, 0.16, '#237970')
    for (const s of [-1, 1]) box(-9 + s * 1.45, 1.49, 0, 0.082, 1.7, 0.09, wood)
  } else {
    rod([0, -0.4, 0], [0, 0.69, 0], 11, stone, 9.6, 22)
    rod([0, 0.61, 0], [0, 0.93, 0], 10, '#93aa4c', 9.41, 22)
    for (let j = 0; j < 66; j++) {
      const a = j * 0.956
      k.add(
        new T.DodecahedronGeometry(0.53 + rand() * 0.64),
        ['#8f8070', '#786761', '#565960'][j % 3],
        Math.cos(a) * 10.3,
        0.17,
        Math.sin(a) * 10.3,
      )
    }
    if (style === 0) {
      cottage(0, 0, ['#32607a', roof, '#366b64'][Math.floor(Math.random() * 3)])
    } else if (style === 3) {
      tree(0, 0, 8.3)
    } else {
      for (let j = 0; j < 5; j++)
        rod(
          [3, 0.8 + j * 2, 1],
          [3, 2.8 + j * 2, 1],
          2 - j * 0.18,
          j % 2 ? roof : cream,
          1.82 - j * 0.18,
          16,
        )
      rod([3, 10.8, 1], [3, 11.18, 1], 1.82, wood, 1.82, 16)
      glow.rod([3, 11.15, 1], [3, 12.56, 1], 0.99, '#fff1af')
      const railing = new T.TorusGeometry(1.71, 0.052, 5, 24).rotateX(Math.PI / 2)
      k.add(railing, wood, 3, 11.92, 1)
      for (let i = 0; i < 8; i++) {
        const dx = Math.cos((i * Math.PI) / 4) * 1.71,
          dz = Math.sin((i * Math.PI) / 4) * 1.71
        rod([3 + dx, 11.15, 1 + dz], [3 + dx, 11.92, 1 + dz], 0.044, wood)
        const x = 3 + Math.cos(i * 0.785),
          z = 1 + Math.sin(i * 0.785)
        rod([x, 11.15, z], [x, 12.58, z], 0.066, wood)
      }
      rod([3, 12.55, 1], [3, 13.83, 1], 1.55, roof, 0.065)
    }
  }
  group.add(k.finish())
  if (glow.parts.length) group.add(glow.finish(light))
  return group
}
export function route(scene: T.Scene) {
  const group = new T.Group()
  scene.add(group)
  const models = [0, 1, 2, 3].map(island)
  const sailboat = new Kit()
  sailboat.add(new T.SphereGeometry(1, 16, 8).scale(3.7, 0.73, 1.15), '#994435', 0, 0.16, 0)
  sailboat.rod([0, 0.71, 0], [0, 7.46, 0], 0.061, wood)
  for (const side of [-1, 1]) {
    const cloth = new T.BufferGeometry()
    cloth.setAttribute(
      'position',
      new T.Float32BufferAttribute(
        [side * 0.12, 1.1, 0, side * 2.89, 1.22, 0, side * 0.12, side > 0 ? 7.25 : 5.9, 0],
        3,
      ),
    )
    cloth.setIndex([0, 1, 2, 2, 1, 0])
    const folded = cloth.toNonIndexed()
    folded.computeVertexNormals()
    sailboat.add(folded, side > 0 ? '#fff8df' : '#f3af57', 0, 0, 0)
  }
  const buoy = new Kit()
  buoy.rod([0, -0.38, 0], [0, 0.52, 0], 0.86, roof, 0.65)
  buoy.rod([0, 0.52, 0], [0, 1.65, 0], 0.32, cream, 0.21)
  buoy.rod([0, 1.65, 0], [0, 1.96, 0], 0.29, roof)
  const reef = new Kit()
  for (let i = 0; i < 15; i++) {
    reef.add(
      new T.DodecahedronGeometry(0.5 + Math.random() * 1.42).scale(1, 0.64, 1),
      i % 2 ? '#736666' : '#766e61',
      Math.random() * 9 - 4.5,
      0.2,
      Math.random() * 3 - 1.5,
    )
  }
  for (const model of [
    sailboat.finish(),
    buoy.finish(),
    reef.finish(),
    country(false),
    country(true),
  ]) {
    const holder = new T.Group()
    holder.add(model)
    models.push(holder)
  }
  const names = [
    '海边小屋',
    '灯塔',
    '水上车站',
    '独树小岛',
    '帆船',
    '航标',
    '浅礁',
    '青禾小路',
    '金色稻田',
  ]
  // Shuffle without replacement. Keep long stretches of water between encounters.
  const bag: number[] = []
  let previous = -1,
    untilCountry = 0
  function draw() {
    if (!bag.length) {
      for (let i = 0; i < 7; i++) bag.push(i)
      for (let i = bag.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1))
        ;[bag[i], bag[j]] = [bag[j], bag[i]]
      }
      if (bag.at(-1) === previous) bag.reverse()
    }
    return bag.pop()!
  }
  let nextRoad = Math.random() < 0.5 ? 7 : 8
  function place(forceRoad = false) {
    const isRoad = forceRoad || untilCountry === 0
    if (isRoad) untilCountry = 3 + Math.floor(Math.random() * 3)
    else untilCountry--
    const style = isRoad ? nextRoad : draw()
    if (isRoad) nextRoad = 15 - nextRoad
    previous = style
    const item = models[style].clone()
    const scale = isRoad || style === 2 ? 1 : 0.71 + Math.random() * 0.39
    item.scale.setScalar(scale)
    item.rotation.y = isRoad || style === 2 ? 0 : (Math.random() - 0.5) * 1.4
    item.position.z = isRoad ? 0 : style === 2 ? -7.2 : -(21 + Math.random() * 34)
    // Small accents vary the composition without adding a second major landmark.
    if (!isRoad && style !== 2 && Math.random() < 0.46) {
      const accent = models[style === 6 ? 5 : 6].clone()
      accent.position.set(
        (Math.random() < 0.5 ? -1 : 1) * (13 + Math.random() * 5),
        0,
        -4 - Math.random() * 4,
      )
      accent.rotation.y = Math.random() * Math.PI
      accent.scale.setScalar(0.45 + Math.random() * 0.35)
      item.add(accent)
    }
    if (isRoad) item.scale.x = 0.87 + Math.random() * 0.26
    group.add(item)
    return { style, item }
  }
  const stops = [place()]
  stops[0].item.position.x = 355
  function advance(forceRoad: boolean) {
    for (const stop of stops) group.remove(stop.item)
    const next = place(forceRoad)
    next.item.position.x = next.style >= 7 ? 9 : 3
    stops.splice(0, stops.length, next)
    return names[next.style]
  }
  const birds = Array.from({ length: 7 }, (_, i) => {
    const gull = new T.Group()
    for (const side of [-1, 1]) {
      const wing = new T.Mesh(
        new T.ConeGeometry(0.1, 0.76, 4)
          .rotateZ((-side * Math.PI) / 2)
          .scale(1, 0.33, 1)
          .translate(side * 0.38, 0, 0),
        new T.MeshBasicMaterial({ color: '#fdf9e4' }),
      )
      gull.add(wing)
    }
    gull.position.set(i * 1.85, 7 + (i % 3), -17 - Math.abs(i - 3) * 1.3)
    group.add(gull)
    return gull
  })
  return {
    group,
    advance,
    update(step: number, t: number, coast: T.Vector2, shelter: T.Vector3) {
      coast.set(2000, 1)
      shelter.set(2000, 0, 1)
      for (const { item, style } of stops) {
        item.position.x -= step
        if (group.visible && style < 7 && Math.abs(item.position.x) < 260) {
          const radius = [11, 11, 17, 11, 3, 0.9, 5][style] * item.scale.x
          shelter.set(item.position.x, item.position.z, radius)
        }
        if (group.visible && style >= 7 && Math.abs(item.position.x) < 360)
          coast.set(item.position.x, item.scale.x)
        if (style === 4 || style === 5) {
          item.rotation.z = Math.sin(t * 1.6) * 0.038
          item.position.y = Math.sin(t * 2.11) * 0.074
        }
      }
      const last = stops[stops.length - 1].item.position.x
      if (last < -155) {
        const next = place()
        next.item.position.x = last + 650 + Math.random() * 190
        stops.push(next)
      }
      if (stops[0].item.position.x < -525) group.remove(stops.shift()!.item)
      birds.forEach((g, i) => {
        g.position.x = 16 + Math.sin(t * 0.12) * 17 - i * 2.4
        g.position.y = 7 + (i % 3) + Math.sin(0.77 * t + i)
        g.rotation.y = -1.05
        g.children.forEach(
          (wing, j) => (wing.rotation.z = (j ? 1 : -1) * (0.12 + Math.sin(t * 4.1 + i) * 0.36)),
        )
      })
    },
  }
}
