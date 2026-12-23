// Plays any built game without knowing it and says what it saw:
//   node play.mjs <built folder> [--size 390x844] [--lang zh-CN] [--out folder] [--seconds 120] [--seed 1] [--speed 3]
// Writes report.json and pictures. Exit code: 0 no fault seen, 1 faults, 2 the tester itself failed. See README.md.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { fileURLToPath } from 'node:url';
import { openPage, wait } from './chrome.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const TYPES = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', json: 'application/json', css: 'text/css', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', wasm: 'application/wasm', wav: 'audio/wav', mp3: 'audio/mpeg', ogg: 'audio/ogg', ttf: 'font/ttf', otf: 'font/otf' };
const PACKED = /\.(js|mjs|json|css|html|ttf|otf|bin|wav|cconb)$/, SOUND = /\.(wav|mp3|ogg)$/;
const MB_LIMIT = 5, BASE = '/play/game/';

// What names tell. They only decide what is pressed first; everything else gets its turn too.
const START = /start|play|begin|new|go\b|begin|continue|开始|出发|继续|新|はじ|始|スタート|あそ/i;
const AGAIN = /again|retry|replay|restart|rematch|another|next|再|重来|重试|重新|下一|もう一|もういち|やり直|次/i;
const LEAVE = /back|home|quit|exit|title|close|lang|sound|mute|setting|option|help|how|credit|rank|board|online|invite|room|friend|share|返回|退出|标题|设置|联机|戻|やめ|設定/i;
const PAUSE = /pause|menu|暂停|菜单|ポーズ|メニュー/i;
const END_EVENT = /^(level_end|level_complete|level_fail|level_failed|battle_end|game_over|game_end|run_end|match_end|rank_submit)$/;
const END_SCENE = /result|over|done|finish|ending|gameend|score/i;

class Bad extends Error {}
function options(argv) {
  const o = { folder: null, size: '390x844', lang: 'zh-CN', out: null, seconds: '120', seed: '1', speed: '3' };
  for (let i = 0; i < argv.length; i++) { const a = argv[i]; if (a.startsWith('--')) { const k = a.slice(2); if (!(k in o) || k === 'folder' || argv[i + 1] === undefined) throw new Bad(`unknown or unfinished option ${a}`); o[k] = argv[++i]; } else if (!o.folder) o.folder = a; else throw new Bad(`one folder only, got also ${a}`); }
  if (!o.folder) throw new Bad('usage: node play.mjs <built folder> [--size 390x844] [--lang zh-CN] [--out folder] [--seconds 120] [--seed 1] [--speed 3]');
  o.folder = path.resolve(o.folder); if (!fs.existsSync(path.join(o.folder, 'index.html'))) throw new Bad(`no index.html in ${o.folder}`);
  const m = /^(\d{2,4})x(\d{2,4})$/.exec(o.size); if (!m) throw new Bad(`--size must look like 390x844, got ${o.size}`);
  o.width = +m[1]; o.height = +m[2]; o.touch = Math.min(o.width, o.height) < 600;
  for (const k of ['seconds', 'seed', 'speed']) { o[k] = Number(o[k]); if (!(o[k] > 0)) throw new Bad(`--${k} must be a number above 0`); }
  o.out = path.resolve(o.out ?? `play-${path.basename(o.folder)}`); fs.mkdirSync(o.out, { recursive: true });
  return o;
}

/** Serves the folder as a real host would (packed, below a folder of its own), counts what is sent and lets the page helper reach the runtime. */
async function serve(folder) {
  const count = { game: 0, sound: 0, files: 0, runtime: false };
  const server = http.createServer((q, r) => {
    const asked = decodeURIComponent(new URL(q.url, 'http://x').pathname);
    // Outside the game's folder lies the site (its settings, its icon): not there, and no fault of the game.
    if (!asked.startsWith(BASE)) { r.writeHead(404).end(); return; }
    const name = asked.slice(BASE.length) || 'index.html', file = path.join(folder, name);
    if (!file.startsWith(folder + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) { r.writeHead(404).end(); return; }
    let body = fs.readFileSync(file);
    const packed = PACKED.test(name), size = packed ? zlib.gzipSync(body).length : body.length;
    if (/^assets\/main\/index[^/]*\.js$/.test(name)) { const text = body.toString(), t = text.replace(/\.rt=new ([A-Za-z_$][\w$]*\([^)]*\))/, '.rt=globalThis.__rt=new $1'); count.runtime = t !== text; body = Buffer.from(t); }
    if (SOUND.test(name)) count.sound += size; else count.game += size; count.files++;
    const head = { 'content-type': TYPES[path.extname(name).slice(1)] ?? 'application/octet-stream', 'cache-control': 'no-store' };
    if (packed) { body = zlib.gzipSync(body, { level: 1 }); head['content-encoding'] = 'gzip'; }
    r.writeHead(200, { ...head, 'content-length': body.length }).end(body);
  });
  await new Promise((ok, no) => { server.once('error', no); server.listen(0, '127.0.0.1', ok); });
  return { url: `http://127.0.0.1:${server.address().port}${BASE}`, count, close: () => { server.closeAllConnections(); server.close(); } };
}

const KEY_NUMBERS = { Space: 32, Enter: 13, Escape: 27, Tab: 9, Backspace: 8, ShiftLeft: 16, ShiftRight: 16, ControlLeft: 17, ControlRight: 17, AltLeft: 18, AltRight: 18, ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40, Comma: 188, Period: 190, Slash: 191, Semicolon: 186, Quote: 222, BracketLeft: 219, BracketRight: 221, Minus: 189, Equal: 187 };
const keyNumber = (code) => KEY_NUMBERS[code] ?? (/^Key[A-Z]$/.test(code) ? code.charCodeAt(3) : /^Digit\d$/.test(code) ? code.charCodeAt(5) : /^Numpad\d$/.test(code) ? 96 + +code[6] : /^F\d+$/.test(code) ? 111 + +code.slice(1) : 0);

/** Fingers, mouse and keys. */
function hands(page, touch) {
  const mouse = (type, x, y, button = 'left') => page.cdp('Input.dispatchMouseEvent', { type, x, y, button, buttons: type === 'mouseReleased' ? 0 : button === 'right' ? 2 : 1, clickCount: 1 });
  const fingers = (type, list) => page.cdp('Input.dispatchTouchEvent', { type, touchPoints: list.map((p, id) => ({ x: p.x, y: p.y, id })) });
  const key = (type, code) => page.cdp('Input.dispatchKeyEvent', { type, code, key: /^Key/.test(code) ? code[3].toLowerCase() : /^Digit/.test(code) ? code[5] : code === 'Space' ? ' ' : code.replace(/(Left|Right)$/, (m) => (/^Arrow/.test(code) ? m : '')), windowsVirtualKeyCode: keyNumber(code), nativeVirtualKeyCode: keyNumber(code) });
  return {
    press: async (x, y, ms = 90) => { if (touch) { await fingers('touchStart', [{ x, y }]); await wait(ms); await fingers('touchEnd', []); } else { await page.cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y }); await mouse('mousePressed', x, y); await wait(ms); await mouse('mouseReleased', x, y); } },
    drag: async (a, b, ms = 350) => { const at = (t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t }); if (touch) await fingers('touchStart', [a]); else await mouse('mousePressed', a.x, a.y); for (let i = 1; i <= 6; i++) { await wait(ms / 6); const p = at(i / 6); if (touch) await fingers('touchMove', [p]); else await page.cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x: p.x, y: p.y, button: 'left', buttons: 1 }); } if (touch) await fingers('touchEnd', []); else await mouse('mouseReleased', b.x, b.y); },
    keys: async (codes, ms) => { for (const c of codes) await (/^Mouse/.test(c) ? mouse('mousePressed', 200, 200, c === 'Mouse2' ? 'right' : 'left') : key('rawKeyDown', c)); await wait(ms); for (const c of codes) await (/^Mouse/.test(c) ? mouse('mouseReleased', 200, 200, c === 'Mouse2' ? 'right' : 'left') : key('keyUp', c)); },
    /** Holds several touch controls at once: a stick pushed to one side, a button pressed. */
    pads: async (list, ms) => { await fingers('touchStart', list.map((p) => p.from)); if (list.some((p) => p.to)) await fingers('touchMove', list.map((p) => p.to ?? p.from)); await wait(ms); await fingers('touchEnd', []); },
  };
}

async function play(o) {
  const began = Date.now(), lines = [], pictures = [], errors = new Map(), missing = new Set(), outside = new Set(), scenes = new Set();
  const say = (id, result, text, more) => { const l = { id, result, text, ...more }; const i = lines.findIndex((x) => x.id === id); if (i < 0) lines.push(l); else lines[i] = l; };
  const trouble = (text) => { const t = text.replace(/\s+/g, ' ').slice(0, 300); errors.set(t, (errors.get(t) ?? 0) + 1); };
  let seed = o.seed >>> 0; const rnd = () => { seed = (seed + 0x6d2b79f5) >>> 0; let t = seed; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const pick = (list) => list[Math.floor(rnd() * list.length)];

  const host = await serve(o.folder); let page;
  try {
    page = await openPage({ width: o.width, height: o.height, touch: o.touch, lang: o.lang, begin: `globalThis.__ptSeed=${o.seed};\n${fs.readFileSync(path.join(HERE, 'page.js'), 'utf8')}` });
    page.on((method, p) => {
      if (method === 'Runtime.exceptionThrown') trouble(p.exceptionDetails.exception?.description ?? p.exceptionDetails.text);
      else if (method === 'Runtime.consoleAPICalled' && p.type === 'error') trouble(p.args.map((a) => a.value ?? a.description ?? '').join(' '));
      else if (method === 'Network.responseReceived' && p.response.status >= 400) { const at = new URL(p.response.url).pathname; if (at.startsWith(BASE)) missing.add(at.slice(BASE.length)); }
      else if (method === 'Network.requestWillBeSent' && /^(https?|wss?):/.test(p.request.url) && !p.request.url.startsWith('http://127.0.0.1:')) outside.add(new URL(p.request.url).host);
    });
    const NUMBER = /^[\d\s:.,/%+×x*#()-]*$/i, inside = (t, b) => Math.abs(t.x - b.x) < b.w / 2 && Math.abs(t.y - b.y) < b.h / 2;
    /** Some games look after their buttons themselves, unseen from here. Then short words on the screen are taken for buttons, wanted words always. */
    const state = async () => { const q = await page.run(() => globalThis.__pt.state()), none = !q.buttons.length; for (const t of q.words) if (t.text.length <= 16 && !NUMBER.test(t.text) && (none || AGAIN.test(t.text) || START.test(t.text)) && !q.buttons.some((b) => inside(t, b))) q.buttons.push({ name: t.text, kind: 'text', x: t.x, y: t.y, w: Math.max(30, t.w), h: t.h, wide: 0.01 }); return q; };
    const look = () => page.run(() => globalThis.__pt.look()), hand = hands(page, o.touch);
    const picture = async (name) => { const f = `${name}.jpg`; await page.picture(path.join(o.out, f)); if (!pictures.includes(f)) pictures.push(f); };
    const speed = (v) => page.run((x) => { globalThis.__pt.speed = x; }, v);
    const finish = () => {
      const list = [...errors].map(([text, times]) => ({ text, times })), lost = [...missing];
      if (list.length || lost.length) say('errors', 'fault', `${list.length} different errors, ${lost.length} files not found`, { errors: list.slice(0, 20), missing: lost.slice(0, 20) });
      else say('errors', 'ok', 'no error reported and no file missing during the whole visit');
      if (outside.size) say('outside', 'not known', 'the game asked for other hosts; the tester keeps them shut', { hosts: [...outside] });
      return { lines, pictures, scenes: [...scenes], took: Math.round((Date.now() - began) / 1000) };
    };

    // ───── loading ─────
    await page.go(host.url);
    let s = null, first = null;
    for (let i = 0; i < 300; i++) { await wait(200); s = await state(); if (s.loaded === 1 && first === null) first = { ...host.count }; if (s.loaded === 1 && s.scene && s.frames > 20) break; if (errors.size && i > 75) break; }
    if (!(s.loaded === 1 && s.scene)) {
      await picture('stopped');
      say('load', 'fault', `the game did not get to its first scene (loaded ${s.loaded}, frames ${s.frames})`);
      for (const [id, t] of [['title', 'title'], ['start', 'start'], ['input', 'input'], ['scenes', 'scenes'], ['end', 'end of a run'], ['again', 'another run'], ['texts', 'texts'], ['size', 'size before the title']]) say(id, 'not known', `${t}: the game did not load`);
      return finish();
    }
    say('load', 'ok', `first scene "${s.scene}" reached`);
    const mb = +(first.game / 1048576).toFixed(2), sound = +(first.sound / 1048576).toFixed(2);
    say('size', mb <= MB_LIMIT ? 'ok' : 'fault', `${mb} MB before the title (limit ${MB_LIMIT}); sounds fetched beside it: ${sound} MB`, { mb, soundMb: sound });
    const about = s.rt ? await page.run(() => globalThis.__pt.about()) : null;
    // A game made for the other way of holding the phone: the player turns it, so the window is turned as well.
    const way = about?.screen.orientation, turned = o.touch && ((way === 'landscape' && o.width < o.height) || (way === 'portrait' && o.width > o.height));
    if (turned) { [o.width, o.height] = [o.height, o.width]; await page.cdp('Emulation.setDeviceMetricsOverride', { width: o.width, height: o.height, deviceScaleFactor: 1, mobile: true }); await wait(800); }
    if (!about) say('runtime', 'not known', 'the runtime could not be reached: only errors, picture and scene names are judged');

    // ───── what is on the screen ─────
    const cut = new Map(), under = new Map(), readAt = new Set(); let read = 0;
    /** Reads every text of a screen once; twice shortly after each other, so that moving texts are left out. */
    const texts = async (key) => {
      if (!about || readAt.has(key) || readAt.size > 40) return; readAt.add(key);
      const a = await page.run(() => globalThis.__pt.texts()); await wait(250); const b = await page.run(() => globalThis.__pt.texts());
      const was = new Map(a.texts.map((t) => [t.id, t]));
      for (const t of b.texts) {
        const p = was.get(t.id); if (!t.fixed || !p || t.turned || Math.abs(p.x - t.x) + Math.abs(p.y - t.y) > 0.5 || p.text !== t.text) continue; read++;
        const l = t.x - t.w / 2, r = t.x + t.w / 2, u = t.y + t.h * 0.3, d = t.y - t.h * 0.3, X = b.W / 2, Y = b.H / 2;
        if (r < -X || l > X || d > Y || u < -Y) continue;
        const over = Math.max(-X - l, r - X, 0), high = Math.max(u - Y, -Y - d, 0);
        if ((!t.wraps && over > 4) || high > 2) cut.set(t.text, { text: t.text, scene: s.scene, by: Math.round(Math.max(over, high)) });
        for (const c of b.pads) { const x = Math.max(l, Math.min(r, c.x)), y = Math.max(d, Math.min(u, c.y)); if (!t.wraps && Math.hypot(x - c.x, y - c.y) < c.r * 0.7) under.set(t.text, { text: t.text, scene: s.scene, control: c.name }); }
      }
    };
    const screenKey = (q) => `${q.scene}|${q.dialog}|${q.buttons.map((b) => b.name.replace(/\d+/g, '#')).sort().join()}`;
    let shots = 0;
    const seen = async (q) => { if (!scenes.has(q.scene)) { scenes.add(q.scene); if (scenes.size > 1 && shots++ < 12) { await wait(500); await picture(`scene-${q.scene.replace(/[^\w-]/g, '_')}`); } } };

    // ───── title ─────
    await wait(1500); s = await state(); scenes.add(s.scene); let l = await look(); await picture('title');
    if (l && l.spread > 3) say('title', 'ok', `"${s.scene}" is drawn, ${s.buttons.length} things to press`); else say('title', l ? 'fault' : 'not known', l ? 'the first screen is one empty colour' : 'the picture could not be read');
    await texts(screenKey(s));
    let idle = 0; for (let i = 0; i < 4; i++) { await wait(300); l = await look(); if (l) idle = Math.max(idle, l.moved); }

    // ───── one press after another ─────
    const tried = new Map(), worked = new Map(); let lastKey = '', lastName = '', inputs = 0, answers = 0, stillFor = 0;
    const keyOf = (q, b) => `${q.scene}|${b.name}|${Math.round(b.x / 12)},${Math.round(b.y / 12)}`;
    const tap = async (q, b) => { const k = keyOf(q, b); tried.set(k, (tried.get(k) ?? 0) + 1); lastKey = k; lastName = b.name; await hand.press(b.x + (rnd() - 0.5) * b.w * 0.3, b.y + (rnd() - 0.5) * b.h * 0.3); };
    const spot = (q) => { const c = q.canvas ?? { x: 0, y: 0, w: o.width, h: o.height }; return { x: c.x + c.w * (0.12 + rnd() * 0.76), y: c.y + c.h * (0.15 + rnd() * 0.7) }; };
    /** A small thing in the upper corner is a pause or a way out, whatever it is called. */
    const aside = (q, b) => LEAVE.test(b.name) || PAUSE.test(b.name) || (b.wide < 0.03 && b.y < (q.canvas?.y ?? 0) + (q.canvas?.h ?? o.height) * 0.12);
    /** The least tried button, wanted names first, ways out last; what has led somewhere may be pressed more often. */
    const choose = (q, wanted) => { const w = (b) => (tried.get(keyOf(q, b)) ?? 0) * 3 - (worked.get(keyOf(q, b)) ?? 0) * 2.4 + (aside(q, b) ? 3 : 0) + (wanted.test(b.name) ? -4 : 0) + (LEAVE.test(b.name) ? 5 : 0) + (PAUSE.test(b.name) ? 4 : 0) + (b.wide > 0.5 ? 1 : 0) + rnd(); return [...q.buttons].sort((a, b) => w(a) - w(b))[0]; };
    const own = about ? Object.entries(about.actions).filter(([, a]) => a.player === 1 && !(a.kind === 'button' && a.keys.every((k) => k === 'Escape' || k === 'KeyP'))) : [], used = new Set();
    const SIDES = { arrows: ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'], wasd: ['KeyA', 'KeyD', 'KeyW', 'KeyS'] };
    let side = pick([0, 1, 2, 3]);
    /** One declared action, or a direction together with a button; false when this screen offers none. */
    const act = async (q) => {
      const ms = 120 + rnd() * 500; if (rnd() < 0.35) side = pick([0, 1, 2, 3]); lastName = '';
      if (o.touch) {
        const pads = Object.entries(q.pads); if (!pads.length) return false;
        const stick = pads.find(([, p]) => p.kind === 'stick'), buttons = pads.filter(([, p]) => p.kind !== 'stick'), list = [];
        if (stick && (rnd() < 0.7 || !buttons.length)) { const [n, p] = stick, axes = about?.actions[n]?.axes; let d = side; if (axes === 'x') d %= 2; if (axes === 'y') d = 2 + (d % 2); used.add(n); list.push({ from: { x: p.x, y: p.y }, to: { x: p.x + [-1, 1, 0, 0][d] * p.r * 0.8, y: p.y + [0, 0, -1, 1][d] * p.r * 0.8 } }); }
        if (buttons.length && (!list.length || rnd() < 0.6)) { const [n, p] = pick(buttons); used.add(n); list.push({ from: { x: p.x, y: p.y } }); }
        await hand.pads(list, ms); return true;
      }
      if (!own.length) return false;
      const sticks = own.filter(([, a]) => a.kind === 'stick' && a.keys !== 'none'), buttons = own.filter(([, a]) => a.kind === 'button' && a.keys.some((k) => k !== 'Escape')), codes = [];
      if (sticks.length && (rnd() < 0.7 || !buttons.length)) { const [n, a] = pick(sticks); let d = side; if (a.axes === 'x') d %= 2; if (a.axes === 'y') d = 2 + (d % 2); codes.push(SIDES[a.keys === 'wasd' ? 'wasd' : 'arrows'][d]); used.add(n); }
      if (buttons.length && (!codes.length || rnd() < 0.6)) { const [n, a] = pick(buttons); codes.push(a.keys.find((k) => k !== 'Escape')); used.add(n); }
      if (!codes.length) return false; await hand.keys(codes, ms); return true;
    };
    /** Any input that may fit; one in a few goes to a button of the screen. */
    const anything = async (q, wanted) => { const b = q.buttons.length ? choose(q, wanted) : null; if (b && (q.dialog || rnd() < (aside(q, b) ? 0.08 : 0.5))) return tap(q, b); lastKey = ''; if (rnd() < 0.72 && (await act(q))) return; lastName = ''; if (rnd() < 0.6) await hand.press(...Object.values(spot(q))); else await hand.drag(spot(q), spot(q)); };
    const starts = (q) => q.log.filter((e) => e === 'level_start').length, ends = (q) => q.log.filter((e) => END_EVENT.test(e)).length;
    const changed = (a, b) => a.scene !== b.scene || a.dialog !== b.dialog || starts(a) !== starts(b) || screenKey(a) !== screenKey(b);

    // ───── start ─────
    const home = s.scene; let started = null;
    for (let i = 0; i < 24 && !started; i++) {
      const before = await state(); let what;
      const b = before.buttons.length && i % 4 !== 3 ? choose(before, START) : null;
      if (b) { what = `button "${b.name}"`; await tap(before, b); }
      else if (i % 2 || !own.length) { what = 'a press in the middle'; await hand.press(o.width / 2, o.height / 2); }
      else { const [n, a] = pick(own.filter(([, x]) => x.kind === 'button').length ? own.filter(([, x]) => x.kind === 'button') : own); what = `action "${n}"`; if (o.touch && !before.pads[n]) await hand.press(o.width / 2, o.height * 0.7); else if (o.touch) await hand.press(before.pads[n].x, before.pads[n].y); else await hand.keys([Array.isArray(a.keys) ? a.keys[0] : 'ArrowRight'], 120); }
      for (let k = 0; k < 6; k++) { await wait(250); s = await state(); if (s.scene !== before.scene || starts(s) > starts(before)) break; }
      await seen(s); if (s.scene !== home || starts(s) > starts(before)) started = { what, presses: i + 1 };
      else if (changed(before, s)) await texts(screenKey(s));
    }
    const run = started ?? { what: 'nothing', presses: 24 };
    if (started) say('start', 'ok', `${started.what} led from "${home}" to "${s.scene}" (press ${started.presses})`);
    else if (about && about.scenes.length > 1) say('start', 'fault', `24 presses and keys did not lead out of "${home}"`); else say('start', 'not known', `24 presses gave no sign that a run began in "${home}"`);

    // ───── play ─────
    await speed(o.speed); await wait(800); await picture('play'); await look();
    let quiet = 0; for (let i = 0; i < 4; i++) { await wait(250); l = await look(); if (l) quiet = Math.max(quiet, l.moved); }
    s = await state(); let base = ends(s), end = null, heroOut = 0, heroWorst = 0, heroSeen = 0, before = s, moment = Date.now(), still = null, stuck = null, padsSeen = false;
    const until = Date.now() + o.seconds * 1000, playKeys = new Set(), playWords = new Set(); let halfway = false;
    const note = (q) => { playKeys.add(screenKey(q)); for (const t of q.words) playWords.add(t.text); }; note(s);
    while (Date.now() < until && !end) {
      before = s; note(s); await anything(s, s.dialog ? START : AGAIN); inputs++; await wait(120); s = await state(); await seen(s); l = await look();
      const now = Date.now(), gap = (now - moment) / 1000; moment = now;
      if (changed(before, s) || (l && l.moved > Math.max(0.004, quiet * 1.3))) answers++;
      if (Object.keys(s.pads).length) padsSeen = true;
      if (changed(before, s) && lastKey) worked.set(lastKey, (worked.get(lastKey) ?? 0) + 1);
      // Standing still counts as stuck only when everything on the screen has been pressed twice meanwhile.
      if (changed(before, s) || !l || l.moved > 0.0005) still = null; else { still ??= { from: now, inputs: 0, keys: new Map() }; still.inputs++; if (lastKey) still.keys.set(lastKey, (still.keys.get(lastKey) ?? 0) + 1); }
      stuck = still && now - still.from > 20000 && still.inputs >= 30 && s.buttons.every((b) => (still.keys.get(keyOf(s, b)) ?? 0) >= 2) ? Math.round((now - still.from) / 1000) : null;
      if (s.hero) { heroSeen++; heroOut = s.hero.in ? 0 : heroOut + gap * o.speed; heroWorst = Math.max(heroWorst, heroOut); }
      if (screenKey(before) !== screenKey(s)) await texts(screenKey(s));
      if (!halfway && now > until - o.seconds * 500) { halfway = true; await picture('halfway'); }
      const offer = s.buttons.find((b) => /again|retry|replay|rematch|再来|再玩|再试|もう一度|もういちど/i.test(b.name)), was = before.buttons.some((b) => b.name === offer?.name);
      if (ends(s) > base) end = { how: `event "${s.log.filter((e) => END_EVENT.test(e)).at(-1)}"` };
      else if (s.scene !== before.scene && END_SCENE.test(s.scene) && s.scene !== home) end = { how: `scene "${s.scene}"` };
      else if (offer && !was && !s.paused && starts(s) === starts(before) && !PAUSE.test(lastName)) end = { how: `the offer "${offer.name}"`, guess: true };
    }
    await picture('later');
    if (inputs === 0) say('input', 'not known', 'no input was made'); else if (answers >= 2) say('input', 'ok', `${answers} of ${inputs} inputs changed the picture more than waiting did, or changed the screen`, { inputs, answers });
    else if (stuck) say('input', 'fault', `the picture stood still for ${stuck} s whatever was pressed`); else say('input', 'not known', `the picture moves by itself; ${inputs} inputs made no clear difference`);

    // ───── the end and another run ─────
    if (!end) {
      if (stuck) say('end', 'fault', `the game stood still for the last ${stuck} s whatever was pressed, and no result came`); else say('end', 'not known', `no end of a run seen in ${o.seconds} s at ${o.speed} times the pace; random play may be too weak, or the end never comes`);
      say('again', 'not known', 'no result was seen');
    } else {
      const label = (b) => `${b.name}|${Math.round(b.x / 12)},${Math.round(b.y / 12)}`, known = new Set(before.buttons.map(label)), atEnd = screenKey(s), from = starts(s), scene = s.scene, was = before.scene; let result = null, again = null; const last = Date.now() + 40000 / Math.min(o.speed, 2);
      // Some games set up the next try by themselves, without a result.
      // The play screen must be back and stay for a while: a result may take a moment to come.
      let back = 0;
      for (let i = 0; i < 14 && !result && !again; i++) {
        await wait(300); s = await state();
        if (starts(s) > from) again = 'the next run began by itself'; else if (s.scene === was && s.buttons.length && playKeys.has(screenKey(s)) && screenKey(s) !== atEnd) { if (++back >= 8) again = 'the game set up the next try by itself'; } else back = 0;
      }
      if (again) result = 'none, the game goes on without one';
      for (let i = 0; Date.now() < last && !again; i++) {
        s = await state(); await seen(s);
        const fresh = s.buttons.filter((b) => !known.has(label(b)));
        const news = s.words.map((t) => t.text).filter((t) => !NUMBER.test(t) && !playWords.has(t));
        if (!result && (fresh.length || s.dialog || news.length > 1 || (s.scene !== was && s.scene !== home))) { result = fresh.length ? `offers ${fresh.slice(0, 5).map((b) => `"${b.name || 'a button without words'}"`).join(', ')}` : news.length > 1 ? `shows ${news.slice(0, 4).map((t) => `"${t}"`).join(', ')}` : `scene "${s.scene}"`; await wait(900); await picture('result'); s = await state(); await texts('result|' + screenKey(s)); }
        const from2 = s, b = s.buttons.length && i % 5 !== 4 ? choose({ ...s, buttons: fresh.length ? fresh : s.buttons }, AGAIN) : null;
        const what = b ? `"${b.name}"` : 'a press'; if (b) await tap(s, b); else if (i % 2 && (await act(s))) { /* keys may carry it on too */ } else await hand.press(o.width / 2, o.height / 2);
        for (let k = 0; k < 5; k++) { await wait(300); s = await state(); if (starts(s) > from || s.scene !== from2.scene) break; }
        await seen(s);
        if (starts(s) > from) again = `${what} began another run`; else if (result && s.scene !== from2.scene && s.scene !== home) again = `${what} led from "${from2.scene}" to "${s.scene}"`; else if (result && s.scene === was && scene !== was) again = `${what} led back to "${was}"`;
        else if (b && fresh.length && AGAIN.test(b.name) && !s.buttons.some((x) => fresh.some((f) => label(f) === label(x)))) again = `${what} closed the result and the game went on`;
        else if (result && s.scene === home && home !== was) again = `${what} led back to the first screen "${home}"`;
      }
      if (again) { await wait(800); await picture('again'); }
      // A first run that was over at once says little about the input: a few more in the second one.
      if (again && answers < 2) {
        for (let i = 0; i < 15 && answers < 2; i++) { const q = await state(); await anything(q, AGAIN); inputs++; await wait(120); s = await state(); await seen(s); l = await look(); if (changed(q, s) || (l && l.moved > Math.max(0.004, quiet * 1.3))) answers++; }
        if (answers >= 2) say('input', 'ok', `${answers} of ${inputs} inputs changed the picture more than waiting did, or changed the screen`, { inputs, answers });
      }
      if (result || again) say('end', 'ok', `the run ended (${end.how})${result ? '; result: ' + result : ''}`); else say('end', 'fault', `the run ended (${end.how}) but no result came: no new screen and nothing new to press`);
      if (again) say('again', 'ok', again); else say('again', end.guess ? 'not known' : 'fault', 'after the end nothing that was pressed led to another run');
    }

    // ───── the rest ─────
    if (about) {
      const not = about.scenes.filter((n) => !scenes.has(n)); say('scenes', not.length ? 'not known' : 'ok', not.length ? `reached ${[...scenes].join(', ')}; never seen: ${not.join(', ')}` : `all scenes reached: ${about.scenes.join(', ')}`, { reached: [...scenes], notReached: not });
      const idleOnes = own.map(([n]) => n).filter((n) => !used.has(n)); say('actions', own.length && !idleOnes.length ? 'ok' : 'not known', !own.length ? 'the game declares no actions' : o.touch && !padsSeen ? 'no touch controls were on the screen: it was played by pressing and dragging on the picture; its keys need a run at a desktop size' : `used by ${o.touch ? 'touch' : 'keys'}: ${[...used].join(', ') || 'none'}${idleOnes.length ? '; never used: ' + idleOnes.join(', ') : ''}`);
      const bad = [...cut.values()], hid = [...under.values()];
      if (bad.length || hid.length) say('texts', 'fault', `${bad.length} texts leave the picture, ${hid.length} lie under touch controls`, { cut: bad.slice(0, 20), under: hid.slice(0, 20) });
      else say('texts', read ? 'ok' : 'not known', read ? `${read} standing texts on ${readAt.size} screens lie inside the picture${o.touch ? ' and clear of the touch controls' : ''}; texts that move with the camera are not judged` : 'no standing text was found to judge');
      if (heroSeen > 5) say('hero', heroWorst > 5 ? 'fault' : 'ok', heroWorst > 5 ? `the hero was out of the picture for ${Math.round(heroWorst)} s of play` : 'the hero stayed in the picture'); else say('hero', 'not known', 'no actor is tagged as the hero');
    } else for (const id of ['scenes', 'texts']) say(id, 'not known', 'needs the runtime');
    await wait(300); return finish();
  } finally { host.close(); await page?.close(); }
}

async function main() {
  const o = options(process.argv.slice(2)), report = await play(o), count = (r) => report.lines.filter((l) => l.result === r).length;
  const full = { game: path.basename(o.folder), at: new Date().toISOString(), size: `${o.width}x${o.height}`, asked: o.size, input: o.touch ? 'touch' : 'keys and mouse', lang: o.lang, seed: o.seed, seconds: report.took, ok: count('ok'), faults: count('fault'), notKnown: count('not known'), lines: report.lines, scenes: report.scenes, pictures: report.pictures,
    notTested: ['whether it is fun', 'how it sounds', 'a real phone in the hand', 'a gamepad', o.touch ? 'keyboard and mouse (run again with --size 1280x800)' : 'touch (run again with --size 390x844)', 'online play with several players', 'draw calls and triangles'] };
  fs.writeFileSync(path.join(o.out, 'report.json'), JSON.stringify(full, null, 2) + '\n');
  for (const l of report.lines) console.log(`${l.result.padEnd(9)} ${l.id.padEnd(8)} ${l.text}`);
  console.log(`${full.game}: ${full.ok} ok, ${full.faults} faults, ${full.notKnown} not known, ${full.seconds} s, ${path.join(o.out, 'report.json')}`);
  return full.faults ? 1 : 0;
}
main().then((c) => { process.exitCode = c; }, (e) => { console.error(`play.mjs failed: ${e instanceof Bad ? e.message : e.stack}`); process.exitCode = 2; });
