'use strict';
const assert = require('node:assert/strict');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(require.resolve('playwright', {
  paths: [__dirname, path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]
}));
const root = path.resolve(__dirname, '../..');

async function smoke(browser){
  const page = await browser.newPage();
  page.setDefaultTimeout(5000);
  const open = name => page.goto(pathToFileURL(path.join(root,name+'.html')).href);
  const failures = [];
  page.on('pageerror',e=>failures.push(e.message));
  page.on('requestfailed',r=>failures.push(r.url()));
  await open('index');
  await page.click('#start');
  await page.waitForSelector('#next');
  await open('pier');
  await page.click('#talk');
  await page.waitForSelector('#hook');
  for(const file of ['tour','explore']){
    await open(file);
    await page.click('#map');
    await page.waitForSelector('#modal[data-mode=map]');
    await page.keyboard.press('Escape');
    await page.keyboard.press('n');
    const input = page.locator('textarea');
    const empty = await input.inputValue();
    await input.fill('原笔记');
    await page.keyboard.press('Escape');
    await page.keyboard.press('n');
    const existing = await input.inputValue();
    console.log(file, {empty,existing});
    if(empty || existing!=='原笔记') failures.push(file + ' N 键修改笔记');
  }
  assert.deepEqual(failures,[]);
  console.log('旧试玩入口与两版 N 键复测通过');
}

async function test(page){
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('requestfailed', r => errors.push(r.url()));
  page.setDefaultTimeout(12000);
  const ui = s => page.locator(s);
  const click = s => ui(s).click();
  const key = k => page.keyboard.press(k);
  const text = s => ui(s).innerText();
  const tag = (type,id) => '[data-' + type + '="' + id + '"]';
  const at = id => ui('#stage' + tag('place',id)).waitFor();
  const point = () => ui('#player').evaluate(el=>[el.offsetLeft,el.offsetTop]);
  const screen = () => ui('#player').evaluate(el=>{
    const rect=el.getBoundingClientRect();
    return rect.left + rect.width/2;
  });
  const shot = name => page.screenshot({path:path.join(root,'docs/qa/qa-explore-'+name+'.png')});
  async function travel(type,id,expected){
    if(type==='path') await key('m');
    await page.keyboard.down('Shift');
    await click(tag(type,id));
    await at(id);
    await page.keyboard.up('Shift');
    const pos = await point();
    console.log(type, id, pos);
    if(expected) assert.deepEqual(pos,expected);
  }
  await page.goto(pathToFileURL(path.join(root,'explore.html')).href);
  await at('manor');
  assert.deepEqual(await point(),[648,519]);
  assert.equal(await ui('#stage').getAttribute('data-time'),'0');
  const start = await screen();
  const offset = await ui('#terrain').getAttribute('style');
  await page.keyboard.down('d');
  await page.waitForFunction(()=>document.querySelector('#player').offsetLeft > 679);
  await page.waitForTimeout(250);
  await page.keyboard.up('d');
  const [x,y] = await point();
  assert(x<=683 && x>679 && y===519, '石泉阻挡角色');
  assert.notEqual(await ui('#terrain').getAttribute('style'),offset);
  assert(Math.abs(await screen()-start)<3, '行走时镜头跟随');
  await click('[aria-label="石泉"]');
  await ui('#body h2').waitFor();
  await click('#close');
  await key('e');
  assert.equal(await text('#body h2'),'石泉');
  await click('#close');
  console.log('出生点、键盘移动、石泉阻挡、镜头随动、E 调查通过');
  await travel('route','birch',[1386,508]);
  await travel('path','school');
  assert(await ui('#radar').isHidden());
  await travel('door','birch',[768,363]);
  assert(await ui('#radar').isVisible());
  await travel('route','manor',[135,551]);
  await travel('route','stone',[139,471]);
  await travel('route','manor',[1401,551]);
  await travel('route','reed',[751,147]);
  await travel('route','manor',[768,811]);
  await travel('path','hall');
  await travel('door','study');
  await travel('door','hall');
  await travel('door','manor',[769,415]);
  console.log('三镇往返、学校回街、门厅与书房往返通过');
  await page.setViewportSize({width:1280,height:800});
  await key('g');
  const places = await ui('[data-preview]').evaluateAll(els=>els.map(el=>el.dataset.preview));
  assert.equal(new Set(places).size,22);
  for(const id of places){
    await click(tag('preview',id));
    await at(id);
    await ui('#picture').evaluate(async el=>{
      const img = new Image();
      img.src = getComputedStyle(el).backgroundImage.slice(5,-2);
      await img.decode();
    });
    await key('g');
  }
  await click(tag('preview','manor'));
  console.log('22 个地点快速前往及底图解码通过');
  await click('[data-npc="ruben"]');
  await click('[data-choice="0"]');
  const memory = await text('.memory');
  await key('Escape');
  await page.reload();
  const cast=await page.evaluate(()=>window.tourCast);
  assert.equal(cast.length,16);
  for(let t=0;t<3;t++){
    if(t) await key('t');
    assert.equal(await ui('#stage').getAttribute('data-time'),String(t));
    for(const p of cast){
      await key('r');
      await click(tag('find',p.id));
      assert.equal(await text('#body h2'),p.name);
      assert((await text('.dialogue')).includes(p.lines[t]));
      assert.equal(await ui(tag('npc',p.id)).count(),1);
      if(p.id==='ruben') assert.equal(await text('.memory'),memory);
      await key('Escape');
    }
  }
  await key('n');
  assert.equal(await ui('textarea').inputValue(),'');
  await ui('textarea').fill('P07 漫游笔记');
  await key('Escape');
  await key('h');
  assert(await ui('#hud').isHidden());
  await key('h');
  await click('#options');
  await page.getByRole('button',{name:'重置漫游'}).click();
  await page.getByRole('button',{name:'确认重置'}).click();
  await page.reload();
  await at('manor');
  await key('n');
  assert.equal(await ui('textarea').inputValue(),'');
  assert.equal(await ui('.saved button').count(),1);
  assert.match(await text('.saved button'),/P07 漫游笔记$/);
  assert.deepEqual(await page.evaluate(()=>Object.keys(localStorage).sort()),['babel.walkabout.1','babel.walkabout.notes.1']);
  console.log('3 时段 48 次找人、记忆、笔记、重置及存档隔离通过');
  assert.deepEqual(errors,[]);
  await shot('notes');
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  const page=await browser.newPage({viewport:{width:1440,height:810}});
  console.log(new Date().toISOString(),browser.version());
  try {
    if(!process.argv.includes('--smoke')) await test(page);
    await smoke(browser);
  }
  catch(error){
    await page.screenshot({path:path.join(root,'docs/qa/qa-explore-failure.png')});
    throw error;
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
