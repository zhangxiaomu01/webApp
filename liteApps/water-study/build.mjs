import { build } from 'vite'
import { writeFileSync } from 'node:fs'

// Inject only in memory. Both materials use the same reflection, weather, and mesh.
const result = await build({
  mode: 'study',
  base: './',
  plugins: [
    {
      name: 'water-study',
      enforce: 'pre',
      transform(source, id) {
        function replace(hook, code) {
          if (source.split(hook).length !== 2) throw Error('Water study hook changed: ' + hook)
          source = source.replace(hook, () => code)
        }
        // Both sides of A/B use the production resolution and quality budget.
        if (id.endsWith('/src/cameras.ts')) {
          replace(
            '  select(1)\n  canvas.addEventListener',
            `
  const wakeView=document.getElementById('tail-view')!
  let fromRear=false
  function showWake(rear:boolean){
    fromRear=rear
    select(1)
    const s=adjust()
    if(rear)camera.position.set(-39*s,10.8*s,14*s)
    else camera.position.set(22*s,12*s,29*s)
    controls.target.set(rear?-9:2,1.35,0)
    controls.update()
    wakeView.textContent=rear?'看车头':'看车尾'
    wakeView.title=rear?'从斜前方观察起波':'从斜后方观察余波'
    notice(rear?'车尾视角  ·  空格暂停观察余波':'车头视角  ·  拖动环绕  ·  R 复位')
  }
  wakeView.onclick=()=>showWake(!fromRear)
  showWake(false)
  canvas.addEventListener`,
          )
          return source
        }
        if (id.endsWith('/src/main.ts')) {
          replace(
            "import.meta.env.MODE === 'study' ? undefined : installWake(sea.ocean, uni).update",
            'study(sea.ocean, uni)',
          )
          return "import { study } from '../water-study/study'\n" + source
        }
      },
    },
  ],
  build: { write: false, assetsInlineLimit: 3500000, chunkSizeWarningLimit: 3800 },
})
const asset = (ext) => result.output.find((a) => a.fileName.endsWith(ext))
const html = asset('.html')
  .source.replace('潮汐列车 · Tidal Railway', '潮汐列车 · 列车尾波')
  .replace(/<script type="module".+?<\/script>/, '')
  .replace(/<link rel="stylesheet".+?>/, () => '<style>' + asset('.css').source + '</style>')
  .replace(
    '</body>',
    () =>
      '<script type="module">' +
      asset('.js').code.replaceAll('</script', '<\\/script') +
      '</script></body>',
  )
if (!html.includes('data:image/png;base64,') || !html.includes('试风') || !html.includes('waveAt('))
  throw Error('Incomplete water study')
writeFileSync('reviews/train-wake.html', html)
