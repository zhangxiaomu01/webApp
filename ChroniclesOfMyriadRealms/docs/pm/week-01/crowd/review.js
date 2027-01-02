'use strict';
const $=key=>document.getElementById(key);
const hair='玉簪披发 中分直披 侧分披肩 半束高髻 低束散发 云鬓侧披 高马尾 低马尾 短束冲天 双高束 双低束 节束长尾 道髻 低盘髻 双环髻 飞天髻 偏云髻 螺髻 单长辫 双垂辫'.split(' ');
const robe='月白 青玉 墨梅 逐风 藏夜 松岭 青囊 听雨 镇关 渡川'.split(' ');
const brow='清和 英气 温柔 沉静'.split(' ');
const female='圆润 鹅蛋 短圆 柔方 清秀长 饱满 娇小'.split(' ');
const male='圆润 清秀 方正 国字 清瘦长 宽厚'.split(' ');
const num=n=>String(n).padStart(2,'0');
const label=p=>[[p.male?'男脸 M':'女脸 F',num(p.face),(p.male?male:female)[p.face-1]],['眉眼 L',p.brow,brow[p.brow-1]],['发式 H',num(p.hair),hair[p.hair-1]],['衣装 W',num(p.robe),robe[p.robe-1]]];
let seed=0, view='bridge', slot=58, side=0, list='here';
const scene=()=>book.views.find(v=>v.key===view && v.variant===seed);
const people=()=>book.people.filter(p=>p.variant===seed);
const person=i=>people()[i];
const photo=(i,d=side)=>'images/p'+seed+'-'+num(i)+'-'+d+'.png';
function entries(){
    const query=$('search').value.trim().toLowerCase();
    let a=list==='all'?people():list==='hair'?people().slice(0,20).sort((a,b)=>a.hair-b.hair):
        scene().points.slice().sort((a,b)=>a.x-b.x||a.y-b.y).map(pt=>person(pt.slot));
    return a.filter(p=>[p.name,p.job,p.taste,p.code,...label(p).flat()].join(' ').toLowerCase().includes(query));
}
function pick(next){
    slot=next;
    const p=person(slot),pt=scene().points.find(q=>q.slot===slot);
    $('who').textContent=p.name;
    $('bio').textContent=p.job+' · '+p.age+' 岁';
    $('act').textContent=(pt?pt.activity:'画面外')+'　·　喜'+p.taste;
    $('look').innerHTML=label(p).map(([k,id,value])=>'<div><dt>'+k+id+'</dt><dd>'+value+'</dd></div>').join('');
    $('portrait').src=photo(slot);
    $('side').textContent=side?'看正面 ↻':'看背面 ↻';
    for(const b of document.querySelectorAll('[data-i]'))b.classList.toggle('current',Number(b.dataset.i)===slot);
}
function roll(){
    const a=entries();
    $('count').textContent=a.length+' 人';
    $('roll').innerHTML=a.map(p=>'<button data-i="'+p.slot+'" title="'+p.code+'"><span><img src="'+photo(p.slot)+'" alt=""></span><b>'+p.name+'</b><small>H'+num(p.hair)+' · '+hair[p.hair-1]+'</small></button>').join('');
    $('roll').querySelectorAll('button').forEach(b=>b.onclick=()=>{
        pick(Number(b.dataset.i));
        if($('turn').getBoundingClientRect().top<0)$('turn').scrollIntoView({block:'center'});
    });
    for(const b of $('scope').children)b.setAttribute('aria-pressed',b.dataset.list===list);
    $('prev').disabled=$('next').disabled=!a.length;
    pick(slot);
}
function render(){
    const v=scene();
    $('caption').textContent=v.name+'　'+v.time+(v.sky?' · 夜光预览':'')+'　×'+v.scale;
    $('street').src='images/'+v.key+'-'+seed+'.png';
    $('street').alt=v.name+' '+v.time;
    for(const b of $('views').children)b.setAttribute('aria-pressed',b.dataset.key===view);
    for(const b of $('seeds').children)b.setAttribute('aria-pressed',Number(b.dataset.seed)===seed);
    $('marks').replaceChildren();
    for(const pt of v.points.slice().sort((a,b)=>a.y-b.y)){
        const b=document.createElement('button');
        b.title=person(pt.slot).name+' · '+pt.activity;
        b.setAttribute('aria-label',b.title);
        b.dataset.i=pt.slot;
        Object.assign(b.style,{left:pt.x/14.4+'%',top:pt.y/8.4+'%',width:29*v.scale/14.4+'%',height:61*v.scale/8.4+'%'});
        b.onclick=()=>{list='here';$('search').value='';slot=pt.slot;roll();};
        $('marks').appendChild(b);
    }
    roll();
}
for(const v of book.views.filter(v=>v.variant===0)){
    const b=document.createElement('button');
    b.textContent=v.name;b.dataset.key=v.key;
    b.onclick=()=>{
        view=v.key;list='here';$('search').value='';
        if(!scene().points.some(pt=>pt.slot===slot))slot=scene().points[0].slot;
        render();
    };
    $('views').appendChild(b);
}
for(const b of $('seeds').children)b.onclick=()=>{seed=Number(b.dataset.seed);$('search').value='';render();};
for(const b of $('scope').children)b.onclick=()=>{
    list=b.dataset.list;$('search').value='';
    if(!entries().some(p=>p.slot===slot))slot=entries()[0].slot;
    roll();
};
$('turn').onclick=()=>{side=1-side;roll();};
$('search').oninput=()=>{
    if($('search').value)list='all';
    if(entries().length)slot=entries()[0].slot;
    roll();
};
function step(k){
    const a=entries(),i=a.findIndex(p=>p.slot===slot);
    if(a.length)pick(a[(i+k+a.length)%a.length].slot);
}
$('prev').onclick=()=>step(-1);
$('next').onclick=()=>step(1);
const dialog=document.querySelector('dialog'),movie=document.querySelector('video');
$('watch').onclick=()=>{dialog.showModal();movie.play();};
$('close').onclick=()=>dialog.close();
dialog.onclose=()=>movie.pause();
document.addEventListener('keydown',e=>{
    if(dialog.open||e.target.tagName==='INPUT')return;
    if(e.key==='ArrowLeft'||e.key==='ArrowRight')step(e.key==='ArrowLeft'?-1:1);
});
render();
