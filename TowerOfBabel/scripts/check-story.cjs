'use strict'
// Real file:// pages in disposable profiles. Deterministic dice are injected only in tests.
const assert=require('node:assert/strict')
const path=require('node:path')
const {pathToFileURL}=require('node:url')
const {chromium}=require(require.resolve('playwright',{paths:[
  __dirname,path.join(require('node:os').homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node')
]}))
const root=path.resolve(process.argv[2]||path.join(__dirname,'..'))
const url=pathToFileURL(path.join(root,'play.html')).href
const slot='babel.grey.story.1'
const errors=[]
async function setup(browser,width,mode){
  const page=await browser.newPage({offline:true,viewport:{width,height:width===1280?720:768}})
  page.setDefaultTimeout(5000)
  page.on('pageerror',e=>errors.push(e.message))
  page.on('requestfailed',r=>errors.push(r.url()))
  await page.addInitScript(mode=>{
    if(mode==='disabled')Object.defineProperty(window,'localStorage',{get(){throw new DOMException('disabled','SecurityError')}})
    if(mode==='quota')Storage.prototype.setItem=()=>{throw new DOMException('full','QuotaExceededError')}
    window.nodes=0
    const create=AudioContext.prototype.createGain
    AudioContext.prototype.createGain=function(){
      const gain=create.call(this)
      if(++window.nodes===1){
        const meter=this.createAnalyser()
        gain.connect(meter)
        window.level=()=>{
          const data=new Float32Array(meter.fftSize)
          meter.getFloatTimeDomainData(data)
          return Math.max(...data.map(Math.abs))
        }
      }
      return gain
    }
  },mode)
  await page.goto(url)
  const ui=q=>page.locator(q),key=k=>page.keyboard.press(k),act=id=>ui('[data-action="'+id+'"]')
  const save=()=>page.evaluate(k=>JSON.parse(localStorage.getItem(k)),slot)
  const dice=n=>page.evaluate(n=>Math.random=()=>(n-.5)/100,n)
  const actions=async(...ids)=>{for(const id of ids)await act(id).click()}
  async function go(id){
    if(await ui('#stage').getAttribute('data-place')!==id){
      await key('g')
      await ui('[data-preview="'+id+'"]').click()
    }
    await key('q')
  }
  async function read(id,...ids){await go(id);await actions(...ids,'continue')}
  async function resume(){await page.reload();await ui('#resume').click()}
  async function first(){
    await actions('chair','train','arrive')
    await read('hall','hall')
    await read('dining','dinner')
    await read('dining','first')
  }
  return {page,ui,key,act,save,dice,actions,go,read,resume,first}
}
async function storage(browser,mode){
  const {page,ui,actions,first,save,resume}=await setup(browser,1280,mode)
  if(mode==='disabled')assert.match(await ui('.saveStatus').innerText(),/不可用/)
  if(mode==='malformed'||mode==='invalid'){
    const raw=mode==='malformed'?'{':'{"flags":{},"skills":{},"log":[],"removed":[],"bell":0}'
    await page.evaluate(([k,v])=>localStorage.setItem(k,v),[slot,raw])
    await page.reload()
    assert.match(await ui('.saveStatus').innerText(),/损坏/)
    assert.equal(await ui('#resume').count(),0)
    await ui('#begin').click()
    await actions('cancel')
    assert.equal(await page.evaluate(k=>localStorage.getItem(k),slot),raw)
  }
  await ui('#begin').click()
  await actions('sign')
  await first()
  assert.equal(await ui('#stage').getAttribute('data-bell'),'1')
  if(['disabled','quota'].includes(mode))assert.equal(await ui('#stage.volatile').count(),1)
  else {
    const v=await save()
    if(mode==='legacy'){
      await page.evaluate(([k,v])=>{
        localStorage.setItem('babel.grey.world.1',JSON.stringify(v.world))
        delete v.world
        localStorage.setItem(k,JSON.stringify(v))
        localStorage.setItem('babel.walkabout.1','unrelated')
      },[slot,v])
    }
    await resume()
    assert.equal(await ui('#stage').getAttribute('data-place'),'dining')
    await page.keyboard.press('Escape')
    await actions('home')
    await ui('#begin').click()
    await actions('sign')
    const next=await save()
    assert.deepEqual(next.world,{place:'manor',time:0,visited:['manor'],met:[],memory:{}})
    assert.deepEqual(next.log,[])
    if(mode==='legacy')assert.equal(await page.evaluate(()=>localStorage.getItem('babel.walkabout.1')),'unrelated')
  }
  await page.close()
  console.log('PASS storage',mode)
}
async function play(browser,route,width){
  const {page,ui,key,act,save,dice,actions,go,read,resume,first}=await setup(browser,width)
  const focus=()=>page.evaluate(()=>document.activeElement.id)
  const hidden=()=>ui('#modal').isHidden()
  const count=()=>page.evaluate(()=>window.nodes)
  assert.equal(await focus(),'begin')
  await key('Enter')
  await key('Escape')
  assert(await act('sign').isVisible())
  const stat=ui('.stat')
  for(let i=0;i<5;i++)await stat.nth(0).locator('button').first().click()
  assert(await stat.nth(0).locator('button').first().isDisabled())
  assert(await act('sign').isDisabled())
  for(let i=0;i<5;i++)await stat.nth(5).locator('button').last().click()
  await ui('.tabs button').nth(2).click()
  await stat.nth(1).locator('button').first().click()
  assert(await stat.nth(3).locator('button').last().isDisabled())
  await ui('.tabs button').first().click()
  await key('1')
  const signed=await save()
  assert.equal(signed.page,'rent')
  await resume()
  assert.deepEqual(await save(),signed)
  await first()
  for(const k of ['b','j','n','g','m','r']){
    await key(k);assert(!(await hidden()))
    await key('Tab')
    assert(await page.evaluate(()=>document.querySelector('#sheet').contains(document.activeElement)))
    await key(k);assert(await hidden())
  }
  await key('b')
  assert(await act('bandage').isDisabled()&&await act('letter').isDisabled())
  await key('Escape')
  await read('school','bat')
  await read('workshop','hook')
  await read('office','gun')
  assert.equal((await save()).hand,'hook')
  await key('b')
  await actions('bat')
  assert.match(await ui('.skills').innerText(),/斗殴\s*50\s*＋ 15/)
  await actions('bat')
  assert.equal((await save()).hand,'')
  assert.doesNotMatch(await ui('.skills').innerText(),/＋ 15/)
  await actions(route==='hook'?'hook':'bat','close')
  await key('Escape')
  await actions('sound')
  const silent=await count()
  await page.waitForFunction(()=>window.level()<.00001)
  await actions('back')
  await key('Escape')
  assert.equal(await count(),silent)
  if(route==='reduced')await actions('motion')
  await resume()
  await key('Escape')
  assert.match(await act('sound').innerText(),/开启音效/)
  const before=await count()
  await actions('sound','back')
  assert((await count())>before)
  await page.waitForFunction(()=>window.level()>.00001)
  if(route==='reduced')assert(await ui('#stage.reduced').count())
  await go('pier')
  await actions('pier')
  if(route==='hook'){
    await actions('hook')
    assert.equal((await save()).fight.phase,'safe')
  }else{
    await actions('approach')
    await dice(route==='down'?100:30)
    await actions('bat')
    const snap=await save()
    assert.equal(snap.fight.roll.target,65)
    assert.equal(snap.fight.hp,route==='down'?7:8)
    if(route==='reduced'){
      assert(await ui('[data-skip-battle]').isHidden())
      assert.equal(await page.evaluate(()=>document.querySelector('.arena').getAnimations({subtree:true}).length),0)
    }else if(route==='down')await ui('[data-skip-battle]').click()
    else await key('Escape')
    assert.deepEqual(await save(),snap)
    const last=await ui('.duel-summary').innerText()
    assert.match(last,/挥棒/)
    assert.match(last,/生命 −2/)
    assert.match(last,route==='down'?/失足/:/敌意 −2|−2/)
    assert.match(await ui('.hp b').innerText(),route==='down'?/7 \/ 10/:/8 \/ 10/)
    await resume()
    assert.deepEqual(await save(),snap)
    assert.equal(await ui('.duel-summary').innerText(),last)
    if(route==='down'){
      assert.match(await ui('.dice').innerText(),/大失败/)
      await dice(100)
      for(let n=0;n<10&&(await save()).fight.phase==='fight';n++)await actions('bat')
      assert.equal((await save()).fight.phase,'down')
    }else{
      await dice(80)
      await actions('shoot')
      assert.equal((await save()).fight.ammo,1)
      await dice(1)
      await actions('shoot')
      assert.equal((await save()).fight.ammo,0)
      assert.equal((await save()).fight.phase,'won')
      assert.match(await ui('.dice').innerText(),/大成功/)
      await resume()
      assert.equal((await save()).fight.phase,'won')
    }
  }
  await actions('leave','continue')
  if(route==='down')assert.equal((await save()).hp,3)
  if(route==='won'||route==='reduced'){
    await key('b')
    assert.match(await act('bandage').innerText(),/生命 \+2/)
    await actions('bandage','letter','close')
    await resume()
    const v=await save()
    assert.deepEqual([v.hp,v.san,v.ammo,v.bandage,v.letter],[10,60,0,0,0])
  }
  assert.equal((await save()).bag,route!=='down')
  assert.deepEqual((await save()).skills,signed.skills)
  if(route==='down'){
    // After a knockout and failed checks the investigation must remain playable.
    await read('east','east')
    await read('east','chalk')
    await read('school','school')
    await read('school','ledger')
    await dice(100)
    await read('clinic','aid')
    const fail=await save()
    assert.match(fail.log.at(-1).body,/大失败/)
    await resume()
    assert.deepEqual(await save(),fail)
    await read('kitchen','phone')
    await read('tower','trial')
    await read('tower','choose','wait')
    await read('tower','bell2','ring2')
    await read('servants','shoes')
    await read('servants','key')
    await read('study','order')
    await read('office','wire')
    await read('tower','marta')
    await go('tower')
    await actions('rack','strip2','check3','ring3','continue')
    await read('tower','cage')
    await read('tower','rope','alone')
    await go('tower')
    await actions('last','release','ring4','monday','keep','seal','next','finish')
    await resume()
    assert.equal(await ui('.folio h2').innerText(),'那根钉子')
    assert.match(await ui('.prose').innerText(),/当夜没有人失踪/)
    console.log('PASS knockout and fumbled aid to ending')
  }
  await page.close()
  console.log('PASS input, inventory, combat, settings',route,width)
}
;(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true})
  console.log(browser.version(),root)
  try{
    for(const mode of ['malformed','invalid','disabled','quota','legacy'])await storage(browser,mode)
    for(const route of ['won','reduced','hook','down'])await play(browser,route,route==='reduced'?1366:1280)
    assert.deepEqual(errors,[])
  }finally{await browser.close();if(errors.length)console.error(errors)}
})().catch(e=>{console.error(e);process.exitCode=1})
