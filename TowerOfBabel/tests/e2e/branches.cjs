'use strict'
const assert=require('node:assert/strict')
const path=require('node:path')
const fs=require('node:fs')
const {pathToFileURL}=require('node:url')
const {chromium}=require(require.resolve('playwright',{paths:[
  __dirname,path.join(require('node:os').homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node')
]}))
const root=path.resolve(__dirname,'../..')
const folder=path.join(root,'docs/qa')
async function verify(page){
  const errors=[]
  page.on('pageerror',err=>errors.push(err.message))
  const shot=async id=>page.screenshot({path:path.join(folder,id+'.png')})
  const click=selector=>page.locator(selector).click()
  const key=k=>page.keyboard.press(k)
  const wait=selector=>page.locator(selector).waitFor({state:'visible'})
  const settle=async()=>page.waitForFunction(()=>getComputedStyle(document.querySelector('#fade')).opacity==='0'&&!document.querySelector('#fade').classList.contains('active'))
  async function forward(){
    await wait('#next')
    for(let i=0;i<15;i++){
      await settle()
      if(!await page.isVisible('#next'))return
      await key('Enter')
    }
    throw new Error('dialogue did not close')
  }
  async function visit(id){
    await click('[data-spot='+id+']')
    await forward()
  }
  const tower=()=>wait('[data-spot=rack]')
  const panel=async()=>{await click('[data-spot=rack]');await wait('#ring')}
  async function checkEnd(title){
    await click('#ring')
    await click('#confirm')
    await forward()
    await wait('#ending')
    assert((await page.innerText('#ending')).includes(title))
    console.log('OK',title)
  }
  await page.goto(pathToFileURL(path.join(root,'index.html')).href)
  await shot('title')
  await click('#start');await forward()
  await wait('[data-spot=pip]')
  await shot('east')
  await key('j');await wait('#back');await key('Escape')
  await key('m');await key('m')
  await page.keyboard.down('ArrowLeft');await page.waitForTimeout(250);await page.keyboard.up('ArrowLeft')
  await visit('desk');await visit('clock');await visit('pip');await visit('pip')
  await page.waitForTimeout(1300)
  await shot('chalk')
  await visit('gate');await visit('pier');await visit('wall');await visit('deya');await visit('home')
  await tower();await shot('tower')
  await visit('rack');await visit('notes')
  await panel()
  await click('#ring');await click('#rethink')
  await checkEnd('还差一节车厢')
  await click('#retry');await tower();await panel();await click('#tag1')
  await checkEnd('门后的陌生人')
  await click('#retry');await tower();await panel();await click('#tag2')
  await checkEnd('铁轨接上了')
  await page.reload();await click('#continue');await wait('#ending');await settle()
  await click('#title');await click('#start');await click('#cancel');await wait('#continue')
  await click('#start');await click('#restart');await forward();await wait('[data-spot=pip]')
  assert((await page.innerText('#goal')).includes('孩子'))
  assert.deepEqual(errors,[])
}
async function run(){
  fs.mkdirSync(folder,{recursive:true})
  const browser=await chromium.launch({channel:'chrome',headless:true})
  try{
    const page=await browser.newPage({viewport:{width:1280,height:720}})
    page.setDefaultTimeout(10000)
    try{await verify(page)}catch(error){
      console.error(await page.locator('body').innerText())
      await page.screenshot({path:path.join(folder,'branch-fail.png')})
      throw error
    }
  }finally{await browser.close()}
}
run().catch(error=>{console.error(error);process.exitCode=1})
