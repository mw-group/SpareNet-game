// Runs draw.mjs from start to end with a fake Codex, in a scratch folder. Costs nothing.
//
//   node games/subgame/art-tool/test/test.mjs
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { Reject, bounds, fit } from '../fit.mjs';
import { blank, readPng, resample, writePng } from '../png.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const lists = ['hyakki', 'kitsunebi', 'midnight-yatai', 'magpie-bridge', 'tidelight', 'rust-garden', 'paper-duel', 'dew-dye', 'here-comes-the-rain',
  'snowball-run', 'six-sided-town', 'paper-boats', 'toybox-golf', 'tide-cards', 'train-yard', 'clockwork-chick'];
const read = (game) => JSON.parse(readFileSync(join(here, '..', 'manifests', game + '.json'), 'utf8')).items;

function scratch(t) {
  const dir = mkdtempSync(join(tmpdir(), 'art-test-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  mkdirSync(join(dir, 'home'));
  const run = (args, env = {}) => new Promise((done) => {
    const p = spawn(process.execPath, [join(here, '..', 'draw.mjs'), ...args], { env: { ...process.env, CODEX_HOME: join(dir, 'home'), ART_GAMES: join(dir, 'games'), ART_BUILD: join(dir, 'build'), ART_CODEX: join(here, 'fake-codex.mjs'), OPENAI_API_KEY: 'x', CODEX_API_KEY: 'x', OPENAI_BASE_URL: 'x', ...env } });
    let text = '';
    p.stdout.on('data', (d) => (text += d)); p.stderr.on('data', (d) => (text += d));
    p.on('close', (code) => done({ code, text }));
  });
  const calls = () => { const f = join(dir, 'home', 'calls.jsonl'); return existsSync(f) ? readFileSync(f, 'utf8').trim().split('\n').map((l) => JSON.parse(l)) : []; };
  const pic = (game, file) => readPng(readFileSync(join(dir, 'games', game, file)));
  return { dir, run, calls, pic, has: (game, file) => existsSync(join(dir, 'games', game, file)) };
}
const opts = { concurrency: true };

test('PNG files survive writing and reading, and an unchanged resample is exact', () => {
  const img = blank(37, 23);
  for (let i = 0; i < img.data.length; i++) img.data[i] = (i * 73) % 256;
  for (let i = 3; i < img.data.length; i += 4) img.data[i] = 255;
  assert.deepEqual(readPng(writePng(img)).data, img.data);
  assert.deepEqual(readPng(writePng(img, true)).data, img.data);
  assert.deepEqual(resample(img, { x: 0, y: 0, w: 37, h: 23 }, 37, 23).data, img.data);
});

test('edges the games stand on: roof, plank and moon disc end where they should', () => {
  const part = (w, h, x, y, bw, bh) => { const img = blank(w, h); for (let j = y; j < y + bh; j++) for (let i = x; i < x + bw; i++) img.data.fill(255, (j * w + i) * 4, (j * w + i) * 4 + 4); return img; };
  const stall = { transparent: true, size: [150, 140], align: 'bottom', fill: true };
  const roof = bounds(fit(part(600, 600, 50, 80, 500, 440), stall).img);
  assert.deepEqual([roof.y, roof.h, roof.w], [0, 140, 150]);
  assert.throws(() => fit(part(600, 600, 50, 200, 500, 250), stall), Reject);
  const plank = bounds(fit(part(600, 400, 50, 100, 500, 120), { transparent: true, size: [144, 48], align: 'top' }).img);
  assert.deepEqual([plank.x, plank.y, plank.w], [0, 0, 144]);
  const sky = blank(500, 500);
  for (let y = 0; y < 500; y++) for (let x = 0; x < 500; x++) { const d = Math.hypot(x - 240, y - 260); sky.data.set([255, 240, 200, d < 150 ? 255 : Math.max(0, 200 - (d - 150) * 2.5)], (y * 500 + x) * 4); }
  const moon = fit(sky, { transparent: true, size: [240, 240], core: 0.4 }).img, disc = bounds(moon, undefined, 230);
  assert.ok(Math.abs(disc.w - 96) <= 2 && Math.abs(disc.x + disc.w / 2 - 120) <= 1, JSON.stringify(disc));
  for (let i = 0; i < 240; i++) assert.ok(moon.data[i * 4 + 3] < 8);
});

test('a flower that turns has the middle of its petals in the middle, whatever the spout does', () => {
  const img = blank(600, 700), item = { transparent: true, size: [150, 170], hub: true };
  const dot = (x, y) => img.data.set([255, 0, 0, 255], (y * 600 + x) * 4);
  for (let y = 0; y < 700; y++) for (let x = 0; x < 600; x++) if (Math.hypot(x - 290, y - 400) < 200 || (Math.abs(x - 290) < 30 && y > 160 && y < 400)) dot(x, y);
  const b = bounds(fit(img, item).img);
  assert.ok(Math.abs(b.x + b.w / 2 - 75) <= 1 && Math.abs(b.y + b.h - b.w / 2 - 85) <= 1.5 && b.y >= 1, JSON.stringify(b));
  for (let y = 0; y < 120; y++) for (let x = 260; x < 320; x++) dot(x, y + 60);
  assert.throws(() => fit(img, item), Reject);
});

test('the lists are complete and every reference is drawn earlier', () => {
  for (const game of lists) {
    const items = read(game), names = items.map((i) => i.name);
    assert.equal(new Set(names).size, names.length);
    items.forEach((it, i) => {
      assert.ok(it.rotate || it.prompt.length > 20, it.name);
      assert.ok(it.sheet || it.size?.length === 2, it.name);
      for (const need of [it.ref, it.twin, it.rotate]) if (need) assert.ok(names.indexOf(need) >= 0 && names.indexOf(need) < i, `${game}/${it.name} needs ${need}`);
      if (it.twin) assert.equal(it.twin, it.ref);
      if (it.ref) assert.ok(['same', 'cast', 'part'].includes(it.refUse), it.name);
    });
  }
});

test('the default run draws one picture, keeps keys away, and a second run draws nothing', opts, async (t) => {
  const s = scratch(t), a = await s.run([]);
  assert.equal(a.code, 0, a.text);
  assert.match(a.text, /完成，\d+ 秒\n[\s\S]*成品 192×240，游戏里显示 64×80/);
  assert.deepEqual([s.pic('hyakki', 'assets/img/hero.png').w, s.pic('hyakki', 'assets/img/hero.png').h], [192, 240]);
  const [call] = s.calls();
  assert.equal(s.calls().length, 1);
  assert.deepEqual(call.env.filter((k) => /KEY|OPENAI/.test(k)), []);
  assert.equal(call.args[call.args.indexOf('--sandbox') + 1], 'read-only');
  assert.match((await s.run([])).text, /没有要画的图/);
  assert.equal(s.calls().length, 1);
});

for (const game of lists) test(`all of ${game}: exact sizes, alpha where wanted, references passed`, opts, async (t) => {
  const s = scratch(t), a = await s.run(['--game', game, '--all']);
  assert.equal(a.code, 0, a.text);
  const items = read(game);
  assert.equal(s.calls().length, items.filter((i) => !i.rotate).length);
  for (const it of items) {
    const p = s.pic(game, it.file), want = it.sheet ? [it.sheet.cell[0] * it.sheet.cols, it.sheet.cell[1] * it.sheet.rows] : it.size;
    const k = p.w / want[0], most = it.sheet || it.tile || it.transparent === false ? 2 : 3;
    assert.ok(k >= 1 && k <= most && Math.abs(p.h - want[1] * k) <= 1 + k, `${it.name}: ${p.w}×${p.h}`);
    if (it.sheet) assert.equal(k, 2, it.name);
    let clear = 0;
    for (let i = 3; i < p.data.length; i += 4) if (p.data[i] < 8) clear++;
    assert.equal(clear > 0, it.transparent !== false, it.name);
    // The fake draws solid shapes, so these are at their limit exactly.
    if (it.maxAlpha) assert.equal(p.data.reduce((m, v, i) => (i % 4 === 3 && v > m ? v : m), 0), Math.floor(it.maxAlpha * 255), it.name);
  }
  assert.ok(s.calls().every((c) => c.refs.every((r) => r.there)));
  assert.equal(s.calls().filter((c) => c.refs.length).length, items.filter((i) => i.ref).length);
});

// The first two of midnight-yatai do not depend on each other.
const FAILS = [
  ['a used up image quota stops at once', ['imagelimit'], ['--limit', '3'], 1, /额度用完/],
  ['a used up plan stops at once', ['limit'], ['--limit', '3'], 1, /额度用完/],
  ['a login problem stops at once', ['login'], ['--limit', '3'], 1, /登录有问题/],
  ['no file: one retry each, stop after two pictures', ['nofile'], ['--limit', '5'], 4, /连续两张都失败/, 'midnight-yatai'],
  ['an opaque picture is refused', ['opaque'], ['--only', 'hero'], 2, /背景不透明/],
  ['an empty picture is refused', ['empty'], ['--only', 'hero'], 2, /图是空的/],
  ['a damaged file is refused', ['broken'], ['--only', 'hero'], 2, /读不出来/],
  ['a blocked prompt is not tried again', ['blocked'], ['--only', 'hero'], 1, /没有出图/],
];
for (const [name, plan, args, count, text, game = 'hyakki'] of FAILS) test(name, opts, async (t) => {
  const s = scratch(t), a = await s.run(['--game', game, ...args], { FAKE_PLAN: plan.join() });
  assert.equal(a.code, 1, a.text);
  assert.match(a.text, text);
  assert.equal(s.calls().length, count, a.text);
  assert.ok(!s.has('hyakki', 'assets/img/hero.png'));
});

for (const act of ['fewframes', 'touching']) test(`a bad sprite sheet (${act}) is refused`, opts, async (t) => {
  const s = scratch(t), a = await s.run(['--game', 'kitsunebi', '--only', 'fox'], { FAKE_PLAN: act });
  assert.equal(a.code, 1);
  assert.match(a.text, /画出来了但不能用：动作表/);
  assert.ok(!s.has('kitsunebi', 'assets/fox.png'));
  assert.equal(readdirSync(join(s.dir, 'build', 'kitsunebi')).filter((f) => f.includes('rejected')).length, 2);
});

test('the trial never retries', opts, async (t) => {
  const s = scratch(t);
  assert.equal((await s.run([], { FAKE_PLAN: 'nofile' })).code, 1);
  assert.equal(s.calls().length, 1);
});

test('a retry can succeed, and a stopped run goes on where it was', opts, async (t) => {
  const s = scratch(t), a = await s.run(['--game', 'hyakki', '--limit', '3'], { FAKE_PLAN: 'nofile,ok,limit' });
  assert.equal(a.code, 1);
  assert.ok(s.has('hyakki', 'assets/img/hero.png') && !s.has('hyakki', 'assets/img/lantern.png'));
  const b = await s.run(['--game', 'hyakki', '--limit', '2'], { FAKE_PLAN: 'ok' });
  assert.equal(b.code, 0, b.text);
  assert.match(b.text, /跳过已经完成的 1 张/);
  assert.equal(s.calls().length, 5);
});

test('an API key login is refused before anything is drawn', opts, async (t) => {
  const s = scratch(t), a = await s.run([], { FAKE_LOGIN: 'Logged in using an API key - sk-***' });
  assert.equal(a.code, 1);
  assert.match(a.text, /不是用 ChatGPT 登录/);
  assert.equal(s.calls().length, 0);
});

test('a run that hangs is ended', opts, async (t) => {
  const s = scratch(t), a = await s.run([], { FAKE_PLAN: 'hang', ART_TIMEOUT_MS: '1500' });
  assert.equal(a.code, 1);
  assert.match(a.text, /没有画完/);
});

test('files made by hand, a second window and wrong options are left alone', opts, async (t) => {
  const s = scratch(t), hero = join(s.dir, 'games/hyakki/assets/img/hero.png');
  mkdirSync(dirname(hero), { recursive: true });
  writeFileSync(hero, writePng(blank(10, 10)));
  assert.match((await s.run([])).text, /尺寸不对。没有动它/);
  mkdirSync(join(s.dir, 'build'));
  writeFileSync(join(s.dir, 'build/running.pid'), String(process.pid));
  assert.match((await s.run(['--game', 'hyakki', '--only', 'boss'])).text, /另一个窗口/);
  for (const bad of [['--all'], ['--game', 'nope'], ['--game', 'hyakki'], ['--game', 'hyakki', '--limit', '0'], ['--game', 'hyakki', '--all', '--redo'], ['--what'], ['--game', 'hyakki', '--only', 'typo']]) assert.equal((await s.run(bad)).code, 1, bad.join(' '));
  assert.equal(s.calls().length, 0);
});
