import { build } from 'vite'
import { writeFileSync } from 'node:fs'

// Keep the railway and its regular production build untouched. Only this
// in-memory Vite build includes the comparison panel and cloud shaders.
const result = await build({
  mode: 'study',
  base: './',
  plugins: [
    {
      name: 'cloud-study',
      enforce: 'pre',
      transform(source, id) {
        if (!id.endsWith('/src/sea.ts')) return
        function inject(old, next) {
          if (!source.includes(old)) throw Error('Missing study hook: ' + old)
          source = source.replace(old, () => next)
        }
        inject('const uniforms = {', 'const uniforms = { ...studyControls(),')
        inject('noise + atmosphere', 'noise + studySky(atmosphere)')
        inject('fragmentShader: cloudPass', 'fragmentShader: studyVolume(cloudPass)')
        return (
          "import { studyControls,studySky,studyVolume } from '../cloud-study/study'\n" + source
        )
      },
    },
  ],
  build: { write: false, assetsInlineLimit: 3500000, minify: true, chunkSizeWarningLimit: 3800 },
})
const asset = (ext) => result.output.find((a) => a.fileName.endsWith(ext))
const html = asset('.html')
  .source.replace('<title>潮汐列车 · Tidal Railway</title>', '<title>潮汐列车 · 云景对比</title>')
  .replace(/<script type="module".+?<\/script>/, '')
  .replace(/<link rel="stylesheet".+?>/, () => '<style>' + asset('.css').source + '</style>')
  .replace(
    '</body>',
    () =>
      '<script type="module">' +
      asset('.js').code.replaceAll('</script', '<\\/script') +
      '</script></body>',
  )
if (!html.includes('data:image/png;base64,') || !html.includes('手绘分层'))
  throw Error('Incomplete study')
writeFileSync('reviews/cloud-study.html', html)
