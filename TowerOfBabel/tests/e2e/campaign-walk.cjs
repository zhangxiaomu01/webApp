'use strict';
// A fresh campaign, on foot. Only the local map, road signs and physical doors may change scenes.
const assert = require('node:assert/strict');
const path = require('node:path');
const os = require('node:os');
const { pathToFileURL } = require('node:url');
const { chromium } = require(require.resolve('playwright', {
  paths: [__dirname, path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]
}));
const root = path.resolve(__dirname, '../..');
require('node:fs').mkdirSync(path.join(root,'docs/qa'),{recursive:true});
const towns = ['manor','birch','stone','reed'];

async function walk(page) {
  page.setDefaultTimeout(14000);
  const ui = s=>page.locator(s);
  const press = k=>page.keyboard.press(k);
  const data = key=>ui('#stage').getAttribute('data-'+key);
  const errors = [], visited = new Set(['manor']);
  const shot = name=>page.screenshot({path:path.join(root,'docs/qa/p10-walk-'+name+'.png')});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('requestfailed',r=>errors.push(r.url()));
  let hops=0;
  async function go(...destinations) {
    for(const id of destinations) {
      const from=await data('place'), bell=await data('bell');
      const mode=towns.includes(from)?towns.includes(id)?'route':'path':'door';
      if(mode==='path') await press('m');
      const control=ui('[data-'+mode+'="'+id+'"]');
      const before=await ui('#player').evaluate(el=>[el.offsetLeft,el.offsetTop]);
      await page.keyboard.down('Shift');
      try {
        await control.click();
        await page.waitForFunction(([x,y])=>{
          const p=document.querySelector('#player');
          return Math.hypot(p.offsetLeft-x,p.offsetTop-y)>5;
        },before);
        await ui('#stage[data-place="'+id+'"]').waitFor();
      } finally {await page.keyboard.up('Shift');}
      assert.equal(await data('bell'),bell,'行走不应敲钟');
      visited.add(id);
      console.log(++hops,mode,from,'→',id);
    }
  }
  const action = id=>ui('[data-action="'+id+'"]');
  async function choose(...ids) {
    for(const id of ids) await action(id).click();
  }
  async function investigate(...ids){
    if(await ui('.clue').count()) {
      await page.keyboard.down('Shift');
      try {
        await ui('.clue').click();
        await action(ids[0]).waitFor();
      } finally {await page.keyboard.up('Shift');}
    } else await press('q');
    await choose(...ids);
  }
  const read = (...ids)=>investigate(...ids,'continue');
  try {
    await page.goto(pathToFileURL(path.join(root,'play.html')).href);
    await ui('#begin').click();
    await choose('sign','chair','train','arrive');
    await go('hall');
    await read('hall');
    await go('dining');
    await read('dinner');
    await read('first');
    await go('hall','east');
    await read('east');
    await read('chalk');
    await go('hall','manor','birch','school');
    await read('school');
    await read('ledger');
    await go('birch','workshop','birch','deyaHouse','birch','shore','birch','manor','hall','tower');
    await read('trial');
    await read('choose','rescue');
    await go('hall','manor','reed','reeds','reed','cart');
    await read('cart');
    await go('reed','clinic');
    await read('evacuate');
    await go('reed','manor','hall','kitchen','hall','tower');
    await read('bell2','ring2');
    await go('hall','manor','yard','manor','servants');
    await read('shoes');
    await go('manor','stone','dorm');
    await read('crew');
    await go('stone','office');
    await read('wire');
    await go('stone','pier','stone','manor','hall','study');
    await read('order');
    await go('hall','tower');
    await read('marta');
    await investigate('rack','reconnect','check3');
    assert.equal(await ui('.manifest .safe').count(),3);
    await shot('third');
    await choose('ring3','continue');
    await read('cage');
    await read('rope','witness');
    await investigate('last','exchange','ring4','monday','donate','publish','next','finish');
    await shot('ending');
    assert.equal(await ui('#body h2').innerText(),'迟到二十三年');
    assert.match(await ui('.prose').innerText(),/当夜没有人失踪/);
    assert.equal(visited.size,22);
    assert.match(await ui('.balance').innerText(),/22 处到访/);
    assert.deepEqual(errors,[]);
    console.log('PASS',hops,'次步行切换',visited.size,'处到访');
  } catch(e){
    console.error('失败现场',await data('place'),await data('bell'),await ui('#body').innerText(),errors);
    await shot('failure');
    throw e;
  }
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  console.log(new Date().toISOString(),browser.version());
  try{await walk(await browser.newPage({offline:true,viewport:{width:1280,height:720}}));}
  finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
