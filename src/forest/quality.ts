// Bound the total pixel count, including on portrait and ultrawide displays.
export function renderScale(
  w: number,
  h: number,
  dpr: number,
  preview: boolean,
  quality: number,
  locked: boolean,
) {
  if (preview) return Math.min(dpr, 1600 / w, 1200 / h) * 0.75
  const budget = locked ? 3840 * 2160 : 2560 * 1440
  const ratio = locked ? Math.max(dpr * 1.25, 1.75) : Math.max(1.5, dpr)
  return (
    Math.min(ratio, Math.sqrt(budget / (w * h)), 4096 / Math.max(w, h)) * (locked ? 1 : quality)
  )
}

// One slow window lowers the load. Wait for sustained headroom before
// stepping back up to avoid oscillating between resolutions.
export class AutoQuality {
  private readonly levels = [1, 0.86, 0.73, 0.62, 0.53]
  private level = 0
  private stable = 0

  get scale() {
    return this.levels[this.level]
  }

  resetSamples() {
    this.stable = 0
  }

  sample(fps: number) {
    this.stable = fps >= 46 ? this.stable + 1 : 0
    if (fps < 26 && this.level < this.levels.length - 1) this.level++
    else if (this.stable >= 3 && this.level > 0) this.level--
    else return false
    this.resetSamples()
    return true
  }
}
