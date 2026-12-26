import { createServer } from 'vite'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { RepeatWrapping } from 'three'

const reference = readFileSync('reviews/14-swell.html')
assert.equal(
  createHash('sha256').update(reference).digest('hex'),
  'b29d9e639575c1d8859ad00d7cf57b9651652905d5d6e2ce93f3a37385d64f0c',
)
const page = readFileSync('reviews/train-wake.html', 'utf8')
assert(
  page.includes('data:image/png;base64,') &&
    page.includes('waveAt(') &&
    page.includes('float independent='),
)
assert(!/<script[^>]* src=|<link[^>]*stylesheet/.test(page))
const server = await createServer({
  server: { middlewareMode: true, hmr: false },
  optimizeDeps: { noDiscovery: true, include: [] },
  appType: 'custom',
})
try {
  const { createWake } = await server.ssrLoadModule('/water-study/wake.ts')
  const trail = createWake()
  const { data: map, width: columns, height: rows } = trail.texture.image
  function profile(x) {
    const col = Math.floor((x * trail.transform.x + trail.transform.z) * columns)
    return Array.from({ length: rows - 2 }, (_, j) => map[((j + 1) * columns + col) * 4 + 2] - 128)
  }
  const peak = (x) => Math.max(...profile(x))
  const crest = (x) => profile(x).findLastIndex((h) => h > peak(x) * 0.5)
  for (const speed of [7, 3.5, 10.5]) {
    const probes = [13, 7, 0, -7, -13]
    assert(
      probes.every((x) => peak(x) === 0),
      'No wake before the train starts',
    )
    const arrival = probes.map(() => -1)
    for (let frame = 0; frame < 60 * 14; frame++) {
      trail.update(1 / 60, speed / 60)
      if (frame === 14) assert(peak(13) > 15 && peak(0) === 0 && peak(-13) === 0)
      if (frame % 6 === 0)
        probes.forEach((x, i) => {
          if (arrival[i] < 0 && peak(x) > 5) arrival[i] = (frame + 1) / 60
        })
    }
    console.log(
      speed,
      'm/s, first wave at nose through tail (s)',
      arrival.map((t) => t.toFixed(2)),
    )
    assert(arrival.every((t, i) => t >= 0 && (i === 0 || t > arrival[i - 1])))
    assert(peak(16) === 0 && crest(13) < crest(7) && crest(7) < crest(0))
    if (speed === 7) {
      // At cruising speed the two lobes straddle the undisturbed travel ray.
      // Keep some secondary ripples, but avoid two equally strong tracks.
      for (const x of [-7, -13, -24]) {
        const heights = profile(x)
        const split = Math.round(((13.86 - x) * 1.82) / Math.sqrt(speed ** 2 - 1.82 ** 2) / 0.16)
        const ratio = Math.max(...heights.slice(0, split)) / Math.max(...heights.slice(split))
        assert(ratio > 0.2 && ratio < 0.8, 'Secondary wake should be softer at x=' + x)
      }
    }
    const before = crest(7)
    for (let i = 0; i < 60; i++) trail.update(1 / 60, 0)
    const shift = crest(7) - before
    assert(shift >= 8 && shift <= 15, 'Outward crest should continue after stopping')
    for (let i = 0; i < 30; i++) trail.update(0.5, 0)
    assert(peak(-15) === 0 && peak(-30) === 0)
  }
  trail.texture.dispose()
  console.log('Wake propagation, decay, restart and three train speeds OK')
  const { surfaceTexture } = await server.ssrLoadModule('/water-study/texture.ts')
  const tex = surfaceTexture()
  const { data, width: n } = tex.image
  assert(tex.wrapS === RepeatWrapping && tex.wrapT === RepeatWrapping && tex.generateMipmaps)
  // Test both axes of the repeat boundary against the interior differences.
  for (let ch = 0; ch < 4; ch++) {
    const pixel = (x, y) => data[4 * ((y % n) * n + (x % n)) + ch]
    for (const dir of [0, 1]) {
      let all = 0,
        edge = 0
      for (let y = 0; y < n; y++)
        for (let x = 0; x < n; x++) {
          const jump = Math.abs(pixel(x, y) - pixel(x + dir, y + 1 - dir))
          all += jump
          if ((dir ? x : y) === n - 1) edge += jump
        }
      assert(all > 0 && (edge * n) / all < 1.65)
    }
  }
  tex.dispose()
  console.log('Reference unchanged, offline assets embedded, normal field repeat edges OK')
} finally {
  await server.close()
}
