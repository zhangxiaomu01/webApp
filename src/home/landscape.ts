// Draw the distant scenery once at display resolution, animate the water and sky separately.
export function landscape(canvas: HTMLCanvasElement, night: boolean, tile = false) {
  const c = canvas.getContext('2d')!
  let frame = (_t: number) => {}
  function resize() {
    const W = (canvas.width = tile
      ? 420
      : Math.min(2200, Math.ceil(canvas.clientWidth * devicePixelRatio)))
    const H = (canvas.height = tile
      ? 240
      : Math.min(1650, Math.ceil(canvas.clientHeight * devicePixelRatio)))
    const scale = H / 900,
      w = W / scale,
      compact = w <= 900
    const horizon = compact ? 625 : 550
    const x = w * (tile ? 0.59 : compact ? 0.64 : 0.707),
      y = night ? (compact ? 335 : 270) : horizon - 97
    const sky = document.createElement('canvas')
    sky.width = W
    sky.height = H
    const g = sky.getContext('2d')!
    g.scale(scale, scale)
    let seed = 18373
    const rand = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296
    const gradient = (stops: string[], a = 0, b = horizon) => {
      const col = g.createLinearGradient(0, a, 0, b)
      stops.forEach((s, i) => col.addColorStop(i / (stops.length - 1), s))
      return col
    }
    g.fillStyle = gradient(
      night
        ? ['#080d30', '#1b2460', '#3d5499', '#7ea4c8', '#efbdd3']
        : ['#535195', '#aa6394', '#ed7c7c', '#ffa765', '#ffdf90'],
    )
    g.fillRect(0, 0, w, horizon)
    const light = (cx: number, cy: number, r: number, col: string) => {
      const glow = g.createRadialGradient(cx, cy, 0, cx, cy, r)
      glow.addColorStop(0, col)
      glow.addColorStop(1, col.slice(0, 7) + '00')
      g.fillStyle = glow
      g.fillRect(cx - r, cy - r, 2 * r, 2 * r)
    }
    if (night) {
      for (let i = 0; i < 5400; i++) {
        const u = rand() * w,
          v = rand() * horizon
        const band = Math.exp(-(((u - x + 0.7 * y - 0.7 * v + 230) / 140) ** 2))
        if (rand() > 0.28 + band * 0.7) continue
        if (i % 6 === 0) light(u, v, rand() * 80, '#aca6fa0c')
        g.fillStyle = 'rgba(230,247,255,' + rand() ** 2 + ')'
        const size = 0.35 + rand() ** 5 * 1.65
        g.fillRect(u, v, size, size)
      }
    } else {
      for (let i = 0; i < 110; i++) {
        const u = rand() * w,
          v = 60 + rand() * 405,
          r = rand() * 145
        g.fillStyle = i % 2 ? '#70396417' : '#ffedab1b'
        for (let j = 0; j < 12; j++) {
          g.beginPath()
          g.ellipse(
            u + rand() * r,
            v + rand() * r * 0.08,
            r * rand() + 1,
            rand() * r * 0.065 + 0.6,
            -0.05,
            0,
            7,
          )
          g.fill()
        }
      }
    }
    light(x, y, night ? 320 : 600, night ? '#89dfff99' : '#ffcb48cf')
    light(x, y, night ? 135 : 230, night ? '#d7eeff85' : '#ffec93e0')
    g.beginPath()
    g.arc(x, y, night ? 60 : 78, 0, 7)
    g.fillStyle = night ? '#e5f6ff' : '#fffbcd'
    g.fill()
    if (night) {
      g.save()
      g.clip()
      for (let i = 0; i < 75; i++)
        light(x + rand() * 120 - 60, y + rand() * 120 - 60, rand() * 23, '#9ebfdf55')
      g.restore()
    }
    // Layered jagged ridgelines with a valley below the moon.
    function ridge(index: number, col: string, base: number, amp: number, trees = false) {
      const phase = rand() * 15
      const height = (u: number) => {
        const k = u / 160 + phase
        const rough =
          Math.sin(k * 0.92) * 0.46 +
          Math.sin(3 * k) * 0.13 +
          Math.sin(8 * k) * 0.065 +
          Math.sin(k * 22) * 0.021 +
          rand() * 0.023
        return base - amp * (rough + Math.min(1, Math.abs(u - x) / 520))
      }
      g.fillStyle = col
      g.beginPath()
      g.moveTo(0, 900)
      for (let u = 0; u < w + 3; u += 2) g.lineTo(u, height(u))
      g.lineTo(w, 900)
      g.fill()
      if (trees)
        for (let u = 0; u < w; u += 2 + rand() * 8) {
          const v = height(u),
            h = (12 + rand() ** 3 * 93) * index
          g.fillRect(u, v - h, 1, h + 9)
          for (let j = 1; j <= 9; j++) {
            const z = v - h + j * h * 0.085,
              r = h * 0.014 * j
            g.beginPath()
            g.moveTo(u - r, z + h * 0.13)
            g.lineTo(u, z - h * 0.12)
            g.lineTo(u + r, z + h * 0.13)
            g.lineTo(u, z + h * 0.08)
            g.fill()
          }
        }
    }
    if (night) {
      ridge(0, '#7774a6', horizon - 32, 151)
      ridge(0, '#474a81', horizon - 27, 112)
      ridge(0, '#212e5c', horizon - 5, 73)
    } else {
      ridge(0, '#c16b68', horizon + 20, 66)
      ridge(0, '#8c5361', horizon + 35, 62)
    }
    g.fillStyle = gradient(
      night ? ['#7796cb', '#284278', '#111f48'] : ['#ffb966', '#cd6263', '#5d4574', '#302d56'],
      horizon,
      900,
    )
    g.fillRect(0, horizon, w, 900 - horizon)
    for (let i = 0; i < 6200; i++) {
      const depth = rand()
      g.fillStyle = i % 2 ? '#ffffff18' : '#20103e1f'
      g.fillRect(
        rand() * w,
        horizon + 350 * depth,
        rand() * 45 * (depth + 0.2),
        rand() * (1 + 2 * depth),
      )
    }
    if (!night) {
      // A little headland, with an illuminated lantern and a keeper's cottage.
      const bx = Math.min(w - 48, x + Math.min(w * 0.15, 242)),
        by = horizon + 12
      g.save()
      g.translate(bx, by)
      g.fillStyle = '#4e374f'
      g.beginPath()
      g.moveTo(-152, 0)
      g.lineTo(-93, -10)
      g.lineTo(-79, -21)
      g.lineTo(-28, -32)
      g.lineTo(52, -34)
      g.lineTo(98, -19)
      g.lineTo(171, 0)
      g.fill()
      g.fillRect(22, -51, 57, 24)
      g.beginPath()
      g.moveTo(15, -51)
      g.lineTo(40, -67)
      g.lineTo(69, -67)
      g.lineTo(84, -51)
      g.fill()
      g.fillStyle = '#ffdb85'
      g.fillRect(56, -46, 7, 10)
      g.fillStyle = '#553a50'
      g.beginPath()
      g.moveTo(-23, -27)
      g.lineTo(-13, -151)
      g.lineTo(14, -151)
      g.lineTo(24, -27)
      g.fill()
      g.fillStyle = '#ffba78'
      g.beginPath()
      g.moveTo(-23, -31)
      g.lineTo(-13, -151)
      g.lineTo(-7, -151)
      g.lineTo(-9, -31)
      g.fill()
      g.fillStyle = '#43354b'
      g.fillRect(-20, -153, 40, 6)
      g.fillRect(-14, -178, 28, 26)
      g.beginPath()
      g.moveTo(-20, -176)
      g.lineTo(0, -189)
      g.lineTo(20, -176)
      g.fill()
      g.fillRect(-1, -199, 2, 14)
      g.fillStyle = '#fff5ae'
      g.fillRect(-11, -172, 21, 16)
      light(0, -163, 42, '#ffbc41bb')
      g.restore()
    }
    const shore = document.createElement('canvas')
    shore.width = W
    shore.height = H
    if (night) {
      // Save the foreground separately so the reflected light stays behind the trees.
      const l = shore.getContext('2d')!
      l.drawImage(sky, 0, 0)
      g.clearRect(0, 0, w, 900)
      ridge(0.5, '#132649', 792, 103, true)
      ridge(1, '#091634', 885, 154, true)
      const fg = document.createElement('canvas')
      fg.width = W
      fg.height = H
      fg.getContext('2d')!.drawImage(sky, 0, 0)
      g.drawImage(shore, 0, 0, w, 900)
      l.clearRect(0, 0, W, H)
      l.drawImage(fg, 0, 0)
    }
    const glints = Array.from({ length: 840 }, () => ({
      d: rand(),
      a: rand() - rand(),
      b: rand() * 6,
      f: rand() * 2 + 1,
    }))
    c.setTransform(scale, 0, 0, scale, 0, 0)
    frame = (t) => {
      c.drawImage(sky, 0, 0, w, 900)
      c.fillStyle = night ? '#d8ecff' : '#fffbb8'
      for (const { a, b, d, f } of glints) {
        const offset = a * (50 + 135 * d)
        c.globalAlpha = (0.51 + 0.49 * Math.sin(b + t * f)) * (1 - Math.abs(a)) * (1 - d * 0.9)
        c.fillRect(
          x + offset + Math.sin(t * f + b) * 7,
          horizon + 350 * d * d,
          3 + f * (3 + d * 7),
          1 + d * 2,
        )
      }
      c.globalAlpha = 1
      if (night) {
        c.drawImage(shore, 0, 0, w, 900)
        const k = (t + 1) % 9
        if (k < 1.65) {
          c.globalAlpha = Math.sin((k / 1.65) * Math.PI)
          const mx = x - 15 - 289 * k,
            my = 40 + 143 * k
          const line = c.createLinearGradient(mx, my, mx + 154, my - 76)
          line.addColorStop(0, '#fff')
          line.addColorStop(1, '#ffffff00')
          c.strokeStyle = line
          c.lineWidth = 2
          c.beginPath()
          c.moveTo(mx, my)
          c.lineTo(mx + 154, my - 76)
          c.stroke()
        }
      } else {
        c.strokeStyle = '#613750'
        c.lineWidth = 2
        for (let i = 0; i < 6; i++) {
          const u = x - 150 + Math.sin(t * 0.1) * 105 - i * 26,
            v = y - 118 + Math.sin(i * 5) * 24
          const flap = 5 + 4 * Math.sin(t * 2.6 + i)
          c.beginPath()
          c.moveTo(u - 10, v - flap)
          c.quadraticCurveTo(u - 3, v - 4, u, v)
          c.quadraticCurveTo(u + 4, v - 5, u + 10, v - flap)
          c.stroke()
        }
      }
      c.globalAlpha = 1
    }
    frame(0)
  }
  resize()
  if (!tile) window.addEventListener('resize', resize)
  return (t: number) => frame(t)
}
