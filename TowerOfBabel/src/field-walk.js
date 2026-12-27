(() => {
  'use strict'

  const W = 1536, H = 1024, STEP = 4
  const COLS = W / STEP + 1, SIZE = COLS * (H / STEP + 1)
  const DIR = [1, COLS, COLS + 1, COLS - 1, -1, -COLS, -COLS - 1, 1 - COLS]
  const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y)
  const node = i => ({ x: (i % COLS) * STEP, y: Math.floor(i / COLS) * STEP })
  const clamp = (n, max) => Math.max(0, Math.min(n, max))
  const camera = (p, w, h) => ({
    x: clamp(p.x - w / 2, W - w), y: clamp(p.y - h / 2, H - h)
  })

  // Distance to the finite centre line gives both the round ends and the
  // normal needed for sliding along the side of a sloping road.
  function project(s, x, y) {
    const u = clamp(((x - s.x) * s.dx + (y - s.y) * s.dy) * s.inv, 1)
    return { x: s.x + u * s.dx, y: s.y + u * s.dy }
  }

  function inside(s, x, y) {
    const p = project(s, x, y)
    return (x - p.x) ** 2 + (y - p.y) ** 2 <= s.radius ** 2 + 1e-8
  }

  function blocked(a, b, blocks) {
    for (const [l, t, r, bottom] of blocks) {
      if ((a.x < l && b.x < l) || (a.x > r && b.x > r) ||
          (a.y < t && b.y < t) || (a.y > bottom && b.y > bottom)) continue
      const dx = b.x - a.x, dy = b.y - a.y
      const start = Math.max(0, dx ? ((dx > 0 ? l : r) - a.x) / dx : 0,
        dy ? ((dy > 0 ? t : bottom) - a.y) / dy : 0)
      const end = Math.min(1, dx ? ((dx > 0 ? r : l) - a.x) / dx : 1,
        dy ? ((dy > 0 ? bottom : t) - a.y) / dy : 1)
      if (start <= end) return true
    }
    return false
  }

  function build(paths, blocks, spawn) {
    const roads = []
    const floor = new Uint32Array(SIZE)
    for (const path of paths) {
      const radius = path[0]
      for (let k = 1; k + 1 < path.length; k += 2) {
        const x = path[k], y = path[k + 1]
        const x2 = path[k + 2] ?? x, y2 = path[k + 3] ?? y
        const dx = x2 - x, dy = y2 - y
        const segment = { x, y, dx, dy, radius, inv: 1 / (dx * dx + dy * dy || 1) }
        roads.push(segment)
        const left = Math.ceil(Math.max(0, Math.min(x, x2) - radius) / STEP)
        const top = Math.ceil(Math.max(0, Math.min(y, y2) - radius) / STEP)
        const right = Math.min(W, Math.max(x, x2) + radius) / STEP
        const bottom = Math.min(H, Math.max(y, y2) + radius) / STEP
        for (let j = top; j <= bottom; j++) {
          for (let i = left; i <= right; i++) {
            if (inside(segment, i * STEP, j * STEP)) floor[j * COLS + i] = roads.length
          }
        }
        if (k + 4 >= path.length) break
      }
    }
    for (const [l, t, r, b] of blocks) {
      for (let y = Math.ceil(Math.max(0, t) / STEP); y <= Math.min(b, H) / STEP; y++) {
        for (let x = Math.ceil(Math.max(0, l) / STEP); x <= Math.min(r, W) / STEP; x++) {
          floor[y * COLS + x] = 0
        }
      }
    }

    function contains(x, y) {
      return x >= 0 && x <= W && y >= 0 && y <= H &&
        !blocks.some(([l, t, r, b]) => x >= l && x <= r && y >= t && y <= b) &&
        roads.some(s => inside(s, x, y))
    }

    // A segment in one convex capsule is safe. Split only across road joins.
    function covered(a, b) {
      if (roads.some(s => inside(s, a.x, a.y) && inside(s, b.x, b.y))) return true
      const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }
      if (!roads.some(s => inside(s, mid.x, mid.y))) return false
      return distance(a, b) < 0.01 || (covered(a, mid) && covered(mid, b))
    }

    const clear = (a, b) => !blocked(a, b, blocks) && covered(a, b)
    let origin = -1, best = Infinity
    let visibleOrigin = -1, visibleDistance = STEP * 3
    const validSpawn = contains(spawn.x, spawn.y)
    for (let i = 0; i < SIZE; i++) {
      if (!floor[i]) continue
      const a = node(i), d = distance(a, spawn)
      if (d < best) { best = d; origin = i }
      if (validSpawn && d < visibleDistance && clear(a, spawn)) {
        visibleDistance = d
        visibleOrigin = i
      }
    }
    if (visibleOrigin >= 0) origin = visibleOrigin
    if (origin < 0) throw new RangeError('No walkable field grid points')

    // Flood once on entry. Keep actual crossing permissions, including thin
    // fences that can intersect a diagonal without covering either endpoint.
    const seen = new Uint8Array(SIZE), edges = new Uint8Array(SIZE)
    const island = [origin]
    seen[origin] = 1
    for (let n = 0; n < island.length; n++) {
      const i = island[n], a = node(i)
      for (let k = 0; k < 8; k++) {
        const j = i + DIR[k]
        if (!floor[j] || (edges[i] & (1 << k))) continue
        const b = node(j)
        if (Math.abs(b.x - a.x) > STEP || blocked(a, b, blocks)) continue
        if (floor[i] !== floor[j] && !covered(a, b)) continue
        edges[i] |= 1 << k
        edges[j] |= 1 << (k ^ 4)
        if (!seen[j]) {
          seen[j] = 1
          island.push(j)
        }
      }
    }

    // Keep exact sub-grid coordinates when possible. Off-road clicks snap
    // to the closest reachable node, refined towards the edge of the road.
    function anchor(p) {
      let id = origin, score = Infinity
      const valid = contains(p.x, p.y)
      for (const i of island) {
        const a = node(i)
        const d = (a.x - p.x) ** 2 + (a.y - p.y) ** 2
        if (valid && d <= 4 * STEP ** 2 && clear(a, p)) return { id: i, point: p }
        if (d >= score) continue
        id = i
        score = d
      }
      const a = node(id)
      if (valid && clear(a, p)) return { id, point: p }
      let lo = 0, hi = 1, point = a
      function refine(candidate) {
        const d = distance(candidate, p)
        if (d < distance(point, p) && contains(candidate.x, candidate.y) && clear(a, candidate)) {
          point = candidate
        }
      }
      // Preserve the coordinate parallel to a straight verge or wall.
      refine({ x: clamp(p.x, W), y: clamp(p.y, H) })
      for (const road of roads) {
        const c = project(road, p.x, p.y), d = distance(c, p)
        if (d > road.radius) {
          refine({ x: c.x + (p.x - c.x) * road.radius / d,
            y: c.y + (p.y - c.y) * road.radius / d })
        }
      }
      for (const [l, t, r, b] of blocks) {
        refine({ x: l - 1e-4, y: p.y })
        refine({ x: r + 1e-4, y: p.y })
        refine({ x: p.x, y: t - 1e-4 })
        refine({ x: p.x, y: b + 1e-4 })
      }
      for (let n = 0; n < 22; n++) {
        const t = (lo + hi) / 2
        const b = { x: a.x + (p.x - a.x) * t, y: a.y + (p.y - a.y) * t }
        if (contains(b.x, b.y) && clear(a, b)) {
          lo = t
          if (distance(b, p) < distance(point, p)) point = b
        }
        else hi = t
      }
      return { id, point }
    }

    function route(start, target) {
      const goal = anchor(target)
      if (clear(start, goal.point)) return [goal.point]
      const from = anchor(start).id, end = node(goal.id)
      const cost = new Float64Array(SIZE).fill(Infinity)
      const parent = new Int32Array(SIZE)
      const open = new Heap()
      cost[from] = 0
      open.push({ id: from, score: 0, cost: 0 })
      while (open.items.length) {
        const current = open.pop(), i = current.id
        if (i === goal.id) break
        if (current.cost !== cost[i]) continue
        for (let k = 0; k < 8; k++) {
          if (!(edges[i] & (1 << k))) continue
          const j = i + DIR[k]
          const g = cost[i] + (k & 2 ? Math.SQRT2 : 1) * STEP
          if (g >= cost[j]) continue
          cost[j] = g
          parent[j] = i
          open.push({ id: j, cost: g, score: g + distance(node(j), end) })
        }
      }
      const chain = [goal.point]
      for (let i = goal.id; i !== from; i = parent[i]) chain.push(node(i))
      chain.push(node(from))
      const result = []
      let current = start
      for (let i = chain.length - 1; i >= 0;) {
        while (i > 0 && clear(current, chain[i - 1])) i--
        current = chain[i--]
        result.push(current)
      }
      return result
    }

    function slide(a, dx, dy) {
      const b = { x: clamp(a.x + dx, W), y: clamp(a.y + dy, H) }
      if (contains(b.x, b.y) && clear(a, b)) return b
      let best = a, advance = 0
      function tryStep(x, y) {
        const progress = (x - a.x) * dx + (y - a.y) * dy
        if (progress > advance && contains(x, y) && clear(a, { x, y })) {
          advance = progress
          best = { x, y }
        }
      }
      tryStep(b.x, a.y)
      tryStep(a.x, b.y)
      for (const s of roads) {
        if (!inside(s, a.x, a.y)) continue
        const p = project(s, b.x, b.y)
        const d = distance(b, p)
        if (d <= s.radius) continue
        tryStep(p.x + (b.x - p.x) * s.radius / d, p.y + (b.y - p.y) * s.radius / d)
      }
      return best
    }

    return { contains, anchor, route, slide }
  }

  class Heap {
    constructor() { this.items = [] }
    push(v) {
      const a = this.items
      let i = a.length
      while (i && a[(i - 1) >> 1].score > v.score) {
        a[i] = a[(i - 1) >> 1]
        i = (i - 1) >> 1
      }
      a[i] = v
    }
    pop() {
      const a = this.items, first = a[0], last = a.pop()
      if (!a.length) return first
      let i = 0
      while (2 * i + 1 < a.length) {
        let child = 2 * i + 1
        if (child + 1 < a.length && a[child + 1].score < a[child].score) child++
        if (a[child].score >= last.score) break
        a[i] = a[child]
        i = child
      }
      a[i] = last
      return first
    }
  }

  function create({ onMove = () => {} } = {}) {
    let field, point, face, speed, trip, walking, phase
    const pose = () => ({ ...point, face, walking, phase })
    const nearest = (x, y) => field.anchor({ x, y }).point
    const contains = (x, y) => field.contains(x, y)

    function reset(options) {
      const { x, y, paths, blocks = [] } = options
      field = build(paths, blocks, { x, y })
      point = nearest(x, y)
      speed = options.speed ?? 150
      face = options.face || 'down'
      trip = null
      walking = false
      phase = 0
      onMove(pose())
    }

    function go(x, y, onArrival, direction) {
      trip = { path: field.route(point, { x, y }), onArrival, direction }
    }

    function stop() {
      trip = null
      if (!walking) return
      walking = false
      phase = 0
      onMove(pose())
    }

    function update(dt, dx = 0, dy = 0) {
      if (!field || !(dt > 0) || !Number.isFinite(dt)) return
      const before = pose()
      let remaining = speed * dt
      let arrival, direction
      if (dx || dy) {
        trip = null
        const length = Math.hypot(dx, dy)
        while (remaining > 1e-8) {
          const step = Math.min(remaining, STEP / 2)
          const next = field.slide(point, step * dx / length, step * dy / length)
          if (distance(next, point) < 1e-8) break
          point = next
          remaining -= step
        }
      } else if (trip) {
        while (trip.path.length) {
          const p = trip.path[0], d = distance(point, p)
          if (d > remaining) {
            point = { x: point.x + (p.x - point.x) * remaining / d,
              y: point.y + (p.y - point.y) * remaining / d }
            break
          }
          point = trip.path.shift()
          remaining -= d
        }
        if (!trip.path.length) {
          arrival = trip.onArrival
          direction = trip.direction
          trip = null
        }
      }
      const moved = distance(before, point) > 1e-8
      const vx = moved ? point.x - before.x : dx, vy = moved ? point.y - before.y : dy
      if (direction) face = direction
      else if (vx || vy) face = Math.abs(vx) > Math.abs(vy) + 1e-8
        ? (vx > 0 ? 'right' : 'left') : (vy > 0 ? 'down' : 'up')
      walking = moved && !!(dx || dy || trip)
      phase = walking ? (phase + dt / 0.55) % 1 : 0
      if (moved || face !== before.face || walking !== before.walking) onMove(pose())
      arrival?.()
    }

    return { reset, pose, go, stop, update, nearest, contains }
  }

  const api = { create, camera }
  if (typeof window !== 'undefined') window.FieldWalk = api
  if (typeof module !== 'undefined' && module.exports) module.exports = api
})()
