(() => {
'use strict'
const $=id=>document.getElementById(id)
const fields=window.Fields
const game=window.ManorCampaign
const areas=Object.keys(fields)
const {sprite,scene:indoor}=window.tourPlaces
const region=areas.map(id=>fields[id].name)
const spots=[...areas.map((id,i)=>[id,region[i],i]),...window.tourPlaces.spots.slice(1)]
const ids=spots.map(v=>v[0])
const name=id=>spots.find(s=>s[0]===id)[1]
const areaOf=id=>spots.find(s=>s[0]===id)[2]
const mapOf=id=>areas[areaOf(id)]
const imageOf=id=>'url("assets/fields/'+fields[id].image+'.png")'
const people=window.tourCast.map(p=>({...p,places:p.places.map(id=>{
  const town=mapOf(id)
  const outdoor = ['manor','pier','shore','reeds','cart','yard','workshop','deyaHouse'].includes(id) || p.id==='nell' || (id==='school' && p.id!=='pip') || (id==='clinic' && p.id==='anna')
  return outdoor && fields[town].locals[p.id]?town:id
})}))
const cast=people
const saveKey='babel.walkabout.1'
const storage=game?.storage||{
  getItem:()=>localStorage.getItem(saveKey),
  setItem:(_,value)=>localStorage.setItem(saveKey,value)
}
const store=window.TourState.create(cast,ids,storage)
function scene(id,t){
  if(!fields[id])return game?game.scene(id,t,indoor):indoor(id,t)
  const f=fields[id]
  return {id,area:areaOf(id),name:f.name,h:f.size,spawn:f.start}
}
const sound=window.manorSound,keys=new Set()
const times=['周五傍晚','周六清晨','周六暮色']
const phases=['第一响前','第一响后','第二响后']
const mood=['帮助','欺骗','损害']
const noteKey=game?'babel.grey.notes.1':'babel.walkabout.notes.1'
const notes=new Map()
const doorNames={hall:'主宅门厅',yard:'温室后院',pier:'西浮桥',shore:'湖岸',reeds:'苇场'}
// Door centre on the hall plate. Badge, clickable arch, threshold and return share X.
const arches={kitchen:174,dining:495,tower:800,study:1107,east:1428}
const symbols={
  kitchen:'M5 12h18L21 23H7ZM3 12h22M10 8c-4-3 3-3 0-6M17 8c-4-3 3-3 0-6',
  dining:'M5 3v7q4 5 8 0V3M9 3v22M22 3q-6 3-5 13h5M22 3v22',
  tower:'M4 21c6-5 0-15 10-15s4 10 10 15ZM11 24q3 3 6 0M14 6V3',
  study:'M14 8Q9 4 3 5v17q6-1 11 2 5-3 11-2V5Q19 4 14 8V24',
  east:'M4 24V12a10 10 0 0 1 20 0v12M9 24V13a5 5 0 0 1 10 0v11M4 24h20'
}
const signs={manor:{birch:'← 桦镇',reed:'↓ 苇镇',stone:'石堤镇 →'},birch:{manor:'庄园 →'},reed:{manor:'↑ 庄园'},stone:{manor:'← 庄园'}}
let scale,now,room,actors=[],points=[],mode='',near,step=-1,clean=false,muted=false,prevFocus,noticeTimer
let walker,field,camera={x:0,y:0},zoom=1,preferredZoom=1.68,route=null,swapTime=0,travelText='',lastHint='',targetPerson=null,groundGoal=null
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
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
  Object.assign(item.style,{left:Math.round(x)+'px',top:Math.round(y)+'px',zIndex:String(Math.round(y)+1)})
}

function nearby(p){
  let nearest=1
  near=null
  for(const obj of actors.concat(points)){
    const acrossDoor=room.plate==='east'&&obj.p?.id==='pip'
    const ratio=distance(p,obj)/(acrossDoor?210:obj.p?(field?70:161):(field?58:132))
    if(ratio<nearest){near=obj;nearest=ratio}
  }
  for(const obj of actors.concat(points))obj.b.classList.toggle('near',near===obj)
  const hint=travelText || (near?'E　'+(near.p?'与'+near.p.name+'交谈':near.label):(field?'WASD 移动　Shift 跑步　E 互动':'走到门口自动通行　·　E 互动'))
  if(lastHint!==hint){lastHint=hint;$('hint').textContent=hint}
}
function percent(el,x,y){
  el.style.left=x/15.36+'%'
  el.style.top=y/10.24+'%'
}
function move(p){
  const phase=Math.floor(p.phase*4)
  if(p.walking&&phase!==step&&phase%2===0)sound.step()
  step=p.walking?phase:-1
  const face=['down','left','up','right'].indexOf(p.face)
  const offset=p.face==='left'||p.face==='up'?2:0
  const h=room.plate==='east'?Math.round(152+66*Math.max(0,Math.min(1,(p.y-510)/275))):room.h
  sprite($('player').firstChild,p.walking&&phase%2===0?(face%2?'stride':'depth')+(offset+phase/2):'idle'+face,h)
  position($('player'),p.x,p.y)
  if(field){
    camera=FieldWalk.camera({x:p.x,y:p.y-62/zoom},1600/zoom,900/zoom)
    $('terrain').style.transform='translate3d('+Math.round(-camera.x*zoom)+'px,'+Math.round(-camera.y*zoom)+'px,0) scale('+zoom+')'
    // Keep signs above the player's hat when passing under them. Retire distant
    // labels as they scroll behind the fixed header, leaving the map pins intact.
    for(const {b,anchorX,anchorY,dest} of points){
      const overlap=dest && Math.abs(p.x-anchorX)<50 && anchorY<=p.y+24
      const top=overlap?Math.min(anchorY,p.y-room.h-10):anchorY
      const underHeader=(top-camera.y)*zoom<145
      b.hidden=underHeader && Math.abs(p.y-anchorY)>145
      b.style.top=(b.hidden?top:Math.max(top,camera.y+145/zoom))+'px'
    }
    percent($('me'),p.x,p.y)
    percent($('viewbox'),camera.x,camera.y)
  }
  nearby(p)
}
const road=FieldWalk.create({onMove:move})
const floorWalk=window.createWalker({onMove:move})
function cancel(){
  groundGoal=null
  route=null;travelText='';targetPerson=null
  walker?.stop()
  if(walker)nearby(walker.pose())
}
function cleanView(value){
  clean=value
  $('stage').classList.toggle('clean',clean)
  if(clean)notice('纯净画面　·　按 H 或点击画面恢复')
  else $('notice').hidden=true
}
function close(){
  if(!mode)return
  $('modal').hidden=true
  delete $('modal').dataset.lock
  $('body').replaceChildren()
  $('hud').inert=false
  $('world').inert=false
  mode=''
  if(prevFocus?.isConnected)prevFocus.focus({preventScroll:true})
}
function open(kind){
  delete $('modal').dataset.lock
  $('notice').hidden=true
  if(clean)cleanView(false)
  if(!mode)prevFocus=document.activeElement
  mode=kind
  keys.clear()
  cancel()
  $('modal').className=''
  $('modal').hidden=false
  $('modal').dataset.mode=kind
  $('modal').setAttribute('aria-label',({inspect:'查看',map:'路线地图',gallery:'地点总览',roster:'人物位置',notes:'巡游笔记',talk:'交谈',options:'巡游选项',reset:'重置'})[kind])
  $('hud').inert=true
  $('world').inert=true
  $('body').replaceChildren()
  $('close').focus({preventScroll:true})
  return $('body')
}
$('modal').onclick=e=>{if(e.target===$('modal')&&!$('modal').dataset.lock)close()}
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

function localDoors(id){
  if(field)return Object.entries(field.exits).map(([dest,[x,y]])=>[dest,x,y])
  if(id==='hall')return [...Object.entries(arches).map(([dest,x])=>[dest,x,638,x,282]),['manor',800,848,800,881]]
  // Walk to the left edge of the actual floor, including the smaller schoolyard.
  const [left,top,,bottom]=room.areas.reduce((a,b)=>a[0]<b[0]?a:b)
  return [[arches[id]?'hall':mapOf(id),left+24,Math.max(top,bottom-48),Math.max(111,left+24),Math.min(797,bottom)]]
}
function addPoint(x,y,label,dest,description,displayX=x,displayY=y){
  const isGate=field&&fields[dest]
  const b=btn($('points'),description?'✧':label,()=>approach(obj),'point'+(isGate?' route':'')+(description?' look':''))
  if(description)el(b,'span','',label)
  if(!field && arches[dest]){
    b.classList.add('arch')
    const svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
    svg.setAttribute('viewBox','0 0 28 28')
    svg.setAttribute('aria-hidden','true')
    const path=document.createElementNS(svg.namespaceURI,'path')
    path.setAttribute('d',symbols[dest])
    svg.append(path)
    b.prepend(svg)
  }else if(!field)b.classList.add('back')
  b.setAttribute('aria-label',label)
  if(dest)b.dataset.door=dest
  b.tabIndex=-1
  const left=field?Math.min(1492,Math.max(44,displayX)):displayX
  // Leave space for the ferryman's two-line nameplate above the first pier post.
  const lift=description?6:({pier:85,workshop:57}[dest]||44)
  const top=field?(isGate?Math.max(92,Math.min(934,y-15)):displayY-lift):displayY
  const obj={x,y,label,dest,description,b,anchorX:left,anchorY:top}
  points.push(obj)
  b.style.left=left+'px'
  b.style.top=top+'px'
  if(field){
    if(isGate)btn($('roads'),label,()=>approach(obj)).dataset.route=dest
    const mark=el($('radar'),'i','dot')
    percent(mark,x,y)
  }
}
function enter(id,{from,t,spawn,face,focus}={}){
  if(mode)close()
  // A doorway changes the walking surface, not the state of held keys.
  if(!from)keys.clear()
  groundGoal=null
  walker?.stop()
  if(game){game.schedule(cast);t=game.time()}
  if(t!==undefined)store.setTime(t)
  store.go(id)
  now=store.get()
  room=scene(id,now.time)
  field=fields[id]
  camera={x:0,y:0}; zoom=field?preferredZoom:1
  walker=field?road:floorWalk
  $('stage').classList.toggle('outdoor',!!field)
  $('stage').dataset.place=id
  $('stage').dataset.time=now.time
  $('place').textContent=room.name
  $('region').textContent=(field?'灰汀水库　/　户外':region[room.area]+'　/　近景')
  $('world').setAttribute('aria-label',room.name)
  const land=$('terrain')
  land.style.width=field?'1536px':'1600px'
  land.style.height=field?'1024px':'900px'
  land.style.transform=''
  $('radar').hidden=!field
  $('radar').querySelectorAll('i').forEach(i=>i.remove())
  if(field){
    $('radar').style.backgroundImage=$('picture').style.backgroundImage=imageOf(id)
    $('picture').style.backgroundSize='100% 100%'
    $('picture').style.backgroundPosition='center'
    $('viewbox').style.width=1600/zoom/15.36+'%'
    $('viewbox').style.height=900/zoom/10.24+'%'
  }else setPlate(room.plate)
  sound.outside(!!field||['yard','shore','deyaHouse','workshop','reeds','cart','pier'].includes(id))
  if(!game)Array.from($('times').children).forEach((b,i)=>{
    b.classList.toggle('selected',i===now.time)
    b.setAttribute('aria-pressed',i===now.time)
  })
  $('points').replaceChildren();$('people').replaceChildren();$('roads').replaceChildren()
  points=[]
  for(const [dest,x,y,dx,dy] of localDoors(id)){
    const label=signs[id]?.[dest]||(!field&&!arches[dest]?(id==='hall'?'↓ 庄园前庭':'← 返回'+name(dest)):doorNames[dest]||name(dest))
    addPoint(x,y,label,dest,undefined,dx,dy)
  }
  for(const [dx,dy,x,y,title,line] of field?.details||[])addPoint(x,y,title,null,line,dx,dy)
  if(game&&!field){
    const clue=game.marker(id)
    if(clue){
      const [dx,dy,x,y,label]=clue
      addPoint(x,y,label,null,'investigate',dx,dy)
      const marker=points.at(-1)
      marker.b.classList.add('clue')
      marker.inspect=true
    }
  }
  actors=store.here().map((p,i)=>{
    const [x,y]=field?field.locals[p.id]:room.plate==='east'&&p.id==='pip'?room.positions[1]:room.positions[i]
    const b=btn($('people'),'',()=>approach(actor),'actor npc')
    b.tabIndex=-1;b.dataset.npc=p.id
    b.setAttribute('aria-label',p.name+' · '+p.work[now.time])
    sprite(el(b,'i'),p.id,Math.round(room.h*(p.id==='pip'?(room.plate==='east'?.52:.72):1)))
    const tag=el(b,'span','',p.name)
    el(tag,'small','',p.work[now.time])
    position(b,x,y)
    const actor={p,x,y,b,origin:[x,y],end:field?.walks[p.id],clock:i*1.8}
    return actor
  })
  const dest=field?.exits[from]
  const returning=id==='hall'&&arches[from]
  const [x,y]=spawn||(dest?dest.slice(2,4):returning?[arches[from],690]:id==='hall'&&from==='manor'?[670,805]:room.spawn)
  const startFace=face||(dest?dest[4]||'down':returning?'down':'up')
  walker.reset(field?{...field,x,y,face:startFace,speed:165}:{x,y,face:startFace,rects:room.areas})
  swapTime=performance.now()
  if(game)game.here(id)
  if(focus)talk(focus)
}
function changeTime(t){
  const last=mode,p=walker.pose()
  cancel()
  enter(now.place,{t,spawn:[p.x,p.y],face:p.face})
  if(last==='roster')roster()
  else if(last==='map')atlas()
  else if(last==='gallery')gallery()
  else notice(phases[t]+(t===2?'　·　皮普已回家，诊所已疏散':''))
}
if(!game)times.forEach((s,t)=>{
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
  $('modal').classList.toggle('left',(a.x-camera.x)*zoom>=800)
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
  if(game)game.inTalk(nav,p.id)
  else btn(nav,'查看行踪',roster)
  btn(nav,'告辞',close,'active')
}

function showDetail(obj){
  const box=open('inspect')
  el(box,'h2','',obj.label)
  el(box,'p','',obj.description)
  btn(box,'离开',close)
}
function activate(obj){
  if(!obj)return
  if(obj.inspect)return game.shortcut('q')
  if(obj.p)return talk(obj.p)
  if(obj.description)return showDetail(obj)
  const last=now.place
  const next=obj.dest
  cancel()
  enter(next,{from:last})
  sound.step()
  if(!reduced())
    $('terrain').animate([{opacity:.25},{opacity:1}],230)
}
function approach(obj){
  if(mode)close()
  cancel()
  if(obj.p)targetPerson=obj
  route=obj
  travelText='正在前往 '+(obj.p?.name||obj.label)+'　·　方向键取消'
  let {x,y}=obj
  if(obj.p){
    const dx=walker.pose().x<x?-1:1
    const stand=field?road.nearest(x+dx*36,y+6):{x:x+dx*90,y}
    x=stand.x;y=stand.y
  }
  walker.go(x,y,()=>{
    if(route!==obj)return
    route=null;travelText='';targetPerson=null
    activate(obj)
  })
  nearby(walker.pose())
}
function walkTo(x,y){
  cancel()
  groundGoal={x,y}
  const end=field?road.nearest(x,y):{x,y}
  $('ping').style.left=end.x-12+'px'
  $('ping').style.top=end.y-5+'px'
  $('ping').animate(reduced()?[{opacity:1},{opacity:0}]:[{opacity:1,scale:.6},{opacity:0,scale:1.7}],550)
  walker.go(end.x,end.y)
}
function atlas(){
  if(!field)return gallery()
  const box=open('map')
  const chart=el(box,'div','chart')
  chart.style.backgroundImage=imageOf(now.place)
  chart.onclick=e=>{
    const rect=chart.getBoundingClientRect()
    const x=(e.clientX-rect.left)*1536/rect.width
    const y=(e.clientY-rect.top)*1024/rect.height
    close();walkTo(x,y)
  }
  const side=el(box,'div')
  side.id='directions'
  el(side,'h2','',field.name)
  el(side,'small','','点路标自动步行　·　方向键打断')
  for(const obj of points.filter(o=>o.dest)){
    const {x,y,label,dest}=obj
    const b=btn(chart,label,e=>{e.stopPropagation();approach(obj)},'point'+(fields[dest]?' route':''))
    b.dataset.path=dest
    percent(b,Math.min(1431,Math.max(x,105)),Math.min(951,Math.max(y,93)))
    const item=btn(side,label,()=>approach(obj),'selection')
    el(item,'small','',fields[dest]?'跨区':'进入')
  }
  for(const a of actors)percent(el(chart,'i','npcdot'),a.x,a.y)
  const p=walker.pose()
  percent(el(chart,'i','here'),p.x,p.y)
  el(chart,'span','sub','白点为伊莱　·　青点为居民　·　点空地走到那里')
  el(side,'p','sub','通往三镇的山路在庄园交汇。走到区域边界即可穿行。')
  btn(side,'快速前往全部地点　G',gallery)
}
function gallery(){
  const box=open('gallery')
  const row=el(box,'div','row')
  el(row,'h2','','快速前往')
  if(!game)btn(row,times[now.time]+' ↻',()=>changeTime((now.time+1)%3),'period')
  else el(row,'small','',game.objective())
  el(row,'small','','户外地图与室内近景　·　点选直接抵达')
  const grid=el(box,'div','gallery')
  for(const [id,title,i] of spots){
    const b=btn(grid,'',()=>{cancel();enter(id)},id===room.id?'current':'')
    b.dataset.preview=id
    if(fields[id])b.style.backgroundImage=imageOf(id)
    else setPlate(scene(id,now.time).plate,b)
    const goal=game?.target()===id
    b.classList.toggle('objective',goal)
    el(b,'span','',(goal?'◆ ':'')+(fields[id]?'户外 · '+title:region[i]+' · '+title))
  }
}
function roster(){
  const box=open('roster')
  el(box,'h2','','人物行踪')
  const summary=el(box,'div','row')
  if(!game)btn(summary,times[now.time]+' ↻',()=>changeTime((now.time+1)%3),'period')
  el(summary,'small','','已交谈 '+now.met.length+' / 16　·　点击人物直达并交谈'+(game?'':'　·　T 切换时段'))
  const list=el(box,'div','directory')
  cast.forEach(p=>{
    const id=store.find(p.id)
    const here=scene(id,now.time)
    const b=btn(list,'',()=>enter(id,{focus:p,spawn:fields[id]?.locals[p.id]?.map((n,i)=>n+(i?14:-52))}),'row')
    b.dataset.find=p.id
    sprite(el(el(b,'div','portrait'),'i','mini'),p.id,p.id==='pip'?83:105)
    const copy=el(b,'div')
    el(copy,'strong','',p.name)
    el(copy,'small','',fields[id]?here.name+' · 户外':region[here.area]+' · '+here.name)
    el(copy,'div','sub',p.work[now.time])
    if(now.met.includes(p.id))el(b,'div','mark',now.memory[p.id]===undefined?'已谈':'记得你')
  })
}

function labelFor(key){
  const [id,t]=key.split('-'), spot=scene(id,Number(t))
  return [region[spot.area],fields[id]?'户外':spot.name,times[t]].join(' · ')
}
function journal(){
  if(game)return game.journal()
  const box=open('notes')
  const key=room.id+'-'+now.time
  el(box,'h2','','漫游笔记')
  el(box,'small','',labelFor(key))
  const input=el(box,'textarea')
  input.rows=4
  input.placeholder='这里还缺什么？把场景、人物或路线的意见记在这里。'
  input.value=notes.get(key)||''
  const row=el(box,'div','spread')
  const info=el(row,'span','sub')
  const download=btn(row,'导出全部笔记',()=>{
    if(!notes.size)return notice('先写下一条笔记')
    const md=['# 灰汀庄园 · 漫游意见',...Array.from(notes,([k,v])=>'## '+labelFor(k)+'\n\n'+v)].join('\n\n')
    const url=URL.createObjectURL(new Blob([md],{type:'text/markdown;charset=utf-8'}))
    const a=el(box,'a');a.href=url;a.download='灰汀庄园-漫游笔记.md';a.click();a.remove()
    setTimeout(()=>URL.revokeObjectURL(url),3000)
  })
  download.className='active'
  const list=el(box,'div','saved')
  function refresh(){
    list.replaceChildren()
    for(const [k,v] of notes){
      const [place,t]=k.split('-')
      btn(list,labelFor(k)+'　'+v,()=>{enter(place,{t:Number(t)});journal()})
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
  if(game)return game.menu()
  const box=open('options')
  el(box,'h2','','三镇漫游')
  el(box,'small','',now.visited.length+' / '+spots.length+' 处已到访　·　'+now.met.length+' / 16 人已交谈')
  el(box,'p','','WASD 或方向键行走，按住 Shift 跑步。点击地面可自动寻路，方向键随时接管。')
  el(box,'p','','走到路口、向上走进门洞或向下走进岸边标记即可换区。近景向左走出，门厅沿红毯向下返回。按住方向键可以继续移动。E 或空格互动。')
  el(box,'p','','滚轮或加减键缩放户外视野。M 当地路线　·　G 快速前往　·　R 人物　·　T 换时段　·　N 笔记　·　H 隐藏界面')
  el(box,'p','sub','独立保存地点、时段和居民记忆。第二响后按皮普平安、诊所疏散的路线展示。重置不清空笔记。')
  if(!now.persistent)el(box,'p','sub','存档不可用，本次进度仅在当前页面保留。')
  const row=el(box,'div','spread')
  row.style.marginTop='28px'
  btn(row,muted?'开启音效':'关闭音效',()=>{muted=!muted;sound.mute(muted);options()})
  btn(row,'重置漫游',()=>{
    const box=open('reset')
    el(box,'h2','','回到周五傍晚？')
    el(box,'p','','清空本次到访、交谈和选择记录，原有试玩不受影响。')
    const buttons=el(box,'div','spread')
    btn(buttons,'取消',options)
    btn(buttons,'确认重置',()=>{store.reset();enter('manor')},'active')
  })
  btn(row,'返回',close,'active')
}
$('map').onclick=$('location').onclick=$('radar').onclick=atlas
$('roster').onclick=roster
$('notes').onclick=journal
$('options').onclick=options
$('clean').onclick=()=>cleanView(true)
$('world').onclick=e=>{
  if(mode||e.target.closest('button'))return
  const rect=$('stage').getBoundingClientRect()
  const x=(e.clientX-rect.left)/scale/zoom+camera.x
  const y=(e.clientY-rect.top)/scale/zoom+camera.y
  walkTo(x,y)
}
$('world').addEventListener('click',e=>{if(clean){cleanView(false);e.stopImmediatePropagation()}},true)
function enable(){
  sound.enable()
  window.removeEventListener('pointerdown',enable)
  window.removeEventListener('keydown',enable)
}
addEventListener('pointerdown',enable)
addEventListener('keydown',enable)
function setZoom(delta){
  if(mode||!field)return
  preferredZoom=zoom=Math.min(2.5,Math.max(1.16,zoom+delta))
  $('viewbox').style.width=1600/zoom/15.36+'%'
  $('viewbox').style.height=900/zoom/10.24+'%'
  move(walker.pose())
}
$('world').addEventListener('wheel',e=>{
  if(e.ctrlKey||e.metaKey)return
  e.preventDefault()
  setZoom(-Math.sign(e.deltaY)*.13)
},{passive:false})
addEventListener('keydown',e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||e.isComposing)return
  const k=e.key.toLowerCase()
  if(game&&mode&&game.key(k,e))return
  if(k==='escape'){
    if(e.repeat)return
    if(mode)close()
    else if(clean)cleanView(false)
    else if(route||walker.pose().walking)cancel()
    else options()
    return
  }
  if(document.activeElement.tagName==='TEXTAREA')return
  if(mode && k==='tab'){
    const buttons=Array.from($('sheet').querySelectorAll('button:not(:disabled), textarea')).filter(b=>b.getClientRects().length)
    const index=buttons.indexOf(document.activeElement)
    const dest=(index<0?(e.shiftKey?buttons.length-1:0):(index+(e.shiftKey?-1:1)+buttons.length)%buttons.length)
    e.preventDefault();buttons[dest]?.focus();return
  }
  if(!mode&&['arrowup','arrowleft','arrowdown','arrowright','w','a','s','d','shift'].includes(k)){
    e.preventDefault()
    if(k!=='shift'&&!keys.has(k))cancel()
    keys.add(k);return
  }
  if(e.repeat)return
  if(k==='m')return mode===(field?'map':'gallery')?close():atlas()
  if(k==='g')return mode==='gallery'?close():gallery()
  if(k==='r')return mode==='roster'?close():roster()
  if(k==='n'){e.preventDefault();return mode==='notes'?close():journal()}
  if(!game&&k==='t' && ['','map','gallery','roster'].includes(mode))return changeTime((now.time+1)%3)
  if(mode)return
  if(game&&['q','b','j'].includes(k))return game.shortcut(k)
  if(['+','=','-'].includes(k))setZoom(k==='-'?-.13:.13)
  if(k==='h')cleanView(!clean)
  if(k==='e'||k===' '){
    e.preventDefault()
    if(near)activate(near)
    else if(game)game.shortcut('q')
    else notice('请走近人物或路标，也可以点击目标')
  }
})
addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()))
addEventListener('blur',()=>keys.clear())
const held=(a,b)=>Number(keys.has(a)||keys.has(b))
const motionSetting=matchMedia('(prefers-reduced-motion: reduce)')
const reduced=()=>$('stage').classList.contains('reduced')||motionSetting.matches
// A boundary exit spans the full width of its road, including both verges.
function crossing(gate,p,dx,dy){
  if(!gate.dest)return false
  const ax=Math.abs(p.x-gate.x),ay=Math.abs(p.y-gate.y)
  const clicked=groundGoal&&distance(groundGoal,gate)<(field?44:98)
  if(!field){
    if(room.id==='hall'){
      if(gate.dest==='manor')return ax<92&&p.y>=837&&(dy>0||clicked)
      return ax<97&&p.y<=651&&(dy<0||clicked)
    }
    return p.x<=gate.x+10 && ay<100 && (dx<0||clicked)
  }
  if(!fields[gate.dest]){
    if(gate.dest==='shore'||gate.dest==='reeds')return ax<=35&&ay<=24&&(dy>0||clicked)
    if(gate.dest==='pier')return ax<29&&p.y>=gate.y-6&&p.y<=gate.y+15&&(dy>0||clicked)
    return ax<=(gate.dest==='hall'?46:29)&&ay<16&&(dy<0||clicked)
  }
  if(gate.x<70)return p.x<=60 && Math.abs(p.y-gate.y)<44
  if(gate.x>1466)return p.x>=1476 && Math.abs(p.y-gate.y)<44
  if(gate.y<70)return p.y<=68 && Math.abs(p.x-gate.x)<44
  return p.y>=gate.y-20 && Math.abs(p.x-gate.x)<80
}
let lastTime=performance.now()
function tick(t){
  const dt=Math.min(.08,(t-lastTime)/1000)
  lastTime=t
  if(!mode){
    const dx=held('d','arrowright')-held('a','arrowleft')
    const dy=held('s','arrowdown')-held('w','arrowup')
    walker.update(keys.has('shift')?dt*1.65:dt,dx,dy)
    const player=walker.pose()
    if(field&&!mode){
      for(const a of actors){
        if(!a.end||a===targetPerson||distance(a,player)<76)continue
        a.clock=(a.clock+dt)%14
        const u=a.clock<3?0:a.clock<5?(a.clock-3)/2:a.clock<10?1:Math.max(0,(12-a.clock)/2)
        const x=a.origin[0]+(a.end[0]-a.origin[0])*u
        const y=a.origin[1]+(a.end[1]-a.origin[1])*u
        if(a.x!==x||a.y!==y){
          a.x=x;a.y=y;position(a.b,x,y)
          a.b.firstChild.style.translate='0 '+(!reduced()&&u>0&&u<1?-Math.abs(Math.sin(a.clock*11))*1.5:0)+'px'
        }
      }
      nearby(player)
    }
    if(!mode&&!route && t-swapTime>170){
      const gate=points.find(o=>crossing(o,player,dx,dy))
      if(gate)activate(gate)
      else if(!player.walking)groundGoal=null
    }
  }
  requestAnimationFrame(tick)
}
if(game)game.bind({enter,open,close,el,btn,notice,store,cast,gallery,roster,name,atlas,
  refresh(){const p=walker.pose();enter(room.id,{spawn:[p.x,p.y],face:p.face})},
  mute(){muted=!muted;sound.mute(muted);return muted},muted:()=>muted})
enter(store.get().place)
if(game)game.boot()
if(!now.persistent)notice('浏览器无法保存进度，本次漫游仅在当前页面保留')
requestAnimationFrame(tick)
})()
