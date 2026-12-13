import { defineConfig } from 'vite'
import { readFileSync } from 'node:fs'

const license = readFileSync('node_modules/three/LICENSE', 'utf8')
export default defineConfig(({ mode }) => ({
  build: {
    rollupOptions: {
      input:
        mode === 'forest' || mode === 'lake'
          ? mode + '.html'
          : mode === 'launcher'
            ? 'index.html'
            : ['study', 'snapshot', 'offline'].includes(mode)
              ? 'train.html'
              : ['index.html', 'train.html', 'forest.html', 'lake.html'],
    },
  },
  plugins: [
    {
      name: 'three-license',
      transformIndexHtml(html) {
        return html.replace('</head>', '<!--\n' + license + '\n-->\n</head>')
      },
    },
  ],
}))
