// Runs built games that have no engine of their own (tools/build.mjs --split) in a headless Chrome and tells which
// of them start, go on running after a few clicks and keys, and stay free of errors: once with the plain engine
// file and once with the one whose inner names were replaced (docs/引擎保护方案.md, step 3), and once the way the
// platform is to hand the engine out: by the gate, against a pass (step 4).
//
//   node tools/enginecheck.mjs <folder of built games> [game ...]      (no game named: the listed games, server/games.json)
//
// It cannot play a game: "goes on running" means frames are still drawn after the clicks. Pictures of the last
// moment of each run are kept in <folder>/.check/. Ends with code 1 when a game fails.

import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const dist = resolve(process.argv[2] ?? '');
if (!process.argv[2] || !existsSync(dist)) { console.error('usage: node tools/enginecheck.mjs <folder of built games> [game ...]'); process.exit(2); }
const games = process.argv.length > 3 ? process.argv.slice(3) : JSON.parse(readFileSync(join(root, 'server', 'games.json'), 'utf8')).map((g) => g.id);
const CHROME = process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.ogg': 'audio/ogg', '.bin': 'application/octet-stream', '.wasm': 'application/wasm', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// The games as the platform hands them out: the files, and the gate that gives a game its levels and takes its
// results (the real rules of server/gate.ts over a database in memory, with what the builds put into .data/content).
// Below /short/ the engine file is answered with the one that has short names.
const { gate } = await import('../server/gate.ts'), { handle } = await import('../server/app.ts');
const { gatedPage } = await import('./split.mjs');
const { localContent, localEngine } = await import('../server/dev.ts'), { openLocal } = await import('../server/local.ts'), { seed } = await import('../server/first.ts');
const db = openLocal(':memory:');
await seed(db, { demo: true });
const gateDeps = { db, master: 'check', local: true, ip: () => null, content: localContent(join(root, '.data', 'content')), engine: localEngine(join(dist, '.engine')) };
const server = createServer(async (req, res) => {
  const chunks = [];
  for await (const c of req) chunks.push(c);
  let path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (path.startsWith('/gate/') || path.startsWith('/api/')) {
    const headers = new Headers();
    for (const [k, v] of Object.entries(req.headers)) if (typeof v === 'string') headers.set(k, v);
    const asked = new Request(`http://${req.headers.host}${req.url}`, { method: req.method, headers, body: req.method === 'GET' || req.method === 'HEAD' ? undefined : Buffer.concat(chunks) });
    const out = path.startsWith('/gate/') ? await gate(asked, gateDeps) : await handle(asked, { db, devLogin: true });
    res.statusCode = out.status;
    out.headers.forEach((v, k) => res.setHeader(k, v));
    res.end(Buffer.from(await out.arrayBuffer()));
    return;
  }
  const short = path.startsWith('/short/'), gated = path.startsWith('/gated/');
  path = normalize(path.replace(/^\/(short|plain|gated)\//, '/'));
  // Below /gated/ the engine files are not lying about: only the gate has them, and the page is the one that asks it.
  if (gated && path.startsWith('/.engine/')) { res.writeHead(404).end(); return; }
  const page = gated ? /^\/([a-z0-9-]+)\/(index\.html)?$/.exec(path) : null;
  if (page && existsSync(join(dist, page[1], 'build.json'))) {
    const build = JSON.parse(readFileSync(join(dist, page[1], 'build.json'), 'utf8'));
    res.writeHead(200, { 'content-type': 'text/html', 'cache-control': 'no-store' }).end(gatedPage(readFileSync(join(dist, page[1], 'index.html'), 'utf8'), build.enginePack.hash, build.game, build.enginePack.url));
    return;
  }
  if (path === '/config.json') { res.writeHead(200, { 'content-type': 'application/json' }).end(JSON.stringify({ gate: { url: '/gate' } })); return; }
  if (short && /^\/\.engine\/[0-9a-f]+\.js$/.test(path)) path = path.replace(/\.js$/, '.m.js');
  let file = join(dist, path);
  if (!file.startsWith(dist)) { res.writeHead(403).end(); return; }
  if (existsSync(file) && statSync(file).isDirectory()) file = join(file, 'index.html');
  if (!existsSync(file)) { res.writeHead(404).end(); return; }
  res.writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'application/octet-stream', 'cache-control': 'no-store' }).end(readFileSync(file));
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const base = `http://127.0.0.1:${server.address().port}`;

const port = 9300 + Math.floor(Math.random() * 600);
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=/tmp/enginecheck-${Date.now()}`, '--no-first-run', '--mute-audio', '--window-size=1280,800', 'about:blank'], { stdio: 'ignore' });
let info;
for (let i = 0; i < 50 && !info; i++) { await sleep(200); try { info = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); } catch { /* not up yet */ } }
const ws = new WebSocket(info.find((t) => t.type === 'page').webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let id = 0, errors = [];
const waits = new Map();
ws.addEventListener('message', (m) => {
  const d = JSON.parse(m.data);
  if (d.id && waits.has(d.id)) { waits.get(d.id)(d.result ?? d.error); waits.delete(d.id); }
  if (d.method === 'Runtime.exceptionThrown') errors.push('thrown: ' + (d.params.exceptionDetails.exception?.description ?? d.params.exceptionDetails.text ?? '').split('\n')[0]);
  else if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') errors.push('error: ' + d.params.args.map((a) => a.value ?? a.description ?? '').join(' ').split('\n')[0]);
});
const send = (method, params = {}) => new Promise((r) => { waits.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async (expression) => (await send('Runtime.evaluate', { expression, returnByValue: true })).result?.value;
const frames = () => js('window.cc && cc.director && cc.director.getScene() ? cc.director.getTotalFrames() : -1');
const click = async (x, y) => { for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 }); };
const key = async (k, code, vk) => { for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: k, code, windowsVirtualKeyCode: vk }); };

async function run(game, mode) {
  errors = [];
  await send('Page.navigate', { url: `${base}/${mode}/${game}/` });
  let started = -1;
  for (let i = 0; i < 60 && started < 30; i++) { await sleep(500); started = (await frames()) ?? -1; }
  if (started < 30) return { ok: false, why: 'did not start', errors: [...new Set(errors)] };
  await sleep(1500);
  const { w, h } = JSON.parse(await js('JSON.stringify({ w: innerWidth, h: innerHeight })'));
  // The middle, where most start buttons are, then below and beside it, with the keys games begin with in between.
  for (const [x, y] of [[0.5, 0.5], [0.5, 0.7], [0.5, 0.6], [0.3, 0.5], [0.7, 0.5], [0.5, 0.85]]) { await click(w * x, h * y); await sleep(350); }
  await key('Enter', 'Enter', 13); await sleep(300); await key(' ', 'Space', 32); await sleep(300); await click(w * 0.5, h * 0.5);
  const before = await frames();
  await sleep(2500);
  const after = await frames();
  mkdirSync(join(dist, '.check'), { recursive: true });
  writeFileSync(join(dist, '.check', `${game}-${mode}.jpg`), Buffer.from((await send('Page.captureScreenshot', { format: 'jpeg', quality: 70 })).data, 'base64'));
  const seen = [...new Set(errors)];
  // Frames are drawn behind the platform's own screen too (it could not be reached, or it did not let this page
  // play, engine/cocos/gate.ts) and behind the page's word that the engine did not arrive: a game that shows one has not begun.
  const held = await js(`(function () { var c = document.getElementById('mw-wait'); return c && c.style.display !== 'none' ? c.firstChild.textContent : document.querySelector('body > div > button') ? 'the engine did not arrive' : ''; })()`);
  if (held) return { ok: false, why: 'held: ' + held, errors: seen };
  return { ok: after > before + 20 && seen.length === 0, why: after > before + 20 ? (seen.length ? 'errors' : '') : 'stopped drawing', errors: seen };
}

let failed = 0;
try {
  await send('Runtime.enable'); await send('Page.enable');
  for (const [i, game] of games.entries()) {
    // Where an engine has mixed files, each game meets another of them: the gate's clock stands a week further every time.
    gateDeps.now = () => new Date(Date.now() + i * 168 * 3_600_000);
    if (!existsSync(join(dist, game, 'index.html'))) { console.log(`${game}: NOT BUILT`); failed++; continue; }
    const plain = await run(game, 'plain'), short = existsSync(join(dist, '.engine')) ? await run(game, 'short') : null;
    const gated = short ? await run(game, 'gated') : null;
    const bad = !plain.ok || (short && !short.ok) || (gated && !gated.ok);
    if (bad) failed++;
    console.log(`${game}: plain ${plain.ok ? 'ok' : 'FAILED (' + plain.why + ')'}${short ? ', short names ' + (short.ok ? 'ok' : 'FAILED (' + short.why + ')') : ''}${gated ? ', by the gate ' + (gated.ok ? 'ok' : 'FAILED (' + gated.why + ')') : ''}`);
    for (const [name, r] of [['plain', plain], ['short', short], ['gated', gated]]) for (const e of r?.errors.slice(0, 4) ?? []) console.log(`    ${name}: ${e.slice(0, 260)}`);
  }
} finally { ws.close(); chrome.kill(); server.close(); }
console.log(failed ? `${failed} of ${games.length} failed` : `all ${games.length} passed`);
process.exit(failed ? 1 : 0);
