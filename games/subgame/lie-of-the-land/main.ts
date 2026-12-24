// Lie of the Land: the title, the village with its orders, the slabs of clay, and the way between them.
import { defineGame, type ActionDef, type Actor, type Ctx } from '../../../engine/api/core';
import { C, GROUND, PICTURES, TILE, mini, need } from './art';
import { CELLS, GOODS, ORDERS, PRICES, STAMPS, asked, pay, tally, type House, type Tool } from './land';
import { Play, type Mode, type Result } from './play';
import { LAYER, Notes, Sheet, dress, load, store, write, type Store } from './ui';
import { LandView } from './view';
import { GOOD, NAME, STAMP, T, TALK, TITLE, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, notes: Notes | null = null, s: Store;
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const table = (ctx: Ctx): void => { need(ctx, ['table']); ctx.world.spawn({ x: 0, y: 0, image: 'table', size: { width: 600, height: 1200 }, layer: LAYER.back }); };
const SOFT = '#74604f';

// ───────── The title: a land that the rain has just visited ─────────
const SHOW = [5, 4, 3, 3, 4, 5, 4, 4, 3, 2, 3, 4, 3, 3, 2, 2, 2, 3, 3, 2, 1, 1, 2, 3, 2, 2, 1, 0, 1, 2, 3, 2, 1, 0, 1, 2];
let land: LandView | null = null, clock = 0;
function title(ctx: Ctx): void {
  s = load(ctx); dress(ctx); play = null; clock = 0; const lang = langOf(ctx);
  table(ctx);
  land = new LandView(ctx, SHOW); const t = tally(SHOW); land.rain.plan(SHOW, t); land.pour();
  ctx.time.after(4.4, () => land?.dryUp()); ctx.time.after(5.2, () => { land?.grow(t); land?.house('wheel', 26); land?.house('lookout', 0); });
  // Every letter stands on a block of its own height.
  const rows = TITLE[lang], most = Math.max(...rows.map((r) => r.length)), w = Math.min(rows.length > 1 ? 62 : 104, 500 / most), k = w / 76, up = [2, 0, 5, 1, 3, 4, 2, 0, 3];
  rows.forEach((row, r) => [...row].forEach((c, i) => {
    if (c === ' ') return;
    const h = lang === 'zh' ? [2, 3, 5, 0][i] : up[(i * 2 + r * 3) % 9], x = (i - (row.length - 1) / 2) * w, y = (rows.length > 1 ? 412 - r * 86 : 366), im = `tile-${h}-${i % 3}`;
    need(ctx, [im]);
    const a = ctx.world.spawn({ x, y: y + 40, image: im, size: { width: TILE.width * k, height: TILE.height * k }, layer: LAYER.hud + r * 2 }), l = write(ctx, x, y - (68 - 14 - 30) * k + h * 12 * k + 40, c, w * 0.72, h === 5 || h === 3 ? '#4a3440' : '#fffaf0', LAYER.hud + r * 2 + 1, { font: 'title', ...(h === 5 || h === 3 ? {} : { shadow: { color: '#1c152699', dy: -2, blur: 3 } }) });
    for (const q of [a, l]) { const to = q.y - 40; q.alpha = 0; ctx.time.after(0.1 + i * 0.07 + r * 0.2, () => { void q.tween({ y: to, alpha: 1 }, 0.22, 'out'); }); }
  }));
  menu(ctx);
  ctx.audio.music('eaves', { volume: 0.36 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), fresh = !s.seen.first;
  p.text(0, -184, say(T.under, lang), 22, '#e8ecf8', { room: 500 });
  p.button(0, -262, 330, 74, say(fresh ? T.start : T.goOn, lang), () => (fresh ? ctx.goto('play', { kind: 'first' }) : ctx.goto('village')), 'main', 29);
  p.button(-126, -350, 236, 58, say(T.today, lang), () => days(ctx, () => menu(ctx)), 'side', 23);
  p.button(126, -350, 236, 58, say(T.free, lang), () => ctx.goto('play', { kind: 'free' }), 'side', 23);
  p.button(-126, -426, 236, 54, say(T.help, lang), () => help(ctx, () => menu(ctx)), 'quiet', 21);
  p.button(126, -426, 236, 54, say(T.book, lang), () => book(ctx, () => menu(ctx)), 'quiet', 21);
}

// ───────── The village: ten people, two orders each ─────────
const nowText: { a: Actor | null } = { a: null };
function village(ctx: Ctx, say1 = true): void {
  s = load(ctx); dress(ctx); play = null; const lang = langOf(ctx); table(ctx); notes = new Notes(ctx);
  need(ctx, ['coin', 'tick', 'flower', 'plinth', 'b-undo']);
  square(ctx);
  ctx.audio.music('eaves', { volume: 0.34 });
  if (say1 && s.at >= ORDERS.length && !s.seen.over) { s.seen.over = true; store(ctx, s); const p = open(ctx); p.shade(); p.panel(0, 40, 440, 420); p.image(0, 130, 'who-map-glad', 130); p.text(0, 30, say(T.over, lang), 28, C.ink, { font: 'title', width: 380 }); p.text(0, -36, say(T.overHow, lang), 21, SOFT, { width: 370 }); p.button(0, -112, 220, 58, say(T.close, lang), () => square(ctx), 'main'); p.back = () => square(ctx); }
}
function square(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx);
  p.text(-250, 440, say(T.village, lang), 38, '#fff4dc', { font: 'title', align: 'left' });
  p.image(150, 440, 'coin', 42); nowText.a = p.text(180, 440, String(s.coins), 28, '#ffe9a8', { align: 'left' });
  for (let q = 0; q < 10; q++) {
    const who = ORDERS[q * 2].who, x = q % 2 ? 133 : -133, y = 342 - Math.floor(q / 2) * 147, free = q * 2 <= s.at;
    p.panel(x, y, 254, 130, free ? 'shelf' : 'dim', -1).alpha = free ? 1 : 0.55;
    const a = p.image(x - 72, y + 6, 'who-' + who + (s.best[q * 2] !== undefined && s.at > q * 2 + 1 ? '-glad' : ''), 100); if (!free) a.alpha = 0.3;
    p.text(x - 72, y - 53, say(NAME[who], lang), 18, free ? '#d9d3ea' : '#8f97b8', { room: 118, outline: { color: '#231c36', width: 4 } });
    for (const e of [0, 1]) {
      const n = q * 2 + e, on = n <= s.at, py = y + 29 - e * 58, best = s.best[n], b = p.panel(x + 52, py, 124, 50, n === s.at ? 'main' : on ? 'quiet' : 'dim', 0);
      if (!on) b.alpha = 0.5;
      const t = p.text(x + 32, py + 1, String(n < s.at ? best : asked(n, s.misses[n] ?? 0)), 25, n === s.at ? '#fffaf0' : on ? C.ink : '#8f97b8'); if (!on) t.alpha = 0.7;
      if (on) p.image(x + 88, py, n < s.at ? (best >= ORDERS[n].goal + 10 ? 'flower' : 'tick') : 'deco-sheep', n < s.at ? 32 : 36, n < s.at ? 32 : 30);
      if (on) { p.key(x + 52, py, 126, 54, () => ctx.goto('play', { kind: 'order', n }), b); if (n === Math.min(s.at, 19)) p.first(p.count - 1); }
    }
  }
  const bar: [string, string, () => void][] = [['shovel', say(T.shop, lang), () => shop(ctx, () => square(ctx))], ['stamp-snake', say(T.book, lang), () => book(ctx, () => square(ctx))], ['orchard', say(T.today, lang), () => days(ctx, () => square(ctx))]];
  bar.forEach(([im, label, fn], k) => { const x = -108 + k * 148; p.button(x, -424, 140, 78, '', fn, 'side'); p.image(x - 42, -420, im, 52, im === 'stamp-snake' ? 52 : 58); p.text(x + 23, -422, label, 21, C.ink, { room: 82 }); });
  p.key(-226, -424, 62, 62, () => ctx.goto('title'), p.image(-226, -424, 'b-undo', 68)); p.back = () => ctx.goto('title');
}

// ───────── Slabs ─────────
function help(ctx: Ctx, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx), d = ctx.input.device;
  p.shade(); p.panel(0, 6, 510, 850);
  p.text(0, 384, say(T.help, lang), 38, C.ink, { font: 'title' });
  const y = [276, 140, -4, -140]; ['tile-3-0', 'stamp-river8', 'stamp-lake', 'inn'].forEach((im, i) => p.image(-192, y[i] + (i ? 0 : 6), im, i ? 88 : 80, i === 0 ? 134 : i === 3 ? 100 : 88));
  [T.h1, T.h2, T.h3, T.h4].forEach((l, i) => p.text(44, y[i], say(l, lang), 21, C.ink, { width: 366, align: 'left' }));
  p.text(0, -262, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, lang), 19, SOFT, { width: 450 });
  p.button(0, -362, 220, 58, say(T.back, lang), back, 'main'); p.back = back;
}
function shop(ctx: Ctx, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx);
  p.shade(); p.panel(0, 6, 520, 900);
  p.text(-226, 414, say(T.shop, lang), 36, C.ink, { font: 'title', align: 'left' }); p.image(134, 414, 'coin', 38); p.text(162, 414, String(s.coins), 27, C.ink, { align: 'left' });
  GOODS.forEach((g, i) => {
    const y = 332 - i * 102, own = s.own.includes(g), price = PRICES[g], rich = s.coins >= price;
    p.panel(0, y, 490, 96, 'bed', 0).alpha = 0.16; p.image(-196, y, g, 80, 90);
    p.text(-142, y + 28, say(GOOD[g][0], lang), 24, C.ink, { align: 'left', font: 'title' }); p.text(-14, y - 15, say(GOOD[g][1], lang), 18, SOFT, { width: 256, align: 'left' });
    if (own) { p.image(182, y + 10, 'tick', 40); p.text(182, y - 24, say(T.have, lang), 18, SOFT, { room: 96 }); }
    else { p.image(154, y + 25, 'coin', 26); p.text(172, y + 25, String(price), 23, C.ink, { align: 'left' }); if (rich) p.button(182, y - 17, 108, 46, say(T.buy, lang).split('  ')[0], () => { s.coins -= price; s.own.push(g as House | Tool); store(ctx, s); ctx.audio.play('coin', { volume: 0.7 }); ctx.platform.event('buy', { what: g }); shop(ctx, back); }, 'main', 20); else p.text(182, y - 17, say(T.poor, lang, price - s.coins), 19, '#a4583e', { room: 108 }); }
  });
  p.button(0, -400, 220, 54, say(T.close, lang), back, 'quiet'); p.back = back;
}
function book(ctx: Ctx, back: () => void, lands = false): void {
  const p = open(ctx), lang = langOf(ctx);
  p.shade(); p.panel(0, 6, 524, 910);
  p.button(-122, 414, 230, 54, say(T.stamps, lang, s.stamps.length), () => book(ctx, back), lands ? 'quiet' : 'side', 20); p.button(122, 414, 230, 54, say(T.lands, lang), () => book(ctx, back, true), lands ? 'side' : 'quiet', 21);
  if (!lands) STAMPS.forEach((q, i) => { const x = -190 + (i % 4) * 126.6, y = 330 - Math.floor(i / 4) * 122, has = s.stamps.includes(q); p.image(x, y, has ? 'stamp-' + q : 'stamp-none', 80); p.text(x, y - 55, say(STAMP[q], lang), 18, has ? C.ink : '#8a7560', { room: 122 }); });
  else ORDERS.forEach((_, i) => {
    const x = -200 + (i % 4) * 133, y = 322 - Math.floor(i / 4) * 142, b = s.lands[i];
    if (b) { mini(ctx, 'mini-' + i, b, tally(b, ORDERS[i])); p.keep(ctx.world.spawn({ x, y, image: 'mini-' + i, size: { width: 122, height: 107 }, layer: LAYER.text })); } else p.panel(x, y, 112, 96, 'bed', 0).alpha = 0.18;
    p.text(x, y - 65, b ? `${i + 1} · ${s.best[i]}` : String(i + 1), 19, b ? C.ink : '#a5947f');
    if (b && s.best[i] >= ORDERS[i].goal + 10) p.image(x + 48, y + 42, 'flower', 34, 34, 2);
  });
  p.button(0, -412, 200, 50, say(T.close, lang), back, 'main', 21); p.back = back;
}
const dayName = (back: number): string => { const d = new Date(Date.now() - back * 86400000); return `${d.getFullYear()}-${('0' + (d.getMonth() + 1)).slice(-2)}-${('0' + d.getDate()).slice(-2)}`; };
function days(ctx: Ctx, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx);
  p.shade(); p.panel(0, 6, 480, 780);
  p.text(0, 350, say(T.today, lang), 36, C.ink, { font: 'title' }); p.text(0, 290, say(T.day, lang), 20, SOFT, { width: 420 });
  for (let i = 0; i < 7; i++) { const day = dayName(i), best = s.days[day], y = 226 - i * 72; p.button(0, y, 410, 62, '', () => ctx.goto('play', { kind: 'day', day }), i ? 'quiet' : 'main'); p.text(-180, y + 1, day, 24, i ? C.ink : '#fffaf0', { align: 'left' }); p.text(180 - 60, y + 1, best === undefined ? '' : say(T.best, lang, best), 21, i ? SOFT : '#fff0d0', { room: 130 }); }
  p.button(0, -318, 220, 54, say(T.back, lang), back, 'quiet'); p.back = back;
}

// ───────── Over a plot ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
const home = (ctx: Ctx, m: Mode): void => { ctx.goto(m.kind === 'order' ? 'village' : 'title'); };
function pause(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true);
  p.shade(); p.panel(0, 20, 420, 560);
  p.text(0, 244, say(T.paused, lang), 36, C.ink, { font: 'title', room: 370 });
  p.button(0, 160, 310, 68, say(T.resume, lang), () => shut(ctx), 'main', 26); p.back = () => shut(ctx);
  p.button(0, 72, 310, 60, say(T.help, lang), () => help(ctx, () => pause(ctx)), 'side', 23);
  p.button(0, -8, 310, 60, m.kind === 'free' ? say(T.wipe, lang) : say(T.leave, lang), () => { if (m.kind === 'free') { s.free = Array<number>(CELLS).fill(-1); store(ctx, s); ctx.goto('play', m); } else { s.plot = null; store(ctx, s); home(ctx, m); } }, 'quiet', 22);
  p.button(0, -88, 310, 60, m.kind === 'order' ? say(T.village, lang) : say(T.title, lang), () => home(ctx, m), 'quiet', 22);
  if (m.kind === 'order') p.button(0, -168, 310, 60, say(T.title, lang), () => ctx.goto('title'), 'quiet', 22);
}
function result(ctx: Ctx, r: Result): void {
  const m = play!.mode, lang = langOf(ctx);
  s.plot = null;
  if (m.kind === 'free') { ctx.time.after(0.4, () => { const p = open(ctx); ctx.platform.mayLeave(true); p.button(-124, -436, 230, 60, say(T.again, lang), () => ctx.goto('play', m), 'main', 22); p.button(124, -436, 230, 60, say(T.title, lang), () => ctx.goto('title'), 'quiet', 22); }); store(ctx, s); return; }
  const fresh = r.stamps.filter((q) => !s.stamps.includes(q)); s.stamps.push(...fresh);
  const n = m.kind === 'order' ? m.n : -1, goal = n >= 0 ? asked(n, s.misses[n] ?? 0) : 0, ok = r.total >= goal, first = n >= 0 && n === s.at;
  let coins = 0;
  if (n >= 0) {
    coins = ok ? pay(n) : Math.floor(pay(n) / 2); if (!first && ok) coins = Math.floor(coins / 2);
    s.coins += coins;
    if (ok && first) s.at++; if (!ok && first) s.misses[n] = (s.misses[n] ?? 0) + 1;
    if (ok && r.total > (s.best[n] ?? -99)) { s.best[n] = r.total; s.lands[n] = r.board; }
  } else if (m.kind === 'day') { if (r.total > (s.days[m.day] ?? -99)) s.days[m.day] = r.total; if (m.day === dayName(0)) ctx.platform.rank.submit(r.total, 'day'); }
  store(ctx, s);
  ctx.platform.event('level_end', { kind: m.kind, order: n + 1, score: r.total, goal, won: ok, river: r.tally.river.length });
  ctx.audio.play(ok ? 'won' : 'dry', { volume: 0.7 });
  const show = (): void => {
    const p = open(ctx); ctx.platform.mayLeave(true);
    const who = n >= 0 ? ORDERS[n].who : 'map', top = -60, tall = 610 + (fresh.length ? 70 : 0), y0 = top + tall / 2;
    p.shade(0.35); p.panel(0, top, 500, tall);
    p.image(-172, y0 - 82, `who-${who}${ok ? '-glad' : ''}`, 124);
    p.text(76, y0 - 52, ok ? say(T.won, lang) : say(T.dry, lang), 26, C.ink, { font: 'title', width: 324 });
    p.text(76, y0 - 118, `${say(TALK[who][ok ? 1 : 2], lang)}`, 19, SOFT, { width: 318 });
    const rows: [string, number][] = [[say(T.river, lang), r.tally.river.length * 3], [say(T.lake, lang), r.tally.lakes.reduce((v, l) => v + l.length, 0) * (n >= 0 ? ORDERS[n].lake ?? 4 : 4)], [say(T.spring, lang), r.tally.springs.length * 3], [say(T.both, lang), r.tally.both], [say(T.houses, lang), 0], [say(T.hole, lang), -r.tally.holes * 2]];
    rows[4][1] = r.total - rows.reduce((v, x) => v + x[1], 0);
    const lines = rows.filter(([, v]) => v !== 0).slice(0, 6);
    lines.forEach(([name, v], i) => { const x = i % 2 ? 122 : -122, y = y0 - 186 - Math.floor(i / 2) * 42; p.text(x - 96, y, name, 21, SOFT, { align: 'left' }); p.text(x + 74, y, v > 0 ? '+' + v : '−' + -v, 23, v > 0 ? C.ink : '#a4583e'); });
    p.text(0, y0 - 334, goal ? `${r.total} / ${goal}` : String(r.total), 58, ok ? '#7d3a24' : SOFT, { font: 'title' });
    if (n >= 0 && r.total >= ORDERS[n].goal + 10) p.image(160, y0 - 330, 'flower', 58);
    if (n >= 0) { p.image(-96, y0 - 388, 'coin', 32); p.text(-72, y0 - 388, `${say(T.pay, lang, coins)}${!ok && first && asked(n, s.misses[n]) < goal ? '   ' + say(T.less, lang, asked(n, s.misses[n])) : ''}`, 20, SOFT, { align: 'left', room: 290 }); } else p.text(0, y0 - 388, say(T.best, lang, s.days[(m as { day: string }).day]), 21, SOFT);
    let y = y0 - 444;
    if (fresh.length) { fresh.slice(0, 5).forEach((q, i) => p.image(-((Math.min(5, fresh.length) - 1) * 37) + i * 74, y, 'stamp-' + q, 70)); ctx.audio.play('stamp', { volume: 0.5 }); y -= 74; }
    const again = (): void => ctx.goto('play', m), slip = !ok || n < 0 ? r.slip : null;
    if (n >= 0 && ok) { p.button(-120, y - 2, 220, 62, say(T.village, lang), () => home(ctx, m), 'quiet', 22); p.button(120, y - 2, 220, 62, n + 1 < ORDERS.length ? say(T.onward, lang) : say(T.again, lang), () => { void ctx.platform.ads.break().then(() => ctx.goto(n + 1 < ORDERS.length ? 'play' : 'play', n + 1 < ORDERS.length ? { kind: 'order', n: n + 1 } : m)); }, 'main', 24); p.first(1); }
    else { p.button(-120, y - 2, 220, 62, n >= 0 ? say(T.village, lang) : say(T.title, lang), () => home(ctx, m), 'quiet', 22); p.button(120, y - 2, 220, 62, say(T.again, lang), again, 'main', 24); p.first(1); }
    if (slip) p.button(0, y - 74, 300, 52, say(T.look, lang), () => { const q = open(ctx); play!.showSlip(slip); q.button(0, -436, 240, 60, say(T.back, lang), show, 'main'); q.back = show; }, 'side', 21);
    p.back = () => home(ctx, m);
  };
  ctx.time.after(0.6, show);
}

const beats: Record<string, ActionDef> = {};
for (let i = 1; i <= 6; i++) beats['pick' + i] = { kind: 'button', label: String(i), keys: ['Digit' + i] };
const SFX = ['no', 'take', 'cut', 'throw', 'tap', 'count', 'lake', 'spring', 'hole', 'house', 'won', 'dry', 'stamp', 'coin', 'rain', 'stream', ...[0, 1, 2, 3, 4, 5].map((h) => 'lay' + h), ...Array.from({ length: 12 }, (_, i) => 'river' + i)];
void GROUND;

export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: {
    images: PICTURES,
    sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])),
    music: { eaves: 'sfx/eaves.wav' },
    fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B, Y and the shoulders.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    toss: { kind: 'button', label: 'Throw', keys: ['KeyX'] },
    undo: { kind: 'button', label: 'Undo', keys: ['Backspace', 'KeyZ'] },
    shovel: { kind: 'button', label: 'Shovel', keys: ['KeyQ'] },
    next: { kind: 'button', label: 'Next', keys: ['Tab', 'KeyE'] },
    prev: { kind: 'button', label: 'Previous', keys: ['KeyW'] },
    less: { kind: 'button', label: '-', keys: ['Minus', 'Comma'] },
    more: { kind: 'button', label: '+', keys: ['Equal', 'Period'] },
    rain: { kind: 'button', label: 'Rain', keys: ['KeyR'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    ...beats,
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) { title(ctx); },
      update(ctx, dt) { dt = Math.min(dt, 0.1); clock += dt; land?.update(dt); if (clock > 1.2) land?.water(clock - 1.2); sheet?.update(dt); void ctx; },
    },
    village: { controls: 'none', enter(ctx) { ctx.platform.mayLeave(true); village(ctx); }, update(_ctx, dt) { sheet?.update(dt); notes?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) {
        s = load(ctx); dress(ctx); sheet?.kill(); sheet = null; land = null;
        const m = (data ?? { kind: 'order', n: Math.min(s.at, ORDERS.length - 1) }) as Mode;
        play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (r) => result(ctx, r), first: () => { s.seen.first = true; store(ctx, s); ctx.goto('play', { kind: 'order', n: 0 }); } });
      },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
  },
});
