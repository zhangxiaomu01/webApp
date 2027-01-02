'use strict';
const $=id=>document.getElementById(id);
const [hairNames,hairHex]=[palettes.slice(0,6).map(c=>c[0]),palettes.slice(0,6).map(c=>c[1])];
const [skinNames,skinHex]=[palettes.slice(6).map(c=>c[0]),palettes.slice(6).map(c=>c[1])];
const people=['白衣女修',...pair.map(p=>p.name)];
let model=0,hair=2,skin=2,dir=0,back=1;
const path=(m,h,s,b)=>'pictures/'+[m,h,s,b].join('-')+'.png';
function buttons(who,names,selected,choose,colors){
 const pane=$(who);
 if(!pane.children.length)names.forEach((label,i)=>{
   const option=document.createElement('button');
   if(colors){
     const swatch=document.createElement('i');
     swatch.style.background='#'+colors[i];
     option.appendChild(swatch);
   }
   option.appendChild(document.createTextNode(label));
   option.onclick=()=>{choose(i);refresh()};
   pane.appendChild(option);
 });
 Array.from(pane.children).forEach((b,i)=>b.setAttribute('aria-pressed',i===selected));
}
function figures(elem,original){
 const container=$(elem);
 if(container.dataset.pose===String(back))return;
 container.dataset.pose=back;
 container.replaceChildren();
 pair.forEach((p,i)=>{
    const row=document.createElement('div');
    const img=document.createElement('img');
    const b=document.createElement('b');
    const h=original?0:p.Hair,s=original?0:p.Skin;
    img.src=path(i+1,h,s,back);
    img.alt=p.name;
    b.textContent=p.name+' · '+hairNames[h]+' / '+skinNames[s];
    row.append(img,b);
    container.appendChild(row);
 });
}
function refresh(){
 buttons('models',people,model,i=>model=i);
 buttons('hair',hairNames,hair,i=>hair=i,hairHex);
 buttons('skin',skinNames,skin,i=>skin=i,skinHex);
 buttons('pose',['正面','背面'],dir,i=>dir=i);
 buttons('turn',['正面','背面'],back,i=>back=i);
 $('before').src=path(model,0,0,dir);
 $('after').src=path(model,hair,skin,dir);
 $('chosen').textContent=hairNames[hair]+' · '+skinNames[skin];
 figures('oldpair',true);figures('newpair',false);
}
$('reset').onclick=()=>{hair=skin=0;refresh()};
refresh();
