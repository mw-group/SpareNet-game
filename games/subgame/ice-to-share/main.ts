// Ice to Share: the title under the northern light, the way across the sea, the sled, album and tales.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { C, FOLK, PICTURES, chipPicture, need, sizeOf } from './art';
import { Play, type End, type Mode } from './play';
import { LAYER, Sheet, dress, load, store, write, type Store } from './ui';
import { KINDS, LOOKS, PRICES, SIZE, TOOLS, TRIPS, area, dayTrip, pay, type Kind } from './ice';
import { LOOK, NAME, SEA, T, TALE, TALK, TITLE, TOOL, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, s: Store, clock = 0, crew: { a: Actor; y: number; k: number }[] = [];
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const back = (ctx: Ctx, name: string): void => { need(ctx, [name]); ctx.world.spawn({ x: 0, y: 0, image: name, size: { width: 600, height: 1000 }, layer: LAYER.back }); };
const SOFT = '#a9c6e2';

// ───────── The title: everybody who has been carried across stands on one floe ─────────
function title(ctx: Ctx): void {
  s = load(ctx); dress(ctx); play = null; clock = 0; crew = []; const lang = langOf(ctx); back(ctx, 'night'); need(ctx, ['raft', 'hero']);
  TITLE[lang].forEach((row, r) => { const t = write(ctx, 0, 402 - r * (lang === 'ja' ? 98 : 104), row, lang === 'zh' ? 116 : lang === 'ja' ? 92 : 112, r ? C.glow : '#ffffff', 5, { font: 'title', room: 500, outline: { color: C.ink, width: 16 } }), y = t.y; t.y = y + 40; t.alpha = 0; ctx.time.after(0.15 * r, () => { void t.tween({ y, alpha: 1 }, 0.4, 'back'); }); });
  const seen: Kind[] = KINDS.filter((k) => s.met.includes(k)), wide = seen.length ? 520 : 300; crew.push({ a: ctx.world.spawn({ x: 0, y: 24, image: 'raft', size: { width: wide, height: 130 }, layer: 6 }), y: 24, k: 0 });
  const put = (n: string, x: number, y: number, k: number, l: number): void => { need(ctx, [n]); const a = ctx.world.spawn({ x, y, image: n, size: sizeOf(n), layer: l }); a.scaleX = a.scaleY = k; crew.push({ a, y, k: 0 }); };
  seen.forEach((k, i) => put(FOLK[k][0].name, [-160, 160, -92, 94, -146, 172, 40][i], [64, 66, 100, 100, 22, 24, 122][i], k === 'bear' || k === 'walrus' ? 0.95 : 0.72, i > 3 && i < 6 ? 9 : 7)); put('hero', 0, 76, 1.12, 8);
  menu(ctx); ctx.audio.music('night', { volume: 0.34 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx); p.text(0, -84, say(T.under, lang), 22, C.pale, { width: 480 });
  p.button(0, -182, 340, 84, say(T.start, lang), () => (s.at < 18 ? ctx.goto('play', { kind: 'trip', n: s.at }) : ctx.goto('way')), 'main', 34);
  p.button(-132, -276, 252, 62, say(T.map, lang), () => ctx.goto('way'), 'side', 23); p.button(132, -276, 252, 62, say(T.today, lang), () => today(ctx), 'side', 23);
  const l: [string, () => void][] = [[say(T.album, lang), () => album(ctx, () => menu(ctx))], [say(T.tales, lang), () => tales(ctx, () => menu(ctx))], [say(T.help, lang), () => help(ctx, () => menu(ctx))]]; if (s.at >= 18) l.unshift([say(T.far, lang), () => ctx.goto('play', { kind: 'far' })]);
  const w = 516 / l.length; l.forEach(([t, fn], i) => p.button(-258 + w * (i + 0.5), -354, w - 10, 58, t, fn, 'quiet', 20));
}

// ───────── The way: eighteen floes, two for each piece of sea, up to the shore ─────────
const spot = (n: number): [number, number] => { const r = Math.floor(n / 2), side = r % 2 ? -1 : 1; return [side * (n % 2 ? 176 : 66), -326 + r * 73 + (n % 2 ? 20 : 0)]; };
function way(ctx: Ctx): void {
  s = load(ctx); dress(ctx); play = null; crew = []; back(ctx, 'sea'); need(ctx, ['shore', 'floe', 'floe-off', 'floe-now', 'star', 'coin', 'fish', 'hero', 'b-back']); ctx.world.spawn({ x: 0, y: 408, image: 'shore', size: { width: 600, height: 260 }, layer: 0 }); chart(ctx); ctx.audio.music('night', { volume: 0.32 });
}
function chart(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), now = Math.min(s.at, 17);
  p.panel(0, 446, 516, 58, 'dark', -1); p.image(-218, 446, 'coin', 62, 36); p.text(-180, 446, String(s.coins), 27, C.pale, { align: 'left', font: 'num' }); p.image(-52, 446, 'fish', 62, 36); p.text(-14, 446, String(s.fish), 27, C.pale, { align: 'left', font: 'num' }); p.image(110, 446, 'star', 40); p.text(136, 446, `${s.just.length} / 18`, 24, C.pale, { align: 'left', font: 'num' });
  for (let n = 0; n < 18; n++) {
    const [x, y] = spot(n), on = n <= s.at, a = p.image(x, y, n === now && s.at < 18 ? 'floe-now' : on ? 'floe' : 'floe-off', n === now && s.at < 18 ? 112 : 92, n === now && s.at < 18 ? 94 : 74, -3);
    p.text(x, y + 4, String(n + 1), 30, on ? C.ink : SOFT, { font: 'num' }); if (s.just.includes(n)) p.image(x + 34, y + 24, 'star', 42, 42, 1);
    if (on) { p.key(x, y, 100, 74, () => ctx.goto('play', { kind: 'trip', n }), a); if (n === now) p.first(p.count - 1); }
    if (!(n % 2)) { const r = n / 2; p.text(r % 2 ? 136 : -136, y + 10, say(SEA[r], lang), 21, on ? C.pale : '#6f93b8', { room: 250 }); }
  }
  p.key(-226, -430, 68, 68, () => ctx.goto('title'), p.image(-226, -430, 'b-back', 74)); p.back = () => ctx.goto('title');
  p.button(-64, -430, 226, 64, say(T.sled, lang), () => sled(ctx, () => chart(ctx)), 'main', 24); p.button(166, -430, 200, 64, say(T.album, lang), () => album(ctx, () => chart(ctx)), 'side', 22);
  if (s.at >= 18 && !s.seen.over) { s.seen.over = true; store(ctx, s); const q = open(ctx); q.shade(); q.panel(0, 20, 470, 470); need(ctx, ['hero-glad', 'raft']); q.image(0, 128, 'raft', 280, 90); q.image(0, 172, 'hero-glad', 168, 179, 1); q.text(0, 28, say(T.over, lang), 40, C.glow, { font: 'title' }); q.text(0, -54, say(T.overHow, lang), 21, C.pale, { width: 400 }); q.button(0, -154, 280, 68, say(T.far, lang), () => ctx.goto('play', { kind: 'far' }), 'main', 25); q.back = () => chart(ctx); }
}
function sled(ctx: Ctx, close: () => void): void {
  const p = open(ctx), lang = langOf(ctx); p.shade(); p.panel(0, 0, 520, 830); need(ctx, ['coin', ...TOOLS]);
  p.text(-226, 366, say(T.sled, lang), 36, C.glow, { align: 'left', font: 'title', room: 280 }); p.image(134, 366, 'coin', 58, 34); p.text(172, 366, String(s.coins), 27, C.pale, { align: 'left', font: 'num' });
  TOOLS.forEach((t, i) => {
    const y = 278 - i * 104, own = s.own.includes(t), price = PRICES[t]; p.panel(0, y, 488, 94, own ? 'dark' : 'row'); p.image(-192, y, t, 92, 80); p.text(-138, y + 20, say(TOOL[t][0], lang), 24, C.pale, { align: 'left', room: 220 }); p.text(-26, y - 17, say(TOOL[t][1], lang), 18, SOFT, { align: 'left', width: 226 });
    if (own) p.text(166, y, say(T.have, lang), 23, C.aurora); else if (s.coins >= price) p.button(166, y, 142, 62, `${say(T.buy, lang)}  ${price}`, () => { s.coins -= price; s.own.push(t); store(ctx, s); ctx.audio.play('buy', { volume: 0.6 }); ctx.platform.event('buy', { what: t }); sled(ctx, close); }, 'main', 22); else { p.text(166, y + 15, String(price), 25, C.pale, { font: 'num' }); p.text(166, y - 17, say(T.poor, lang, price - s.coins), 18, SOFT); }
  });
  p.button(0, -358, 230, 62, say(T.close, lang), close, 'quiet'); p.back = close;
}
function album(ctx: Ctx, close: () => void): void {
  const p = open(ctx), lang = langOf(ctx); p.shade(0.75); p.panel(0, 0, 524, 900); p.text(-226, 408, say(T.album, lang), 34, C.glow, { align: 'left', font: 'title', room: 300 }); p.text(194, 408, `${Object.keys(s.album).length} / 24`, 25, C.pale, { font: 'num' });
  LOOKS.forEach((l, i) => { const x = -192 + (i % 4) * 128, y = 328 - Math.floor(i / 4) * 122, o = s.album[l]; p.panel(x, y, 122, 116, o ? 'dark' : 'row'); if (o) { chipPicture(ctx, 'album-' + l, o); p.keep(ctx.world.spawn({ x, y: y + 13, image: 'album-' + l, size: { width: 72, height: 72 }, layer: LAYER.text })); } else p.text(x, y + 13, '?', 34, '#5f86ad', { font: 'num' }); p.text(x, y - 42, say(LOOK[l], lang), 18, o ? C.pale : SOFT, { room: 112 }); });
  p.button(0, -400, 230, 60, say(T.close, lang), close, 'quiet'); p.back = close;
}
function tales(ctx: Ctx, close: () => void): void {
  const p = open(ctx), lang = langOf(ctx); p.shade(); p.panel(0, 0, 520, 850); need(ctx, ['fish']); p.text(-226, 382, say(T.tales, lang), 34, C.glow, { align: 'left', font: 'title', room: 280 }); p.image(140, 382, 'fish', 62, 36); p.text(180, 382, String(s.fish), 27, C.pale, { align: 'left', font: 'num' }); p.text(0, 338, say(T.talesHow, lang), 20, SOFT, { room: 460 });
  KINDS.forEach((k, i) => {
    const y = 276 - i * 90, met = s.met.includes(k), n = s.tales[k] ?? 0, im = FOLK[k][0].name, d = sizeOf(im); p.panel(0, y, 488, 82, met ? 'dark' : 'row'); if (!met) { p.text(0, y, '?', 32, '#5f86ad', { font: 'num' }); return; }
    need(ctx, [im]); p.image(-196, y + 6, im, d.width * 0.56, d.height * 0.56); p.text(-140, y + 14, say(NAME[k], lang), 22, C.pale, { align: 'left', room: 190 }); for (let j = 0; j < 3; j++) p.image(-126 + j * 32, y - 18, 'fish', 32, 19).alpha = j < n ? 1 : 0.25;
    if (n) p.button(96, y, 84, 56, n > 1 ? '1–' + n : '1', () => tale(ctx, k, 0, close), 'quiet', 21); if (n < 3) { if (s.fish >= 6) p.button(192, y, 96, 56, say(T.tell, lang, 6), () => { s.fish -= 6; s.tales[k] = n + 1; store(ctx, s); ctx.audio.play('buy', { volume: 0.5 }); tale(ctx, k, n, close); }, 'main', 20); else { p.image(176, y, 'fish', 38, 22); p.text(214, y, '6', 22, SOFT, { font: 'num' }); } }
  });
  p.button(0, -376, 230, 60, say(T.close, lang), close, 'quiet'); p.back = close;
}
function tale(ctx: Ctx, k: Kind, i: number, close: () => void): void {
  const p = open(ctx), lang = langOf(ctx), n = s.tales[k] ?? 0, im = FOLK[k][0].name + '-glad', d = sizeOf(im), end = (): void => tales(ctx, close); need(ctx, [im, 'raft']); p.shade(0.8); p.image(0, 120, 'raft', 300, 96); p.image(0, 196, im, d.width * 1.6, d.height * 1.6, 1); p.panel(0, -70, 480, 210, 'pale'); p.text(0, -70, say(TALE[k][i], lang), 24, C.ink, { width: 420 }); p.text(0, 44, `${i + 1} / 3`, 21, SOFT, { font: 'num' });
  if (i + 1 < n) p.button(112, -226, 210, 66, '2 / 3'.replace('2', String(i + 2)), () => tale(ctx, k, i + 1, close), 'main'); p.button(i + 1 < n ? -112 : 0, -226, 210, 66, say(T.back, lang), end, 'side'); p.back = end;
}
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), lang = langOf(ctx), d = ctx.input.device; p.shade(); p.panel(0, 0, 514, 840); need(ctx, ['bubble', 'rock', 'floe-now', 'fish', 'floe', 'hand', 'hero']); p.text(0, 372, say(T.help, lang), 36, C.glow, { font: 'title' });
  p.image(-184, 294, 'bubble', 92, 46); p.text(-184, 298, '4', 27, C.ink, { font: 'num' }); p.image(-184, 230, 'rock', 78, 83); p.image(-184, 104, 'floe-now', 118, 99); p.image(-184, 104, 'hand', 56, 64, 1); p.image(-184, -44, 'fish', 108, 62); p.image(-184, -186, 'floe', 122, 98); p.image(-184, -160, 'hero', 74, 79, 1);
  [T.h1, T.h2, T.h3, T.h4].forEach((l, i) => p.text(54, 262 - i * 148, say(l, lang), 21, C.pale, { width: 342, align: 'left' })); p.text(0, -290, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, lang), 18, SOFT, { width: 460 });
  p.button(0, -366, 230, 62, say(T.ok, lang), close, 'main'); p.back = close;
}
const dayName = (): string => { const d = new Date(); return `${d.getFullYear()}-${('0' + (d.getMonth() + 1)).slice(-2)}-${('0' + d.getDate()).slice(-2)}`; };
function today(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), day = dayName(), t = dayTrip(day), b = s.days[day], close = (): void => menu(ctx); p.shade(); p.panel(0, 20, 470, 560); chipPicture(ctx, 'today', t.ice); p.keep(ctx.world.spawn({ x: 0, y: 176, image: 'today', size: { width: 210, height: 210 }, layer: LAYER.text }));
  p.text(0, 58, day, 22, SOFT, { font: 'num' }); p.text(0, 0, say(T.day, lang), 21, C.pale, { width: 400 }); if (b !== undefined) p.text(0, -62, say(T.best, lang, b), 26, C.glow, { font: 'title' }); p.button(0, -126, 280, 72, say(T.start, lang), () => ctx.goto('play', { kind: 'day', day }), 'main', 28); p.button(0, -206, 210, 54, say(T.close, lang), close, 'quiet', 21); p.back = close;
}

// ───────── Over a trip ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
function pause(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true); p.shade(0.7); need(ctx, ['raft', 'hero']); p.image(0, 196, 'raft', 260, 84); p.image(0, 252, 'hero', 136, 145, 1); p.text(0, 128, say(T.paused, lang), 44, '#ffffff', { font: 'title', room: 480 }); if (m.kind === 'trip') p.text(0, 78, `${m.n + 1}  ${say(SEA[Math.floor(m.n / 2)], lang)}`, 22, SOFT);
  p.button(0, 10, 330, 78, say(T.resume, lang), () => shut(ctx), 'main', 28); p.back = () => shut(ctx); p.button(0, -76, 330, 62, say(T.help, lang), () => help(ctx, () => pause(ctx)), 'side'); p.button(0, -152, 330, 62, say(T.quit, lang), () => ctx.goto('play', m), 'quiet'); p.button(0, -228, 330, 62, say(m.kind === 'trip' ? T.map : T.title, lang), () => ctx.goto(m.kind === 'trip' ? 'way' : 'title'), 'quiet');
}
/** Every piece of the trip in a row under the northern light; no card, the night itself is the page. */
function result(ctx: Ctx, e: End): void {
  const m = play!.mode, lang = langOf(ctx), n = m.kind === 'trip' ? m.n : -1, first = n >= 0 && n === s.at && e.won, coins = n >= 0 ? pay(n, e.won) : 0, left = area(e.left), good = e.gives.filter((g) => g.ok), mean = good.length ? Math.round((good.reduce((v, g) => v + g.off, 0) / good.length) * 100) : 0; let points = 0;
  s.fish += e.fish; s.coins += coins; const line = m.kind === 'trip' ? TRIPS[m.n].guests : []; for (const g of line.slice(0, e.served)) if (!s.met.includes(g.kind)) s.met.push(g.kind);
  if (n >= 0 && e.won) { if (e.right && !s.just.includes(n)) s.just.push(n); if (first) s.at++; } else if (m.kind === 'far') { points = e.served; s.far = Math.max(s.far, points); ctx.platform.rank.submit(points, 'far'); } else if (m.kind === 'day') { points = e.served * 100 + (e.won ? Math.min(99, Math.round((left / area(dayTrip(m.day).ice)) * 100)) : 0); s.days[m.day] = Math.max(s.days[m.day] ?? 0, points); for (const k of Object.keys(s.days).sort().slice(0, -30)) delete s.days[k]; if (m.day === dayName()) ctx.platform.rank.submit(points, 'day'); }
  store(ctx, s); ctx.platform.event(e.won || m.kind === 'far' ? 'level_pass' : 'level_fail', { kind: m.kind, trip: n + 1, served: e.served, mean, just: e.fish }); ctx.platform.mayLeave(true);
  const p = open(ctx); need(ctx, ['night', 'hero', 'hero-glad', 'coin', 'fish', 'star', 'mat']); const bg = p.keep(ctx.world.spawn({ x: 0, y: 0, image: 'night', size: { width: 600, height: 1000 }, layer: LAYER.shade })); bg.alpha = 0; void bg.tween({ alpha: 0.98 }, 0.35);
  p.text(0, 408, say(m.kind === 'far' ? T.farGot : e.won ? T.land : T.served, lang, e.served, e.all), e.won ? 34 : 36, C.glow, { font: 'title', width: 500, outline: { color: C.ink, width: 9 } });
  // The ice that is left, with the small one on it.
  chipPicture(ctx, 'left-over', e.left); const k = Math.min(1, 0.45 + left * 0.055); p.keep(ctx.world.spawn({ x: 52, y: 226, image: 'left-over', size: { width: 230 * k, height: 230 * k }, layer: LAYER.text })); p.image(-46 - 52 * k, 236, e.won ? 'hero-glad' : 'hero', 124, 132, 1); p.panel(0, 104, 300, 46, 'dark'); p.text(0, 104, say(T.left, lang, left.toFixed(1)), 23, C.pale, { room: 280 });
  const l = e.gives.slice(-12), cols = l.length > 8 ? 6 : Math.max(4, Math.min(4, l.length)), rows = Math.ceil(l.length / cols), w = 504 / cols, y0 = 24 - (rows < 2 ? 50 : 0); p.panel(0, -46, 520, rows < 2 ? 124 : 214, 'dark');
  l.forEach((g, i) => { const x = (i % cols - ((Math.floor(i / cols) < rows - 1 ? cols : l.length - cols * (rows - 1)) - 1) / 2) * w, y = y0 - Math.floor(i / cols) * 100, pct = Math.round(g.off * 100), just = g.ok && Math.abs(g.off) <= 0.05; chipPicture(ctx, 'cut-' + i, g.poly, just ? '#ffe0a0' : '#dff5ff'); const a = p.keep(ctx.world.spawn({ x, y, image: 'cut-' + i, size: { width: 62, height: 62 }, layer: LAYER.text })); if (!g.ok) a.alpha = 0.35; p.text(x, y - 42, (pct > 0 ? '+' : pct < 0 ? '−' : '') + Math.abs(pct) + '%', 20, just ? C.glow : g.ok ? C.pale : C.coral); });
  p.text(0, -180, mean > 1 ? say(T.bias, lang, mean) : mean < -1 ? say(T.biasLess, lang, -mean) : say(e.right ? T.allRight : T.biasNone, lang), 22, C.pale, { room: 500, outline: { color: C.ink, width: 6 } });
  let y = -232; p.panel(0, y, 440, 54, 'dark'); if (n >= 0) { p.image(-152, y, 'coin', 58, 34); p.text(-116, y, '+' + coins, 26, C.pale, { align: 'left', font: 'num' }); p.image(48, y, 'fish', 58, 34); p.text(84, y, '+' + e.fish, 26, C.pale, { align: 'left', font: 'num' }); } else p.text(0, y, say(T.best, lang, m.kind === 'far' ? s.far : m.kind === 'day' ? s.days[m.day] : 0), 26, C.glow, { font: 'title' });
  y = -294; if (e.fresh.length) { p.image(-232, y, 'star', 36); p.text(8, y, `${say(T.fresh, lang)}  ${e.fresh.slice(0, 3).map((v) => say(LOOK[v], lang)).join(' · ')}`, 20, C.glow, { room: 440, outline: { color: C.ink, width: 6 } }); }
  const home = (): void => ctx.goto(n >= 0 ? 'way' : 'title'); p.button(-132, -380, 240, 74, say(n >= 0 ? T.map : T.title, lang), home, 'side', 24); p.back = home; p.button(132, -380, 240, 74, say(first && s.at < 18 ? T.next : T.again, lang), () => { void ctx.platform.ads.break().then(() => ctx.goto('play', first && s.at < 18 ? { kind: 'trip', n: s.at } : m)); }, 'main', 26); p.first(1); void SIZE; void TALK;
}

const SFX = ['crack', 'snap', ...[0, 1, 2, 3, 4, 5].map((k) => 'hop' + k), 'just', 'land', 'crumble', 'drip', 'float', 'freeze', 'choir', 'whale', 'shore', 'tap', 'buy'];
export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: {
    images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { night: 'sfx/night.wav' },
    fonts: { num: 'fonts/num.ttf', title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text-en.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B, Y, RB, LB.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    swap: { kind: 'button', label: 'Swap', keys: ['KeyX', 'Tab'] },
    undo: { kind: 'button', label: 'Back', keys: ['Backspace', 'KeyZ'] },
    none: { kind: 'button', label: '-', keys: ['KeyY'] },
    right: { kind: 'button', label: 'Turn right', keys: ['KeyE'] },
    left: { kind: 'button', label: 'Turn left', keys: ['KeyQ'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { clock += dt; for (const c of crew) c.a.y = c.y + Math.sin(clock * 1.1) * 4; sheet?.update(dt); } },
    way: { controls: 'none', enter(ctx) { ctx.platform.mayLeave(true); way(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) { s = load(ctx); dress(ctx); sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); const m = (data ?? { kind: 'trip', n: Math.min(s.at, 17) }) as Mode; play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (e) => result(ctx, e) }); ctx.audio.music('night', { volume: 0.24 }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
  },
});
