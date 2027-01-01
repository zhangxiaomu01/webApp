// Scene navigation stays in explore.js. Only explicit decisions advance time.
window.ManorCampaign=(()=>{
'use strict'
const $=id=>document.getElementById(id),E=window.Encounter,text=window.ManorStory,sound=window.manorSound
const slot='babel.grey.story.1'
const skillNames={shoot:'射击',dodge:'闪避',brawl:'斗殴',insight:'灵感',observe:'观察',aid:'急救'}
const presets=[['战地担架兵',35,55,50,45,50,65],['军列守卫',70,60,55,35,45,35],['渡口遗孤',30,45,35,75,65,50]]
const endings={release:'那根钉子',returning:'迟到二十三年',loss:'空床名单'}
const chapters=['第一章　六位唯一继承人','第二章　火车少了一节','第三章　九岁的鞋','第四章　末班渡船','尾声　门槛']
const pics={rent:'opening',letter:'opening',train:'train',dinner:'feast',first:'feast',east:'chalk',chalk:'chalk',school:'shore',ledger:'shore',trial:'tower',second:'tower',ship:'ferry',voice:'pier',cage:'tower',returning:'ferry',loss:'ferry',release:'pier',coat:'ferry',nail:'opening',trainEnd:'sun',emptyEnd:'shore',monday:'return'}
const events={yard:'树枝上的车票',shore:'水下的红伞',reeds:'空摇篮',dorm:'门背后的罚款单',study:'交班簿抄本',deyaHouse:'六把椅子'}
const fresh=()=>({bell:0,removed:[false,false,false],flags:{},log:[],hp:10,san:60,bandage:1,letter:1,ammo:0,hand:'',skills:null,page:'rent'})
let api,el,btn,place,s=fresh(),saved=false,persistent=true,pane,commands,initialCast,damaged=false
const settingsKey='babel.grey.options.1'
const integer=(n,max,min=0)=>Number.isInteger(n)&&n>=min&&n<=max
const recordObject=o=>!!o&&typeof o==='object'&&!Array.isArray(o)
const locations=new Set([...Object.keys(window.Fields),...window.tourPlaces.spots.map(([id])=>id)])
function validStats(v){
  return integer(v.hp,10)&&integer(v.san,60)&&integer(v.bandage,2)&&integer(v.letter,1)&&integer(v.ammo,2)
}
function validSave(v){
  if(!recordObject(v)||!validStats(v)||!v.hp||!v.san||!recordObject(v.skills)||!integer(v.bell,4))return false
  const scores=Object.keys(skillNames).map(k=>v.skills[k])
  if(!scores.every(n=>integer(n,75,30))||scores.reduce((a,b)=>a+b)!==300)return false
  if(!Array.isArray(v.removed)||v.removed.length!==3||!v.removed.every(x=>typeof x==='boolean'))return false
  if(!recordObject(v.flags)||!Array.isArray(v.log)||!v.log.every(l=>l&&[l.k,l.title,l.body].every(x=>typeof x==='string')&&locations.has(l.place)&&integer(l.bell,v.bell)&&v.flags[l.k]===true))return false
  if(Object.keys(v.flags).some(k=>!v.log.some(entry=>entry.k===k)))return false
  if(v.world!==undefined&&(!locations.has(v.world?.place)||!Array.isArray(v.world.visited)||!Array.isArray(v.world.met)||!recordObject(v.world.memory)))return false
  if(!['','bat','hook'].includes(v.hand)||(v.hand&&!v[v.hand]))return false
  const pages=v.bell===4?['verdict','monday','press','kitchen','threshold','end']:v.bell?[null]:['rent','letter','train',null]
  if(!pages.includes(v.page))return false
  if(v.bell&&!['hall','dinner','first'].every(k=>v.flags[k]))return false
  if(v.bell>=2&&!['east','chalk','school','ledger','trial','firstChoice','second'].every(k=>v.flags[k]))return false
  if(v.bell>=3&&(!v.flags.marta||!(v.flags.ship||v.flags.voice)))return false
  if(v.bell===4&&(!v.flags.rope||typeof v.breakSeal!=='boolean'))return false
  const f=v.fight
  if(f!=null){
    if(!v.bell||v.bell===4||!validStats(f)||!['fight','pier','won','down','safe','escaped'].includes(f.phase))return false
    if(!integer(f.foe,5)||!integer(f.round,10000,1)||![0,20].includes(f.bonus)||!Array.isArray(f.log)||!f.log.every(l=>typeof l==='string'))return false
    if(!Object.keys(skillNames).every(k=>f.skills?.[k]===v.skills[k]))return false
    if(f.roll&&(!integer(f.roll.value,100,1)||!integer(f.roll.target,100,1)))return false
    if(f.last&&(!integer(f.last.round,10000,1)||!integer(f.last.hp,10)||!integer(f.last.san,60)||!integer(f.last.foe,5)||!['pier','fight'].includes(f.last.phase)||(['dodge','shoot','bat','insight'].includes(f.last.id)&&!f.roll)))return false
  }
  return true
}
try{
  const raw=localStorage.getItem(slot)
  if(raw!==null){
    let old
    try{old=JSON.parse(raw)}catch{}
    if(validSave(old)){s=old;saved=true}else damaged=true
  }
}catch{persistent=false}
// Keep location and character decisions in the same commit as the bell and encounter.
// P09 used an independent world slot. Read it until the next save, never during a restart.
const storage={
  getItem(){
    if(!saved)return null
    if(s.world)return JSON.stringify(s.world)
    try{return localStorage.getItem('babel.grey.world.1')}catch{persistent=false;return null}
  },
  setItem(_,value){s.world=JSON.parse(value);save()}
}
function save(){
  if(!s.skills)return
  saved=true
  try{localStorage.setItem(slot,JSON.stringify(s))}
  catch{persistent=false;$('stage').classList.add('volatile')}
}
const done=k=>!!s.flags[k]
const time=()=>Math.min(s.bell,2)
const rooms=()=>Bells.rooms(s)
const result=()=>Bells.outcome(s)
function chapter(){return chapters[s.bell===1?(!done('chalk')?0:done('trial')?2:1):s.bell]}
function goal(){
  if(s.bell===4)return ['hall','周一结案']
  if(!done('hall'))return ['hall','查看钥匙板']
  if(!done('dinner'))return ['dining','入席对信']
  if(!s.bell)return ['dining','等玛塔叫甜点']
  if(!done('east'))return ['east','推开裂缝']
  if(!done('chalk'))return ['east','递给皮普粉笔']
  if(!done('school'))return ['school','和黛娅检查墙面']
  if(!done('ledger'))return ['school','翻开领用簿']
  if(!done('trial'))return ['tower','试验小铃']
  if(s.bell===1){
    if(!done('firstChoice'))return ['tower','决定第一室去留']
    if(!s.clinic&&!done('defer'))return ['kitchen','请露西通知诊所']
    return ['tower','核对第二响']
  }
  if(s.bell===2){
    if(!done('shoes'))return ['servants','翻看床下鞋盒']
    if(!done('wire'))return ['office','核对求救钟讯']
    if(!done('order'))return ['study','找出调度令']
    if(!done('marta'))return ['tower','和玛塔对质']
    return ['tower','重排三室签条']
  }
  return ['tower',!done('cage')?'揭开停试记录':!done('rope')?'让玛塔松手':'核对末响名单']
}
const target=()=>goal()[0]
const objective=()=>api.name(target())+'　·　'+goal()[1]
function schedule(cast){
  for(const p of cast)for(const k of ['places','work','lines'])p[k]=initialCast[p.id][k].slice()
  const change=(id,where,work,line)=>{
    const p=cast.find(a=>a.id===id),t=time()
    if(where)p.places[t]=where
    p.work[t]=work;p.lines[t]=line
  }
  if(s.bell)change('simon','office','摊开钟讯纸卷',done('wire')?'三次求救，三次回执。我父亲没有睡着。':'替我按住这一头。你看这三组孔眼，间隔一模一样。')
  if(s.bell===1){
    change('deya','school','守着校舍',done('chalk')?'这烟囱是他画的。他说火车跑得快，烟囱也得往后倒。':'你在山上也听见孩子喊了？那是我的皮普。')
    if(!done('chalk'))change('pip','east','摸索门缝','那边有人吗？我的粉笔滚到你脚边去了。')
    change('anna','clinic','整理床单','艾达站不起来。要是有辆板车，我和你能把母女俩一起送出去。')
    if(s.clinic){
      change('anna','cart','照看母女','她们都在棚里。你听，孩子睡着了。')
      change('lucy','kitchen','放下听筒','安娜说母女都出来了。这下可以放心了。')
    }
  }
  if(s.bell<2)return
  const [one,two,three]=rooms()
  if(s.rescue||!one.here){
    change('deya','deyaHouse','给儿子热牛奶','他非要我把厨房门卸了。也好，今晚咱们都敞着睡。')
    change('pip','deyaHouse','攥着妈妈的围裙','妈，你先别松手。我想再过一次门。')
  }
  if(!s.clinic){
    change('anna',null,'攥着枕套','艾达和孩子还留在里面。门框烫手，谁也推不开。')
    change('lucy',null,'敲打铜管','隔着墙也能听见婴儿在哭。摘掉第二条，答应我。')
    change('lida',null,'用指节敲筐沿','回声是从山上传过来的。')
  }
  if(!s.rescue&&one.here){
    change('marta',null,'守着钟绳','我知道他在等。他隔着门跟我说了。')
    change('finn',null,'翻找大衣口袋','你听见他说“再等一声”了？我一点儿也不敢听。')
    change('pip','east','把椅子拖到门边','我把册子给你们了。妈妈知道我还在这儿吗？')
    change('deya','school','贴着砖墙','皮普还在等。别让他再过一夜。')
    change('mia',null,'攥着晾衣绳','我把干床单叠好了。等黛娅把孩子接回家。')
    change('otto',null,'拿着折尺守门','墙上的线比早晨又长了一寸。')
    change('beth',null,'收拾托盘','我再去热一遍，孩子还没吃。')
  }else if(!s.rescue)change('pip',null,'把粉笔收进口袋','我答应等一声。你们叫我多等了一声。')
  if(s.rescue&&one.here)change('otto',null,'检查校舍门锁','好在这回先落了锁。门又不见了，里头可没孩子。')
  if(done('rope')){
    change('marta','tower','捧着童鞋',s.witness?'周一我会把每一个名字都告诉律师。':'绳子交给你了。让我坐一会儿。')
    if(s.companion){
      change('deya','tower','陪玛塔坐在窗前','一只鞋我拿着。玛塔，咱们坐在这儿等。')
      change('pip','deyaHouse','坐在门边','妈妈让我跟邻居待一会儿。她答应我，天黑也会回来。')
    }
  }
  change('ruben',null,'数门牌','我报给你听。东翼现在接了 '+rooms().filter(r=>r.here).length+' 间。')
  if(!two.here){
    change('nora',null,'在名字旁打勾','母女俩我都记上了。你来看看，还有谁没回来？')
    change('lucy',null,'核对姓名','门回来了，我再把两个人的名字念给你听。')
    change('anna',null,'守着病床','孩子醒了。她妈妈想回去拿一床厚被子。')
    change('lida',null,'编一只新筐','她在我手上睡着了。')
  }
  if(three.here){
    change('simon','office','记录宿舍消失的时刻','宿舍门不见了。你看，钟讯纸上又多了三个孔。')
    if(!s.crew){
      change('tao',null,'朝山上打灯','埃文和格里在宿舍。要是看得见我，叫他们回个信号。')
      change('nell',null,'护住灯芯','两个人都没出来。只要他们还在里面，这盏灯就不能灭。')
    }
  }
}
function sceneTime(id,t){
  if(s.bell<1)return t
  const [one,two]=rooms()
  if(id==='east')return one.here&&!s.rescue?1:two.here?2:0
  if(id==='school')return one.here?1:0
  if(id==='clinic')return two.here?2:0
  return t
}
function scene(id,t,indoor){
  const view=indoor(id,sceneTime(id,t))
  if(id==='dorm'&&rooms()[2].here){
    view.plate='sealed'
    view.h=155
  }
  // Only the child is on the far side of the impossible threshold.
  if(view.plate==='east')view.areas[1][1]=675
  return view
}
function bind(obj){
  api=obj;el=obj.el;btn=obj.btn
  // A P09 encounter can end without walking. Capture the restored world before
  // that first story-only save, even when TourState has no new visits to write.
  if(saved&&!s.world){
    const {place,time,visited,met,memory}=api.store.get()
    s.world={place,time,visited,met,memory}
  }
  try{
    const options=JSON.parse(localStorage.getItem(settingsKey))
    if(options?.muted===true)api.mute()
    if(options?.reduced===true)$('stage').classList.add('reduced')
  }catch{}
  $('stage').classList.toggle('volatile',!persistent)
  initialCast=Object.fromEntries(api.cast.map(p=>[p.id,{...p}]))
  $('actHere').onclick=investigate;$('task').onclick=journal;$('pack').onclick=pack
}
function here(id){
  place=id
  const local=jobs()
  $('stage').dataset.bell=s.bell
  $('stage').classList.toggle('rails',id==='east'&&done('chalk')&&sceneTime(id,time())===1)
  $('task').textContent=chapter().split('　')[0]+'　◆　'+objective()
  $('actHere').textContent='Q　'+(local.length?local[0][1]:'查看调查手记')
  $('actHere').classList.toggle('mainAction',target()===id)
  $('pack').textContent='B　行囊　·　生命 '+s.hp+'　理智 '+s.san
  $('region').textContent=['周五傍晚',done('chalk')?'周六清晨':'周五夜里','周六暮色','周六夜里','周一'][s.bell]+'　/　'+['未响','一响','二响','三响','末响'][s.bell]
}
function panel(title,body='',label=chapter(),art='',locked=false){
  const box=api.open('story')
  $('modal').setAttribute('aria-label',title)
  if(locked){
    $('modal').dataset.lock='1'
    $('body').tabIndex=-1
    $('body').focus({preventScroll:true})
  }
  if(art)el(box,'div','still '+art)
  pane=el(box,'section','folio')
  el(pane,'small','caption',label);el(pane,'h2','',title)
  if(body)el(pane,'p','prose',body)
  commands=el(pane,'div','actions')
  pane.scrollTop=0
}
function action(id,title,fn,desc='',disabled=false){
  const b=btn(commands,'',()=>{if(!b.isConnected||disabled)return;sound.click();fn()},'choice')
  b.dataset.action=id;b.disabled=disabled
  el(b,'span','',title)
  if(desc)el(b,'small','',desc)
  return b
}
function add(tag,cls,value){
  const node=el(pane,tag,cls,value);pane.insertBefore(node,commands);return node
}
function log(k,title,body){
  s.flags[k]=true;s.log.push({k,title,body,place,bell:s.bell})
}
function read(entry,back){
  panel(entry.title,entry.body,api.name(entry.place)+'　/　'+['钟响前','第一响后','第二响后','第三响后','末响后'][entry.bell],pics[entry.k])
  action('continue',back?'回到手记':'继续探索',back||api.close)
}
function record(k,title,body=text[k]){
  log(k,title,body);save();api.refresh();read(s.log.at(-1))
}
function home(){
  const box=api.open('home')
  $('modal').dataset.lock='1'
  $('modal').setAttribute('aria-label','灰汀庄园')
  const cover=el(box,'div','cover')
  el(cover,'small','','巴 别 塔　　 /　　 第 一 部')
  el(cover,'h1','','灰汀庄园')
  el(cover,'p','','北岸共和国　　·　　一九三四年秋')
  if(saved)btn(cover,s.page==='end'?'查看结案记录':'继续调查　　'+(s.bell===4?'尾声':s.page?'序章':chapter().split('　')[0]),resume,'primary').id='resume'
  btn(cover,saved?'重新开始':'开启调查',()=>card(0),saved?'':'primary').id='begin'
  el(cover,'small','saveStatus',damaged?'存档损坏，重新签名后将建立新存档':persistent&&api.store.get().persistent?'本机自动存档　 /　 WASD 移动　 Q 调查':'存档不可用，本次进度仅在页面保留')
  cover.querySelector('.primary').focus({preventScroll:true})
}
function card(i){
  const values=presets[i].slice(1)
  panel('伊莱 · 沃德','34 岁，修鞋匠。北境战场的弹片还留在左膝里。你记得最清楚的是哪段往事？','人物履历　/　签名后基础能力固定','opening',true)
  const tabs=add('div','tabs')
  presets.forEach(([name],n)=>btn(tabs,name,()=>card(n),n===i?'active':''))
  const grid=add('div','skills')
  const left=add('small','balance')
  const confirm=action('sign','签名出发',()=>{
    s=fresh();s.skills=Object.fromEntries(Object.keys(skillNames).map((key,j)=>[key,values[j]]))
    s.background=presets[i][0]
    damaged=false;api.store.reset();api.enter('manor');resume()
  },saved?'确认后覆盖这次调查的旧存档':'掷 D100 不高于能力即成功，1 大成功，100 大失败')
  action('cancel','返回封面',home)
  function update(){
    const n=300-values.reduce((a,b)=>a+b,0)
    left.textContent='剩余 '+n+' 点　·　先减后加，每项 30 至 75'
    confirm.disabled=n!==0
    Array.from(grid.children).forEach((row,j)=>{
      row.children[1].disabled=values[j]<=30
      row.children[2].textContent=values[j]
      row.children[3].disabled=!n||values[j]>=75
    })
  }
  Object.values(skillNames).forEach((name,j)=>{
    const row=el(grid,'div','stat');el(row,'span','',name)
    btn(row,'−',()=>{values[j]--;update()}).setAttribute('aria-label',name+'减一')
    el(row,'b')
    btn(row,'+',()=>{values[j]++;update()}).setAttribute('aria-label',name+'加一')
  })
  update()
}
function page(key){s.page=key;save();resume()}
function resume(){
  if(s.fight)return fight()
  if(!s.page)return api.close()
  if(s.page==='end')return ending()
  if(s.bell===4)return epilogue()
  const k=s.page
  panel(({rent:'最后一件家具',letter:'一封来信',train:'窗外的孩子'})[k],text[k],'序章　/　维岬港',pics[k],true)
  if(k==='rent'){
    for(const [id,label,hint] of [['chair','卖掉椅子','保留工具'],['tools','抵押修鞋工具','托木匠修理板车'],['promise','替房东白做一个月工','保留工具，欠下一份工钱']])
      action(id,label,()=>{s.rent=id;log('rent','临行前的房租',label+'。'+hint+'。');page('letter')},hint)
  }else if(k==='letter')action('train','拿起车票',()=>{log('letter','奥斯温的信',text.letter);page('train')})
  else action('arrive','在庄园下车',()=>{s.page=null;save();api.enter('manor');api.notice('走到主宅门口　·　Q 调查现场　·　G 快速前往')})
}
function boot(){home()}
function options(){
  try{localStorage.setItem(settingsKey,JSON.stringify({muted:api.muted(),reduced:$('stage').classList.contains('reduced')}))}
  catch{api.notice('偏好设置仅在本页生效')}
  menu()
}
function menu(){
  panel('灰汀庄园','方向键或 WASD 行走，Shift 跑步。走到门洞或路口可直接穿过。近景向左离开，门厅沿红毯向下回前庭。\nQ 调查现场　E 互动　J 手记　B 角色与行囊\nG 地点直达　R 人物　M 路线　H 隐藏界面\n数字键选择行动。调查、对话与赶路不会自动敲钟。',persistent&&api.store.get().persistent?'已在本机自动保存':'存档不可用')
  action('back','继续调查',api.close)
  action('sound',api.muted()?'开启音效':'关闭音效',()=>{api.mute();options()})
  action('motion',$('stage').classList.contains('reduced')?'跟随系统动态设置':'减弱动态效果',()=>{$('stage').classList.toggle('reduced');options()})
  action('home','回到封面',home)
}
function key(k,e){
  const locked=$('modal').dataset.lock
  const story=$('modal').dataset.mode==='story'
  if(!story&&!locked)return false
  if(k==='tab')return false
  if(e.repeat){e.preventDefault();return true}
  if(k==='escape'&&window.BattleView.skip())return true
  if(k==='escape'&&!locked){api.close();return true}
  if(!locked&&['g','m','r'].includes(k))return false
  if(!locked&&['j','n','b','q'].includes(k)){
    const toggle=({j:'records',n:'records',b:'skills'})[k]
    if(toggle&&pane.querySelector('.'+toggle))api.close()
    else shortcut(k)
    return true
  }
  if((k==='enter'||k===' ')&&document.activeElement.matches('button:not(#close)'))return false
  e.preventDefault()
  const choices=$('body').querySelectorAll('.choice')
  if(/^[1-9]$/.test(k))choices[Number(k)-1]?.click()
  if((k==='enter'||k===' ')&&choices.length===1)choices[0].click()
  return true
}

function report(root,rows){
  const table=el(root,'div','manifest')
  rows.forEach(r=>{
    const bar=el(table,'div','')
    el(bar,'b','',r.name+' · '+r.signer)
    el(bar,'span','',r.here?'接入东翼':'镇内')
    el(bar,'span',r.people.length?'risk':'safe',r.people.join('、')||'无人受困')
  })
}
function journal(){
  panel('调查手记',objective()+'　　·　　'+s.log.length+' 条记录')
  if(done('ledger'))report(add('div'),rooms())
  action('guide','前往'+api.name(target()),()=>api.enter(target()),'抵达后按 Q 调查，不会推进时间')
  action('places','查看全部地点　G',api.gallery,'可自由回访')
  action('items','人物与行囊　B',pack)
  if(done('trial')){
    add('p','sub',s.bell===1?(s.clinic?'艾达母女已撤出，可回钟楼核对第二响。':'第二响前可去苇镇奶车棚修车、诊所疏散，或去厨房请露西通知诊所。'):s.bell===2?(s.crew?'渡工已撤出。':'第三响前可到石堤镇渡工宿舍点名。')+'桦镇木工作坊可借长钩，值班房可借枪，西浮桥有一只账袋。':result().docked?'客渡已靠岸。末响前仍可摘条。':'客渡无法靠岸，末响将送回所有房间。')
  }
  const list=add('div','records')
  for(const item of s.log.slice().reverse()){
    const b=btn(list,item.title,()=>read(item,journal))
    el(b,'small','',api.name(item.place))
  }
}
function pack(){
  panel('伊莱 · 沃德','生命 '+s.hp+' / 10　　理智 '+s.san+' / 60　　'+s.background,'人物卡　/　固定基础能力')
  const grid=add('div','skills')
  Object.entries(skillNames).forEach(([k,n])=>el(grid,'div','stat',n+'　'+s.skills[k]+(k==='brawl'&&s.hand==='bat'?' ＋ 15':'')))
  const things=[s.rent==='tools'?'工具已抵押':'修鞋工具',s.gun?'手枪 · '+s.ammo+' 发':'',s.bat?'旧球棒':'',s.hook?'长钩':'',s.bag?'交班账袋':''].filter(Boolean)
  add('p','sub',things.join('　 /　 ')+'\n手持　'+({bat:'旧球棒',hook:'长钩'}[s.hand]||'空手'))
  for(const [key,title] of [['bat','球棒 · 斗殴 +15'],['hook','长钩 · 可远取账袋']]){
    if(s[key])action(key,(s.hand===key?'收起':'装备')+title,()=>{s.hand=s.hand===key?'':key;save();pack()})
  }
  for(const [key,n,stat,amount,max] of [['bandage','绷带','hp',3,10],['letter','家书','san',5,60]]){
    const gain=Math.min(max-s[stat],amount)
    action(key,n+' × '+s[key],()=>{s[stat]+=gain;s[key]--;save();here(place);pack()},(stat==='hp'?'生命':'理智')+(gain?' +'+gain:'已满'),!s[key]||!gain)
  }
  action('close','合上行囊',api.close,'D100 ≤ 目标即成功，1 大成功，100 大失败')
}
function test(k,title,skill,win,fail,apply){
  if(done(k))return
  const r=E.roll(s.skills[skill])
  const cost=r.success?0:r.value===100?5:2
  s.san=Math.max(0,s.san-cost)
  const shaken=!s.san
  if(shaken)s.san=10
  if(r.success&&apply)apply()
  record(k,title,'D100　'+r.value+' / '+r.target+'　·　'+r.grade+'\n'+(r.success?win:fail+'　理智 −'+cost)+(shaken?'\n同伴扶你坐下。回过神时，理智恢复至 10。':''))
}
function jobs(){
  const list=[]
  if(!s.skills)return list
  const offer=(id,title,fn,desc='')=>list.push([id,title,fn,desc])
  const note=(id,title,body)=>{if(!done(id))offer(id,title,()=>record(id,title,body))}
  const check=(id,title,skill,yes,no,apply)=>{
    if(!done(id))offer(id,title,()=>test(id,title,skill,yes,no,apply),skillNames[skill]+' '+s.skills[skill]+' · 失败理智 −2，大失败 −5')
  }
  const pickup=(key,title,body,apply)=>{if(!done(key))offer(key,title,()=>{apply();record(key,title,body)})}
  const b=s.bell
  if(place==='hall'){
    note('hall','查看钥匙板')
    if(b===0)offer('paper','翻看茶杯下的纸页',()=>{
      panel('冬赈物资签领人名单','上冬　／　北岸仓房　　第七批\n\n米娅　　　粗布二匹　　　　签收\n陶　　　　棉手套三副　　　代领\n……　　　煤油一桶　　　　水渍\n\n纸背一圈茶渍还没有干。','门房杂物')
      add('i','dryMark')
      action('put','把茶杯放回去',api.close)
    })
  }
  if(place==='dining'&&done('hall')&&!b){
    if(!done('dinner'))note('dinner','入席对信')
    else offer('first','等玛塔叫甜点',()=>{s.bell=1;sound.bell();record('first','第一响 · 墙纸裂开')},'第一响 · 桦镇学校')
  }
  if(place==='east'&&b){
    if(!done('east'))note('east','推开裂缝')
    else if(!done('chalk'))offer('chalk','从门缝递进粉笔',()=>{sound.scratch();record('chalk','火车少了一节')})
    if(b===1)check('shadow','辨认鞋尖的倒影','insight','水里有一扇船窗，窗后一个女人正剥梨。她用左手，和母亲一样。','你数到第六扇窗时，玻璃上忽然贴满了人的脸。')
    if(b>=2)offer('windows','逐扇查看接入的房间',()=>{
      panel('接收走廊','面前的每扇门都只能从另一边打开。')
      report(add('div'),rooms());action('back','回到走廊',api.close)
    })
  }
  if(place==='school'){
    if(done('chalk')&&!done('school'))note('school','和黛娅检查墙面')
    else if(done('school'))note('ledger','翻开领用簿')
    pickup('bat','借用器材棚的球棒','球棒上刻着一排比赛日期。握住它时，近身斗殴 +15。',()=>{s.bat=true;s.hand='bat'})
    if(s.rescue&&b===2)note('waitedBook','从空教室取值班簿','最后一页的值守人是玛塔·莱恩。皮普替你留了一支粉笔，夹在这一页。')
  }
  if(place==='workshop'){
    pickup('hook','借奥托的长钩','木柄有两道刻痕。站在岸上也够得到牵引绳。长件只能同时手持一件。',()=>{s.hook=true;s.hand='hook'})
    if(s.rent==='tools'&&b<2)note('repair','取下木匠配好的皮带','奥托在皮带上别了一张纸条。“给奶车棚的板车，多打了两个孔。”现在可以去修车了。')
  }
  if(place==='cart'&&b<2&&!s.clinic){
    if(s.rent!=='tools'||done('repair'))note('cart','修好板车的挽带','板车压过碎石路，垫着干草的车板没有再歪向一边。现在去诊所就能接人。')
    else offer('need','检查破损的皮带',()=>api.notice('工具已经抵押，去桦镇木工作坊取备用皮带。'))
  }
  if(place==='clinic'){
    if(done('ledger')&&b===1&&!s.clinic){
      if(done('cart'))pickup('evacuate','把艾达母女送到院里','安娜抱起女婴，艾达靠在板车的草垫上。第二室已空。',()=>{s.clinic=true})
      else check('aid','协助安娜用床单转移病人','aid','婴儿的呼吸渐渐均匀了。安娜举起两根手指，母女都到了院外。','艾达直冒冷汗。去奶车棚修车，或者请露西打电话。',()=>{s.clinic=true})
    }
    pickup('stock','取一包备用绷带','诊所的铁盒里还有一包干净的绷带。生命不足时可在行囊使用。',()=>s.bandage++)
  }
  if(place==='kitchen'&&done('ledger')&&b===1&&!s.clinic){
    pickup('phone','请露西通知诊所','“把婴儿抱稳，床单打结，去奶车棚等我。”接线员没有挂断。等了几分钟，安娜报来了艾达母女平安的消息。',()=>{s.clinic=true})
    if(!done('defer'))note('defer','暂不打电话','第二响仍会接入病房。若还有人没撤出，摘下第二张签条能救他们。')
  }
  if(place==='servants'&&b===2){
    note('shoes','翻看床下鞋盒')
    if(done('shoes'))note('key','私下向费恩要柜钥匙','“匙是我拿的。第一室也是我签的。”他把两样东西放下，“要我再答一次，先把孩子送出去。”')
  }
  if(place==='study'){
    if(b===2)note('order','找出拖轮调度令')
    check('carbon','侧光下辨认被刮掉的字','observe','合同空白处印着三十七户人家的拾柴权。你把拓印夹进康拉德的买卖契约。','纸背映出另一只正握笔的手。你赶紧合上契约。',()=>{s.carbon=true})
  }
  if(place==='office'&&b>=1){
    note('wire','和西蒙核对求救钟讯')
    pickup('gun','借值班房的旧手枪','你在借用簿上签字，取出一把民用手枪和两发子弹。柜门里贴着老陶的字条。“桥板滑，别朝灯打。”',()=>{s.gun=true;s.ammo=2})
    if(!s.crew&&b<3)check('roster','核对当班名册','observe','埃文和格里刚换下夜班，还在宿舍里睡觉。工头同意立刻把他们叫到院子里。','同一行姓名挤进了四种笔迹。去宿舍再点一次名。',()=>{s.crew=true})
  }
  if(place==='dorm'&&done('ledger')&&b<3&&!s.crew){
    pickup('crew','改在院里点名','你把名册和提灯搬到院里。埃文扣错两颗扣子，格里光着一只脚追出来。你让他们再数一次，宿舍里已经没人。',()=>{s.crew=true})
  }
  if(place==='dorm'&&rooms()[2].here)note('brick','轻敲封墙',s.crew?'砖缝里掉出一小截旧鞋带。埃文和格里都在院里，墙后静得出奇。':'你叩两下，墙后也叩两下。埃文喊格里别怕，山顶的钟声从他身后传来。')
  if(place==='pier'&&b>=1&&!done('pier'))offer('pier','调查第四双靴子',startFight,'可能遭遇敌人 · 可撤退')
  if(place==='deyaHouse'&&b===2&&s.rescue&&!s.crew)
    pickup('runner','请黛娅替你去宿舍传话','黛娅把皮普交给邻居，抄奶车道跑了一趟。埃文和格里都已在院子里。',()=>{s.crew=true})
  if(place==='tower'){
    if(done('ledger')&&!done('trial'))offer('trial','摘夹条，摇响试验小铃',()=>{sound.bell(true);record('trial','搪瓷杯的往返')},'不会推进主钟')
    if(b===1&&done('trial')){
      if(!done('firstChoice'))offer('choose','决定第一室去留',choose)
      else offer('bell2','核对第二响',second)
    }
    if(b===2&&done('shoes')&&done('order')&&done('wire')){
      if(!done('marta'))offer('marta',done('key')?'用费恩的钥匙开柜，向玛塔对质':'拿鞋盒里的印信蜡纸向玛塔对质',()=>record('marta','第六封信的寄信人',text.marta+'\n\n'+(done('key')?'钟柜里挂着三张签条。':'她打开钟柜。')+'第一室是费恩，第二室是露西，第三室是康拉德。三副不同的嗓子，都答过“这里有人接”。'))
      else offer('rack','重排三室签条',rack)
    }
    if(b===3){
      if(!done('cage'))note('cage','揭开停试记录')
      else if(!done('rope'))offer('rope','请玛塔松手',rope)
      else offer('last','核对末响名单',last)
    }
  }
  if(events[place]&&!(place==='dorm'&&rooms()[2].here))note(place,events[place])
  if(place==='manor'&&!done('hall'))offer('foyer','前往主宅',()=>api.enter('hall'),'也可走进石泉北面的正门')
  if(s.bell&&place==='hall')offer('status','查阅当前调查记录',journal)
  return list
}
// Object on the plate, then the point at which the investigator can reach it.
const clues={
  hall:[654,446,648,681],dining:[760,468,760,692],east:[805,624,800,711],
  kitchen:[763,450,770,640],study:[788,510,791,653],servants:[1196,540,1190,650],
  tower:[807,300,807,571],yard:[867,432,867,565],school:[854,489,854,637],
  workshop:[594,478,594,635],shore:[902,525,904,635],deyaHouse:[683,473,683,723],
  clinic:[671,383,671,546],reeds:[1316,400,1288,550],cart:[899,547,899,664],
  office:[790,414,790,556],dorm:[805,514,805,624],pier:[700,564,700,616]
}
function marker(id){
  if(id!==place)place=id
  const first=jobs()[0]
  if(!first||!clues[id]||['paper','status','windows'].includes(first[0]))return
  const spot=id==='school'&&!rooms()[0].here?[815,342,830,445]:id==='clinic'&&rooms()[1].here?[671,430,671,632]:id==='dorm'&&rooms()[2].here?[799,417,803,594]:clues[id]
  return [...spot,first[1]]
}
function investigate(){
  const list=jobs()
  if(!list.length)return journal()
  panel(api.name(place),place===target()?'◆　'+goal()[1]:'主线　·　'+objective(),chapter()+'　/　现场调查')
  for(const args of list)action(...args)
  action('back','继续走动',api.close)
}
function inTalk(nav,id){
  const links={pip:'east',deya:'school',lucy:'kitchen',marta:'tower',finn:'servants',nora:'dining',anna:'clinic',konrad:'study',simon:'office'}
  if(links[id]===place&&jobs().length)btn(nav,'调查现场',investigate)
  else btn(nav,'查看行踪',api.roster)
}
function shortcut(k){if(k==='q')investigate();else if(k==='b')pack();else journal()}
function choose(){
  panel('第一室的签条','只要现在摘下，第二响就会先把教室送回。皮普还能替你够到柜顶的旧册子。','试验小铃　/　下一响先退件')
  action('rescue','现在摘条，让皮普回家',()=>{s.rescue=true;record('firstChoice','先送孩子回家','铜夹落进掌心。通知黛娅，第二响在校门外等他。空教室里那本册子可以稍后再拿。')})
  action('wait','请皮普再等一响',()=>{s.rescue=false;record('firstChoice','皮普的值班簿',text.wait)},'先借册子，第一条留在架上')
}
function second(){
  panel('拉响第二声？',(s.rescue?'第一条已摘下，皮普将回到学校。':'第一条还在，皮普会继续受困。')+'\n'+(s.clinic?'病房已清空，艾达和女儿都在外面。':'病房还有艾达母女。现在可去厨房请露西打电话。')+'\n第二响后，只能靠撤签把未疏散的人送回去。')
  if(!s.clinic)action('phoneRoute','先去厨房',()=>api.enter('kitchen'))
  action('ring2','确认 · 第二响',()=>{
    s.bell=2;sound.bell()
    record('second','第二响 · 两扇门',text.second+'\n'+(s.rescue?'校门重新开了。黛娅一把抱住皮普。':'皮普还在门边等。')+(s.clinic?'第二室空无一人。':'第二室里传来一声婴儿的啼哭。'))
  })
  action('cancel','再去查查',api.close)
}
function rack(){
  panel('三室签条','先摘条，下一响才会退回房间。第三响接入宿舍。三室齐全时，客渡才能靠岸。','第三响前　/　调整会自动保留')
  pane.classList.add('rack')
  const next=Bells.rooms({...s,bell:3})
  report(add('div'),next)
  add('small','balance','上表为第三响后的预计位置。'+(!s.crew?'还可去宿舍疏散工人。':'渡工均在院外。'))
  if(s.rescue)action('reconnect',s.reconnect?'取消重接空教室':'请费恩重接空教室',()=>{
    s.reconnect=!s.reconnect;s.removed[0]=false;save();rack()
  },'黛娅锁好空教室，费恩用原钥匙再应一次铃')
  next.forEach((r,i)=>{
    if(!i&&s.rescue)return
    action('strip'+i,r.name+'　'+(s.removed[i]?'撤销摘条':'摘下签条'),()=>{s.removed[i]=!s.removed[i];save();rack()},s.removed[i]?'签条已摘，下响生效':'保留在架')
  })
  action('check3','检查第三响',third,result().docked?'客渡将靠岸':'三室未齐')
  action('back','暂离钟楼控制台',api.close)
}
function third(){
  const out=result()
  panel('确认第三响',out.docked?'三室齐全。客渡将贴近二楼。末响仍可撤签。':'东翼将有空位。客渡无法靠岸，末响会送回所有人。')
  report(add('div'),Bells.rooms({...s,bell:3}))
  action('ring3','拉下钟绳',()=>{
    s.bell=3;sound.bell()
    const k=out.docked?'ship':'voice'
    record(k,'第三响 · '+(out.docked?'贴岸':'接收筒'),text[k])
  })
  action('return','回到钟架',rack)
}
function rope(){
  panel('“让我再等一会儿。”','玛塔把那双鞋藏在围裙里。“他只要伸出一只脚来，我就知道买小了没有。”')
  action('witness','把停试记录读给她听',()=>{s.witness=true;record('rope','空下来的手','她听到鸽笼时松了手。“叫他们周一来问我。哪根绳子是谁接的，我记得。”')})
  if(s.rescue||!rooms()[0].here)action('deya','请黛娅陪她等',()=>{s.witness=true;s.companion=true;record('rope','等候','黛娅接过童鞋，把一只放在自己膝上。她们约好周一一起去见律师。')})
  action('alone','自己接过钟绳',()=>{s.witness=false;record('rope','守在窗边的人','玛塔攥紧鞋带，不再作声。门房进来，扶她坐在接收窗前。')})
}
function last(){
  const out=result()
  panel('第四格 · 交讫','本次呼叫将在末响结束。请逐一核对在场人员。')
  report(add('div'),rooms())
  action('release',out.docked?'摘一条，送所有人回家':'让所有房间复位',()=>confirmLast(true),'失去接回船客的机会')
  if(out.docked)action('exchange','保留三条，接回船客',()=>confirmLast(false),out.lost.length?'将失去 '+out.lost.join('、'):'三间空屋，无人被换走')
}
function confirmLast(breakSeal){
  const out=Bells.outcome({...s,breakSeal})
  panel('末响不可撤销',out.lost.length?'下面的人将随船消失，再也不能回来。\n\n'+out.lost.join('　·　')+'\n\n你仍要让船客上岸吗？':breakSeal?'三室全数归还。你再也无法确认那是不是母亲。':'让船客走进三间空屋。二十三年没有在他们身上经过。')
  action('ring4','确认 · 第四响',()=>{s.breakSeal=breakSeal;s.bell=4;sound.bell();page('verdict')})
  action('return','重新考虑',last)
}
function epilogue(){
  const out=result()
  function show(k,title){panel(title,text[k],chapter(),pics[k],true)}
  switch(s.page){
    case 'verdict':
      show(out.ending,'第四响 · '+endings[out.ending])
      action('monday','卸下钟舌，等律师到来',()=>page('monday'));break
    case 'monday':
      show('monday','清偿之后')
      action('donate','让出份额，赎回学校',()=>{s.donate=true;page('press')})
      action('keep','留着钱，回城租铺',()=>{s.donate=false;page('press')});break
    case 'press':
      panel('诺拉的校样',(out.lost.length?'“先别放进死者栏。家属还没点头。”她把那行铅字拣回来，排进寻人栏。':'诺拉给旧船难的家属递去校样，请他们逐一确认姓名。')+'\n西蒙把父亲的钟讯纸卷放在调度令旁边。',chapter(),'',true)
      action('publish','刊登调度令和钟讯',()=>{s.publish=true;page('kitchen')},'隐去旅客私事，澄清西蒙父亲的责任')
      action('seal','将原件封存，交给家属',()=>{s.publish=false;page('kitchen')});break
    case 'kitchen':
      show(out.ending==='release'?'nail':'coat','黛娅的厨房')
      action('next','走到门口',()=>page('threshold'));break
    case 'threshold':
      show(out.lost.includes('皮普')?'emptyEnd':'trainEnd','门槛')
      action('finish','合上手记',()=>page('end'));break
  }
}
function ending(){
  const {ending,lost}=result()
  panel(endings[ending],(lost.length?'随船失踪　'+lost.join('、'):'当夜没有人失踪。')+'\n'+(s.donate?'桦镇凑齐了赎回学校的钱。':'伊莱在维岬港租下一间小铺。')+'\n'+(s.publish?'钟讯登报，西蒙的父亲洗清了污名。':'调度令留在家属手里。')+'\n'+(s.witness?'玛塔主动出面作证。':'玛塔被带去问讯。')+'\n'+(s.bag?'你交出账袋，工头补签了换班记录。':'交班簿的页边，仍少一行批注。')+(done('carbon')&&s.carbon?'\n康拉德放弃出售林地。':'')+(s.rent==='promise'?'\n房东的鞋还要再补一个月。':''),'第一部　/　灰汀庄园　·　完',ending==='release'?'shore':'ferry',true)
  add('small','balance',api.store.get().visited.length+' 处到访　/　'+api.store.get().met.length+' 人交谈　/　'+s.log.length+' 条记录')
  action('home','返回封面',home)
  action('again','重新建卡',()=>card(0))
}

function startFight(){
  s.fight=E.create({...s,hasBat:s.hand==='bat',hasHook:s.hand==='hook'})
  save();fight()
}
function fight(previous){
  const f=s.fight,combat=f.phase==='fight',ended=!combat&&f.phase!=='pier'
  const found=['safe','won'].includes(f.phase)
  const lastLines=f.log.slice(f.from??0).filter(l=>!l.includes('D100')).join(' ')
  panel(ended?(found?'铁链沉入水下':'回到岸边'):combat?'第四双靴子':'桥板上的脚步',lastLines||'铁链擦过栏杆，火星洒进水里。',combat?'浮桥　/　第 '+f.round+' 回合':'石堤镇　/　西浮桥','battle',true)
  const still=$('body').querySelector('.battle')
  window.BattleView.render(still,f,previous,f.last?.id)
  if(combat)add('small','risk','下一手　'+E.intent(f)+(f.bonus?'　／　攻击 +20':''))
  const move=(id,title,desc,disabled)=>action(id,title,()=>{
    const n=E.act(f,id)
    if(n===f)return
    n.from=f.log.length
    n.last={id,phase:f.phase,round:f.round,hp:f.hp,san:f.san,foe:f.foe}
    s.fight=n;save()
    fight(f)
  },desc,disabled)
  if(ended){
    action('leave','离开浮桥',()=>{
      window.BattleView.skip()
      for(const key of ['hp','san','ammo','bandage','letter'])s[key]=f[key]
      if(f.phase==='down'){s.hp=Math.max(3,s.hp);s.san=Math.max(10,s.san)}
      s.fight=null;s.bag=found
      record('pier',found?'防水账袋':'没带回来的原件',(found?'工头的手批还在。“为省灯油，交班一律挤在宿舍。违者扣薪。”这回他没法再抵赖了。':'原件留在桥上。庄园书房还存有交班簿抄本，仍能查到班次。')+(f.phase==='down'?'\n露西把你救醒。已用物资不会返还。':'')+'\n\n'+f.log.join('\n'))
    });return
  }
  if(!combat){
    if(f.hasHook)move('hook','用长钩勾住牵引绳','安全取回账袋')
    move('insight','凝视水面','灵感 '+f.skills.insight+' · 失败理智 −2，大失败 −5',f.tried)
    move('approach','跨过铁链','进入战斗')
    move('retreat','放弃原件','回书房查抄本')
  }else{
    commands.classList.add('two')
    move('bat',f.hasBat?'挥动球棒':'徒手攻击','斗殴 '+Math.min(100,f.skills.brawl+(f.hasBat?15:0)+f.bonus)+' · 伤害 '+(f.hasBat?2:1))
    move('shoot','射击 × '+f.ammo,'射击 '+Math.min(100,f.skills.shoot+f.bonus)+' · 伤害 4',!f.ammo)
    move('dodge','闪避','闪避 '+f.skills.dodge+' · 成功后攻击 +20')
    move('bandage','绷带 × '+f.bandage,'生命 +'+Math.min(3,10-f.hp)+' · 一回合',!f.bandage||f.hp===10)
    move('letter','家书 × '+f.letter,'理智 +'+Math.min(5,60-f.san)+' · 一回合',!f.letter||f.san===60)
    move('flee','逃回岸上','放弃账袋')
  }
}
return {storage,bind,here,schedule,scene,time,target,objective,boot,inTalk,journal,shortcut,key,menu,marker}
})()


