// Exercise the real offline comparison with alternating playback and idle periods.
// No browser profile, server or user-facing window. Each cycle starts one minute apart.
const {chromium}=require("playwright");
const path=require("path"),fs=require("fs");
const {pathToFileURL}=require("url");
const rounds=Number(process.argv[2]||1);
if(!Number.isInteger(rounds)||rounds<1||rounds>60)throw Error('Expected 1..60 cycles');
const tmp=path.resolve(__dirname,"../../../../.godot/testing/d65pm");
const file=path.join(tmp,"playback-"+rounds+".json");
const log={started:new Date().toISOString(),cycles:[],errors:[]};
fs.mkdirSync(tmp,{recursive:true});
const save=()=>fs.writeFileSync(file,JSON.stringify(log,null,2));
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 try{
  const p=await browser.newPage({viewport:{width:1440,height:960},deviceScaleFactor:1});
  p.setDefaultTimeout(15000);
  p.on('pageerror',e=>log.errors.push(String(e)));
  p.on('crash',()=>log.errors.push('crash'));
  await p.goto(pathToFileURL(path.join(__dirname,'Review.html')).href);
  const start=Date.now();
  for(let i=0;i<rounds;i++){
   if(i)await p.waitForTimeout(Math.max(0,start+i*60000-Date.now()));
   for(const fn of [()=>p.locator('#camera button').nth(i%7).click(),()=>p.locator('.card').nth(i%13).click(),
                    ()=>p.locator('#shortcuts button').nth(i%6).click(),()=>p.click('#rotate')])await fn();
   const desired=(i*28)%182-90;
   await p.locator('#orbitAngle').evaluate((input,target)=>{
     // Simulate changing direction during an in-flight seek.
     for(const v of [90,-90,46,4,-8,12,target]){
       input.value=String(v);input.dispatchEvent(new Event('input'));
     }
   },desired);
   await p.waitForFunction(a=>{
      const v=document.getElementById('orbit');
      return !v.seeking&&Math.floor(v.currentTime*20+.001)===45-a/2&&
        !document.querySelector('.well canvas').hidden&&document.getElementById('bearing').textContent!=='读取中';
   },desired);
   await p.click('#same');await p.click('#same');
   await p.keyboard.press('Escape');
   await p.locator('#picker button').nth((7*i)%13).click();
   await p.locator('#poses button').nth(i%3).click();
   await p.locator('#cuts button').first().click();
   await p.waitForFunction(()=>document.getElementById('frame').textContent==='第 0 帧');
   await p.click('#play');
   await p.waitForFunction(()=>document.getElementById('movie').currentTime>1);
   await p.click('#mirror');await p.click('#mirror');
   await p.waitForFunction(()=>document.getElementById('movie').ended);
   await p.waitForFunction(()=>document.getElementById('frame').textContent==='第 299 帧');
   const sample=await p.evaluate(async()=>{
    const player=document.getElementById('movie');
    const stats=player.getVideoPlaybackQuality();
    for(const v of document.querySelectorAll('video'))if(v.error||!v.videoWidth)throw Error('bad media');
    for(const pic of document.images)if(pic.src)await pic.decode();
    if(document.querySelectorAll('.card').length!==13||document.querySelector('dialog').open)throw Error('bad gallery');
    return {id:document.querySelector('#to').value,angle:document.getElementById('bearing').textContent,
             total:stats.totalVideoFrames,dropped:stats.droppedVideoFrames,
             canvases:document.querySelectorAll('canvas').length,media:document.querySelectorAll('video').length};
   });
   if(sample.canvases!==4||sample.media!==2||log.errors.length)throw Error('invalid state');
   log.cycles.push({...sample,index:i+1,at:new Date().toISOString()});
   save();
   if(i%10===0)console.log('played',i+1,sample.id,sample.angle);
  }
  log.durationSeconds=(Date.now()-start)/1000;
  console.log('complete',rounds,log.durationSeconds);
 }catch(e){log.errors.push(String(e));throw e}
 finally{save();await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
