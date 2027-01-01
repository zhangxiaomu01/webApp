// Regenerate the transparent atlases and clip metadata.
const {chromium}=require("playwright");
const fs=require("node:fs");
(async()=>{
const b=await chromium.launch({channel:"chrome",headless:true,args:["--disable-gpu"]});
try{
const p=await b.newPage();
const base=__dirname+"/";
await p.addScriptTag({path:base+"head.js"});
await p.addScriptTag({path:base+"figure.js"});
const folder=base+'frames/';
fs.mkdirSync(folder,{recursive:true});
const data=await p.evaluate(()=>{
 const slots=Array.from({length:264},(_,i)=>i);
 const root=slots.map(i=>Number(White.root(i).toFixed(3)));
 return {name:"Bailu",fps:32,count:264,width:576,height:448,cols:6,rows:4,origin:[244,396],shadow:false,
 sections:[['idle',0,40],['walk',40,136],['draw',136,176],['slash',176,212],['return',212,264]],root,
 sockets:slots.map(i=>{const a=White.pose(i);return {sword:a.sword.map(x=>+x.toFixed(2)),radians:+a.angle.toFixed(4),feet:[a.L.slice(0,2),a.R.slice(0,2)].flat().map(x=>+x.toFixed(2))}})}
});
for(let id=0;id<11;id++){
 const buf=await p.evaluate(id=>{
 const page=document.createElement('canvas'),cell=document.createElement('canvas');
 page.width=576*6;page.height=448*4;cell.width=1152;cell.height=896;
 const ca=page.getContext('2d'),c=cell.getContext('2d');
 ca.imageSmoothingEnabled=true;ca.imageSmoothingQuality='high';
 for(let i=0;i<24;i++){c.resetTransform();c.clearRect(0,0,1152,896);c.scale(2,2);c.translate(244,396);White.render(c,id*24+i);ca.drawImage(cell,i%6*576,Math.floor(i/6)*448,576,448)}
 return page.toDataURL().split(',')[1]},id);
 fs.writeFileSync(folder+'atlas-'+String(id).padStart(2,'0')+'.png',Buffer.from(buf,'base64'));
}
fs.writeFileSync(folder+'clip.json',JSON.stringify(data));
console.log('Done',data.count);
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
