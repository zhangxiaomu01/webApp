'use strict';
const assert = require('node:assert/strict');
const path = require('node:path');
const os = require('node:os');
const { pathToFileURL } = require('node:url');
const { chromium } = require(require.resolve('playwright', {
  paths: [__dirname, path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]
}));
const root = path.resolve(__dirname, '../..');
require('node:fs').mkdirSync(path.join(root,'docs/qa'),{recursive:true});
const verdicts = ['那根钉子','迟到二十三年','空床名单'];
const missing = ['皮普','艾达','艾达的女儿','埃文','格里'];

async function story(browser,route,lateRelease=false,companion=false) {
  const page = await browser.newPage({offline:true,viewport:{width:1366,height:768}});
  page.setDefaultTimeout(5000);
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('requestfailed',r=>errors.push(r.url()));
  const ui = s => page.locator(s);
  const key = k => page.keyboard.press(k);
  const act = id => ui('[data-action="'+id+'"]');
  const title = () => ui('#body h2').innerText();
  const body = () => ui('.prose').innerText();
  const place = () => ui('#stage').getAttribute('data-place');
  const say = (...args) => console.log(verdicts[route],lateRelease?'末响撤签':companion?'黛娅陪伴':'',...args);
  const shot = (tag,el=page)=>el.screenshot({path:path.join(root,'docs/qa/p10-'+tag+'.png')});
  async function person(id,where,expected){
    await key('r');
    await ui('[data-find="'+id+'"]').click();
    assert.equal(await place(),where);
    assert.match(await ui('.dialogue').innerText(),expected);
    if(id==='deya'||id==='tao'){
      await page.waitForTimeout(280);
      await shot('after-third-'+id);
      if(id==='tao'){
        const sign=await ui('[data-door="pier"]').boundingBox();
        const tag=await ui('[data-npc="tao"] > span').boundingBox();
        assert(tag && sign,'老陶与西浮桥门牌应同时可见');
        assert(sign.y+sign.height<=tag.y||sign.y>=tag.y+tag.height||
          sign.x+sign.width<=tag.x||sign.x>=tag.x+tag.width,'西浮桥门牌遮住老陶姓名');
      }
    }
    await key('Escape');
  }
  let step;
  async function actions(...ids){
    for(const id of ids){
      step=id;
      await act(id).click();
    }
  }
  async function examine(where,...ids){
    step='go '+where;
    if(await place()!==where){
      await key('g');
      await ui('[data-preview="'+where+'"]').click();
      assert.equal(await place(),where);
    }
    await key('q');
    await actions(...ids);
  }
  async function read(where,...ids){
    await examine(where,...ids,'continue');
  }
  async function resume(){
    await page.reload();
    await ui('#resume').click();
  }
  try {
    await page.goto(pathToFileURL(path.join(root,'play.html')).href);
    await ui('#begin').click();
    await ui('.tabs button').nth(route).click();
    assert.equal((await ui('.stat b').allTextContents()).reduce((n,v)=>n+Number(v),0),300);
    if(route===0){
      await ui('[aria-label="射击减一"]').click();
      assert(await act('sign').isDisabled());
      await ui('[aria-label="灵感加一"]').click();
      assert(await act('sign').isEnabled());
    }
    await actions('sign',['chair','tools','promise'][route],'train','arrive');
    await read('hall','hall');
    await read('dining','dinner');
    await read('dining','first');
    await read('east','east');
    await read('east','chalk');
    await read('school','school');
    await read('school','ledger');
    say('第一响、学校领用簿通过');
    if(route===0&&!lateRelease&&!companion){
      await read('school','bat');
      await examine('pier','pier','approach');
      assert.match(await act('bat').innerText(),/斗殴 65/);
      const clip=await ui('.battle').boundingBox();
      const frame=tag=>page.screenshot({clip,path:path.join(root,'docs/qa/p10-battle-'+tag+'.png')});
      await actions('bat');
      const start=Date.now();
      assert.doesNotMatch(await ui('.duel-summary').innerText(),/生命 −2/);
      await page.waitForTimeout(300);
      await frame('bat');
      await page.waitForTimeout(Math.max(0,930-(Date.now()-start)));
      await frame('chain');
      await page.waitForTimeout(Math.max(0,1200-(Date.now()-start)));
      await frame('impact');
      await ui('.arena[data-phase="fight"]').waitFor();
      assert.match(await ui('.duel-summary').innerText(),/挥棒.*生命 −2\s+溺影.*抽链.*命中/);
      assert.match(await ui('.duel-signal').innerText(),/预警.*低语/);
      await shot('battle-still',ui('.battle'));
      const before=await ui('.dice').innerText();
      const roll=Number(before.match(/D100\s+(\d+)/)[1]);
      assert.equal(await ui('.gauge.hp b').innerText(),(roll===100?7:8)+' / 10');
      assert.equal(await ui('.gauge.foe b').innerText(),(roll===1?1:roll<=65?3:5)+' / 5');
      await resume();
      assert.equal(await ui('.dice').innerText(),before);
      await actions('flee','leave');
      assert.match(await body(),/抄本/);
      await actions('continue');
      await read('study','study');
      await key('b');
      assert.match(await ui('.skills').innerText(),/射击\s*34[\s\S]*灵感\s*46/);
      await actions('close');
      say('战斗续玩、撤退、抄本及改点保留通过',before);
    }
    await read('tower','trial');
    await read('tower','choose',route===1?'rescue':'wait');
    if(route===1){
      await read('workshop','repair');
      await read('cart','cart');
      await read('clinic','evacuate');
    }else{
      await read('kitchen','defer');
    }
    await read('tower','bell2','ring2');
    assert.equal(await ui('#stage').getAttribute('data-bell'),'2');
    const task=await ui('#task').innerText();
    await resume();
    assert.equal(await place(),'tower');
    assert.equal(await ui('#task').innerText(),task);
    if(route===1) await read('dorm','crew');
    await read('servants','shoes');
    await read('office','wire');
    await read('study','order');
    await read('tower','marta');
    await examine('tower','rack');
    if(route===1) await actions('reconnect');
    const earlyRelease=route===0&&!lateRelease;
    if(earlyRelease) {
      const strip=companion?'strip0':'strip1';
      assert.match(await act(strip).innerText(),companion?/教室/:/病房/);
      await actions(strip);
    }
    await actions('check3');
    assert.match(await body(),earlyRelease?/无法靠岸/:/三室齐全/);
    if(route===1) assert.equal(await ui('.manifest .safe').count(),3);
    await actions('ring3','continue');
    await read('tower','cage');
    await read('tower','rope',companion?'deya':route===2?'alone':'witness');
    if(companion){
      await resume();
      await person('deya','tower',/一只鞋我拿着/);
      await person('marta','tower',/律师/);
      await person('pip','deyaHouse',/邻居/);
      await person('simon','office',/宿舍门不见了/);
      await person('tao','stone',/埃文和格里在宿舍/);
      await person('nell','stone',/两个人都没出来/);
    }
    if(route===1){
      await person('simon','office',/宿舍门不见了/);
      await person('tao','stone',/第四双靴子/);
      await person('nell','stone',/在水里亮了两回/);
      await person('otto','birch',/里头可没孩子/);
    }
    await examine('tower','last');
    assert.equal(await act('exchange').count(),earlyRelease?0:1);
    await actions(earlyRelease?'release':'exchange');
    if(route===2||lateRelease) for(const person of missing) assert((await body()).includes(person));
    const label=lateRelease?'late':companion?'companion':route;
    await shot('confirm-'+label);
    await actions('return',route===0?'release':'exchange','ring4');
    assert.equal(await title(),'第四响 · '+verdicts[route]);
    await actions('monday',route===2?'keep':'donate',route===2?'seal':'publish','next');
    assert.match(await body(),route===2?/刷掉/:/皮普趴在/);
    await actions('finish');
    assert.equal(await title(),verdicts[route]);
    const result=await body();
    assert(result.includes(route===2?'随船失踪　'+missing.join('、'):'当夜没有人失踪'));
    if(earlyRelease)assert.match(result,/玛塔主动出面作证/);
    await resume();
    assert.equal(await body(),result);
    await shot('result-'+label);
    assert.deepEqual(errors,[]);
    say('PASS',result);
  } catch(e) {
    console.error(verdicts[route],step,await place(),await ui('#body').innerText(),errors);
    throw e;
  } finally {await page.close();}
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  console.log(new Date().toISOString(),browser.version());
  try {
    const runs=await Promise.allSettled([story(browser,0),story(browser,1),story(browser,2),story(browser,0,true)]);
    runs.push(...await Promise.allSettled([story(browser,0,false,true)]));
    for(const r of runs) if(r.status==='rejected'){console.error(r.reason);process.exitCode=1;}
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
