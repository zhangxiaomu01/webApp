'use strict';
const assert = require('node:assert/strict');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(require.resolve('playwright', {
  paths: [__dirname, path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]
}));
const root = path.resolve(__dirname, '../..');
const halls = [
  ['kitchen','厨房',174], ['dining','餐厅',495], ['tower','渡运钟楼',800],
  ['study','书房',1107], ['east','东翼',1428]
];
const waterfront = [
  ['birch','桦镇','shore','湖岸',[520,803],[594,794]],
  ['reed','苇镇','reeds','苇场',[971,666],[1040,649]],
  ['stone','石堤镇','pier','西浮桥',[445,693],[390,660]]
];

async function test(page){
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('requestfailed',r=>errors.push(r.url()));
  page.setDefaultTimeout(8000);
  const el = s => page.locator(s);
  const key = k => page.keyboard.press(k);
  const at = id => el('#stage[data-place="'+id+'"]').waitFor();
  const door = id => el('[data-door="'+id+'"]');
  const pos = () => el('#player').evaluate(p=>[p.offsetLeft,p.offsetTop]);
  async function shot(name){
    await el('#picture').evaluate(async p=>{
      const img = new Image();
      img.src = getComputedStyle(p).backgroundImage.slice(5,-2);
      await img.decode();
    });
    await page.waitForTimeout(270);
    await page.screenshot({path:path.join(root,'docs/qa/qa-v2-'+name+'.png')});
  }
  async function jump(id){
    await key('g');
    await el('[data-preview="'+id+'"]').click();
    await at(id);
  }
  async function back(id,name,expected){
    assert((await door(id).innerText()).includes('返回'+name));
    await page.keyboard.down('Shift');
    await door(id).click();
    await at(id);
    await page.keyboard.up('Shift');
    assert.deepEqual(await pos(),expected);
  }
  await page.goto(pathToFileURL(path.join(root,'explore.html')).href);
  await jump('hall');
  await shot('hall');
  assert.equal(await el('.arch').count(),5);
  const stage = await el('#stage').boundingBox();
  for(const [id,name,x] of halls){
    assert.equal(await door(id).innerText(),name);
    // Click the actual opening, well below the label, without invoking the button directly.
    const px = stage.x + stage.width*x/1600, py = stage.y + stage.height*460/900;
    await page.keyboard.down('Shift');
    await page.mouse.click(px,py);
    await at(id);
    await page.keyboard.up('Shift');
    assert.equal(await el('#place').innerText(),name);
    await shot(id);
    await back('hall','门厅',[x,690]);
    assert((await el('#hint').innerText()).includes(name));
    console.log(name,'门洞与返程通过',await pos());
  }
  await page.setViewportSize({width:1280,height:800});
  for(const [area,town,id,name,[x,y],arrival] of waterfront){
    await jump(area);
    assert.equal(await door(id).innerText(),name);
    await key('m');
    const pin=el('[data-path="'+id+'"]');
    assert.equal(await pin.innerText(),name);
    const [mx,my]=await pin.evaluate(b=>[parseFloat(b.style.left)*15.36,parseFloat(b.style.top)*10.24]);
    assert(Math.abs(mx-x)<1 && Math.abs(my-y)<1);
    await page.keyboard.down('Shift');
    await pin.click();
    await at(id);
    await page.keyboard.up('Shift');
    assert.equal(await el('#place').innerText(),name);
    await back(area,town,arrival);
    await shot(area);
    if(id==='pier'){
      assert.match(await el('#player i').getAttribute('data-sprite'),/^idle1/, '离开西浮桥后应朝左');
      const player=await el('#player').boundingBox(), sign=await door(id).boundingBox();
      assert(player.x+player.width <= sign.x || player.x >= sign.x+sign.width ||
             player.y+player.height <= sign.y || player.y >= sign.y+sign.height, '西浮桥门牌遮挡人物');
    }
    if(id==='shore'){
      await page.keyboard.down('s');
      await page.waitForTimeout(620);
      await page.keyboard.up('s');
      const [xx,yy]=await pos();
      assert(yy>arrival[1] && yy<847 && xx<726,'按 S 在沙滩水线前停下');
      console.log('沙滩阻挡',xx,yy);
    }
    await door(id).click();
    await at(id);
    await back(area,town,arrival);
    console.log(town,name,'地图与现场入口往返通过',await pos());
  }
  assert.deepEqual(errors,[]);
}

(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true});
  const page=await browser.newPage({viewport:{width:1366,height:768}});
  console.log(new Date().toISOString(),browser.version());
  try {await test(page);}
  catch(e){
    await page.screenshot({path:path.join(root,'docs/qa/qa-v2-failure.png')});
    throw e;
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
