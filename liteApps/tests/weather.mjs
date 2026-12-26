import { createServer } from 'vite'
import assert from 'node:assert/strict'

const server = await createServer({
  optimizeDeps: { noDiscovery: true, include: [] },
  server: { middlewareMode: true, hmr: false },
  appType: 'custom',
})
try {
  // A stationary buoy should see both lower and higher waves, even before
  // local gusts and moving energy envelopes are applied in the shader.
  const { bands } = await server.ssrLoadModule('/src/waves.ts')
  const components = bands.flat()
  for (const w of components) {
    assert(Math.abs(w.rate ** 2 - 9.81 * Math.hypot(w.x, w.z)) < 1e-6)
  }
  const quantile = (samples, q) =>
    [...samples].sort((a, b) => a - b)[Math.floor(samples.length * q)]
  for (const [x, z] of [
    [0, 8],
    [27, -22],
    [170, 39],
  ]) {
    const periods = [],
      heights = []
    let last,
      previous = 0,
      low = 0,
      high = 0
    for (let frame = 0; frame < 120 * 60; frame++) {
      const t = frame / 60
      const h = components.reduce(
        (sum, w) => sum + w.amp * Math.sin(w.x * x + w.z * z + w.rate * t + w.phase),
        0,
      )
      if (previous < 0 && h >= 0) {
        if (last !== undefined) {
          periods.push(t - last)
          heights.push(high - low)
        }
        last = t
        low = high = 0
      }
      low = Math.min(low, h)
      high = Math.max(high, h)
      previous = h
    }
    const range = (values) => [quantile(values, 0.1), quantile(values, 0.9)]
    const [short, long] = range(periods)
    const [small, large] = range(heights)
    assert(periods.length > 25 && long > short * 1.3 && large > small * 2)
    console.log(
      'Buoy',
      x,
      z,
      '10–90% period (s), height (m)',
      ...[short, long, small, large].map((v) => v.toFixed(2)),
    )
  }
  const { towerField, billowField } = await server.ssrLoadModule('/src/towers.ts')
  const { RepeatWrapping } = await import('three')
  const cells = billowField()
  for (const wrap of [cells.wrapS, cells.wrapT, cells.wrapR]) assert.equal(wrap, RepeatWrapping)
  assert(cells.image.data.some((v) => v > 248))
  assert(cells.image.data.some((v) => v < 16))
  cells.dispose()
  const towers = towerField()
  const { width, height, depth, data } = towers.image
  assert.equal(towers.wrapS, RepeatWrapping)
  assert.equal(data.length, width * height * depth)
  // Check that the horizon surrounds the camera but leaves real openings.
  const skyline = new Uint8Array(width)
  const cloudBase = new Uint8Array(width).fill(height)
  for (let index = 0; index < data.length; index++) {
    if (data[index] < 32) continue
    const row = Math.floor(index / width) % height
    const x = index % width
    skyline[x] = Math.max(skyline[x], row)
    cloudBase[x] = Math.min(cloudBase[x], row)
  }
  assert(Math.max(...skyline) < height - 1)
  for (let i = 0; i < 4; i++) {
    const quadrant = skyline.subarray((i * width) / 4, ((i + 1) * width) / 4)
    assert(Math.max(...quadrant) > height * 0.35)
    assert(Math.min(...quadrant) < height * 0.12)
    assert(quadrant.includes(0), 'Each quadrant needs some completely open sky')
  }
  // Some banks hang clear of the horizon while others sit low over the water.
  const occupied = cloudBase.filter((row) => row < height)
  assert(Math.max(...occupied) - Math.min(...occupied) > 0.12 * height)
  towers.dispose()
  console.log('Cloud tower field and open sky in all four quadrants OK')
  const { weather } = await server.ssrLoadModule('/src/weather.ts')
  const mock = () => ({
    hidden: true,
    children: [],
    setAttribute(k, v) {
      this[k] = v
    },
    querySelector() {
      return this
    },
    append(node) {
      this.children.push(node)
    },
    click() {
      this.onclick()
    },
  })
  const els = {}
  globalThis.document = {
    createElement: mock,
    getElementById: (id) => (els[id] ??= mock()),
    addEventListener() {},
  }
  globalThis.window = { addEventListener() {} }
  const tick = weather(),
    seen = []
  els['weather-cycle'].click()
  let prev = tick(0).cover
  for (let i = 0; i < 320 * 60; i++) {
    const w = tick(1 / 60)
    assert(Math.abs(w.cover - prev) < 0.011)
    prev = w.cover
    assert(Object.values(w).every(Number.isFinite))
    if (i % 2700 === 240) seen.push(els.wind.textContent)
  }
  assert.deepEqual(seen, [
    '少云 · 微风',
    '多云 · 微风',
    '小雨 · 微风',
    '暴雨 · 大风',
    '小雨 · 大风',
    '多云 · 微风',
    '无云 · 无风',
    '少云 · 微风',
  ])
  assert.equal(els.skies.children.length, 5)
  let combos = 0
  for (const a of els.skies.children)
    for (const b of els.winds.children) {
      a.click()
      b.click()
      let result
      for (let i = 0; i < 900; i++) result = tick(1 / 60)
      assert(result.rain > 0.2 === a.textContent.includes('雨'))
      assert(result.swell > 0.9 === (b.textContent === '大风'))
      assert.equal(result.cover === 0, a.textContent === '无云')
      combos++
    }
  els.skies.children[0].click()
  for (let i = 0; i < 18; i++) tick(0.5)
  assert.equal(tick(0).cover, 0)
  els.skies.children[1].click()
  for (let i = 0; i < 240; i++) tick(1 / 240)
  assert(tick(0).cover > 0.1)
  els.winds.children[0].click()
  for (let i = 0; i < 4 * 60; i++) tick(1 / 60)
  assert(tick(0).swell > 0.2 && tick(0).wind < 0.02)
  for (let i = 0; i < 14 * 60; i++) tick(1 / 60)
  assert(tick(0).swell < 0.01)
  // The lakeside panel works without train-specific controls. Paused changes
  // update the image without advancing the wind, rainfall or day clocks.
  const previousGet = document.getElementById
  document.getElementById = (id) => (id === 'destinations' ? null : previousGet(id))
  els.wind.click()
  assert.equal(els.weather.hidden, false)
  const { time, clock } = tick(0)
  els.skies.children[4].click()
  els.winds.children[2].click()
  const storm = tick(0, true)
  assert.equal(storm.time, time)
  assert.equal(storm.clock, clock)
  assert.equal(storm.rain, 1)
  assert.equal(storm.swell, 1)
  els.skies.children[0].click()
  assert.equal(tick(0, true).rain, 0)
  assert.equal(tick(0).cover, 0)
  console.log(combos, 'manual combinations, 315s cycle and slow/fast transitions OK')
} finally {
  await server.close()
}
