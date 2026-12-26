// For the pictures the game itself loads: python3 cut.py <build/soulwork-paint> <build/soulwork-ui/cut>, then python3 atlas.py <that folder> <assets/ui> <ui-atlas.ts>.
// Makes the design pictures of the interface and the page that shows them (dist/_souls/ui.html), with Chrome without a window:
//   node --experimental-strip-types games/subgame/soulwork/art/ui/make.mjs [--again]     --again takes the pictures of the game anew
// Needs the four pictures orders painted (art/paint.mjs ui-strokes, ui-paper, ui-things, ui-words) and the trial build art-tool/build/p10/look-soul/look-pillar.tgz.
import { execFileSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import http from 'node:http';
import { dirname, extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { openPage, wait } from '../../../art-tool/play/chrome.mjs';

const here = dirname(fileURLToPath(import.meta.url)), tool = join(here, '../../../art-tool/build'), work = join(tool, 'soulwork-ui'), game = join(here, '../../../../../.work/soulwork-ui-game'), dist = join(here, '../../../../../dist/_souls');
for (const d of [game, join(work, 'cut'), join(work, 'bg'), join(dist, 'ui')]) mkdirSync(d, { recursive: true });
const shot = async (p, to, quality) => { const r = await p.cdp('Page.captureScreenshot', { format: 'jpeg', quality }); writeFileSync(to, Buffer.from(r.data, 'base64')); };
const size = (p, width, height, deviceScaleFactor) => p.cdp('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor, mobile: false });

// ───────── What lies below: the game itself, without its present interface ─────────
// Where the hero stands, the way the eye looks, its pitch, how long the game runs, the way the hero turns.
const PLACES = { yard: [-4, 2, -162, 180, 2], lamp2: [10.2, 0, -138.6, 130, 4], dark: [2.8, 24, -3.3, 320, 3, 0.6], fight1: [-5, 24, -95.5, 10, 2, 0.5], talk3: [2.4, 24, -0.6, 270, 2, 0.4, 227] };
if (process.argv.includes('--again') || !Object.keys(PLACES).every((n) => existsSync(join(work, 'bg', n + '.jpg')))) {
  execFileSync('tar', ['xzf', join(tool, 'p10/look-soul/look-pillar.tgz'), '-C', game]);
  const main = join(game, 'soulwork/assets/main'), file = join(main, readdirSync(main).find((f) => /^index.*\.js$/.test(f))); let code = readFileSync(file, 'utf8');
  for (const [from, to] of [[/\.rt=new ([A-Za-z_$]+\([^)]*\))/, '.rt=globalThis.__rt=new $1'], [/this\.ready=!0([,;])/, 'this.ready=!0$1globalThis.__p=this$1']]) { const n = code.replace(from, to); if (n === code) throw new Error('patch missing ' + from); code = n; }
  writeFileSync(file, code);
  // The small server of 10's picture script, without the rest of it.
  const own = readFileSync(join(game, 'pics.mjs'), 'utf8'); writeFileSync(join(game, 'serve.mjs'), own.slice(0, own.indexOf('const wait =')) + '\nexport { server };\n');
  const { server } = await import(join(game, 'serve.mjs')), p = await openPage({ width: 1280, height: 720, touch: false, lang: 'zh-CN', begin: '' });
  try {
    await size(p, 1280, 720, 1.5); await p.go(`http://127.0.0.1:${server.address().port}/soulwork/`);
    for (let i = 0; i < 600 && !(await p.run(() => globalThis.__rt?.loaded === 1)); i++) await wait(100); await wait(800);
    for (const type of ['keyDown', 'keyUp']) await p.cdp('Input.dispatchKeyEvent', { type, key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 });
    for (let i = 0; i < 300 && !(await p.run(() => !!globalThis.__p)); i++) await wait(100); await wait(1500);
    await p.run(() => {
      const P = globalThis.__p, w = P.world, up = P.update.bind(P); P.update = () => {}; globalThis.__run = (s) => { for (let i = 0; i < s * 60; i++) up(1 / 60); };
      w.deeds.lit.push(w.areas[0].rests[0].id); Object.assign(w.deeds.bag, { sword: 1, lid: 1 }); w.deeds.worn.right = 'sword'; w.deeds.worn.left = 'lid'; w.changed();
    });
    for (const [n, q] of Object.entries(PLACES)) {
      await p.run(([x, y, z, way, pitch, run = 0.5, turned]) => {
        const P = globalThis.__p, w = P.world, go = globalThis.__run; w.walk.put(w.hero, x, y, z, way); P.eye.behind(w.hero); go(run); if (turned !== undefined) { w.hero.yaw = turned; go(0.1); } P.eye.pitch = pitch; go(0.05);
        for (const a of globalThis.__rt.actors.values?.() ?? globalThis.__rt.actors) if ((a.layer ?? 0) >= 29) a.visible = false;
      }, q);
      await wait(500); await shot(p, join(work, 'bg', n + '.jpg'), 92); console.log('game', n);
    }
  } finally { await p.close(); server.close(); }
}

// ───────── The interface over it ─────────
execFileSync('python3', [join(here, 'cut.py'), join(tool, 'soulwork-paint'), join(work, 'cut')]);
const items = readFileSync(join(here, '../../content/items.ts'), 'utf8'), body = items.slice(items.indexOf('const items'), items.indexOf('\n};') + 3).replace(/^const items[^=]*=/, 'window.ITEMS =');
writeFileSync(join(work, 'items.js'), body); copyFileSync(join(here, 'mock.html'), join(work, 'mock.html'));
for (const f of ['title', 'title-zh', 'body', 'body-ja']) copyFileSync(join(here, '../../assets', f + '.ttf'), join(work, 'cut', f + '.ttf'));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
const files = http.createServer((q, s) => { const f = join(work, decodeURIComponent(q.url.split('?')[0])); if (!existsSync(f) || !statSync(f).isFile()) { s.statusCode = 404; return s.end(); } s.setHeader('content-type', TYPES[extname(f)] ?? 'application/octet-stream'); s.end(readFileSync(f)); });
await new Promise((r) => files.listen(0, '127.0.0.1', r));
const p = await openPage({ width: 1280, height: 720, touch: false, lang: 'zh-CN', begin: '' });
const jobs = []; for (const d of ['a', 'b']) { for (const s of ['fight', 'bag', 'lamp', 'talk']) jobs.push([d, s, 'zh', 0], [d, s, 'zh', 1]); for (const s of ['bag', 'lamp']) for (const l of ['en', 'ja']) jobs.push([d, s, l, 0]); }
for (const s of ['place', 'dead', 'lit']) jobs.push(['b', s, 'zh', 0]);
try {
  for (const [d, s, l, phone] of jobs) {
    await (phone ? size(p, 844, 390, 2) : size(p, 1280, 720, 1.5)); await p.go(`http://127.0.0.1:${files.address().port}/mock.html?d=${d}&s=${s}&l=${l}&p=${phone}`); await wait(150);
    await p.run(async () => { while (document.readyState !== 'complete') await new Promise((r) => setTimeout(r, 30)); await document.fonts.ready; await Promise.all([...document.images].map((i) => i.decode())); await new Promise((r) => setTimeout(r, 120)); });
    await shot(p, join(dist, 'ui', [d, s, l, phone].join('-') + '.jpg'), 90);
  }
} finally { await p.close(); files.close(); }
copyFileSync(join(here, 'page.html'), join(dist, 'ui.html')); console.log(jobs.length, 'pictures'); process.exit(0);
