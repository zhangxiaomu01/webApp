// Pixel-level audit of the offline review in Edge. No game or browser profile changes.
// Run from project root. Requires Playwright and the original uncompressed frames.
const {chromium}=require('playwright');
const path=require('path'),fs=require('fs');
const here=__dirname;
const root=path.resolve(here,'../../../..');
const report=JSON.parse(fs.readFileSync(path.join(here,'runtime/receipt.json'),'utf8'));
const tmp=path.join(root,'.godot/testing/d65pm/display',report.glb.slice(0,10));
const url=require('url').pathToFileURL(path.join(here,'Review.html')).href;
const ids=Array.from({length:13},(_,i)=>i<7?'F0'+(i+1):'M0'+(i-6)).concat('F00','M00');
const pairs=Array.from({length:8},(_,k)=>[ids[7+k],ids[k%7]]);
const smoke=process.argv.includes('--smoke');
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 try{
  const p=await browser.newPage({viewport:{width:1500,height:1220},deviceScaleFactor:1});
  p.setDefaultTimeout(8000);
  const errors=[];
  p.on('pageerror',e=>errors.push(String(e)));
  await p.goto(url);
  await p.evaluate(()=>document.fonts.ready);
  // Present both canvas elements at 1 CSS px per native pixel to compare raw RGB values.
  await p.addStyleTag({content:'dialog{max-width:1300px;width:1300px}.well{height:600px}.well canvas{width:600px}.pair{grid-template-columns:600px 600px;gap:10px}.reel{grid-template-columns:320px 320px 1fr;gap:20px}'});
  for(const mode of ['orbit','walk']){
   const angle=mode==='orbit';
   const n=angle?91:300;
   const w=angle?600:320,h=angle?600:384;
   const target=angle?'.well canvas':'.reel canvas';
   if(angle){await p.click('#compare');await p.click('#rotate')}
   else {await p.keyboard.press('Escape');await p.locator('#walkthrough').evaluate(e=>e.scrollIntoView({block:'center'}))}
   await p.waitForFunction(id=>document.getElementById(id).readyState>=2,angle?'orbit':'movie');
   await p.waitForSelector(target,{state:'visible'});
   for(const [left,right] of pairs){
    const dir=path.join(tmp,mode,left+'-'+right);
    fs.mkdirSync(dir,{recursive:true});
    await p.selectOption(angle?'#right':'#to',right);
    await p.selectOption(angle?'#left':'#from',left);
    await p.mouse.move(0,0);
    const [a,b]=await Promise.all([0,1].map(i=>p.locator(target).nth(i).boundingBox()));
    if(a.y!==b.y||a.height!==h||b.height!==h||a.width!==w||b.width!==w)throw Error(JSON.stringify([a,b]));
    const clip={x:Math.round(a.x),y:Math.round(a.y),width:b.x-a.x+w,height:h};
    if(clip.y<0||clip.y+h>1220||!Number.isInteger(clip.width))throw Error(JSON.stringify(clip));
    const sequence=smoke?[0,1,Math.floor(n/2),n-2,n-1]:Array.from({length:n},(_,i)=>i);
    for(const f of sequence){
     await p.evaluate(async ([f,angle])=>{
       const input=document.getElementById(angle?'orbitAngle':'scrub');
       const player=document.getElementById(angle?'orbit':'movie');
       input.value=String(angle?90-2*f:f);
       input.dispatchEvent(new Event('input'));
       for(let t=0;t<160;t++){
        await new Promise(ok=>requestAnimationFrame(ok));
        if(!player.seeking&&player.readyState>=2&&Math.floor(player.currentTime*(angle?20:30)+.001)===f&&
            (angle?document.getElementById('bearing').textContent!=='读取中':
              document.getElementById('frame').textContent==='第 '+f+' 帧'))return;
       }
       throw Error('seek '+f);
     },[f,angle]);
     await p.screenshot({clip,path:path.join(dir,String(f).padStart(3,'0')+'.png')});
    }
    console.log(mode,left,right,sequence.length,'screen pairs',JSON.stringify(clip));
    if(smoke)break;
   }
  }
  if(errors.length)throw Error(errors);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
