'use strict'
// Run against the real v1 archive before installing v2 over that temporary copy.
const assert=require('node:assert/strict')
const path=require('node:path')
const {execFileSync}=require('node:child_process')
const {pathToFileURL}=require('node:url')
const {chromium}=require(require.resolve('playwright',{paths:[
  __dirname,path.join(require('node:os').homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node')
]}))
const root=path.resolve(__dirname,'..')
const setup=String.raw`import pathlib,subprocess,sys,tempfile,zipfile
with tempfile.TemporaryDirectory(prefix="Grey-Upgrade-") as temp:
    with zipfile.ZipFile("releases/Grey-Manor-Story-v1.zip") as archive:
        archive.extractall(temp)
    subprocess.run(["node", "scripts/check-upgrade.cjs", temp], check=True)
`
if(!process.argv[2]){
  execFileSync('python',['-c',setup],{cwd:root,stdio:'inherit'})
}else{
  run(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1})
}
async function run(tmp){
  assert(path.basename(tmp).startsWith('Grey-Upgrade-'))
  const browser=await chromium.launch({channel:'chrome',headless:true})
  try{
    const page=await browser.newPage({offline:true})
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('requestfailed',r=>errors.push(r.url()))
    page.setDefaultTimeout(5000)
    const click=sel=>page.locator(sel).click()
    const act=async(...ids)=>{for(const id of ids)await click('[data-action="'+id+'"]')}
    async function visit(place,...ids){
      await page.keyboard.press('g')
      await click('[data-preview="'+place+'"]')
      await page.keyboard.press('q')
      await act(...ids)
    }
    const state=()=>page.evaluate(()=>JSON.parse(localStorage.getItem('babel.grey.story.1')))
    const world=()=>page.evaluate(()=>JSON.parse(localStorage.getItem('babel.grey.world.1')))
    await page.goto(pathToFileURL(path.join(tmp,'play.html')).href)
    await click('#begin')
    await act('sign','chair','train','arrive')
    await page.keyboard.press('r')
    await click('[data-find="ruben"]')
    await click('[data-choice="1"]')
    await page.keyboard.press('Escape')
    await visit('hall','hall','continue')
    await visit('dining','dinner','continue')
    await page.keyboard.press('q')
    await act('first','continue')
    await visit('school','bat','continue')
    await visit('pier','pier','approach','bat')
    const before=await state(),old=await world()
    assert.equal(old.memory.ruben,1)
    assert.equal(old.place,'pier')
    assert.equal(before.fight.round,2)
    execFileSync('python',['-m','zipfile','-e',path.join(root,'releases/Grey-Manor-Story-v2.zip'),tmp])
    await page.reload()
    await click('#resume')
    assert.equal(await page.locator('.duel-summary').count(),1)
    assert.deepEqual((await state()).fight,before.fight)
    assert.equal(await page.locator('#stage').getAttribute('data-place'),'pier')
    await act('flee','leave','continue')
    const upgraded=await state()
    assert.deepEqual(upgraded.world,old)
    assert.deepEqual(await world(),old)
    await page.reload()
    await click('#resume')
    assert.deepEqual(await state(),upgraded)
    assert.deepEqual(errors,[])
    console.log('PASS v1 to v2 offline, saved resident choice and combat roll, then resumed after retreat',browser.version())
  }finally{await browser.close()}
}
