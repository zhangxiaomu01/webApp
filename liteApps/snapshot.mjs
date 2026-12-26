import { mkdirSync, writeFileSync } from 'node:fs'
import { build } from 'vite'

// Inline each entry separately. Relative page links keep working over file://.
async function standalone(mode) {
  const { output } = await build({
    mode,
    base: './',
    build: {
      write: false,
      assetsInlineLimit: 3500000,
      chunkSizeWarningLimit: 3800,
      rollupOptions: { output: { inlineDynamicImports: true } },
    },
  })
  const asset = (ext) => output.find((a) => a.fileName.endsWith(ext))
  const js = asset('.js').code
  const css = asset('.css').source
  const html = asset('.html')
    .source.replace(/<script type="module".+?<\/script>/, '')
    .replace(/<link rel="stylesheet".+?>/, () => '<style>' + css + '</style>')
    .replaceAll('href="./"', 'href="./index.html"')
    .replace(
      '</body>',
      () => '<script type="module">' + js.replaceAll('</script', '<\\/script') + '</script></body>',
    )
  if (
    (!['forest', 'lake'].includes(mode) && !js.includes('data:image/png;base64,')) ||
    (['forest', 'launcher'].includes(mode) && !js.includes(';base64,Z2xURg')) ||
    output.filter((a) => a.type === 'chunk').length !== 1 ||
    /<script[^>]* src=|<link[^>]*stylesheet/.test(html)
  )
    throw Error('Incomplete offline build')
  return html
}
const name = process.argv[2]
if (name === '--home') {
  const directory = 'reviews/roamscapes'
  mkdirSync(directory, { recursive: true })
  const home = await standalone('launcher')
  const train = await standalone('offline')
  const forest = await standalone('forest')
  const lake = await standalone('lake')
  writeFileSync(directory + '/lake.html', lake)
  writeFileSync(directory + '/forest.html', forest)
  writeFileSync(directory + '/train.html', train)
  writeFileSync(directory + '/index.html', home)
} else {
  if (!name || !/^[a-z0-9-]+$/.test(name)) throw Error('Use a snapshot name')
  writeFileSync('reviews/' + name + '.html', await standalone('snapshot'))
}
