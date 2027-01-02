const {chromium}=require('playwright')
const url=require('url').pathToFileURL(process.cwd()+'/docs/pm/week-01/faces/Review.html').href
;(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true})
 try{
 const p=await browser.newPage({viewport:{width:1456,height:1200}})
 let issues=[]
 p.on('pageerror',e=>issues.push(String(e)));p.on('requestfailed',r=>{
  // Chromium cancels outstanding byte ranges during frame seeking.
  if (r.resourceType()==='media' && r.headers().range && r.failure()?.errorText==='net::ERR_ABORTED')return;
  issues.push([r.url().split('/').pop(),r.failure()?.errorText,r.headers().range])
 })
 await p.goto(url)

 const save=async(name)=>{await p.mouse.move(0,0);await p.locator('#board').screenshot({path:'docs/pm/week-01/faces/'+name+'.png'})}
 async function check(){
   await p.evaluate(async()=>{
    await document.fonts.ready;
    const all=[...document.images].filter(i=>i.src&&i.getBoundingClientRect().width);
    if(!all.length||document.documentElement.scrollWidth>innerWidth)throw Error("width "+innerWidth);
    await Promise.all(all.map(i=>i.decode()));
    if(document.querySelector('dialog').open && document.querySelector('dialog').scrollWidth>document.querySelector('dialog').clientWidth)throw Error("dialog width "+innerWidth)
   })
 }
 const click=async(selector)=>{await p.locator(selector).first().click();await check()}
 await check();await save('Portraits');await click('#detail');await save('Heads');await click('#detail');
 for(const view of ['front','angle','side','inspect','near','street','lamp']){
   await click('#camera [data-key='+view+']')
   if(view==='near')await save('Town');if(view==='inspect')await save('Inspection')
   await click('#toggleOld')
   if(await p.locator('.card').count()!=15)throw Error('old')
   await click('.card[data-id=M04]')
   if(await p.locator('#left').inputValue()!=='M00')throw Error('sex')
   await p.selectOption('#left','M03');await click('#same')
   if(await p.locator('#a').getAttribute('src')!==await p.locator('#b').getAttribute('src'))throw Error('flip')
   await click('#reset');await click('#forward')
   if(await p.locator('#right').inputValue()!=='M05')throw Error('key')
   await click('#close');await click('#toggleOld')
 }
 await click('#compare');await click('#rotate')
 await p.waitForFunction(()=>!document.querySelector('.well canvas').hidden,{}, {timeout:12000});
 const orbit=async (angle)=>{
   await p.locator('#orbitAngle').evaluate((input,v)=>{input.value=String(v);input.dispatchEvent(new Event('input'))},angle)
   const want = angle===0?'正面':(angle>0?'右 ':'左 ')+Math.abs(angle)+'°';
   await p.waitForFunction(w=>document.querySelector('#bearing').textContent===w,want,{timeout:5000});
   const left=await p.locator('.well canvas').first().getAttribute('aria-label');
   if(!left.endsWith(want))throw Error(left+' error '+want)
 };
 for(const a of [-90,-64,0,90,22,-16,26,48])await orbit(a)
 await click('#turnLeft');await click('#straight');await click('#turnRight')
 for(let k=-90;k<=90;k+=2)await orbit(k)
 for(const b of await p.locator('#shortcuts button').all()){
   await b.click()
   const [left,right]=(await b.innerText()).split(" / ")
   if(await p.locator('#left').inputValue()!==left||await p.locator('#right').inputValue()!==right)throw Error("shortcut")
 }
 await orbit(-44);await p.selectOption('#left','F01');await p.selectOption('#right','F06')
 await p.locator('#dialog').screenshot({path:'.godot/testing/d65pm/turn.png'});
 await click('#same');await click('#same');await click('#pairViews [data-key=front]')
 if(await p.locator('.well canvas').first().isVisible())throw Error('still rotating')
 await click('#close')
 for(const i of await p.locator('#picker button').all()){
   await i.click()
   for(const selector of ['place','position','poses']){
    for(const b of await p.locator('#'+selector+' button').all()){await b.click();await check()}
   }
 }
 await p.keyboard.press('ArrowRight')
 if(await p.locator('#picker button[aria-pressed=true]').getAttribute('data-key')!=='F01')throw Error('arrow')
 await p.locator('#walkthrough').scrollIntoViewIfNeeded();
 await p.waitForFunction(()=>document.querySelector('video').readyState>=2,{},{timeout:5000});
 await click('#play');await p.waitForTimeout(410);await click('#play');
 if(await p.locator('#scrub').inputValue()==='0')throw Error('playback');
 await click('#cuts button:nth-child(2)');
 await p.waitForFunction(()=>document.querySelector('#tc').textContent==='1.47 s');
 await click('#after');await p.waitForFunction(()=>document.querySelector('#tc').textContent==='1.50 s');
 await click('#before');await p.waitForFunction(()=>document.querySelector('#tc').textContent==='1.47 s');
 await click('#slow');await click('#mirror');if(!await p.locator('#from').isDisabled())throw Error("mirror");
 await click('#mirror');if(await p.locator('#from').isDisabled())throw Error("restore");
 if((await p.locator('#frame').innerText())!=='第 44 帧')throw Error('frame');
 await p.selectOption('#from','M03');await p.selectOption('#to','M06')
 await p.locator('#walkthrough').screenshot({path:'.godot/testing/d65pm/replay.png'});
 await p.locator('#scrub').evaluate(e=>{e.value='295';e.dispatchEvent(new Event('input'))})
 await p.waitForFunction(()=>document.querySelector('#tc').textContent==='9.83 s')
 await click('#play')
 await p.waitForFunction(()=>document.querySelector('#movie').ended,{},{timeout:4000})
 if((await p.locator('#frame').innerText())!=='第 299 帧')throw Error('end')
 await click('#play')
 await p.waitForFunction(()=>document.querySelector('#movie').currentTime<1)
 await click('#play')
 for(const width of [1280,930,839,620,360,320]){
  await p.setViewportSize({width,height:740});await check();await click('#compare')
  for(const b of await p.locator('#pairViews button').all()){await b.click();await check()}
  await click('#rotate');await orbit(-88);await check();await p.keyboard.press('Escape')
 }
 await p.evaluate(()=>{for(const video of document.querySelectorAll('video'))if(video.error||!video.videoWidth||video.readyState<2)throw Error('Playback failed '+video.id)})
 if (issues.length)throw Error(issues)
 console.log("OK gallery x7, native orbit + playback and stepping, pairs, 13 selections x9 views, keyboard + dialog, widths 320-1456")
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
