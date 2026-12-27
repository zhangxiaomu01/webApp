'use strict';
const assert = require('node:assert/strict');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(require.resolve('playwright', {
  paths: [__dirname, path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]
}));
const root = path.resolve(__dirname, '../..');
const slot = 'babel.manor.tour.1';
const groups = [
  ['manor','hall','dining','kitchen','study','east','servants','yard','tower'],
  ['school','deyaHouse','workshop','shore'], ['clinic','reeds','cart'], ['dorm','office','pier']
];
const ids = groups.flat();

async function test(browser) {
  const page = await browser.newPage({viewport:{width:1366,height:768}});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('requestfailed', r => errors.push(r.url()));
  page.setDefaultTimeout(3500);
  const ui = s => page.locator(s);
  const click = s => ui(s).click();
  const key = k => page.keyboard.press(k);
  const text = s => ui(s).innerText();
  const attr = a => ui('#stage').getAttribute('data-' + a);
  async function decodePlate(){
    return ui('#picture').evaluate(async el=>{
      const img = new Image();
      img.src = getComputedStyle(el).backgroundImage.slice(5,-2);
      await img.decode();
      return img.naturalWidth > 0;
    });
  }
  async function shot(name) {
    assert(await decodePlate());
    await page.waitForTimeout(250);
    await page.screenshot({path:path.join(root, 'docs/qa/qa-tour-' + name + '.png')});
  }
  const save = () => page.evaluate(k => JSON.parse(localStorage.getItem(k)), slot);
  const reload = async () => {
    const before = await save();
    await page.reload();
    assert.deepEqual(await save(), before);
    assert.equal(await attr('place'), before.place);
    assert.equal(await attr('time'), String(before.time));
  };
  await page.goto(pathToFileURL(path.join(root,'tour.html')).href);
  const initial = await save();
  const cast = await page.evaluate(() => window.tourCast);
  assert.equal(cast.length,16);
  assert.equal(new Set(cast.map(p => p.id)).size,16);
  assert.equal(cast.filter(p => p.choices.length).length,8);
  for(const p of cast){
    assert(p.name && p.role && p.places.every(id => ids.includes(id)));
    for(const row of [p.places,p.work,p.lines]) assert(row.length===3 && row.every(v=>v.trim()));
    assert([0,3].includes(p.choices.length));
    for(const option of p.choices) assert(option.length===2 && option.every(v=>v.trim()));
  }
  console.log('16 人，48 份日程及台词，24 组行动与回应齐全');
  await click('#clean');
  assert(await ui('#hud').isHidden() && await ui('.npc span').first().isHidden());
  await key('h');
  assert(await ui('#hud').isVisible());
  await click('#notes');
  assert(await ui('textarea:focus').isVisible());
  await page.keyboard.type('mrt123');
  assert.equal(await ui('textarea').inputValue(),'mrt123');
  await key('Escape');
  assert(await ui('#notes:focus').isVisible());
  await click('#map');
  await click('[data-region="3"]');
  await key('t');
  const area = await text('.list h2');
  if(area !== '石堤村'){
    errors.push('前庭打开地图预览石堤村，T 后区域跳至' + area);
    await shot('area');
  }
  await key('Escape');
  await click('#times [data-time="0"]');
  for(const [i,group] of groups.entries()){
    for(const id of group){
      await click('#map');
      await click('[data-region="'+i+'"]');
      assert.equal(await ui('[data-goto]').count(),group.length);
      await click('[data-goto="'+id+'"]');
      assert.equal(await attr('place'),id);
    }
  }
  assert.equal((await save()).visited.length,19);
  console.log('地图 4 区 19 地点通过');
  await click('#next');
  for(let t=0;t<3;t++){
    await click('#times [data-time="'+t+'"]');
    for(const id of ids){
      assert.equal(await attr('place'),id);
      assert(await decodePlate());
      const here=cast.filter(p=>p.places[t]===id).map(p=>p.id);
      assert.deepEqual(await ui('[data-npc]').evaluateAll(a=>a.map(el=>el.dataset.npc)),here);
      await key('e');
    }
  }
  await click('#prev');
  assert.equal(await attr('place'),'pier');
  console.log('顺序巡游 57 组场景与居民一致');
  const decisions = {};
  for(let t=0;t<3;t++){
    await click('#times [data-time="'+t+'"]');
    for(const [idx,p] of cast.entries()){
      await click('#roster');
      const target = '[data-find="'+p.id+'"]';
      assert((await text(target)).includes(p.work[t]));
      await click(target);
      assert.equal(await attr('place'),p.places[t]);
      assert.equal(await text('#body h2'),p.name);
      assert((await text('.dialogue')).includes(p.lines[t]));
      if(p.choices.length){
        if(t===0){
          decisions[p.id]=idx%3;
          await click('[data-choice="'+decisions[p.id]+'"]');
        }
        for(const phrase of p.choices[decisions[p.id]]) assert((await text('.memory')).includes(phrase));
        if(t===2 && idx===0) await shot('memory');
      }
      assert.equal(await ui('[data-choice]').count(),0);
      await click('#close');
    }
    const state = await save();
    assert.equal(state.met.length,16);
    assert.deepEqual(state.memory,decisions);
    console.log('时段',t,'人物直达、对话及记忆通过');
    await reload();
  }
  await click('#notes');
  assert.equal(await ui('textarea').inputValue(),'');
  await ui('textarea').fill('母子重逢');
  await key('Escape');
  await click('#options');
  await click('#reset');
  await click('#confirmReset');
  await reload();
  assert.deepEqual(await save(),initial);
  await click('#notes');
  assert.equal(await ui('textarea').inputValue(),'mrt123');
  assert.equal(await ui('.saved button').count(),2);
  await ui('.saved button').last().click();
  assert.equal(await attr('place'),'deyaHouse');
  assert.equal(await attr('time'),'2');
  assert.equal(await ui('textarea').inputValue(),'母子重逢');
  await shot('notes');
  assert.deepEqual(await page.evaluate(()=>Object.keys(localStorage).sort()),[slot,'babel.tour.notes.1']);
  console.log('重置清除进度，2 条笔记及跳转保留，仅写入巡游存档');
  assert.deepEqual(errors,[]);
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  console.log(new Date().toISOString(),browser.version());
  try {await test(browser);} finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
