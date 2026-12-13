import './study.css'

export function studyControls() {
  const mode = { value: 1 }
  const panel = document.createElement('nav')
  panel.id = 'cloud-study'
  panel.className = 'pill'
  panel.setAttribute('aria-label', '云景对比')
  const styles = ['手绘分层', '混合云', '原版体积云']
  const options = styles.map((name, i) => {
    const button = document.createElement('button')
    button.textContent = name
    button.title = name + ' · V 切换云景'
    button.onclick = () => select(i)
    panel.append(button)
    return button
  })
  const key = document.createElement('kbd')
  key.textContent = 'V'
  panel.append(key)
  document.querySelector('.brand')!.replaceWith(panel)
  function select(i: number) {
    mode.value = i
    options.forEach((btn, j) => btn.setAttribute('aria-pressed', String(i === j)))
  }
  select(1)
  window.addEventListener('keydown', (e) => {
    if (e.code === 'KeyV' && !e.altKey && !e.ctrlKey && !e.metaKey && !e.repeat)
      select((mode.value + 1) % styles.length)
  })
  return { studyMode: mode }
}

function patch(src: string, marker: string, replacement: string) {
  if (!src.includes(marker)) throw Error('Cloud shader hook changed: ' + marker)
  return src.replace(marker, () => replacement)
}

export function studyVolume(src: string) {
  src = patch(src, 'float rainFront=', 'float rainFront=studyMode==2 ? 1. : ')
  src = patch(src, 'alpha*=mix(.23', 'if(studyMode==1)alpha*=mix(.23')
  const marker = 'vec3 d=normalize(direction);'
  return (
    'uniform int studyMode;\n' +
    patch(
      src,
      marker,
      'if(studyMode==0 && cloudiness<=.535){gl_FragColor=vec4(0.);return;}\n' + marker,
    )
  )
}

export function studySky(src: string) {
  src = patch(src, 'float middle=.42*broken;', 'float middle=studyMode==1 ? .42*broken : .97;')
  src = patch(src, 'float painted=1.-', 'float painted=studyMode==2 ? 0. : 1.-')
  src = patch(
    src,
    'base=paintSky(base,d,h,painted);',
    'base=paintSky(base,d,h,painted);vec3 paintedBase=base;if(studyMode==0 && painted==1.)return base;',
  )
  const marker = 'return mix(base,vec3(.68,.78,.84)'
  return (
    'uniform int studyMode;\n' +
    patch(src, marker, 'if(studyMode==0)base=mix(base,paintedBase,painted);\n' + marker)
  )
}
