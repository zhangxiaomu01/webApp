(() => {
'use strict'
const $ = id => document.getElementById(id)
const audio = window.manorSound
const base = 'assets/concepts/grey-manor/v02/'
const art = 'assets/demo/'
const slot = 'babel.manor.demo.1'
const sceneNames = {east:'庄园东翼',shore:'桦村湖岸',tower:'渡运钟楼',return:'桦村学校'}
let state, mode='home', spots=[], closeAction, locked=false, scale=1, toastTimer, muted=false
const held = new Set()
const imagePaths = [base+'01-eli.png',base+'03-village.png',base+'05-dinner.png',
  ...['east','shore','tower','return','stride','depth'].map(name=>art+name+'.png')]
const preload = imagePaths.map(path=>{ const img=new Image(); img.src=path; return img })

function fit(){
  scale=Math.min(innerWidth/1600,innerHeight/900)
  $('stage').style.transform='translate(-50%,-50%) scale('+scale+')'
}
fit()
window.addEventListener('resize',fit)
function save(){
  try { localStorage.setItem(slot,JSON.stringify(state)) }
  catch { notify('此浏览器未启用本地存档，本次进度仅在当前页面保留。') }
}
function load(){
  try {
    const s=JSON.parse(localStorage.getItem(slot))
    if(s && ['east','shore','tower'].includes(s.room)) return s
  } catch {}
}
function notify(text){
  clearTimeout(toastTimer)
  $('toast').textContent=text
  toastTimer=setTimeout(()=>$('toast').textContent='',2800)
}
function button(id,label,action,primary=false){
  const b=document.createElement('button')
  b.id=id; b.textContent=label
  if(primary)b.className='primary'
  b.onclick=e=>{e.stopPropagation();if(!locked){audio.click();action()}}
  return b
}
function change(callback){
  if(locked)return
  locked=true;held.clear();walker.stop()
  $('fade').className='active'
  setTimeout(()=>{
    callback()
    $('fade').className=''
    locked=false
  },410)
}
function close(){
  mode='play';closeAction=null
  $('overlay').hidden=true
  $('overlay').onclick=null
  $('overlay').replaceChildren()
  $('spots').hidden=false
  $('hud').hidden=false
  refresh()
}
function overlay(type){
  held.clear();walker.stop()
  mode=type
  $('hud').hidden=true;$('spots').hidden=true
  const o=$('overlay')
  o.hidden=false;o.className='';o.onclick=null;o.replaceChildren()
  closeAction=null
  return o
}
function card(title,html,actions,back=close,kind=''){
  const o=overlay('panel')
  closeAction=back
  o.innerHTML='<article class="card '+kind+'"><h2>'+title+'</h2>'+html+'<div class="actions"></div></article>'
  const row=o.querySelector('.actions')
  for(const a of actions)row.append(button(...a))
  row.querySelector('.primary')?.focus({preventScroll:true})
  return o
}
function talk(lines,finish=close,high=state.room!=='return'){
  const o=overlay('speech')
  o.className='speech'+(high?' high':'')
  let cursor=0
  function advance(){
    if(locked)return
    if(cursor===lines.length){o.onclick=null;finish();return}
    present()
  }
  function present(){
    const [who,words,effect]=lines[cursor++]
    effect?.()
    o.innerHTML='<article><h3></h3><p></p></article>'
    o.querySelector('h3').textContent=who
    o.querySelector('p').textContent=words
    o.firstChild.append(button('next',cursor===lines.length?'◆':'▸',advance))
    $('next').setAttribute('aria-label','继续对话')
  }
  present()
  o.onclick=advance
}
function menu(){
  card('灰汀庄园　·　暂停',
    '<p>点击地面移动，点击菱形标记走近调查。</p><p>方向键或 WASD 移动，E 键调查。空格或回车推进对白。</p><p>J 查看手记　 /　 M 切换音效　 /　 Esc 返回</p><small>每次调查后会自动保存进度。</small>',
    [['resume','继续',close,true],['toTitle','回到标题',title]])
}
function title(){
  mode='home';closeAction=null;held.clear();walker.stop()
  $('home').hidden=false;$('world').hidden=true;$('overlay').hidden=true;$('hud').hidden=true
  $('overlay').replaceChildren();$('launch').replaceChildren()
  audio.outside(false)
  const saved=load()||state
  if(saved)$('launch').append(button('continue','继续调查',()=>{
    audio.enable();state=saved
    change(()=>{enter(state.room);if(state.ending)ending()})
  },true))
  $('launch').append(button('start',saved?'从头开始':'进入庄园',()=>{
    if(!saved)return start()
    $('home').hidden=true
    card('重新开始？','<p>将覆盖这段试玩的本地进度。</p>',[
      ['restart','重新开始',start],['cancel','保留进度',title,true]],title)
  },!saved))
  $('launch').insertAdjacentHTML('beforeend','<small>点击探索　 ·　 或用方向键移动，E 调查</small>')
}
function start(){
  audio.enable()
  state={room:'east',tag1:true,tag2:true}
  save()
  change(()=>{
    $('home').hidden=true
    $('world').hidden=false
    $('set').style.backgroundImage='url("'+base+'05-dinner.png")'
    $('locals').replaceChildren();$('chalk').replaceChildren()
    $('eli').hidden=true
    talk([
      ['周五　·　灰汀庄园','我叫伊莱。三天前，一封信说我继承了这座庄园。今晚，又有五个人带着同样的信来吃晚饭。'],
      ['诺拉','把信放在一起看。连老先生手抖的地方都一样……'],
      ['第一响','楼上响了一声钟。东翼尽头，墙纸之间多了一道光。有人在里面喊妈妈。',()=>audio.bell()]
    ],()=>change(()=>enter('east')),false)
  })
}

// The coordinates are crop bounds for unmodified transparent artwork.
const frames={
  idle:[[320,45,288,625],[817,45,272,625],[1341,45,288,625],[1869,45,250,625]],
  stride:[[289,42,398,631],[809,45,390,627],[1350,45,390,627],[1878,45,394,627]],
  depth:[[305,40,292,642],[790,40,294,642],[1347,40,300,642],[1869,40,298,642]],
  folk:[[569,27,296,685],[1074,15,446,697],[1608,159,263,553]]
}
const sheets={idle:imagePaths[0],folk:imagePaths[1],stride:art+'stride.png',depth:art+'depth.png'}
function sprite(el,sheet,index,height){
  const flag=sheet+index+'-'+height
  if(el.dataset.frame===flag)return
  const [x,y,w,h]=frames[sheet][index], k=height/h
  if(!el.firstChild)el.append(document.createElement('span'))
  const s=el.firstChild
  s.className='sprite'
  Object.assign(s.style,{width:w*k+'px',height:(h+12)*k+'px',backgroundImage:'url("'+sheets[sheet]+'")',
    backgroundSize:2172*k+'px '+724*k+'px',backgroundPosition:(w/2-x)*k+'px '+(6-y)*k+'px'})
  el.dataset.frame=flag
}
function position(el,x,y){
  el.style.left=Math.round(x)+'px'
  el.style.top=Math.round(y)+'px'
  el.style.zIndex=String(Math.round(y))
}
function actor(index,x,y,h){
  const el=document.createElement('div')
  el.className='actor'
  $('locals').append(el);position(el,x,y);sprite(el,'folk',index,h)
  return el
}
let step=-1
const walker=window.createWalker({onMove(p){
  const phase=Math.floor(p.phase*4)
  if(p.walking&&phase!==step&&phase%2===0)audio.step()
  step=p.walking?phase:-1
  const face=['down','left','up','right'].indexOf(p.face)
  const h=state.room==='shore'?139:163
  const sheet=face%2?'stride':'depth'
  const offset=p.face==='left'||p.face==='up'?2:0
  if(!p.walking||phase%2)sprite($('eli'),'idle',face,h)
  else sprite($('eli'),sheet,offset+phase/2,h)
  position($('eli'),p.x,p.y)
  nearby()
}})
const floors={
  east:[[60,790,1540,865],[741,670,861,816]],
  shore:[[65,575,820,617],[572,476,829,610],[626,594,740,865],[556,439,608,507],
    [717,430,860,546],[760,357,830,462],[795,298,885,395],[838,265,940,322],
    [886,235,1034,281],[980,211,1100,252],[1065,186,1144,230]],
  tower:[[132,525,1450,848]]
}
const spawns={east:[557,829,'right'],shore:[685,789,'up'],tower:[777,764,'up']}
function enter(room){
  state.room=room;save()
  $('home').hidden=true;$('world').hidden=false;$('eli').hidden=false
  $('set').style.backgroundImage='url("'+art+room+'.png")'
  $('toast').textContent='';$('locals').replaceChildren()
  $('air').replaceChildren()
  audio.outside(room==='shore')
  if(room==='east')actor(2,804,512,105)
  if(room==='shore')actor(1,473,474,143)
  for(let j=0;j<24;j++){
    const dot=document.createElement('i')
    dot.style.cssText='left:'+Math.random()*100+'%;top:'+Math.random()*100+'%;animation-delay:-'+Math.random()*7+'s'
    $('air').append(dot)
  }
  drawChalk()
  const [x,y,face]=spawns[room]
  walker.reset({x,y,face,rects:floors[room]})
  close()
}
function drawChalk(){
  let d=''
  if(state.room==='east'&&state.track){
    d='M765 259 L739 651 M835 259 L861 651 '
    for(let i=0;i<12;i++)d+='M'+(758-i*2.3)+' '+(270+i*33)+'h'+(84+i*4.6)+' '
  }else if(state.room==='shore'){
    d='M550 383h55m-51-5h43v-17h-19v-10h-19v24m31-14-3-9h7m-11-6q4-12 13-6t-1-9 M571 378a5 5 0 1 1-10 0 M593 378a5 5 0 1 1-10 0'
  }
  $('chalk').innerHTML=d?'<path pathLength="1" d="'+d+'"/>':''
}
function clue(text){
  save();notify(text);close()
}
function objective(){
  if(state.room==='east'){
    if(!state.met)return ['pip','问问门里的孩子']
    if(!state.chalk)return ['desk','在走廊里找一截粉笔']
    if(!state.track)return ['pip','把粉笔递给皮普']
    return ['gate','沿山路去桦村学校']
  }
  if(state.room==='shore'){
    if(!state.mother)return ['deya','找皮普的母亲核对画迹']
    if(!state.wall)return ['wall','检查被封住的校门']
    return ['home','回庄园查旧渡口的钟架']
  }
  if(!state.ledger)return ['notes','翻阅旧调度簿']
  return ['rack','核对签条，决定怎样敲第二响']
}
let near=null
function nearby(){
  const p=walker.pose()
  near=null
  let distance=140
  for(const s of spots){
    const d=Math.hypot(p.x-s.x,p.y-s.y)
    if(d<distance){near=s;distance=d}
  }
  for(const s of spots)s.el.classList.toggle('near',s===near)
  $('hint').textContent=near?'E　'+near.label:'点击菱形调查　 ·　 J 手记'
}
function refresh(){
  spots=[];$('spots').replaceChildren()
  const [key,goal]=objective()
  $('place').textContent=sceneNames[state.room]+'　 /　'+({east:'周五夜',shore:'周六早',tower:'周六暮'})[state.room]
  $('goal').textContent=goal
  function spot(id,label,mx,my,x,y,action,done=false,w=123,h=117,face='up'){
    const el=button('',label,()=>act(s))
    el.removeAttribute('id');el.dataset.spot=id
    el.className='spot'+(id===key?' key':done?' done':'')
    el.innerHTML='<i></i><span>'+label+'</span>'
    el.setAttribute('aria-label',label)
    Object.assign(el.style,{left:mx+'px',top:my+'px',width:w+'px',height:h+'px'})
    const s={x,y,el,label,action,face}
    spots.push(s);$('spots').append(el)
  }
  if(state.room==='east'){
    spot('pip',state.chalk&&!state.track?'递出粉笔':'皮普',802,394,794,711,pip,state.track,140,230)
    spot('desk','翻找抽屉',342,679,345,811,desk,state.chalk,190,155)
    spot('clock','检查落地钟',1358,601,1350,804,clock,state.clock,110,235)
    spot('gate','下山去桦村',78,649,92,808,gate,false,145,205,'left')
  }else if(state.room==='shore'){
    spot('deya','黛娅',450,330,545,513,deya,state.mother,142,245,'left')
    spot('wall','封墙',577,350,608,486,wall,state.wall,100,155)
    spot('pier','旧码头',1105,169,1100,208,pier,state.pier,155,113,'right')
    spot('home','回庄园钟楼',668,816,666,841,home,false,166,117,'down')
  }else{
    spot('notes','调度簿',337,351,352,557,notes,state.ledger,198,143)
    spot('phone','乡线电话',1289,309,1276,552,phone,state.phone,142,149)
    spot('rack','三联钟架',802,185,802,563,rack,false,442,374)
    spot('view','水库',507,149,515,561,view,state.view,147,164)
  }
  nearby()
}
function act(s){
  if(!s||locked||mode!=='play')return
  held.clear()
  walker.go(s.x,s.y,()=>{if(mode==='play')s.action()},s.face)
}

// Investigation
function pip(){
  if(state.track)return talk([['皮普','我听见妈妈在墙那边敲了两下。我回了两下。她一定还在等我。']])
  if(!state.met){
    talk([
      ['皮普','先生，你知道怎么从这儿出去吗？我刚才试了六次。'],
      ['伊莱','他跑到我面前，一脚跨过铜条。我还没来得及伸手，他又从教室后门跑了进来。'],
      ['皮普','我在桦村学校等妈妈收工。天一直亮着……你那边怎么黑了？'],
      ['伊莱','门缝里塞得过东西吗？给我一截粉笔，咱们试试看。'],
      ['皮普','我的都画完了。'+(state.chalk?'你手里那截就行。':'你那边的桌上有白印子。')]
    ],()=>{state.met=true;clue('记下了　·　走不出去的教室')})
    return
  }
  if(!state.chalk)return talk([['皮普','桌上那几本书底下呢？老师总把粉笔藏在抽屉里。']])
  talk([
    ['伊莱','我把粉笔推过铜条。皮普一把接住，指尖却怎么也碰不到我的手。'],
    ['皮普','我画车头，你替我看看，它开出去没有？'],
    ['伊莱','两条线到了铜条就断了。车头呢？',()=>{state.track=true;drawChalk();audio.scratch()}],
    ['皮普','在你脚边呀。烟囱有点歪……要是你见到我妈，让她来接我，好吗？']
  ],()=>clue('新线索　·　消失的车头'))
}
function desk(){
  if(state.chalk)return talk([['抽屉','一叠旧调度单。每张都印着同一句话，“先退件，再接件”。']])
  talk([['旧书桌','抽屉里有半截裁缝用的白粉笔。桌角的调度单上印着六个小字。'],
    ['伊莱','“先退件，再接件。” 这里以前管过什么？']],()=>{
    state.chalk=true;clue('收起了半截白粉笔')
  })
}
function clock(){
  talk([['落地钟','钟摆还在走，指针却停在七点零三分。背板上刻着三行小字。'],
    ['伊莱','桦村、苇村、石堤。每个名字后面，都钉着一枚空钩。']],()=>{
    state.clock=true;clue('记下了三村的顺序')
  })
}
function gate(){
  if(!state.track)return talk([['伊莱','那孩子还在屋里。我得先想个办法，弄清门的另一边是哪儿。']])
  talk([['周六清晨','露西留下来陪皮普。我搭上收奶的车，沿山路往下走了两英里。'],
    ['车夫','你说去学校？昨儿夜里，那儿有个女人守着一堵墙，谁也劝不动。']],()=>change(()=>enter('shore')))
}
function deya(){
  talk([
    ['黛娅','别挡着我！我儿子在里面。昨晚我来接他，这儿只剩下一面墙。'],
    ['伊莱','他让我问你，火车头画得像不像。'],
    ['黛娅','这烟囱画歪了。是我儿子画的。他说火车跑得快，烟囱也得往后倒。'],
    ['黛娅','你听。我敲两下，他会回我的。',()=>audio.knock()],
    ['墙的另一边','咚。咚。',()=>audio.knock()]
  ],()=>{state.mother=true;clue('黛娅认出了车头')},false)
}
function wall(){
  talk([['封墙','铜条下面的粉笔线，和庄园里的一样宽。墙灰一碰就落，底下压着半块旧门牌。'],
    ['伊莱','“旧汀渡 · 候船一室”。教室怎么会用渡口的牌子？'],
    ['校舍领用簿','蓄水迁村。第一套门牌和应铃给了桦村学校，第二套给苇村诊所，第三套去了石堤宿舍。原钟架留在庄园。']
  ],()=>{state.wall=true;clue('新线索　·　候船一室')},false)
}
function pier(){
  talk([['旧码头','缆桩上刻着一高一低两道白线。下面那条石板路，我十一岁时走过。'],
    ['伊莱','母亲以前就站在那棵梨树下面等我。现在只剩半截树桩了。'],
    ['渡工','我年轻时在楼上接铃。拿错了货，摘下签条，下一响就能退回去。那儿还有只试铃。']
  ],()=>{state.pier=true;clue('记下了渡工的口述')},false)
}
function home(){
  if(!state.mother||!state.wall)return talk([['伊莱','得把墙上的画和旧门牌都弄清楚。黛娅也许能帮我。']],close,false)
  talk([['伊莱','把孩子接回来之前，你能先守在门口吗？'],
    ['黛娅','我哪儿也不去。你替我告诉他，今天不收床单了。']],()=>change(()=>enter('tower')),false)
}
function notes(){
  talk([['渡运调度簿','第一响接一室，第二响接二室，第三响接三室。空钩不接。每响之前，先看上次有没有退件。'],
    ['旧批注','摘下签条，下一响先送回原处。若要试手，用桌旁小铃。'],
    ['伊莱','我摘下试铃的夹条。轻轻一摇，接收窗里的搪瓷杯就不见了。',()=>audio.bell(true)],
    ['楼下的厨娘','喂！是谁把我那只缺了口的杯子还回来了？']
  ],()=>{state.ledger=true;clue('试验成功　·　下一响先退件')})
}
function phone(){
  if(state.phone)return talk([['苇村诊所','两位病人都安顿在隔壁。休息间已经空了。']])
  talk([['接线员','石堤的，先把听筒搁下。先生，您要哪儿？'],
    ['伊莱','请接苇村诊所。露西说，别叫她们自己走，有个姑娘昨天才生完孩子。'],
    ['苇村诊所','好。床单系在包袱上，一人一条。我等清点完再回你。'],
    ['片刻之后','两位病人都挪到了隔壁。你问的那间屋子，现在是空的。']
  ],()=>{state.phone=true;clue('苇村诊所　·　病人已撤离')})
}
function view(){
  talk([['伊莱','风从湖上来。我隔着玻璃看见山下那排灯，亮了一盏，灭了一盏。'],
    ['接收筒','……这里有人接吗？']],()=>{state.view=true;clue('一声来历不明的呼叫')})
}
function journal(){
  const entries=[
    ['六封信','每个收信人都被许诺独自继承灰汀庄园。'],
    state.met&&['门槛','皮普一过门槛，就从同一间教室里出来。'],
    state.chalk&&['调度单','“先退件，再接件。” '+(state.track?'粉笔已经交给皮普。':'口袋里有半截粉笔。')],
    state.track&&['铁轨','线条在铜条处中断。'+(state.mother?'黛娅认出了另一端的车头。':'不知另一半落在哪里。')],
    state.clock&&['落地钟','桦村、苇村、石堤。三个名字，三枚空钩。'],
    state.wall&&['门牌','一室是学校，二室是诊所，三室是宿舍。'],
    state.pier&&['老渡工','摘下签条，等下一声钟。'],
    state.ledger&&['试铃','摘签不会马上送回房间。下一响先退件，再接件。'],
    state.phone&&['接线记录','诊所休息间已清空。'],
    state.view&&['接收筒','有人在等一声回答。']
  ].filter(Boolean)
  card('伊莱的手记',entries.map(([title,text])=>'<p><b>'+title+'</b>'+text+'</p>').join('')+
    '<div class="rule"></div><small>下一步　'+objective()[1]+'</small>',[['back','收起手记',close,true]],close,'ledger')
}
function rack(){
  if(!state.ledger)return talk([['伊莱','签条上有三个人的名字。先查查桌上的调度簿，我不能拿孩子试错。']])
  const ticket=(i,name,owner,status)=>'<button class="ticket '+(state['tag'+i]===false?'off':'')+'" id="tag'+i+'" '+
    (i===3?'disabled':'aria-pressed="'+state['tag'+i]+'"')+'><small style="color:inherit">第 '+['','一','二','三'][i]+' 室</small><b>'+name+'</b><em>'+owner+'</em>'+status+
    '<strong>'+(i===3?'第三响生效':state['tag'+i]?'摘下签条':'放回签条')+'</strong></button>'
  const html='<small>第二响之前　 /　 轻触签条可摘下或放回。先退件，再接件。</small><div class="signs">'+
    ticket(1,'桦村学校','费恩 · 已接收',state.tag1?'皮普仍在东翼':'下一响送回')+
    ticket(2,'苇村诊所','露西 · 待接收',state.tag2?(state.phone?'将接入空房':'病人尚未撤离'):'本响不接收')+
    ticket(3,'石堤宿舍','康拉德 · 待接收','尚未轮到')+'</div><small>乡线电话　 /　'+(state.phone?'已确认病人转移':'还未向诊所报信')+'</small>'
  const o=card('渡运钟架',html,[['ring','拉动钟绳',review,true],['leave','先离开',close]],close,'ledger')
  for(const i of [1,2])$('tag'+i).onclick=()=>{
    state['tag'+i]=!state['tag'+i];save();audio.click();rack()
    $('tag'+i).focus({preventScroll:true})
  }
  return o
}
function review(){
  const warning=state.tag2&&!state.phone
  card('敲响第二声？',
    '<p class="'+(state.tag1?'warn':'')+'">一室　 /　'+(state.tag1?'签条还在。皮普会继续困在东翼。':'退回桦村。皮普能从校门出去。')+'</p>'+
    '<p class="'+(warning?'warn':'')+'">二室　 /　'+(warning?'两位病人将随房间被接到庄园。':state.tag2?'诊所已疏散，只接收空房间。':'跳过诊所，房间不移动。')+'</p>'+
    '<div class="rule"></div><small>钟响后进入本段尾声。结束后可以重新选择。</small>',
    [['confirm','确认敲钟',ring,true],['rethink','再看签条',rack],['leave','先离开',close]],rack)
}
function ring(){
  state.ending=true;save();audio.bell()
  change(()=>{
    drawEnd()
    const lines=state.tag1?
      [['庄园东翼','钟声停了。那扇门还在。'],['皮普','先生，这次是还没轮到我吗？']]:
      [['桦村学校','墙上的火车头往前挪了一小截。门从里面开了。'],
      ['黛娅','我摸到你了。看，妈妈手上还有肥皂沫。'],
      ['皮普','妈，你先别松手。我想再过一次门。']]
    if(state.tag2&&!state.phone)lines.push(['东翼传来新的敲门声','门后有人抱着毯子喊道，“这里是苇村诊所。有人能听见我吗？”'])
    talk(lines,ending,state.tag1)
  })
}
function drawEnd(){
  $('chalk').replaceChildren();$('locals').replaceChildren();$('air').replaceChildren()
  $('eli').hidden=true
  audio.outside(!state.tag1)
  if(state.tag1){
    $('set').style.backgroundImage='url("'+base+'06-threshold.png")'
  }else{
    $('set').style.backgroundImage='url("'+art+'return.png")'
    actor(1,540,498,144);actor(2,611,503,98)
  }
}
function ending(){
  drawEnd()
  const danger=state.tag2&&!state.phone
  const report=state.tag1?'教室留在东翼。黛娅仍在学校门外等候。':'皮普随教室回到了桦村。黛娅牵住了他的手。'
  const medical=danger?'两位病人随诊所被带到了庄园。':state.tag2?'苇村的两位病人已撤离。东翼多了一间空屋。':'苇村的房间留在原处，两位病人平安。'
  const panel=card(state.tag1?'还差一节车厢':danger?'门后的陌生人':'铁轨接上了',
    '<small>第二声钟　 /　 试玩片段结束</small><div class="rule"></div><p>'+report+'</p><p>'+medical+'</p>'+
    '<small>这是钟响后的即时结果。渡船的故事还未结束。</small>',
    [['retry','回到敲钟前',()=>{
      state.ending=false
      change(()=>enter('tower'))
    },true],['title','返回标题',title]],title)
  panel.firstChild.id='ending'
}
function sound(){
  muted=!muted;audio.mute(muted)
  $('waves').setAttribute('d',muted?'M22 12L30 20M22 20L30 12':'M21 12Q25 16 21 20M25 8Q33 16 25 24')
  $('sound').setAttribute('aria-label',muted?'打开音效':'关闭音效')
}
$('world').onclick=e=>{
  if(locked||mode!=='play')return
  const box=$('stage').getBoundingClientRect()
  const x=(e.clientX-box.left)/scale,y=(e.clientY-box.top)/scale
  if(state.room==='east'&&x>685&&x<916&&y<659){act(spots[0]);return}
  const marker=$('target')
  marker.style.left=(x-19)+'px';marker.style.top=(y-8)+'px'
  marker.className='';void marker.offsetWidth;marker.className='ping'
  walker.go(x,y)
}
$('journal').onclick=journal;$('menu').onclick=menu;$('sound').onclick=sound
window.addEventListener('keydown',e=>{
  const k=e.key.toLowerCase()
  if(e.ctrlKey||e.metaKey||e.altKey||locked)return
  const ok=k==='enter'||k===' '
  if(mode==='speech'){
    if(ok||k==='e'){e.preventDefault();if(!e.repeat)$('next')?.click()}
    return
  }
  if(k==='escape'&&closeAction){e.preventDefault();closeAction();return}
  if(k==='m'&&!e.repeat){sound();return}
  if(mode!=='play'){
    if(k==='j'&&$('back')&&!e.repeat)close()
    if(mode==='home'&&ok&&!e.repeat&&document.activeElement.tagName!=='BUTTON'){
      e.preventDefault();($('continue')||$('start'))?.click()
    }
    return
  }
  if(['w','a','s','d','arrowup','arrowdown','arrowleft','arrowright'].includes(k)){
    e.preventDefault();held.add(k);return
  }
  if(e.repeat)return
  if(k==='escape')menu()
  if(k==='j')journal()
  if(k==='e'||(ok&&document.activeElement.tagName!=='BUTTON')){
    e.preventDefault()
    if(near)act(near)
    else notify('靠近菱形标记再按 E，或直接点它。')
  }
})
window.addEventListener('keyup',e=>held.delete(e.key.toLowerCase()))
window.addEventListener('blur',()=>held.clear())
let tickTime=performance.now()
const down=(a,b)=>Number(held.has(a)||held.has(b))
function tick(t){
  const dt=Math.min(.08,(t-tickTime)/1000)
  tickTime=t
  if(mode==='play'&&!locked)walker.update(dt,down('d','arrowright')-down('a','arrowleft'),down('s','arrowdown')-down('w','arrowup'))
  requestAnimationFrame(tick)
}
title();requestAnimationFrame(tick)
})()
