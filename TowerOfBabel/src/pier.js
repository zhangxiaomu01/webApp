(() => {
  'use strict'
  const $ = id => document.getElementById(id)
  const audio = window.manorSound
  const E = window.Encounter
  const key = 'babel.pier.prototype.1'
  const fit = () => $('game').style.setProperty('--scale', Math.min(innerWidth/1440,innerHeight/880))
  fit()
  addEventListener('resize',fit)
  let state = E.create(), muted = false, pending = false, storage = true
  try {
    const old = JSON.parse(localStorage.getItem(key))
    if(old && ['pier','fight','down','escaped','safe','won'].includes(old.phase) && Array.isArray(old.log)) state = old
  } catch { storage = false }

  function save(){
    try { localStorage.setItem(key, JSON.stringify(state)) }
    catch { storage = false }
  }
  function choice(id, label, hint, disabled=false, main=false){
    const el = document.createElement('button')
    el.id = id
    el.disabled = disabled
    el.classList.toggle('key',main)
    const num = document.createElement('em')
    num.textContent = $('choices').childElementCount+1
    const name = document.createElement('span')
    name.textContent = label
    const note = document.createElement('small')
    note.textContent = hint
    name.append(note)
    el.append(num,name)
    el.onclick = () => play(id)
    $('choices').append(el)
  }
  function text(label,title,story,foot=''){
    $('eyebrow').textContent = label
    $('title').textContent = title
    $('story').textContent = story
    $('outcome').textContent = foot
    $('outcome').className = ''
    if(state.roll){
      const r = state.roll
      $('outcome').textContent = 'D100　' + r.value + '　／　目标 ' + r.target + '　·　' + r.grade
      if(r.grade.endsWith('失败')) $('outcome').className = 'bad'
    }
  }
  function render(){
    const s = state, fight = s.phase === 'fight'
    const end = !fight && s.phase !== 'pier'
    $('game').className = s.phase
    $('tao').hidden = fight
    $('ghost').hidden = !fight
    $('hp').textContent = s.hp+' / 10'
    $('health').value = s.hp
    $('san').textContent = s.san+' / 60'
    $('mind').value = s.san
    $('choices').replaceChildren()
    $('threat').textContent = ''
    if(end) {
      const done = {
        won:['铁链沉了下去','滴水的渡工散成一摊水。账袋里有三个人的签名，最下面却多出一枚湿手印。'],
        safe:['账袋回到了岸上', (s.last==='hook'?'老陶压住钩柄，你把账袋拉到岸边。':'水下亮起一排船窗。你踩着倒影中的旧桥桩，绕过了铁链。')+'三个人都在岸上，桥板又响了两声。'],
        down:['灯火重新亮起来','老陶把你拖上岸。那本账还在桥上，庄园书房的抄本或许能帮上忙。'],
        escaped:['退回值班房','老陶在门里数了四遍人头，才肯把门闩插上。你还可以回庄园书房查抄本。']
      }[s.phase]
      text('浮桥遭遇结束',...done,'本次记录已保留　·　可重新选择')
      $('threat').textContent = s.phase==='safe'||s.phase==='won'?'取得交班账袋':'线索保留　·　庄园抄本'
      choice('again','再试一次','重置这场遭遇',false,true)
      choice('recap','翻阅记录','查看每次掷骰和后果')
      return
    }
    if(!fight) {
      if(s.last==='talk'){
        text('渡工　／　老陶','“咱仨都停一步。”','“妮尔，埃文，陶。三个。”三个人站定。桥上那双靴子又走了两步。“账袋掉在铁链底下了，拿我这根长钩去。”','借到长钩　·　木柄上烙着桦村木匠的名字')
      }else if(s.tried){
        text('灵感检定　／　水中倒影','有人喊了你的小名','水里那张脸比你年轻二十岁。你退回灯下，铁链仍压着交班账袋。')
      }else{
        text('调查　／　交班账袋','第四双靴子','老陶刚点完名。今晚只有三人当班，桥上却响起第四双靴子的脚步。交班账袋掉在了铁链底下。','选择行动　·　点击或按数字键')
      }
      if(s.hasHook) choice('hook','用长钩取回账袋','留在岸上　·　无需掷骰',false,true)
      else choice('talk','和老陶说话','听他再点一次名',false,true)
      choice('insight','凝视水面',s.tried?'已尝试　·　无法重掷':'灵感 45　·　失败损失理智',s.tried)
      choice('approach','踏上浮桥','靠近铁链　·　可能遇袭')
      choice('retreat','暂时离开','回庄园查抄本')
      return
    }
    $('threat').textContent = '溺影　'+s.foe+' / 5　　下步　'+E.intent(s)
    const result = s.lines.filter(x=>!x.includes('D100')).join('')
    const title = {approach:'桥下爬出一道影子',bat:'挥动球棒',shoot:'手枪射击',dodge:'侧身闪避',bandage:'包扎伤口',letter:'读一封家书'}[s.last]
    text('交锋　／　第 '+s.round+' 回合'+(s.bonus?'　·　下次攻击 +20':''),title,
      s.last==='approach'?'老陶在背后喊你退回来。一个浑身滴水的渡工挡住去路，举起铁链朝你扑来。':result||'攻击落空。',
      '掷出 1 大成功，100 大失败　·　J 查看记录')
    choice('bat','挥动球棒','斗殴 '+(65+s.bonus)+'　·　伤害 2',false,true)
    choice('shoot','手枪射击','射击 '+(35+s.bonus)+'　·　伤害 4　·　余 '+s.ammo+' 发',!s.ammo)
    choice('dodge','闪避','闪避 55　·　成功后攻击 +20')
    choice('bandage','绷带 × '+s.bandage,'生命 +'+Math.min(3,10-s.hp)+'　·　消耗一回合',!s.bandage||s.hp===10)
    choice('letter','家书 × '+s.letter,'理智 +'+Math.min(5,60-s.san)+'　·　消耗一回合',!s.letter||s.san===60)
    choice('flee','逃回岸上','放弃账袋　·　安全离开')
  }
  function play(id){
    if(pending) return
    audio.enable()
    audio.outside(true)
    if(id==='recap') return modal(false)
    const prev = state
    let next
    if(id==='again') next = E.create()
    else if(id==='talk') next = {...prev,hasHook:true,roll:null,log:[...prev.log,'三人站定，第四双靴子又走了两步。老陶借出长钩。']}
    else next = E.act(prev,id)
    if(next===prev) return
    state = {...next,last:id,lines:next.log.slice(prev.log.length)}
    save()
    render()
    pending = true
    setTimeout(()=>pending=false,320)
    if(id==='talk'||id==='approach') audio.knock()
    else if(id==='insight'||state.phase==='won') audio.bell(true)
    else if(id==='bat'||id==='shoot') audio.scratch()
    else audio.click()
    if(matchMedia('(prefers-reduced-motion: reduce)').matches) return
    if(state.roll) $('outcome').animate([{opacity:.1,translate:'0 6px'},{opacity:1,translate:'0 0'}],350)
    if(state.foe<prev.foe && state.phase==='fight') $('ghost').animate([{translate:'20px',filter:'brightness(2)'},{translate:'0',filter:'none'}],350)
    if(state.hp<prev.hp) $('eli').animate([{translate:'-15px',filter:'sepia(1)'},{translate:'0',filter:'none'}],300)
    if(state.san<prev.san) $('lake').animate([{filter:'grayscale(1)'},{filter:'grayscale(0)'}],670)
  }
  function modal(reset){
    $('modalTitle').textContent = reset?'重新开始浮桥遭遇？':'伊莱的记录'
    $('confirm').hidden = !reset
    $('entries').replaceChildren()
    const lines = reset?['将清空本次遭遇记录。《第二声钟》的进度会保留。']:[
      '斗殴 50 ＋ 球棒 15　／　射击 35　／　闪避 55　／　灵感 45',
      'D100 不超过目标即成功。1 大成功，100 大失败。攻击大成功伤害翻倍，战斗大失败另失去 1 点生命。',
      '闪避成功可避开本轮攻击，下次攻击检定加 20，不叠加。物品占用一回合。生命或理智耗尽会失去行动能力。',
      storage?'本次遭遇独立保存在当前浏览器。':'存档不可用，进度仅保留在当前页面。',
      ...state.log]
    lines.forEach(str=>{
      const item = document.createElement('div')
      item.textContent = str
      $('entries').append(item)
    })
    $('modal').showModal()
    $('entries').scrollTop=0
    $('back').focus()
  }
  $('history').onclick=()=>modal(false)
  $('restart').onclick=()=>modal(true)
  $('confirm').onclick=()=>{ $('modal').close(); pending=false;play('again') }
  $('back').onclick=()=>$('modal').close()
  $('mute').onclick=()=>{
    muted=!muted
    audio.mute(muted)
    $('waves').setAttribute('d',muted?'M22 12L30 20M22 20L30 12':'M21 12Q25 16 21 20M25 8Q33 16 25 24')
    $('mute').setAttribute('aria-label',muted?'开启音效':'关闭音效')
  }
  addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||e.repeat)return
    const k = e.key.toLowerCase()
    if($('modal').open){ if(k==='j') $('modal').close(); return }
    if(k==='j')modal(false)
    if(k==='m')$('mute').click()
    if(/^[1-6]$/.test(k))$('choices').children[Number(k)-1]?.click()
  })
  render()
})()
