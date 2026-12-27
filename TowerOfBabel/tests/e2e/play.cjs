'use strict';

// From webApp: node TowerOfBabel/tests/e2e/play.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(require.resolve('playwright', {
  paths: [__dirname, path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')]
}));
const root = path.resolve(__dirname, '../..');
const evidence = path.join(root, 'docs/qa');
const entry = pathToFileURL(path.join(root, 'index.html')).href;
const spot = id => '[data-spot="' + id + '"]';

async function play(page) {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('requestfailed', request => errors.push(request.url() + ' ' + request.failure()?.errorText));
  const ui = selector => page.locator(selector);
  const text = selector => ui(selector).innerText();
  const visible = selector => ui(selector).waitFor({ state: 'visible' });
  const click = selector => ui(selector).click();
  const capture = name => page.screenshot({ path: path.join(evidence, name + '.png') });
  const next = ui('#next');

  async function dialogue(enter = false) {
    for (let n = 0; await next.isVisible(); n++) {
      assert(n < 30, '对话未结束');
      const line = await text('#overlay');
      if (enter && n === 0) await page.keyboard.press('Enter');
      else await next.click();
      await page.waitForFunction(previous => {
        const overlay = document.querySelector('#overlay');
        return overlay.hidden || !overlay.querySelector('#next') || overlay.innerText !== previous;
      }, line);
    }
  }

  async function visit(id, destination) {
    console.log('调查', id);
    await click(spot(id));
    if (destination) await next.or(ui(destination)).filter({ visible: true }).first().waitFor();
    else await visible('#next');
    await dialogue();
    if (destination) {
      await visible(destination);
      await page.waitForFunction(() => getComputedStyle(document.querySelector('#fade')).opacity === '0');
      await dialogue();
    }
    console.log(await text('#place'), await text('#goal'));
  }

  async function finish(pip, clinic) {
    await click('#confirm');
    await visible('#next');
    await dialogue();
    await visible('#ending');
    const result = await text('#ending');
    console.log('结局', result);
    assert.match(result, pip);
    assert.match(result, clinic);
    assert(await ui('#retry:focus').isVisible(), '重试按钮应获得焦点');
  }

  try {
    await page.goto(entry);
    await click('#start');
    await visible('#next');
    await dialogue(true);
    // P01 Click the floor, interrupt the walk with a key and check that the destination clears.
    const stage = await ui('#stage').boundingBox();
    await page.mouse.click(stage.x + stage.width * 0.83, stage.y + stage.height * 0.93);
    await page.waitForFunction(() => document.querySelector('#eli').offsetLeft > 620);
    await page.keyboard.down('ArrowLeft');
    await page.waitForFunction(() => document.querySelector('#eli').offsetLeft < 580);
    await page.keyboard.up('ArrowLeft');
    const stopped = await ui('#eli').evaluate(el => el.offsetLeft);
    await page.waitForFunction(() => document.querySelector('#eli').dataset.frame.startsWith('idle'));
    assert.equal(await ui('#eli').evaluate(el => el.offsetLeft), stopped);
    console.log('点击移动及方向键中断通过');

    await visit('pip');
    await visit('desk');
    await visit('desk');
    await page.keyboard.press('j');
    await visible('#back');
    assert.equal(await ui('#overlay b').filter({hasText:'调度单'}).count(), 1);
    await page.keyboard.press('Escape');
    await visit('pip');
    await visible(spot('gate') + ' span');
    await capture('00-downhill');
    await visit('gate', spot('deya'));
    await visit('deya');
    await visit('wall');

    const saved = [await text('#place'), await text('#goal')];
    await capture('01-village');
    await page.reload();
    await click('#continue');
    await visible(spot('wall'));
    await dialogue();
    assert.deepEqual([await text('#place'), await text('#goal')], saved, '续玩场景或目标丢失');
    console.log('刷新续玩通过', saved);
    await page.setViewportSize({ width: 1024, height: 768 });
    await visit('home', spot('notes'));
    await visit('notes');
    // P03 With no phone call, keep both tags and verify both risks.
    await visit('rack', '#tag1');
    await click('#ring');
    assert.match(await text('#overlay'), /皮普会继续困在东翼/);
    assert.match(await text('#overlay'), /两位病人将随房间被接到庄园/);
    await capture('06-warning');
    await click('#rethink');
    await visible('#tag2');
    await click('#ring');
    await finish(/教室留在东翼/, /两位病人随诊所被带到了庄园/);
    await capture('07-risk');
    await click('#retry');
    await visible(spot('phone'));
    await visit('phone');
    await visit('rack', '#tag1');

    for (const id of ['#tag1', '#tag2']) {
      assert(!await ui(id + '.off').count(), id + ' 应默认挂着');
      await click(id);
      await visible(id + '.off');
      await click(id);
      await visible(id + ':not(.off)');
    }
    await click('#tag1');
    await visible('#tag1.off');
    await capture('02-rack');
    await click('#ring');
    await visible('#confirm');
    console.log('确认前', await text('#overlay'));
    assert.match(await text('#overlay'), /皮普能从校门出去/);
    assert.match(await text('#overlay'), /诊所已疏散/);
    await capture('03-confirm');
    await finish(/皮普随教室回到了桦村/, /两位病人已撤离/);
    await capture('04-ending');
    await click('#retry');
    await visible(spot('rack'));
    await dialogue();
    await visit('rack', '#tag1');
    await visible('#ring');
    await visible('#tag1.off');
    assert.match(await text('#tag2'), /将接入空房/);
    await capture('05-retry');
    assert.deepEqual(errors, [], '页面脚本或资源加载异常');
    console.log('主线、刷新和重试执行完毕');
  } catch (error) {
    console.error(errors, await text('body').catch(() => '页面不可读'));
    await capture('failure').catch(console.error);
    throw error;
  }
}

async function main() {
  assert(fs.existsSync(path.join(root, 'src/game.js')), '等待 src/game.js 集成');
  fs.mkdirSync(evidence, { recursive: true });
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    console.log(new Date().toISOString(), 'Chrome', browser.version(), entry);
    const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });
    page.setDefaultTimeout(8500);
    await play(page);
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
