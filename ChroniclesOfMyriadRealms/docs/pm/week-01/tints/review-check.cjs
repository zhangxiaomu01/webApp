const {chromium}=require('playwright');
const {join}=require('node:path');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 try{
 const tab=await browser.newPage({viewport:{width:1180,height:920}});
 const errors=[];
 tab.on('pageerror',e=>errors.push(e.message));
 await tab.goto(pathToFileURL(join(__dirname,'Review.html')).href);
 const wait=()=>tab.evaluate(()=>Promise.all(Array.from(document.images).map(el=>el.decode())));
 await wait();
 await tab.locator('#twins').screenshot({path:join(__dirname,'Backs.png')});
 await tab.locator('.body').screenshot({path:join(__dirname,'Try.png')});
 const loaded=await tab.evaluate(async()=>{
   const click=(id,i)=>document.querySelector('#'+id).children[i].click();
   const seen=new Set();
   const pic=document.querySelector('#after');
   for(let m=0;m<3;m++)for(let h=0;h<6;h++)for(let s=0;s<5;s++)for(let b=0;b<2;b++){
     click('models',m);click('hair',h);click('skin',s);click('pose',b);
     await pic.decode();
     if(!pic.src.endsWith([m,h,s,b].join('-')+'.png')||pic.naturalWidth!==280)throw Error(pic.src);
     seen.add(pic.src);
   }
   document.querySelector('#reset').click();
   if(pic.src!==document.querySelector('#before').src)throw Error('reset');
   click('turn',0);
   return seen.size;
 });
 assert.equal(loaded,180);
 await wait();
 for(const width of [360,720,900,1080,1420]){
   await tab.setViewportSize({width,height:940});
   assert.ok(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'width '+width);
 }
 assert.deepEqual(errors,[]);
 console.log('OK. 180 Godot samples, reset, two backs, 5 viewport widths.');
 }finally{ await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
