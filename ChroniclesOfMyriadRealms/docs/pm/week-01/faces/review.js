'use strict';
const $ = name => document.getElementById(name);
const {ids,version,profiles} = catalogue;
const old = id => id.charAt(0)+'00';
const isOld = id => id===old(id);
const gender = id => id.startsWith('F')?'女':'男';
const nameOf = id => isOld(id)?'旧版':profiles[id].key.split(' ').pop();
const label = id => id+' '+gender(id)+' · '+nameOf(id);
const people = ['F00',...ids.slice(0,7),'M00',...ids.slice(7)];
const cameras = {
  front:['正面','正面 · 俯 20°','Blender 正交近景，600 × 600。'],
  angle:['斜侧','转向 55° · 俯 10°','看颊面转入下颌的弧线，512 × 512。'],
  side:['侧面','转向 89° · 平视','看鼻、唇、下巴以及领口，512 × 512。'],
  inspect:['实景放大','桥西 · 4.4 倍','独立试玩的检查镜头，320 × 384。'],
  near:['白芦津近景','桥西 · 2.45 倍','白芦津实拍，206 × 212。'],
  street:['常规视距','桥西 · 0.87 倍','实拍 112 × 112，保留人物原始大小。'],
  lamp:['桥灯夜景','桥灯 · 2.45 倍','夜间实拍，206 × 212。']
};
const art = {front:'',angle:'angle/',side:'side/'};
function src(view,id){
  const base = view in art ? '../../../art/d65/'+version+'/'+art[view] : 'plates/'+view+'/';
  return base+id+'.png';
}
function button(text,click){
  const b = document.createElement('button');
  b.textContent=text; b.onclick=click;
  return b;
}
function mark(b,value){b.setAttribute('aria-pressed',String(value))}
function choices(group,items,active,choose){
  $(group).replaceChildren(...Object.entries(items).map(([key,text])=>{
    const b=button(text,()=>choose(key));
    b.dataset.key=key; mark(b,key===active);
    return b;
  }));
}
function reflect(group,active){
  for(const b of $(group).children) mark(b,b.dataset.key===active);
}
function image(view,id,description){
  const pic=new Image();
  pic.src=src(view,id);pic.alt=label(id)+' · '+description;
  return pic;
}
let view='front', selected='F01', showOld=false, place='nearTown', pose='idle', focusFace=true;
let pairView=view, flip=false;
const cameraNames=Object.fromEntries(Object.entries(cameras).map(([v,[name]])=>[v,name]));
function board(){
  reflect('camera',view);
  const [,title,caption]=cameras[view];
  const allowFocus=view in art||view==='inspect';
  const focused=allowFocus&&focusFace;
  $('detail').disabled=!allowFocus;
  mark($('detail'),focused);
  $('title').textContent=(view in art?'人族近景':'白芦津实拍')+'　/　'+title+(focused?'　·　脸部特写':'');
  $('styling').textContent='H13 露额　·　清和眉眼　·　月白　/　'+version.toUpperCase();
  $('caption').textContent=caption+(showOld?'　00 是同性别的 D61 对照。':'');
  const grid=$('gallery');
  grid.dataset.kind=view;
  grid.classList.toggle('focused',focused);
  grid.classList.toggle('old',showOld);
  const cards=(showOld?people:ids).map(id=>{
    const card=button('',()=>openPair(id));
    card.className='card'+(isOld(id)?' oldface':'');
    card.setAttribute('aria-label','对照 '+label(id));
    card.dataset.id=id;
    const photo=document.createElement('span');
    photo.className='photo';photo.append(image(view,id,title));
    const name=document.createElement('span');
    name.className='name';
    const code=document.createElement('span');
    code.className='code';code.textContent=id;
    name.append(code,nameOf(id));card.append(photo,name);
    return card;
  });
  const note=document.createElement('div');
  note.className='info';
  note.innerHTML='<b>大千录</b><span>人族　女七 · 男六</span>';
  if(showOld)note.innerHTML='<b>对照</b><span>00 为旧版</span>';
  grid.replaceChildren(...cards,note);
}
choices('camera',cameraNames,view,key=>{view=key;board()});
$('detail').onclick=()=>{focusFace=!focusFace;board()};
$('toggleOld').onclick=()=>{
  showOld=!showOld;
  mark($('toggleOld'),showOld);
  $('toggleOld').textContent=showOld?'收起旧版':'加入旧版';
  board();
};
const places={nearTown:'桥西近景',streetTown:'常规视距'};
const lighting={sunset:'落日',lamp:'桥灯',hall:'丹房',run:'奔跑'};
const comments={
  nearTown:'桥西日光，俯角 38°，2.45 倍。看下颌与衣领的间距。',
  streetTown:'桥西日光，俯角 38°，0.87 倍。此处更容易认出发型和服饰。',
  sunset:'桥西夕光。观察暗侧脸颊的边缘。',
  lamp:'夜间桥灯。留意下巴与领口之间的阴影。',
  hall:'丹房日光。比较脸侧明暗过渡。',
  run:'桥西跑步第 8 帧，朝南。'
};
function scene(){
  $('activeName').textContent=label(selected);
  reflect('place',place);reflect('position',place);reflect('picker',selected);
  $('bailu').src=src(place,selected);
  $('bailu').alt=label(selected)+' · '+(places[place]||lighting[place]);
  $('context').textContent=comments[place];
  const full=['F03','M04'].includes(selected)&&place.endsWith('Town');
  $('openTown').href=src(full?place.replace('Town','Full'):place,selected);
  $('openTown').textContent=full?'打开完整游戏画面 ↗':'打开原图 ↗';
}
const dirs=['南','西南','西','西北','北','东北','东','东南'];
const motions={idle:'站立',walk:'行走',sword:'出剑'};
function poses(){
  reflect('poses',pose);
  $('viewsTitle').textContent=selected+'　转身与动作';
  $('directions').classList.toggle('four',pose==='sword');
  const views=pose==='sword'?[['cut','挥砍 · 25'],['rise','上挑 · 19'],['thrust','突刺 · 31'],['sweep','横劈 · 18']]
    :dirs.map((d,i)=>[pose==='idle'&&i===0?'near':pose+i,d]);
  $('directions').replaceChildren(...views.map(([v,text])=>{
    const a=document.createElement('a');
    a.className='plate';a.href=src(v,selected);a.target='_blank';a.rel='noopener';
    const desc=document.createElement('span');desc.textContent=text;
    a.append(image(v,selected,text),desc);
    return a;
  }));
  $('motionInfo').textContent=({idle:'待机第 0 帧。背面头发盖住脸，同组看起来相同。',walk:'行走第 10 帧。各方向截取同一时刻。',sword:'四式分别取攻击过程中的一帧，数字是帧号。出剑时显示佩剑和剑鞘。'})[pose]+'　点击可看原图。';
}
function select(id){
  selected=id;scene();poses();
  document.dispatchEvent(new CustomEvent('select-face',{detail:id}));
}
function shift(step){
  const id=ids[(ids.indexOf(selected)+step+ids.length)%ids.length];
  select(id);
  if($('dialog').open){
    if(isOld($('left').value)) $('left').value=old(id);
    $('right').value=id;pair();
  }
}
const move=k=>{place=k;scene()};
choices('place',places,place,move);
choices('position',lighting,place,move);
choices('picker',Object.fromEntries(ids.map(id=>[id,id+' '+nameOf(id)])),selected,select);
choices('poses',motions,pose,k=>{pose=k;poses()});
$('prev').onclick=$('back').onclick=()=>shift(-1);
$('next').onclick=$('forward').onclick=()=>shift(1);
for(const side of ['left','right']){
  for(const id of side==='left'?people:ids)$(side).add(new Option(label(id),id));
  $(side).onchange=()=>{
    if(side==='right'){
      select($('right').value);
      if(isOld($('left').value))$('left').value=old(selected);
    }
    pair();
  };
}
function pair(){
  reflect('pairViews',pairView);
  mark($('same'),flip);$('same').textContent=flip?'还原左图':'左图切到右图';
  $('left').disabled=flip;
  const left=$('left').value,right=$('right').value;
  for(const [key,id] of [['a',flip?right:left],['b',right]]){
    $(key).src=src(pairView,id);$(key).alt=label(id);
    $(key+'link').href=$(key).src;
  }
  $('pairTitle').textContent=flip?'同位查看　/　'+label(right):left+'　与　'+right;
  const info=flip?'左图暂时显示右图。再次切换可看同一位置的变化。':gender(left)!==gender(right)?'跨性别对照会同时改变眉眼细节和肩饰。':'两图发型、眉眼、姿态和机位相同。';
  $('explanation').textContent=info+'　点击图片看原图，左右键换右图，Esc 关闭。';
  document.dispatchEvent(new CustomEvent('pair-updated',{detail:{ids:[flip?right:left,right],info}}));
}
choices('pairViews',cameraNames,view,v=>{pairView=v;pair()});
function openPair(id){
  const previous=selected;
  if(!isOld(id))select(id);
  else if(gender(id)!==gender(selected))select(id.charAt(0)+'01');
  const base=selected[0]+(selected.endsWith('01')?'02':'01');
  $('left').value=isOld(id)||showOld?old(selected)
      :(previous!==selected&&gender(previous)===gender(selected)?previous:base);
  $('right').value=selected;
  flip=false;pairView=view;
  pair();$('dialog').showModal();
}
$('same').onclick=()=>{flip=!flip;pair()};
$('reset').onclick=()=>{flip=false;$('left').value=old(selected);pair()};
$('compare').onclick=()=>openPair(selected);
for(const [l,r] of [['F01','F07'],['F04','F06'],['F02','F05'],['M01','M02'],['M03','M06'],['M04','M05']]){
  const b=button(l+' / '+r,()=>{
    flip=false;
    $('left').value=l;$('right').value=r;
    select(r);pair();
  });
  b.title=label(l)+' 与 '+label(r);
  $('shortcuts').append(b);
}
$('close').onclick=()=>$('dialog').close();
document.addEventListener('keydown',e=>{
  if(e.target.matches('select,input')||e.altKey||e.ctrlKey||e.metaKey)return;
  if(['ArrowLeft','ArrowRight'].includes(e.key)){
    e.preventDefault();shift(e.key==='ArrowLeft'?-1:1);
  }
});
board();scene();poses();
