'use strict';
const assert = require('node:assert/strict');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(require.resolve('playwright', {
  paths: [__dirname, path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]
}));
const root = path.resolve(__dirname, '../..');

async function test(page,entry) {
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('requestfailed', r => errors.push(r.url()));
  page.setDefaultTimeout(8000);
  const pos = () => page.locator('#player').evaluate(el => [el.offsetLeft, el.offsetTop]);
  const place = () => page.locator('#stage').getAttribute('data-place');
  const key = page.keyboard;
  const until = async (direction, condition) => {
    await key.down(direction);
    try { await page.waitForFunction(condition); }
    finally { await key.up(direction); }
  };
  console.log(entry);
  await page.goto(pathToFileURL(path.join(root,entry)).href);
  if(entry==='play.html'){
    await page.click('#begin');
    for(const id of ['sign','chair','train','arrive'])await page.click('[data-action="'+id+'"]');
  }
  assert.equal(await place(),'manor');
  // Watch the rendered scene ID. Catch even a brief return to the previous scene.
  const changes = await page.evaluateHandle(() => {
    const stage = document.querySelector('#stage'), log = [];
    new MutationObserver(() => log.push(stage.dataset.place))
      .observe(stage,{attributes:true,attributeFilter:['data-place']});
    return log;
  });
  async function cross(direction,dest,axis,sign,min=8) {
    const from = await place();
    await changes.evaluate(log => log.splice(0));
    await key.down(direction);
    let landing;
    try {
      await page.waitForFunction(to => document.querySelector('#stage').dataset.place===to,dest);
      landing=await pos();
      await page.waitForTimeout(260);
    } finally { await key.up(direction); }
    const end=await pos();
    console.log(from, direction, dest, landing, end);
    assert((end[axis]-landing[axis])*sign>=min, '按住方向键跨区后应继续向前走');
    await page.waitForTimeout(450);
    assert.deepEqual(await pos(),end,'松开后角色应停止');
    assert.deepEqual(await changes.jsonValue(),[dest],'应只切换一次');
  }
  async function floor(x,y) {
    // M is used only to position on open ground. No destination buttons or E.
    const from = await place();
    await key.press('m');
    const box = await page.locator('.chart').boundingBox();
    const px=box.x+x*box.width/1536, py=box.y+y*box.height/1024;
    assert(await page.evaluate(([a,b])=>!document.elementFromPoint(a,b).closest('button'),[px,py]));
    await page.mouse.click(px,py);
    await page.waitForFunction(([x,y]) => {
      const p = document.querySelector('#player');
      return Math.hypot(p.offsetLeft-x,p.offsetTop-y)<4;
    },[x,y]);
    assert.equal(await place(),from);
  }
  try {
    await cross('a','birch',0,-1);
    await cross('d','manor',0,1);
    await floor(769,444);
    await cross('w','hall',1,-1);
    await until('d',()=>document.querySelector('#player').offsetLeft>=775);
    await cross('w','tower',1,-1);
    await cross('a','hall',0,-1);
    await cross('s','manor',1,1);
    await key.press('g');
    await page.click('[data-preview="birch"]');
    await cross('ArrowUp','school',1,-1);
    await cross('ArrowLeft','birch',0,-1);
    await floor(625,798);
    await until('a',()=>document.querySelector('#player').offsetLeft<=535);
    await cross('s','shore',1,1);
    await cross('a','birch',0,-1);
    assert.deepEqual(errors,[]);
    if(entry==='play.html')assert.equal(await page.locator('#stage').getAttribute('data-bell'),'0');
    console.log('PASS',entry);
  } catch(error) {
    console.error('现场',await place(),await pos(),await changes.jsonValue(),errors);
    throw error;
  }
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  console.log(new Date().toISOString(),browser.version());
  try {
    for(const entry of ['explore.html','play.html']){
      const page=await browser.newPage({offline:true,viewport:{width:1366,height:768}});
      try {await test(page,entry);}
      finally {await page.close();}
    }
  }
  finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
