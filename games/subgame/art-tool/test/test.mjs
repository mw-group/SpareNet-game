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
    const p = spawn(process.execPath, [join(here, '..', 'draw.mjs'), ...args], { env: { ...process.env, ART_PLACES: '1', ART_EACH: '1', CODEX_HOME: join(dir, 'home'), ART_GAMES: join(dir, 'games'), ART_BUILD: join(dir, 'build'), ART_CODEX: join(here, 'fake-codex.mjs'), OPENAI_API_KEY: 'x', CODEX_API_KEY: 'x', OPENAI_BASE_URL: 'x', ...env } });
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

test('walking frames are lined up by head and trunk, and can share one upper body', () => {
  // Four painted poses: the same head, but legs of different length, so the lowest pixel says nothing about the head.
  const img = blank(800, 260), legs = [70, 50, 62, 44], put = (x0, y0, w, h, c) => { for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) img.data.set([...c, 255], (y * 800 + x) * 4); };
  legs.forEach((long, i) => { const x = i * 200 + 70 + i * 3; put(x, 30, 60, 50, [240, 200, 60]); put(x + 10, 80, 40, 60, [40, 90, 220]); put(x + 10 + i * 6, 140, 14, long, [120, 70, 40]); });
  const base = { transparent: true, density: 2, size: [288, 96] }, sheet = { cols: 4, rows: 1, cell: [72, 96], baseline: 4 };
  const tops = (made) => [0, 1, 2, 3].map((i) => bounds(made, { x: i * 144, y: 0, w: 144, h: 192 }).y), spread = (l) => Math.max(...l) - Math.min(...l);
  assert.ok(spread(tops(fit(img, { ...base, sheet }).img)) > 10);
  for (const more of [{}, { trunk: 0.6 }]) {
    const { img: made, notes } = fit(img, { ...base, sheet: { ...sheet, steady: [[0, 3]], ...more } });
    assert.ok(spread(tops(made)) <= 1, tops(made).join());
    assert.equal(bounds(made).y + bounds(made).h, 192 - 8);
    assert.match(notes.join('\n'), /头顶每格移动（显示像素）：原来 .*现在 0\.\d、0\.\d、0\.\d、0\.\d/);
  }
});

test('skins keep their corners, particles become white, ground repeats without a seam', () => {
  // A plate with a 20 pixel rim, drawn at another proportion than the list asks for.
  const plate = blank(800, 400);
  for (let y = 50; y < 350; y++) for (let x = 40; x < 760; x++) plate.data.set(x < 60 || x >= 740 || y < 70 || y >= 330 ? [220, 180, 60, 255] : [150, 40, 30, 255], (y * 800 + x) * 4);
  const skin = { transparent: true, size: [360, 60], skin: [20, 20, 20, 20] }, made = fit(plate, skin).img, gold = (x, y) => made.data[(y * 360 + x) * 4 + 1] > 110;
  assert.deepEqual([made.w, made.h], [360, 60]);
  assert.ok(gold(1, 30) && gold(358, 30) && gold(180, 1) && gold(180, 58) && !gold(7, 30) && !gold(352, 30) && !gold(180, 30));
  assert.throws(() => fit(plate, { ...skin, skin: [200, 10, 200, 10] }), Reject);

  const glow = blank(300, 300);
  for (let y = 0; y < 300; y++) for (let x = 0; x < 300; x++) { const v = Math.max(0, 255 - Math.hypot(x - 150, y - 150) * 2.4); glow.data.set([v, v * 0.9, v, 255], (y * 300 + x) * 4); }
  const white = fit(glow, { transparent: true, white: true, size: [64, 64] }).img;
  for (let i = 0; i < white.data.length; i += 4) assert.equal(white.data[i + 1], 255);
  assert.ok(white.data[3] < 8 && white.data[(32 * 64 + 32) * 4 + 3] > 240);

  const earth = blank(600, 600);
  for (let y = 0; y < 600; y++) for (let x = 0; x < 600; x++) { const v = 60 + x * 0.12 + y * 0.06 + ((x * 7 + y * 13) % 11); earth.data.set([v, v, v + 20, 255], (y * 600 + x) * 4); }
  const tile = fit(earth, { transparent: false, wrap: true, size: [256, 256] }).img, px = (x, y) => tile.data[(y * 256 + x) * 4];
  let seam = 0, inside = 0;
  for (let i = 0; i < 256; i++) { seam += Math.abs(px(255, i) - px(0, i)) + Math.abs(px(i, 255) - px(i, 0)); inside += Math.abs(px(128, i) - px(129, i)) + Math.abs(px(i, 128) - px(i, 129)); }
  assert.ok(seam < inside * 1.6 + 256, `${seam} ${inside}`);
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

test('a run that waits its turn starts when the other one has ended', opts, async (t) => {
  const s = scratch(t), other = spawn(process.execPath, ['-e', 'setTimeout(() => {}, 1500)']);
  mkdirSync(join(s.dir, 'build'));
  writeFileSync(join(s.dir, 'build/running.pid'), `${other.pid}\nrust-garden，24 张，07:00:00 开始\n`);
  const a = await s.run(['--game', 'hyakki', '--only', 'boss', '--wait'], { ART_WAIT_MS: '200' });
  assert.equal(a.code, 0, a.text);
  assert.match(a.text, /排队：前面还有 0 个在等，正在画：rust-garden，24 张/);
  assert.equal(s.calls().length, 1);
});

test('runs that wait are served in the order they came, whoever looks more often', opts, async (t) => {
  const s = scratch(t), other = spawn(process.execPath, ['-e', 'setTimeout(() => {}, 2500)']), ends = [];
  mkdirSync(join(s.dir, 'build'));
  writeFileSync(join(s.dir, 'build/running.pid'), `${other.pid}\nrust-garden，24 张，07:00:00 开始\n`);
  const go = (name, ms) => s.run(['--game', 'hyakki', '--only', name, '--wait'], { ART_WAIT_MS: ms }).then((a) => { assert.equal(a.code, 0, a.text); ends.push(name); });
  const first = go('boss', '900');
  await new Promise((r) => setTimeout(r, 700));
  const second = go('lantern', '50');
  await new Promise((r) => setTimeout(r, 700));
  assert.match((await s.run(['--game', 'hyakki', '--only', 'hero'])).text, /已经有一次画图在进行/);
  await Promise.all([first, second]);
  assert.deepEqual(ends, ['boss', 'lantern']);
  assert.deepEqual(readdirSync(join(s.dir, 'build/queue')), []);
});

test('three games draw side by side, a fourth and a second run of the same game wait', opts, async (t) => {
  const s = scratch(t), other = (ms) => spawn(process.execPath, ['-e', `setTimeout(() => {}, ${ms})`]);
  const long = other(60_000), short = other(2500), env = { ART_PLACES: '3', ART_WAIT_MS: '100' };
  t.after(() => long.kill());
  mkdirSync(join(s.dir, 'build'));
  const place = (n, pid, game) => writeFileSync(join(s.dir, `build/running${n}.pid`), `${pid}\n${game}，24 张，07:00:00 开始\n`);
  place('', long.pid, 'rust-garden');
  // A free place is taken at once.
  const a = await s.run(['--game', 'hyakki', '--only', 'boss', '--wait'], env);
  assert.equal(a.code, 0, a.text);
  assert.doesNotMatch(a.text, /排队/);
  // The same game waits for its own other run although a place is free.
  place('-2', short.pid, 'hyakki');
  assert.match((await s.run(['--game', 'hyakki', '--only', 'lantern'], env)).text, /已经有一次画图在进行/);
  const b = await s.run(['--game', 'hyakki', '--only', 'lantern', '--wait'], env);
  assert.equal(b.code, 0, b.text);
  assert.match(b.text, /排队/);
  assert.notEqual(short.exitCode, null);
  // With every place taken a run is refused, and nobody's place is cleared away.
  place('-2', long.pid, 'mochi-toss'); place('-3', long.pid, 'dew-dye');
  assert.match((await s.run(['--game', 'hyakki', '--only', 'hero'], env)).text, /已经有一次画图在进行/);
  assert.deepEqual(readdirSync(join(s.dir, 'build')).filter((f) => f.endsWith('.pid')).sort(), ['running-2.pid', 'running-3.pid', 'running.pid']);
  assert.equal(s.calls().length, 2);
});

test('who waits for his own game does not hold up the others behind him', opts, async (t) => {
  const s = scratch(t), long = spawn(process.execPath, ['-e', 'setTimeout(() => {}, 60000)']);
  t.after(() => long.kill());
  mkdirSync(join(s.dir, 'build/queue'), { recursive: true });
  writeFileSync(join(s.dir, 'build/running.pid'), `${long.pid}\nrust-garden，24 张，07:00:00 开始\n`);
  for (const n of [1, 2]) writeFileSync(join(s.dir, `build/queue/00000000000000${n}-${long.pid}-rust-garden`), '');
  const a = await s.run(['--game', 'hyakki', '--only', 'boss', '--wait'], { ART_PLACES: '2', ART_WAIT_MS: '100', ART_TIMEOUT_MS: '9000' });
  assert.equal(a.code, 0, a.text);
  assert.equal(s.calls().length, 1);
});

test('three pictures of one game at a time, and one that needs another comes after it', opts, async (t) => {
  const s = scratch(t), items = JSON.parse(readFileSync(join(here, '../manifests/kitsunebi.json'), 'utf8')).items;
  const a = await s.run(['--game', 'kitsunebi', '--all'], { ART_EACH: '3' });
  assert.equal(a.code, 0, a.text);
  assert.match(a.text, /同时画 3 张/);
  assert.equal(s.calls().length, items.filter((i) => !i.rotate).length);
  assert.ok(s.calls().every((c) => c.refs.every((r) => r.there)));
  const b = scratch(t), c = await b.run(['--game', 'hyakki', '--limit', '8'], { ART_EACH: '3', FAKE_PLAN: 'limit' });
  assert.equal(c.code, 1);
  assert.match(c.text, /不再往下画/);
  assert.equal(b.calls().length, 3);
});

test('files made by hand, a second window and wrong options are left alone', opts, async (t) => {
  const s = scratch(t), hero = join(s.dir, 'games/hyakki/assets/img/hero.png');
  mkdirSync(dirname(hero), { recursive: true });
  writeFileSync(hero, writePng(blank(10, 10)));
  assert.match((await s.run([])).text, /尺寸不对。没有动它/);
  mkdirSync(join(s.dir, 'build'));
  writeFileSync(join(s.dir, 'build/running.pid'), String(process.pid));
  assert.match((await s.run(['--game', 'hyakki', '--only', 'boss'])).text, /已经有一次画图在进行/);
  for (const bad of [['--all'], ['--game', 'nope'], ['--game', 'hyakki'], ['--game', 'hyakki', '--limit', '0'], ['--game', 'hyakki', '--all', '--redo'], ['--what'], ['--game', 'hyakki', '--only', 'typo']]) assert.equal((await s.run(bad)).code, 1, bad.join(' '));
  assert.equal(s.calls().length, 0);
});
