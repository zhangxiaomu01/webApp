const test = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const window = {};
vm.runInNewContext(fs.readFileSync(require.resolve('../../src/walk.js'), 'utf8'), { window });

const floor = [[0, 0, 800, 500]];
const corridor = [[0, 0, 100, 390], [0, 300, 500, 390], [400, 0, 500, 390]];
function make(rects = floor, onMove) {
  const walker = window.createWalker({ onMove });
  walker.reset({ x: 50, y: 50, rects });
  return walker;
}

test('direct movement, animation, facing and a single arrival after publishing pose', () => {
  const frames = [];
  const w = make(floor, p => frames.push(p));
  let calls = 0;
  w.go(300, 50, () => {
    calls++;
    assert.equal(frames.at(-1).face, 'up');
    assert.equal(frames.at(-1).walking, false);
  }, 'up');
  w.update(0.275);
  assert.equal(w.pose().x, 118.75);
  assert.equal(w.pose().face, 'right');
  assert.equal(w.pose().phase, 0.5);
  w.update(0.725);
  w.update(1);
  assert.equal(calls, 1);
  assert.equal(frames.length, 3);
  assert.equal(w.pose().phase, 0);
});

test('click beyond a wall, detour through narrow corridor, never leave floor', () => {
  let arrived = false;
  const w = make(corridor, ({ x, y }) => {
    assert.ok(corridor.some(([l, t, r, b]) => x >= l && x <= r && y >= t && y <= b));
  });
  w.go(450, 50, () => { arrived = true; });
  for (let i = 0; i < 240; i++) w.update(1 / 60);
  assert.ok(arrived);
  assert.equal(w.pose().x, 450);
  assert.equal(w.pose().y, 50);
});

test('nearest reachable point, including clicks on disconnected islands', () => {
  const w = make([...corridor, [600, 0, 650, 400]]);
  w.go(630, 80);
  w.update(8);
  assert.equal(w.pose().x, 500);
  assert.equal(w.pose().y, 80);
  w.go(160, 40);
  w.update(8);
  assert.equal(w.pose().x, 100);
  assert.equal(w.pose().y, 40);
});

test('manual input, stop, new clicks and reset discard pending callbacks', () => {
  const w = make();
  const stale = () => assert.fail('stale callback');
  w.go(500, 50, stale);
  w.update(0.1);
  w.stop();
  w.update(2);
  assert.equal(w.pose().x, 75);
  w.go(500, 50, stale);
  w.update(0.1, -1, 0);
  w.update(2);
  assert.equal(w.pose().x, 50);
  w.go(500, 50, stale);
  w.go(50, 50, () => w.reset({ x: 60, y: 60, rects: floor }));
  w.update(2);
  assert.equal(w.pose().x, 60);
  w.go(500, 50, stale);
  w.reset({ x: 0, y: 0, rects: floor });
  w.update(2);
  assert.equal(w.pose().x, 0);
});

test('manual movement cannot tunnel through a wall and slides along it', () => {
  const w = make(corridor);
  w.update(1.6, 1, 0);
  assert.equal(w.pose().x, 100);
  w.update(0.1, 1, 0);
  assert.equal(w.pose().walking, false);
  w.update(0.4, 1, 1);
  assert.equal(w.pose().x, 100);
  assert.ok(Math.abs(w.pose().y - 50 - 100 / Math.SQRT2) < 1e-6);
  w.update(1.3, 1, 1);
  assert.ok(w.pose().x > 100);
  assert.ok(w.pose().y >= 300);
});
