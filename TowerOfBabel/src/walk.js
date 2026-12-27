(() => {
  'use strict';

  const SPEED = 250;
  const CYCLE = 0.55;
  const EPS = 1e-8;
  const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

  function nearest(point, rects) {
    let best, cost = Infinity;
    for (const [l, t, r, b] of rects) {
      const p = { x: clamp(point.x, l, r), y: clamp(point.y, t, b) };
      const d = distance(point, p);
      if (d < cost) {
        best = p;
        cost = d;
      }
    }
    return best;
  }

  // Keep only the island containing the spawn. Each inside corner of the
  // walkable union is a corner of at least one rectangle intersection.
  function buildMap(start, rects) {
    const first = rects.find(([l, t, r, b]) =>
      l <= start.x && start.x <= r && t <= start.y && start.y <= b);
    const connected = new Set([first]);
    const corners = new Map();
    for (const a of connected) {
      for (const b of rects) {
        if (a === b) continue;
        const l = Math.max(a[0], b[0]), t = Math.max(a[1], b[1]);
        const r = Math.min(a[2], b[2]), bottom = Math.min(a[3], b[3]);
        if (l > r || t > bottom) continue;
        connected.add(b);
        for (const x of [l, r]) {
          for (const y of [t, bottom]) corners.set(x + ',' + y, { x, y });
        }
      }
    }
    return { areas: [...connected], corners: [...corners.values()] };
  }

  // Clip a movement segment against the union of rectangles. Stop at the
  // first gap even if a long frame would land on a second patch of floor.
  function reach(areas, p, dx, dy) {
    const spans = [];
    for (const [l, t, r, b] of areas) {
      if (!dx && (p.x < l - EPS || p.x > r + EPS)) continue;
      if (!dy && (p.y < t - EPS || p.y > b + EPS)) continue;
      const tx0 = dx ? ((dx > 0 ? l : r) - p.x) / dx : 0;
      const tx1 = dx ? ((dx > 0 ? r : l) - p.x) / dx : 1;
      const ty0 = dy ? ((dy > 0 ? t : b) - p.y) / dy : 0;
      const ty1 = dy ? ((dy > 0 ? b : t) - p.y) / dy : 1;
      const from = Math.max(tx0, ty0, 0), to = Math.min(tx1, ty1, 1);
      if (from <= to) spans.push([from, to]);
    }
    spans.sort((a, b) => a[0] - b[0]);
    let end = 0;
    for (const [from, to] of spans) {
      if (from > end + EPS) break;
      end = Math.max(end, to);
    }
    return end;
  }

  // Search visible corners only when the direct segment crosses a wall.
  function route({ areas, corners }, start, target) {
    const goal = nearest(target, areas);
    const visible = (a, b) => reach(areas, a, b.x - a.x, b.y - a.y) >= 1 - EPS;
    if (visible(start, goal)) return [goal];
    const open = new Set([start]);
    const cost = new Map([[start, 0]]);
    const parent = new Map();
    while (open.size) {
      let current, best = Infinity;
      for (const p of open) {
        const score = cost.get(p) + distance(p, goal);
        if (score < best) {
          best = score;
          current = p;
        }
      }
      if (visible(current, goal)) {
        const path = [goal];
        for (let p = current; p !== start; p = parent.get(p)) path.unshift(p);
        return path;
      }
      open.delete(current);
      for (const p of corners) {
        const next = cost.get(current) + distance(current, p);
        if (next >= (cost.get(p) ?? Infinity) || !visible(current, p)) continue;
        cost.set(p, next);
        parent.set(p, current);
        open.add(p);
      }
    }
    return [];
  }

  window.createWalker = ({ onMove = () => {} } = {}) => {
    let point = { x: 0, y: 0 }, face = 'down', walking = false, phase = 0;
    let map, trip;
    const pose = () => ({ ...point, face, walking, phase });
    const emit = () => onMove(pose());

    function reset({ x, y, face: direction = 'down', rects }) {
      trip = null;
      const floor = rects?.length ? rects : [[x, y, x, y]];
      point = nearest({ x, y }, floor);
      map = buildMap(point, floor);
      face = direction;
      walking = false;
      phase = 0;
      emit();
    }

    function stop() {
      trip = null;
      if (!walking) return;
      walking = false;
      phase = 0;
      emit();
    }

    function go(x, y, onArrival, direction) {
      const path = route(map, point, { x, y });
      if (path.length) trip = { path, onArrival, direction };
      else stop();
    }

    function turn(dx, dy) {
      face = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 'right' : 'left')
        : (dy > 0 ? 'down' : 'up');
    }

    function slide(dx, dy) {
      const t = reach(map.areas, point, dx, dy);
      point.x += t * dx;
      point.y += t * dy;
      if (t === 1 || !dx || !dy) return;
      const sx = (1 - t) * dx, sy = (1 - t) * dy;
      const x = sx * reach(map.areas, point, sx, 0);
      const y = sy * reach(map.areas, point, 0, sy);
      if (Math.abs(x) > Math.abs(y)) point.x += x;
      else point.y += y;
    }

    function update(dt, dx = 0, dy = 0) {
      if (!map) return;
      const before = pose();
      let remaining = SPEED * Math.max(0, dt);
      let arrival;
      if (dx || dy) {
        trip = null;
        turn(dx, dy);
        const magnitude = Math.hypot(dx, dy);
        // Short steps allow diagonal input to resume after sliding past a corner.
        while (remaining > EPS) {
          const step = Math.min(6, remaining);
          const { x, y } = point;
          slide(step * dx / magnitude, step * dy / magnitude);
          if (point.x === x && point.y === y) break;
          remaining -= step;
        }
      } else if (trip) {
        while (trip.path.length) {
          const p = trip.path[0], d = distance(point, p);
          if (d > EPS) turn(p.x - point.x, p.y - point.y);
          if (d > remaining + EPS) {
            point.x += (p.x - point.x) * remaining / d;
            point.y += (p.y - point.y) * remaining / d;
            break;
          }
          point = { ...trip.path.shift() };
          remaining = Math.max(0, remaining - d);
        }
        if (!trip.path.length) {
          face = trip.direction || face;
          arrival = trip.onArrival;
          trip = null;
        }
      }
      const moved = distance(before, point) > EPS;
      walking = moved && !!(dx || dy || trip);
      phase = walking ? (phase + dt / CYCLE) % 1 : 0;
      if (moved || face !== before.face || walking !== before.walking) emit();
      arrival?.();
    }

    return { reset, go, update, stop, pose };
  };
})();
