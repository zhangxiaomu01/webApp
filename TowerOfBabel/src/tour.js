(() => {
'use strict'
const $=id=>document.getElementById(id)
const {spots,region,scene,sprite}=window.tourPlaces
const cast=window.tourCast
const ids=spots.map(v=>v[0])
const store=window.TourState.create(cast,ids)
const sound=window.manorSound
const times=['周五傍晚','周六清晨','周六暮色']
const phases=['第一响前','第一响后','第二响后']
const mood=['帮助','欺骗','损害']
const outside=['manor','yard','shore','deyaHouse','workshop','reeds','cart','pier']
const keys=new Set()
const noteKey='babel.tour.notes.1'
const notes=new Map()
let scale,now,room,actors=[],mode='',mapArea,near,step=-1,clean=false,muted=false,prevFocus,noticeTimer
try{
  for(const [k,v] of Object.entries(JSON.parse(localStorage.getItem(noteKey)||'{}'))){
    if(typeof v==='string' && ids.some(id=>[0,1,2].some(t=>k===id+'-'+t)))notes.set(k,v)
  }
}catch{}
function fit(){
  scale=Math.min(innerWidth/1600,innerHeight/900)
  $('stage').style.setProperty('--scale',scale)
}
fit()
window.addEventListener('resize',fit)
function el(parent,tag,cls,str){
  const node=document.createElement(tag)
  if(cls)node.className=cls
  if(str!==undefined)node.textContent=str
  parent.append(node)
  return node
}
function btn(parent,str,fn,cls){
  const b=el(parent,'button',cls,str)
  b.onclick=fn
  return b
}
function notice(s){
  clearTimeout(noticeTimer)
  $('notice').textContent=s
  $('notice').hidden=false
  noticeTimer=setTimeout(()=>$('notice').hidden=true,2300)
}
function position(item,x,y){
  Object.assign(item.style,{left:Math.round(x)+'px',top:Math.round(y)+'px',zIndex:String(Math.round(y))})
}
function nearby(p){
  near=actors.filter(a=>Math.hypot(a.x-p.x,a.y-p.y)<154).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0]
  actors.forEach(a=>a.b.classList.toggle('near',a===near))
  const hint=near?'空格　与'+near.p.name+'交谈':('Q / E　切换地点　 ·　 点击地面行走'+(actors.length?'，点人物交谈':'　 ·　 此刻无人'))
  if($('hint').textContent!==hint)$('hint').textContent=hint
}
const walker=window.createWalker({onMove(p){
  const phase=Math.floor(p.phase*4)
  if(p.walking&&phase!==step&&phase%2===0)sound.step()
  step=p.walking?phase:-1
  const face=['down','left','up','right'].indexOf(p.face)
  const offset=p.face==='left'||p.face==='up'?2:0
  sprite($('player').firstChild,p.walking&&phase%2===0?(face%2?'stride':'depth')+(offset+phase/2):'idle'+face,room.h)
  position($('player'),p.x,p.y)
  nearby(p)
}})
function cleanView(value){
  clean=value
  $('stage').classList.toggle('clean',clean)
  if(clean)notice('纯净画面　·　按 H 或点击画面恢复')
  else $('notice').hidden=true
}
function close(){
  $('modal').hidden=true
  $('body').replaceChildren()
  $('hud').inert=false
  $('world').inert=false
  mode=''
  if(prevFocus?.isConnected)prevFocus.focus({preventScroll:true})
}
function open(kind){
  $('notice').hidden=true
  if(clean)cleanView(false)
  if(!mode)prevFocus=document.activeElement
  mode=kind
  keys.clear()
  walker.stop()
  $('modal').className=''
  $('modal').hidden=false
  $('modal').dataset.mode=kind
  $('modal').setAttribute('aria-label',({map:'水库地图',gallery:'地点总览',roster:'人物位置',notes:'巡游笔记',talk:'交谈',options:'巡游选项',reset:'重置'})[kind])
  $('hud').inert=true
  $('world').inert=true
  $('body').replaceChildren()
  $('close').focus({preventScroll:true})
  return $('body')
}
$('modal').onclick=e=>{if(e.target===$('modal'))close()}
$('close').onclick=close
function setPlate(name,target=$('picture')){
  const tile=name.match(/^([a-z]+)(\d)$/)
  const x=tile&&Number(tile[2])%2
  const y=tile&&Number(tile[2])>=2
  const file=tile?'tour/'+tile[1]:'demo/'+name
  // Inset both sides of each atlas seam by a few source pixels.
  target.style.backgroundImage='url("assets/'+file+'.png")'
  target.style.backgroundSize=tile?'202% 202%':'cover'
  target.style.backgroundPosition=tile?(x?'99.5%':'0.5%')+' '+(y?'99.5%':'0.5%'):'center'
}
function enter(id,t,focus){
  if(mode)close()
  keys.clear()
  walker.stop()
  if(t!==undefined)store.setTime(t)
  store.go(id)
  now=store.get()
  room=scene(now.place,now.time)
  $('stage').dataset.time=now.time
  $('stage').dataset.place=id
  $('place').textContent=room.name
  $('region').textContent=region[room.area]+'　/　'+String(ids.indexOf(id)+1).padStart(2,'0')+' · 19'
  $('world').setAttribute('aria-label',region[room.area]+' '+room.name)
  setPlate(room.plate)
  sound.outside(outside.includes(id))
  Array.from($('times').children).forEach((b,i)=>{
    b.classList.toggle('selected',i===now.time)
    b.setAttribute('aria-pressed',i===now.time)
  })
  $('people').replaceChildren()
  actors=store.here().map((p,i)=>{
    const [x,y]=room.positions[i]
    const b=btn($('people'),'',()=>talk(p),'actor npc')
    b.dataset.npc=p.id
    b.setAttribute('aria-label',p.name+' · '+p.work[now.time])
    sprite(el(b,'i'),p.id,Math.round(room.h*(p.id==='pip'?.72:1)))
    const tag=el(b,'span','',p.name)
    el(tag,'small','',p.work[now.time])
    position(b,x,y)
    return {p,x,y,b}
  })
  walker.reset({x:room.spawn[0],y:room.spawn[1],face:'up',rects:room.areas})
  if(focus)talk(focus)
}
function jump(by){enter(ids[(ids.indexOf(now.place)+by+ids.length)%ids.length])}
function changeTime(t){
  const last=mode
  enter(now.place,t)
  if(last==='roster')roster()
  else if(last==='map')atlas(mapArea)
  else if(last==='gallery')gallery()
  else notice(phases[t]+(t===2?'　·　皮普已回家，诊所已疏散':''))
}
times.forEach((s,t)=>{
  const b=btn($('times'),s,()=>changeTime(t))
  b.dataset.time=t
  b.title=phases[t]+' (T 切换)'
})
function talk(p){
  const a=actors.find(v=>v.p===p)
  if(!a)return
  store.meet(p.id)
  now=store.get()
  const box=open('talk')
  $('modal').classList.toggle('left',a.x>=800)
  const top=el(box,'div','row')
  sprite(el(top,'i','mini'),p.id,122)
  const label=el(top,'div')
  el(label,'h2','',p.name)
  el(label,'small','',p.role+'　·　'+p.work[now.time])
  el(box,'p','dialogue','“'+p.lines[now.time]+'”')
  const mem=now.memory[p.id]
  if(mem!==undefined){
    const entry=el(box,'div','memory')
    el(entry,'small','','记得你曾'+p.choices[mem][0])
    el(entry,'p','','“'+p.choices[mem][1]+'”')
  }else if(p.choices.length){
    el(box,'div','sub','可选行动　·　对方会记住你的选择')
    p.choices.forEach(([action],i)=>{
      const choice=btn(box,'',()=>{store.choose(p.id,i);talk(p)},'selection')
      choice.dataset.choice=i
      el(choice,'small','',mood[i])
      choice.append(action)
    })
  }
  const nav=el(box,'div','spread')
  nav.style.marginTop='24px'
  btn(nav,'查看行踪',roster)
  btn(nav,'告辞',close,'active')
}
function atlas(area=room.area){
  mapArea=area
  const box=open('map')
  const map=el(box,'div','atlas')
  const list=el(box,'div','list')
  const pins=[[54,24],[20,54],[46,84],[81,57]]
  region.forEach((title,i)=>{
    const b=btn(map,title,()=>atlas(i),'pin'+(area===i?' active':''))
    b.dataset.region=i
    b.style.left=pins[i][0]+'%'; b.style.top=pins[i][1]+'%'
  })
  el(map,'div','sub','选择区域，再点地点直达')
  btn(map,'全部地点　G',gallery,'allPlaces')
  el(list,'h2','',region[area])
  const summary=el(list,'div','row')
  btn(summary,times[now.time]+' ↻',()=>changeTime((now.time+1)%3),'period')
  el(summary,'small','','已到访 '+now.visited.length+' / 19')
  const grid=el(list,'div','tiles')
  spots.filter(s=>s[2]===area).forEach(([id,name])=>{
    const names=cast.filter(p=>store.find(p.id)===id).map(p=>p.name)
    const b=btn(grid,(now.visited.includes(id)?'◆ ':'◇ ')+name,()=>enter(id),now.place===id?'active':'')
    b.dataset.goto=id
    el(b,'small','',names.join('、')||'此刻无人')
  })
  el(list,'div','sub','◆ 已到访　◇ 未到访　·　T 切换时段')
}
function gallery(){
  const box=open('gallery')
  const row=el(box,'div','row')
  el(row,'h2','','地点总览')
  btn(row,times[now.time]+' ↻',()=>changeTime((now.time+1)%3),'period')
  el(row,'small','','点击画面直达　·　T 切换时段　·　M 地图')
  const grid=el(box,'div','gallery')
  for(const [id,name,area] of spots){
    const b=btn(grid,'',()=>enter(id),id===room.id?'current':'')
    b.dataset.preview=id
    setPlate(scene(id,now.time).plate,b)
    el(b,'span','',region[area]+' · '+name)
  }
  btn(grid,'返回地图　M',()=>atlas())
}
function roster(){
  const box=open('roster')
  el(box,'h2','','人物行踪')
  const summary=el(box,'div','row')
  btn(summary,times[now.time]+' ↻',()=>changeTime((now.time+1)%3),'period')
  el(summary,'small','','已交谈 '+now.met.length+' / 16　·　点击人物直达并交谈　·　T 切换时段')
  const list=el(box,'div','directory')
  cast.forEach(p=>{
    const id=store.find(p.id)
    const here=scene(id,now.time)
    const b=btn(list,'',()=>enter(id,undefined,p),'row')
    b.dataset.find=p.id
    sprite(el(el(b,'div','portrait'),'i','mini'),p.id,p.id==='pip'?83:105)
    const copy=el(b,'div')
    el(copy,'strong','',p.name)
    el(copy,'small','',region[here.area]+' · '+here.name)
    el(copy,'div','sub',p.work[now.time])
    if(now.met.includes(p.id))el(b,'div','mark',now.memory[p.id]===undefined?'已谈':'记得你')
  })
}

function labelFor(key){
  const [id,t]=key.split('-'), spot=scene(id,Number(t))
  return [region[spot.area],spot.name,times[t]].join(' · ')
}
function journal(){
  const box=open('notes')
  const key=room.id+'-'+now.time
  el(box,'h2','','巡游笔记')
  el(box,'small','',labelFor(key))
  const input=el(box,'textarea')
  input.rows=4
  input.placeholder='这里还缺什么？把场景、人物或路线的意见记在这里。'
  input.value=notes.get(key)||''
  const row=el(box,'div','spread')
  const info=el(row,'span','sub')
  const download=btn(row,'导出全部笔记',()=>{
    if(!notes.size)return notice('先写下一条笔记')
    const md=['# 灰汀庄园 · 巡游意见',...Array.from(notes,([k,v])=>'## '+labelFor(k)+'\n\n'+v)].join('\n\n')
    const url=URL.createObjectURL(new Blob([md],{type:'text/markdown;charset=utf-8'}))
    const a=el(box,'a');a.href=url;a.download='灰汀庄园-巡游笔记.md';a.click();a.remove()
    setTimeout(()=>URL.revokeObjectURL(url),3000)
  })
  download.className='active'
  const list=el(box,'div','saved')
  function refresh(){
    list.replaceChildren()
    for(const [k,v] of notes){
      const [place,t]=k.split('-')
      btn(list,labelFor(k)+'　'+v,()=>{enter(place,Number(t));journal()})
    }
    download.disabled=!notes.size
    info.textContent=notes.size+' 条　·　'+(now.persistent?'自动保存在本机浏览器':'仅当前页面保留，请导出')
  }
  input.oninput=()=>{
    if(input.value.trim())notes.set(key,input.value)
    else notes.delete(key)
    refresh()
    try{localStorage.setItem(noteKey,JSON.stringify(Object.fromEntries(notes)))}
    catch{info.textContent='仅当前页面保留，请导出'}
  }
  refresh();input.focus()
}
function options(){
  const box=open('options')
  el(box,'h2','','水库巡游')
  el(box,'small','',now.visited.length+' / 19 处已到访　·　'+now.met.length+' / 16 人已交谈')
  el(box,'p','','Q / E 上一处与下一处　·　1 至 4 直达四个区域')
  el(box,'p','','M 地图　·　G 总览　·　R 人物　·　T 换时段　·　N 笔记　·　H 隐藏界面')
  el(box,'p','','点地面或用方向键、WASD 移动。点人物直接交谈，也可走近后按空格。Esc 返回。')
  el(box,'p','sub','三个时段供自由比较。第二响后按皮普平安、诊所提前疏散的路线展示。时段切换保留人物记忆，不影响其他试玩。')
  if(!now.persistent)el(box,'p','sub','浏览器未启用本地存储，本次进度只在当前页面保留。')
  const row=el(box,'div','spread')
  row.style.marginTop='28px'
  btn(row,muted?'开启音效':'关闭音效',()=>{muted=!muted;sound.mute(muted);options()})
  btn(row,'重置巡游',()=>{
    const box=open('reset')
    el(box,'h2','','回到周五傍晚？')
    el(box,'p','','清空到访、交谈和居民记忆。巡游笔记与其他试玩进度会保留。')
    const buttons=el(box,'div','spread')
    btn(buttons,'取消',options)
    btn(buttons,'确认重置',()=>{store.reset();enter('manor');notice('巡游已重置')},'active').id='confirmReset'
  }).id='reset'
  btn(row,'返回',close,'active')
}
$('map').onclick=$('location').onclick=()=>atlas()
$('roster').onclick=roster
$('notes').onclick=journal
$('options').onclick=options
$('prev').onclick=()=>jump(-1)
$('next').onclick=()=>jump(1)
$('clean').onclick=()=>cleanView(true)
$('world').onclick=e=>{
  if(mode||e.target.closest('.npc'))return
  const rect=$('stage').getBoundingClientRect()
  const x=(e.clientX-rect.left)/scale, y=(e.clientY-rect.top)/scale
  $('ping').style.left=(x-20)+'px'
  $('ping').style.top=(y-8)+'px'
  $('ping').animate([{opacity:1,scale:.65},{opacity:0,scale:1.3}],410)
  walker.go(x,y)
}
$('world').addEventListener('click',e=>{if(clean){cleanView(false);e.stopImmediatePropagation()}},true)
function enable(){
  sound.enable()
  window.removeEventListener('pointerdown',enable)
  window.removeEventListener('keydown',enable)
}
addEventListener('pointerdown',enable)
addEventListener('keydown',enable)
addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return
  const k=e.key.toLowerCase()
  if(k==='escape'){if(mode)close();else if(clean)cleanView(false);else options();return}
  if(document.activeElement.tagName==='TEXTAREA')return
  if(mode && k==='tab'){
    const buttons=Array.from($('sheet').querySelectorAll('button:not(:disabled), textarea'))
    const dest=(buttons.indexOf(document.activeElement)+(e.shiftKey?-1:1)+buttons.length)%buttons.length
    e.preventDefault();buttons[dest]?.focus();return
  }
  if(!mode&&['arrowup','arrowleft','arrowdown','arrowright','w','a','s','d'].includes(k)){
    e.preventDefault();keys.add(k);return
  }
  if(e.repeat)return
  if(k==='m')return mode==='map'?close():atlas()
  if(k==='g')return mode==='gallery'?close():gallery()
  if(k==='r')return mode==='roster'?close():roster()
  if(k==='n'){e.preventDefault();return mode==='notes'?close():journal()}
  if(k==='t' && ['','map','gallery','roster'].includes(mode))return changeTime((now.time+1)%3)
  if(mode)return
  if(k==='h')cleanView(!clean)
  if(k==='q'||k==='pageup')jump(-1)
  if(k==='e'||k==='pagedown')jump(1)
  if(/^[1-4]$/.test(k))enter(spots.find(row=>row[2]===Number(k)-1)[0])
  if(k===' '&&near){e.preventDefault();talk(near.p)}
})
addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()))
addEventListener('blur',()=>keys.clear())
let lastTime=performance.now()
const pressed=(a,b)=>Number(keys.has(a)||keys.has(b))
function tick(t){
  const dt=Math.min(.08,(t-lastTime)/1000)
  lastTime=t
  if(!mode)walker.update(dt,pressed('d','arrowright')-pressed('a','arrowleft'),pressed('s','arrowdown')-pressed('w','arrowup'))
  requestAnimationFrame(tick)
}
for(let i=0;i<22;i++){
  const mote=el($('dust'),'i')
  mote.style.cssText='top:'+Math.random()*92+'%;left:'+Math.random()*100+'%;animation-delay:-'+Math.random()*7+'s'
}
enter(store.get().place)
if(!now.persistent)notice('浏览器无法保存进度，本次巡游仅在当前页面保留')
requestAnimationFrame(tick)
})()
