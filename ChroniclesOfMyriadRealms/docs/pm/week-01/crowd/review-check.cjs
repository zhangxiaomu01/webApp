const {chromium}=require('playwright');
const {join,resolve}=require('node:path');
const {pathToFileURL}=require('node:url');
const check=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 try{
 const page=await browser.newPage({viewport:{width:1420,height:980}});
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('requestfailed',r=>errors.push(r.url()));
 await page.goto(pathToFileURL(join(__dirname,'Review.html')).href);
 const out=resolve(__dirname,'../../../../.godot/testing/d67pm');
 const click=s=>page.locator(s).first().click();
 const text=s=>page.locator(s).first().innerText();
 const wait=()=>page.evaluate(()=>Promise.all(Array.from(document.images).map(el=>el.decode())));
 await wait();
 await page.screenshot({path:join(out,'page.png')});
 for(let size of [360,720,960,1024,1280,1420]){
   await page.setViewportSize({width:size,height:950});
   check.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow '+size);
 }
 for(let i=0;i<7;i++){
   await page.locator('#views button').nth(i).click();
   await click('#marks button');
   const current=await text('#who');
   for(const variant of [1,0]){
      await click('[data-seed="'+variant+'"]');
      await wait();
      check.equal(await text('#who'),current);
      check.equal(await page.locator('#marks button').count(),await page.locator('#roll button').count());
      check.equal(await page.locator('#marks .current').count(),1);
   }
 }
 await click('[data-list="hair"]');check.equal(await text('#count'),'20 人');
 await click('[data-list="all"]');check.equal(await text('#count'),'64 人');
 for(const variant of [1,0]){
   await click('[data-seed="'+variant+'"]');
   for(let j=0;j<2;j++){
      await click('#turn');await wait();
      check.ok((await page.locator('#portrait').getAttribute('src')).endsWith('-'+(1-j)+'.png'));
   }
 }
 await page.fill('#search','H19');check.ok(await page.locator('#roll button').count()>=2);
 await click('#roll button');const first=await text('#who');await click('#next');check.notEqual(await text('#who'),first);
 await click('#prev');check.equal(await text('#who'),first);
 if(!process.argv.includes('--still')){
   await click('#watch');await page.waitForFunction(()=>document.querySelector('video').currentTime>.25);
   const duration=await page.evaluate(()=>document.querySelector('video').duration);
   check.ok(Math.abs(duration-17.4)<.05);await click('#close');
 }
 check.deepEqual(errors,[]);console.log('OK. 14 street views, 256 portraits, 6 widths, selection, identity, search'+(process.argv.includes('--still')?'':', video'));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
