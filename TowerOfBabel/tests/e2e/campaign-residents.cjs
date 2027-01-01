'use strict';
// Separate from the no-fast-travel run. Exercise the story's roster and shortcut UI.
const assert = require('node:assert/strict');
const path = require('node:path');
const os = require('node:os');
const { pathToFileURL } = require('node:url');
const { chromium } = require(require.resolve('playwright', {
  paths: [__dirname, path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]
}));
const root = path.resolve(__dirname, '../..');
require('node:fs').mkdirSync(path.join(root,'docs/qa'),{recursive:true});
const schedule = {
  ruben:['manor','east','hall'], beth:['kitchen','dining','manor'], otto:['birch','birch','birch'],
  mia:['birch','birch','birch'], anna:['reed','clinic','reed'], lida:['reed','clinic','reed'],
  tao:['stone','office','stone'], nell:['stone','stone','stone'], nora:['dining','study','hall'],
  finn:['dining','manor','servants'], lucy:['hall','kitchen','clinic'], konrad:['study','manor','office'],
  simon:['hall','office','office'], marta:['tower','servants','tower'], deya:['birch','school','deyaHouse'],
  pip:['school','east','deyaHouse']
};

async function run(browser,width,height,safe) {
  const page=await browser.newPage({offline:true,viewport:{width,height}});
  page.setDefaultTimeout(5000);
  const problems=[];
  page.on('pageerror',e=>problems.push(e.message));
  page.on('requestfailed',r=>problems.push(r.url()));
  const ui=s=>page.locator(s), press=k=>page.keyboard.press(k), text=s=>ui(s).innerText();
  const attr=k=>ui('#stage').getAttribute('data-'+k);
  async function shot(tag){
    await ui('#picture').evaluate(async el=>{
      const match=/^url\("([^"]+)"\)/.exec(getComputedStyle(el).backgroundImage);
      if(match){
        const image=new Image();
        image.src=match[1];
        await image.decode();
      }
    });
    await page.waitForTimeout(200);
    await page.screenshot({path:path.join(root,'docs/qa/p10-'+width+'-'+tag+'.png')});
  }
  const check=(ok,label)=>{if(!ok){console.error(width,label); problems.push(label);}};
  async function fits(what,selector){
    const missed=await ui(selector).evaluateAll(els=>els.flatMap(b=>{
      const {left:x,top:y,right,bottom,width:w,height:h}=b.getBoundingClientRect();
      if(!w||!h)return [];
      const hit=document.elementFromPoint(x+w/2,y+h/2);
      if(x<0||y<0||right>innerWidth||bottom>innerHeight||!b.contains(hit))return [b.id||b.innerText.slice(0,12)];
      return [];
    }));
    if(missed.length){check(false,what+' 画面边界或遮挡 '+missed.join(',')); await shot('clip-'+what);}
  }
  async function choose(...ids){
    for(const id of ids) await ui('[data-action="'+id+'"]').click();
  }
  async function visit(id){
    await press('g');
    await ui('[data-preview="'+id+'"]').click();
    assert.equal(await attr('place'),id);
  }
  async function examine(place,...ids){
    if(await attr('place')!==place)await visit(place);
    await press('q');
    await choose(...ids);
  }
  const read=(place,...ids)=>examine(place,...ids,'continue');
  const cast=async()=>page.evaluate(()=>window.tourCast);
  const memory={};
  async function label(id,t){
    const hidden=await ui('[data-npc="'+id+'"] > span').evaluate(span=>{
      const box=span.getBoundingClientRect();
      return [...document.querySelectorAll('#points [data-door]:not([hidden])')].flatMap(door=>{
        const d=door.getBoundingClientRect();
        const w=Math.min(box.right,d.right)-Math.max(box.left,d.left);
        const h=Math.min(box.bottom,d.bottom)-Math.max(box.top,d.top);
        return w>0&&h>0?[door.dataset.door]:[];
      });
    });
    if(hidden.length){
      check(false,id+' '+t+' 门牌压住人物标签 '+hidden);
      await shot('label-'+id+'-'+t);
    }
    if((id==='otto'&&t===1)||(id==='tao'&&t===2))await shot('sign-'+id);
  }
  async function talk(id,place,re){
    await press('r');
    await ui('[data-find="'+id+'"]').click();
    assert.equal(await attr('place'),place);
    assert.match(await text('.dialogue'),re);
    await press('Escape');
  }
  async function survey(t){
    await page.reload();
    await ui('#resume').click();
    assert.equal(await attr('time'),String(t));
    const people=await cast();
    assert.equal(people.length,16);
    for(const [i,p] of people.entries()){
      await press('r');
      const row='[data-find="'+p.id+'"]';
      if(!i){
        await fits('roster','[data-find]');
        await shot('roster-'+t);
        await press('t');
        check(!/T 切换时段/.test(await text('#body')),'人物表提示不可用的 T 键');
        assert.equal(await attr('time'),String(t));
      }
      const work=await text(row+' .sub');
      await ui(row).click();
      const here=await attr('place');
      const expected=t===2&&!safe?({pip:'east',deya:'school'}[p.id]||schedule[p.id][t]):schedule[p.id][t];
      check(here===expected,p.id+' 时段 '+t+' 所在 '+here+' 预期 '+expected);
      assert.equal(await text('#body h2'),p.name);
      assert((await text('#body .row small')).includes(work));
      assert((await ui('[data-npc="'+p.id+'"]').getAttribute('aria-label')).includes(work));
      await label(p.id,t);
      const line=await text('.dialogue');
      const branch = !t?{tao:/奥托的木工作坊/}:t===1?{anna:/板车/,simon:/三组孔眼/,deya:/烟囱/}:safe?{ruben:/接了 1 间/,pip:/别松手/,deya:/敞着睡/,lucy:/搬出来/}:
        {ruben:/接了 2 间/,pip:/册子/,deya:/皮普还在等/,lucy:/婴儿在哭/,anna:/还留在里面/,lida:/山上/,marta:/他在等/,finn:/再等一声/,otto:/墙上的线比早晨又长了一寸/,mia:/等黛娅/,beth:/热一遍/};
      if(t===2)branch.simon=/三组孔眼/;
      check(branch[p.id]?branch[p.id].test(line):line.includes(p.lines[t]),p.id+' 时段 '+t+' 台词 '+line);
      if(p.choices.length){
        if(!t){
          const n=(i+Number(safe))%3;
          await ui('[data-choice="'+n+'"]').click();
          memory[p.id]=p.choices[n];
        }
        const recalled=await text('.memory');
        assert(memory[p.id].every(piece=>recalled.includes(piece)));
        assert.equal(await ui('[data-choice]').count(),0);
      }
      if(t===2&&['pip','ruben'].includes(p.id))await shot(p.id);
      await press('Escape');
    }
    console.log(width,t,'16 人对话定位，记忆',Object.keys(memory).length);
    assert.equal(await attr('bell'),String(t));
  }
  try {
    await page.goto(pathToFileURL(path.join(root,'play.html')).href);
    await ui('#begin').click();
    await fits('card','.tabs button,.stat button,.choice');
    await shot('card');
    await choose('sign','chair','train','arrive');
    await fits('hud','#hud button');
    await ui('#map').click();
    await fits('map','#body button');
    await press('Escape');
    check(await ui('#map:focus').isVisible(),'关闭地图后焦点未回到原按钮');
    await press('g');
    assert.equal(await ui('[data-preview]').count(),22);
    await fits('gallery','[data-preview]');
    await press('Escape');
    await survey(0);
    await read('hall','hall');
    await read('dining','dinner');
    await read('dining','first');
    await talk('pip','east',/粉笔滚到/);
    await talk('deya','school',/那是我的皮普/);
    await read('east','east');
    await read('east','chalk');
    await survey(1);
    await read('school','school');
    await read('school','ledger');
    await read('tower','trial');
    await read('tower','choose',safe?'rescue':'wait');
    await read('kitchen',safe?'phone':'defer');
    await read('tower','bell2','ring2');
    await survey(2);
    await read('servants','shoes');
    await read('office','wire');
    await read('study','order');
    await read('tower','marta');
    await examine('tower','rack');
    await fits('rack','.choice');
    await shot('rack');
    await choose('check3','return','check3','ring3','continue');
    await visit('dorm');
    assert.match(await ui('#picture').getAttribute('style'),/sealed/);
    await shot('sealed');
    await read('dorm','brick');
    await talk('simon','office',/宿舍门不见了/);
    await talk('tao','stone',/埃文和格里在宿舍/);
    await talk('nell','stone',/两个人都没出来/);
    await read('tower','cage');
    await read('tower','rope','witness');
    await examine('tower','last',safe?'release':'exchange');
    await fits('last','.choice,.prose');
    await shot('last');
    await choose('return');
    assert.equal(await attr('bell'),'3');
    assert.deepEqual(problems,[]);
    console.log(width,'PASS');
  } catch(e){
    console.error(width,await attr('place'),await text('#body'),problems);
    await shot('issue');
    throw e;
  } finally {await page.close();}
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  console.log(new Date().toISOString(),browser.version());
  try{
    const runs=await Promise.allSettled([run(browser,1280,720,true),run(browser,1366,768,false)]);
    for(const r of runs)if(r.status==='rejected'){console.error(r.reason);process.exitCode=1;}
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
