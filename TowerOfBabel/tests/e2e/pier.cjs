'use strict';
const assert = require('node:assert/strict');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(require.resolve('playwright', {
  paths: [__dirname, path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]
}));

async function run(browser) {
  const root = path.resolve(__dirname, '../..');
  const page = await browser.newPage({viewport: {width: 1440, height: 880}});
  page.setDefaultTimeout(5000);
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('requestfailed', r => errors.push(r.url()));
  const ui = id => page.locator('#' + id);
  const text = id => ui(id).innerText();
  const capture = name => page.screenshot({path: path.join(root, 'docs/qa/pier-' + name + '.png')});
  async function click(id) {
    await page.waitForTimeout(400); // Action lock lasts 320 ms.
    await ui(id).click();
    console.log(id, await text('title'), await text('hp'), await text('san'), await text('outcome'));
  }
  async function reload() {
    const before = await text('game');
    await page.reload();
    assert.equal(await text('game'), before, '刷新后显示状态改变');
  }
  await page.goto(pathToFileURL(path.join(root, 'pier.html')).href);
  const original = await text('game');
  await click('talk');
  assert.match(await text('outcome'), /借到长钩/);
  await reload();
  await click('hook');
  assert.match(await text('threat'), /取得交班账袋/);
  await capture('hook');
  await click('again');
  assert.equal(await text('game'), original);
  await click('approach');
  assert.match(await text('eyebrow'), /第 1 回合/);
  assert(await ui('bandage').isDisabled() && await ui('letter').isDisabled());
  await click('bat'); // Even a critical hit cannot finish the enemy on turn one.
  const roll = await text('outcome');
  assert.match(roll, /D100.*目标 65/);
  assert.equal(await text('hp'), roll.includes('大失败') ? '7 / 10' : '8 / 10');
  await reload();
  await click('bandage');
  assert.equal(await text('hp'), '10 / 10');
  assert.equal(await text('san'), '55 / 60');
  assert.match(await text('bandage'), /× 0/);
  await reload();
  await click('letter');
  assert.equal(await text('san'), '60 / 60');
  assert.match(await text('letter'), /× 0/);
  assert.match(await text('eyebrow'), /第 4 回合/);
  await capture('items');
  await click('flee');
  assert.match(await text('threat'), /庄园抄本/);
  await reload();
  await capture('escape');
  await click('recap');
  assert.equal((await text('entries')).match(/球棒斗殴/g)?.length, 1);
  assert.match(await text('entries'), /包扎伤口[\s\S]*读完家书[\s\S]*跑回岸上/);
  await click('back');
  await click('again');
  await reload();
  assert.equal(await text('game'), original);
  await click('approach');
  assert.match(await text('bandage'), /× 1/);
  assert.match(await text('letter'), /× 1/);
  assert.match(await text('threat'), /5 \/ 5/);
  assert.deepEqual(errors, []);
  console.log('PASS');
}

(async () => {
  const browser = await chromium.launch({channel:'chrome', headless:true});
  console.log(new Date().toISOString(), 'Chrome', browser.version());
  try { await run(browser); } finally { await browser.close(); }
})().catch(error => {console.error(error); process.exitCode = 1;});
