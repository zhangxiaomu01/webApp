// Test the page scripts against simulated DOM and media events. No browser, no application writes.
const fs=require('node:fs'), path=require('node:path'), vm=require('node:vm');
const assert=require('node:assert/strict');
const root=process.argv[2], out=process.argv[3];
assert(!fs.existsSync(out));
const read=f=>fs.readFileSync(path.join(root,f),'utf8');
const html=read('Review.html'), roster=fs.existsSync(path.join(root,'motion.json'))?JSON.parse(read('motion.json')).ids:
 [...JSON.parse(read('data.js').split('=')[1].trim().replace(/;$/,'')).ids,'F00','M00'];
const nodes={}, events={}, calls=[], tasks=[];
function elem(){return {
  children:[],dataset:{},attrs:{},classList:{toggle(k,v){this[k]=v}},
  append(...x){this.children.push(...x)},add(o){this.append(o)},
  setAttribute(k,v){this.attrs[k]=v},replaceChildren(...x){this.children=x},
  events:{},addEventListener(k,fn){this.events[k]=fn},after(node){this.next=node},
  showModal(){this.open=true},close(){this.open=false;this.events.close?.()},
  getContext(){return {drawImage:(source,...rect)=>{calls.push({node:this,time:source.currentTime,rect})}}},
  querySelectorAll(){return []}
}}
for(const [,key] of html.matchAll(/\bid="([^"]+)"/g)){
  assert(!nodes[key],key);
  nodes[key]=elem();
}
const movie=nodes.movie;
Object.assign(movie,{currentTime:0,playbackRate:1,paused:true,readyState:4,
  play(){this.paused=false;this.onplay()},pause(){if(!this.paused){this.paused=true;this.onpause()}}});
const doc={
  getElementById:k=>{assert(nodes[k],k);return nodes[k]},createElement:elem,
  addEventListener(k,fn){events[k]=fn},dispatchEvent(e){events[e.type]?.(e)}
};
const ctx=vm.createContext({document:doc,CustomEvent:class{constructor(type,{detail}){Object.assign(this,{type,detail})}},
 Image:class{},Option:class{constructor(label,value){this.value=value;this.label=label}},
 requestAnimationFrame:fn=>tasks.push(fn)});
for(const name of ['data.js','review.js','replay.js'])vm.runInContext(read(name),ctx,{filename:name});
let checks=0;
const verify=(t,mirror=false)=>{
 const [a,b]=calls.slice(-2);
 assert(a.node===nodes.first && b.node===nodes.second && a.time===b.time);
 assert.equal(Math.floor(30*a.time+0.001),t);
 for(const [control,call] of [[mirror?nodes.to:nodes.from,a],[nodes.to,b]]){
  const i=roster.indexOf(control.value);
  assert(i>=0);
  assert.deepEqual(call.rect,[320*(i%5),384*Math.floor(i/5),320,384,0,0,320,384]);
 }
 assert.equal(nodes.tc.textContent,(t/30).toFixed(2)+' s');
 if(nodes.frame)assert.equal(nodes.frame.textContent,'第 '+t+' 帧');
 checks++;
};
verify(0);
const initial=[nodes.from.value,nodes.to.value];
assert.equal(nodes.from.children.length,15);
assert.equal(nodes.to.children.length,13);
assert.equal(nodes.camera.children.length,7);
for(const [i,b] of nodes.camera.children.entries()){
 b.onclick();
 assert.equal(nodes.detail.disabled,i>=4);
 assert.equal(nodes.gallery.classList.focused,i<4);
}
nodes.camera.children[0].onclick();nodes.detail.onclick();assert(!nodes.gallery.classList.focused);
nodes.detail.onclick();assert(nodes.gallery.classList.focused);
for(const b of nodes.gallery.children.slice(0,13)){
 b.onclick();assert(nodes.dialog.open);
 assert.equal(nodes.right.value,b.dataset.id);
 assert.equal(nodes.to.value,b.dataset.id);
 nodes.same.onclick();assert.equal(nodes.a.src,nodes.b.src);
 nodes.reset.onclick();assert.equal(nodes.left.value,b.dataset.id[0]+'00');
 nodes.close.onclick();verify(0);
}
nodes.toggleOld.onclick();
assert.equal(nodes.gallery.children.length,16);
for(const id of roster.slice(0,13)){
 nodes.to.value=id;nodes.to.onchange();
 for(const ref of roster){nodes.from.value=ref;nodes.from.onchange();verify(0)}
}
for(const t of [0,1,72,127,299]){
 nodes.scrub.value=String(t);nodes.scrub.oninput();movie.onseeked();verify(t);
}
nodes.after.onclick();movie.onseeked();verify(299);
nodes.before.onclick();nodes.before.onclick();movie.onseeked();verify(297);
for(const [i,step] of [0,44,70,138,161].entries()){
 nodes.cuts.children[i].onclick();movie.onseeked();verify(step);
}
nodes.slow.onclick();assert.equal(movie.playbackRate,.5);
nodes.slow.onclick();assert.equal(movie.playbackRate,1);
nodes.play.onclick();
for(let t=0;t<300;t++){
 movie.currentTime=t/30;
 tasks.shift()();
 verify(t);
}
nodes.play.onclick();assert(movie.paused);verify(299);
if(nodes.mirror){
 const choose=(x,val)=>{nodes[x].value=val;nodes[x].onchange()};
 choose('from','F04');choose('to','F04');verify(299);
 assert(nodes.pairStatus.textContent.includes('同一款'));
 choose('to','M06');verify(299);assert(nodes.pairStatus.textContent.includes('跨性别'));
 choose('to','F06');verify(299);assert(nodes.pairStatus.textContent.includes('F04'));
 nodes.mirror.onclick();verify(299,true);
 assert.equal(nodes.from.disabled,true);assert.equal(nodes.mirror.attrs['aria-pressed'],'true');
 assert(nodes.pairStatus.textContent.includes('F06'));
 for(const t of [0,44,70,83,138,161,175,299]){
  nodes.scrub.value=String(t);nodes.scrub.oninput();movie.onseeked();verify(t,true);
 }
 choose('to','F03');verify(299,true);
 nodes.before.onclick();movie.onseeked();verify(298,true);
 nodes.mirror.onclick();verify(298);
 assert.equal(nodes.from.disabled,false);assert.equal(nodes.mirror.attrs['aria-pressed'],'false');
 assert.equal(nodes.from.value,'F04');
 choose('from','F00');choose('to','M03');verify(298);
 assert.equal(nodes.from.value,'M00');
}
const files=['Review.html','data.js','review.css','review.js','replay.js'];
let orbitChecks=0;
if(nodes.orbit){
 files.push('orbit.js');
 const video=nodes.orbit,slide=nodes.orbitAngle;
 Object.assign(video,{currentTime:0,readyState:0,load(){this.readyState=1;this.onloadedmetadata();this.readyState=4;this.onseeked()}});
 let angle='0';
 Object.defineProperty(slide,'value',{get(){return angle},set(v){angle=String(Math.max(-90,Math.min(90,+v)))}});
 vm.runInContext(read('orbit.js'),ctx,{filename:'orbit.js'});
 nodes.compare.onclick();
 nodes.rotate.onclick();
 const verifyAngle=(degrees,flip=false)=>{
  const [a,b]=calls.slice(-2);
  assert(a.node===nodes.alink.next && b.node===nodes.blink.next && a.time===b.time);
  assert(!a.node.hidden&&!b.node.hidden&&nodes.alink.hidden&&nodes.blink.hidden);
  assert.equal(Math.floor(a.time*20+.001),45-degrees/2);
  assert.equal(nodes.bearing.textContent,degrees?(degrees>0?'右 ':'左 ')+Math.abs(degrees)+'°':'正面');
  for(const [control,call] of [[flip?nodes.right:nodes.left,a],[nodes.right,b]]){
   const i=roster.indexOf(control.value);
   assert(i>=0);
   assert.deepEqual(call.rect,[600*(i%5),600*Math.floor(i/5),600,600,0,0,600,600]);
  }
  orbitChecks++;
 };
 verifyAngle(0);
 for(const key of roster.slice(0,13)){
  nodes.right.value=key;nodes.right.onchange();
  for(let d=-90;d<=90;d+=2){
    slide.value=d;slide.oninput();video.onseeked();verifyAngle(d);
  }
  nodes.turnRight.onclick();verifyAngle(90);
  nodes.turnLeft.onclick();video.onseeked();verifyAngle(88);
  nodes.same.onclick();verifyAngle(88,true);
  nodes.reset.onclick();verifyAngle(88);
 }
 slide.value='40';slide.oninput();slide.value='-50';slide.oninput();video.onseeked();video.onseeked();verifyAngle(-50);
 nodes.straight.onclick();video.onseeked();verifyAngle(0);
 nodes.close.onclick();assert(!nodes.alink.hidden&&!nodes.blink.hidden&&nodes.alink.next.hidden);
}
const summary={revision:vm.runInContext('version',ctx),initial,checks,orbitChecks,
  method:'simulated DOM, media callbacks and time; does not test browser hardware or CSS display',
  fileHashes:Object.fromEntries(files.map(f=>[f,require('node:crypto').createHash('sha256').update(read(f)).digest('hex')]))};
console.log(summary);fs.writeFileSync(out,JSON.stringify(summary,null,2),{flag:'wx'});

