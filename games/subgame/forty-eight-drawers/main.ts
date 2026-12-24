// Forty-Eight Drawers: the shop front, the ledger with its pages, and the way from day to day.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { C, PICTURES, need } from './art';
import { GOODS, WHO, type Who } from './goods';
import { Play, type End, type Mode } from './play';
import { DAYS, GOALS, PRICES, STOCK, TOOLS, VISITS, visits, wage, type Tool } from './shop';
import { LAYER, Sheet, dress, load, store, write, type Store } from './ui';
import { DECOR, HELP, NAME, T, TALE, TITLE, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, s: Store;
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const PIC: Record<Tool, string> = { label: 'label3', wax: 'wax', label2: 'label3', tea: 'tea', label3: 'label4', bell: 'doorbell' };

// ───────── The shop front in the evening ─────────
function title(ctx: Ctx): void {
  s = load(ctx); dress(ctx); play = null; const lang = langOf(ctx); need(ctx, ['street', 'noren', 'pole', 'lantern']); ctx.world.spawn({ x: 0, y: 0, image: 'street', size: { width: 1280, height: 600 }, layer: LAYER.back }); ctx.world.spawn({ x: 0, y: 206, image: 'pole', size: { width: 700, height: 16 }, layer: 6 });
  const l = TITLE[lang], n = l.length, w = 660 / n; l.forEach((t, i) => { const x = (i - (n - 1) / 2) * w, a = ctx.world.spawn({ x, y: 120, image: 'noren', size: { width: w - 5, height: 178 }, layer: 5 }), b = write(ctx, x, 124, t, lang === 'zh' ? 84 : lang === 'ja' ? 74 : 62, C.cream, 6, { font: 'title', room: w - 26 }); for (const v of [a, b]) { v.alpha = 0; ctx.time.after(0.08 * i, () => { void v.tween({ alpha: 1 }, 0.3); }); } });
  for (const x of [-378, 378]) ctx.world.spawn({ x, y: 120, image: 'lantern', size: { width: 80, height: 120 }, layer: 6 }); if (s.decor.includes(2)) { need(ctx, ['decor-2']); ctx.world.spawn({ x: 0, y: 240, image: 'decor-2', size: { width: 190, height: 60 }, layer: 7 }); }
  const im = 'who-' + WHO[(s.day * 3 + 7) % 10]; need(ctx, [im]); ctx.world.spawn({ x: 428, y: -152, image: im, size: { width: 150, height: 190 }, layer: 4 }); menu(ctx); ctx.audio.music('afternoon', { volume: 0.32 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx); const under = p.text(0, -6, say(T.under, lang), 22, C.ink, { width: 520 }); p.panel(0, -6, 560, under.height + 24, 'paper', -1);
  p.button(0, -98, 330, 84, `${say(T.start, lang)}`, () => (s.day < DAYS ? go(ctx) : ctx.goto('book')), 'main', 34); if (s.day < DAYS) p.text(0, -158, say(T.day, lang, s.day + 1), 22, C.cream, { outline: { color: C.ink, width: 6 } });
  const l: [string, () => void][] = [[say(T.book, lang), () => ctx.goto('book')], [say(T.store, lang), () => shop(ctx, () => menu(ctx))], [say(T.help, lang), () => help(ctx, () => menu(ctx))]]; if (s.slots.filter((v) => v >= 0).length >= 8) l.splice(2, 0, [say(T.friend, lang), () => friend(ctx)]); const w = 700 / l.length;
  l.forEach(([t, fn], i) => p.button((i - (l.length - 1) / 2) * w, -222, w - 12, 60, t, fn, 'side', 22));
}
/** Opens the day; after a long pause the shelves are gone through first. */
function go(ctx: Ctx): void {
  const have = s.slots.filter((v) => v >= 0); if (s.day && s.time && Date.now() - s.time > 20 * 3600e3 && !s.count.length) s.count = have.sort((a, b) => (s.last[a] ?? 0) - (s.last[b] ?? 0)).slice(0, 12); s.time = Date.now();
  if (s.backs[0]?.day !== s.day) s.backs = [{ day: s.day, slots: [...s.slots] }, ...s.backs].slice(0, 3); store(ctx, s); ctx.goto('play', { kind: 'day', n: s.day });
}

// ───────── The ledger ─────────
function ledger(ctx: Ctx, p: Sheet): void { p.shade(0.5); p.image(0, 0, 'page', 940, 522, -3); }
function book(ctx: Ctx): void { s = load(ctx); dress(ctx); play = null; need(ctx, ['shop']); ctx.world.spawn({ x: 0, y: 0, image: 'shop', size: { width: 1280, height: 600 }, layer: LAYER.back }); calendar(ctx); ctx.audio.music('afternoon', { volume: 0.3 }); }
function calendar(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx); ledger(ctx, p); p.text(-424, 200, say(T.book, lang), 32, C.red, { font: 'title', align: 'left', room: 260 }); p.image(210, 200, 'seal', 42); p.text(238, 200, `${s.seals.length} / 20`, 25, C.ink, { font: 'num', align: 'left' });
  for (let n = 0; n < DAYS; n++) { const side = n < 10 ? -1 : 1, k = n % 10, x = side * 223 + ((k % 5) - 2) * 82, y = 112 - Math.floor(k / 5) * 100, on = n <= s.day, now = n === s.day, a = p.image(x, y, now ? 'sheet-now' : on ? 'sheet' : 'sheet-off', 86, 84, -1); p.text(x, y - 6, String(n + 1), 32, on ? C.ink : '#a08a6a', { font: 'num' }); if (s.seals.includes(n)) p.image(x + 25, y - 25, 'seal', 36, 36, 1); if (on) { p.key(x, y, 80, 80, () => (now ? go(ctx) : ctx.goto('play', { kind: 'old', n })), a); if (now) p.first(p.count - 1); } }
  const d = Math.min(s.day, 19); p.text(-223, -84, `${say(T.day, lang, d + 1)}   ${say(T.plan, lang, VISITS[d], GOALS[d])}`, 22, C.soft, { room: 380 }); if (s.day >= DAYS) p.text(223, -84, say(T.over, lang), 21, C.red, { width: 390 });
  p.key(-404, -190, 66, 66, () => ctx.goto('title'), p.image(-404, -190, 'b-back', 68)); p.back = () => ctx.goto('title'); p.button(-200, -190, 280, 64, say(T.store, lang), () => shop(ctx, () => calendar(ctx)), 'side', 23); if (s.day >= DAYS) p.button(223, -190, 280, 64, say(T.move, lang), () => move(ctx), 'main', 25); else p.button(223, -190, 280, 64, say(T.start, lang), () => go(ctx), 'main', 26);
}
function move(ctx: Ctx): void { const p = open(ctx), lang = langOf(ctx); p.shade(); p.panel(0, 0, 560, 380); need(ctx, ['it-box']); p.image(0, 112, 'it-box', 116); p.text(0, 30, say(T.move, lang), 32, C.red, { font: 'title' }); p.text(0, -44, say(T.moveHow, lang), 21, C.ink, { width: 500 }); p.button(-134, -136, 240, 62, say(T.close, lang), () => calendar(ctx), 'side', 23); p.button(134, -136, 240, 62, say(T.moveGo, lang), () => { Object.assign(s, { day: 0, slots: s.slots.map(() => -1), tags: [], count: [], backs: [], last: [], moves: s.moves + 1, swaps: 3 }); store(ctx, s); ctx.platform.event('move', { time: s.moves }); go(ctx); }, 'main', 24); p.back = () => calendar(ctx); }
function shop(ctx: Ctx, close: () => void): void {
  const p = open(ctx), lang = langOf(ctx); ledger(ctx, p); p.text(-424, 206, say(T.store, lang), 29, C.red, { font: 'title', align: 'left', room: 280 }); p.image(-70, 206, 'coin', 38); p.text(-44, 206, String(s.coins), 25, C.ink, { font: 'num', align: 'left', room: 40 });
  const buy = (price: number, x: number, y: number, own: boolean, fn: () => void): void => { if (own) p.text(x, y, say(T.have, lang), 21, C.green); else if (s.coins >= price) p.button(x, y, 100, 48, String(price), () => { s.coins -= price; fn(); store(ctx, s); ctx.audio.play('buy', { volume: 0.6 }); shop(ctx, close); }, 'main', 23); else { p.text(x, y + 12, String(price), 24, C.ink, { font: 'num' }); p.text(x, y - 13, say(T.poor, lang, price - s.coins), 18, C.soft, { room: 100 }); } };
  TOOLS.forEach((t, i) => { const side = i < 4 ? -1 : 1, y = 142 - (i < 4 ? i : i - 4) * 88, x = side * 223, own = s.own.includes(t); p.image(x - 166, y, PIC[t], 78, 68); p.text(x - 122, y + 18, say(HELP[t][0], lang), 22, C.ink, { align: 'left', room: 206 }); p.text(x - 16, y - 17, say(HELP[t][1], lang), 18, C.soft, { width: 212, align: 'left' }); buy(PRICES[t], x + 150, y, own, () => { s.own.push(t); if (t === 'label') s.labelNote = true; ctx.platform.event('buy', { what: t }); }); });
  DECOR.forEach((d, i) => { const x = 90 + i * 134, y = -52, own = s.decor.includes(i); p.image(x, y, 'decor-' + i, [104, 48, 104][i], [21, 59, 33][i]); p.text(x, y - 44, say(d, lang), 18, C.ink, { room: 126 }); buy(80, x, y - 82, own, () => { s.decor.push(i); }); });
  p.button(-223, -206, 200, 52, say(T.close, lang), close, 'side', 22); p.back = close;
}
function friend(ctx: Ctx): void { const p = open(ctx), lang = langOf(ctx); p.shade(); p.panel(0, 0, 560, 360); need(ctx, ['who-twins-glad']); p.image(0, 104, 'who-twins-glad', 120, 151); p.text(0, 12, say(T.friend, lang), 30, C.red, { font: 'title', room: 500 }); p.text(0, -54, say(T.friendHow, lang), 21, C.ink, { width: 500 }); p.button(-134, -130, 240, 60, say(T.close, lang), () => menu(ctx), 'side', 23); p.button(134, -130, 240, 60, say(T.start, lang), () => ctx.goto('play', { kind: 'friend' }), 'main', 24); p.back = () => menu(ctx); }
function help(ctx: Ctx, close: () => void): void {
  const p = open(ctx), lang = langOf(ctx), d = ctx.input.device; ledger(ctx, p); p.text(-223, 196, say(T.help, lang), 32, C.red, { font: 'title', room: 380 }); need(ctx, ['face-3', 'it-bell', 'who-post', 'stick', 'burn', 'coin', 'sheet-now', 'hole', 'lip']);
  p.image(-376, 96, 'hole', 84, 86); p.image(-376, 60, 'lip', 86, 28, 2); p.image(-376, 102, 'it-bell', 72, 72, 1); p.image(-376, -66, 'who-post', 96, 121); p.image(74, 114, 'coin', 70); p.image(74, 60, 'stick', 88, 9); p.image(116, 60, 'burn', 30, 30, 1); p.image(74, -56, 'sheet-now', 86, 84);
  [T.h1, T.h2, T.h3, T.h4].forEach((l, i) => p.text(i < 2 ? -188 : 268, 88 - (i % 2) * 150, say(l, lang), 21, C.ink, { width: 280, align: 'left' })); p.text(222, -146, say(d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys, lang), 18, C.soft, { width: 390 }); p.button(222, -200, 220, 56, say(T.yes, lang), close, 'main', 23); p.back = close;
}

// ───────── Over a day ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
/** A wooden plate hangs on the door. */
function pause(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true); p.shade(0.65); p.panel(0, 0, 440, 470, 'wood'); p.panel(-120, 256, 4, 60, 'rule'); p.panel(120, 256, 4, 60, 'rule'); p.text(0, 172, say(T.paused, lang), 38, C.cream, { font: 'title', room: 390 }); p.button(0, 86, 330, 72, say(T.resume, lang), () => shut(ctx), 'main', 28); p.back = () => shut(ctx); p.button(0, 4, 330, 60, say(T.help, lang), () => help(ctx, () => pause(ctx)), 'side', 23);
  if (m.kind === 'day' || m.kind === 'old') p.button(0, -70, 330, 60, say(T.redo, lang), () => { play!.home(); if (m.kind === 'day') fresh(); store(ctx, s); ctx.goto('play', m); }, 'side', 22); p.button(0, -144, 330, 60, say(T.title, lang), () => { play!.home(); ctx.goto('title'); }, 'side', 23);
}
/** Takes the goods of today out again. */
function fresh(): void { const from = s.day ? STOCK[s.day - 1] : 0; s.slots = s.slots.map((v) => (v >= from && v < STOCK[Math.min(19, s.day)] ? -1 : v)); s.tags = s.tags.filter((i) => s.slots[i] >= 0); }
function result(ctx: Ctx, e: End): void {
  const m = play!.mode, lang = langOf(ctx), p = open(ctx); ctx.platform.mayLeave(true); play!.home(); ledger(ctx, p);
  if (m.kind === 'friend') { s.friend = s.friend ? Math.min(s.friend, e.opened) : e.opened; store(ctx, s); ctx.platform.event('level_pass', { kind: 'friend', opened: e.opened }); need(ctx, ['who-twins-glad']); p.image(-223, 90, 'who-twins-glad', 170, 214); p.text(-223, -60, say(e.opened <= 22 ? T.friendGood : T.friendBad, lang), 24, C.ink, { font: 'title', width: 380 }); p.text(223, 110, String(e.opened), 96, C.red, { font: 'num' }); p.text(223, 20, say(T.friendGot, lang, e.opened), 23, C.ink, { width: 380 }); p.text(223, -50, say(T.best, lang, s.friend), 21, C.soft); p.button(-223, -180, 260, 64, say(T.title, lang), () => ctx.goto('title'), 'side'); p.button(223, -180, 260, 64, say(T.friend, lang), () => ctx.goto('play', m), 'main', 23); p.back = () => ctx.goto('title'); p.first(1); return; }
  const day = m.kind === 'day', n = play!.day, pay = day ? wage(n, e.ok) : 0; s.coins += pay; if (e.clean && e.ok && !s.seals.includes(n)) s.seals.push(n); let who: Who | null = null, k = 0;
  if (e.ok && day) { const l = visits(n, s.moves).map((v) => v.who); who = n === 19 && (s.told.keeper ?? 0) < 3 ? 'keeper' : ([...new Set([...l.slice(n % 3), ...l, ...WHO])].sort((a, b) => (s.told[a] ?? 0) - (s.told[b] ?? 0)).find((w) => (s.told[w] ?? 0) < 3 && (w !== 'keeper' || n > 5 || (s.told.keeper ?? 0) < 1)) ?? null); if (who) { k = s.told[who] ?? 0; s.told[who] = k + 1; } s.day++; s.swaps = 3; }
  else if (day) fresh(); s.time = Date.now(); store(ctx, s); ctx.platform.event(e.ok ? 'level_pass' : 'level_fail', { kind: m.kind, day: n + 1, coins: e.got, once: e.once, all: e.all });
  p.text(-223, 196, say(T.day, lang, n + 1), 32, C.red, { font: 'title' }); p.image(-342, 118, 'coin', 58); p.text(-206, 118, `${e.got} / ${e.goal}`, 52, e.ok ? C.ink : C.soft, { font: 'num', room: 210 }); p.text(-223, 52, say(e.ok ? T.good : T.bad, lang), 23, C.ink, { width: 380 });
  p.text(-398, -22, say(T.once, lang), 21, C.soft, { align: 'left' }); p.text(-104, -22, say(T.of, lang, e.once, e.all), 21, C.ink, { room: 160 }); if (day) { p.text(-398, -64, say(T.wage, lang), 21, C.soft, { align: 'left' }); p.text(-104, -64, '+' + pay, 24, C.ink, { font: 'num' }); } if (e.clean && e.ok) { p.image(-368, -112, 'seal', 44); p.text(-334, -112, say(T.clean, lang), 21, C.red, { align: 'left', room: 270 }); }
  if (who) { const im = 'who-' + who + (k === 2 ? '-glad' : ''); need(ctx, [im]); p.image(223, 122, im, 142, 179); p.text(223, 14, say(NAME[who], lang), 24, C.blue, { font: 'title' }); p.text(223, -54, say(TALE[who][k], lang), 23, C.ink, { width: 370 }); } else { const g = GOODS[visits(n, s.moves)[0].want[0]]; p.image(223, 80, 'it-' + g.id, 150); p.text(223, -30, g.say[lang][0], 25, C.soft, { font: 'title' }); }
  if (day && s.day > 0 && s.day < DAYS) p.button(-318, -190, 196, 62, say(T.night, lang), () => ctx.goto('play', { kind: 'night' }), 'side', 22); else p.button(-318, -190, 196, 62, say(day && s.day >= DAYS ? T.title : T.book, lang), () => ctx.goto(day && s.day >= DAYS ? 'title' : 'book'), 'side', 22); p.button(-118, -190, 188, 62, say(T.store, lang), () => shop(ctx, () => after(ctx, m, e.ok)), 'side', 20);
  p.button(223, -190, 300, 68, say(e.ok && day ? (s.day < DAYS ? T.next : T.book) : T.again, lang), () => onward(ctx, m, e.ok), 'main', 25); p.first(2); p.back = () => ctx.goto('book'); ctx.audio.play(e.ok ? 'won' : 'lost', { volume: 0.55 }); if (e.clean && e.ok) ctx.time.after(0.9, () => ctx.audio.play('stamp', { volume: 0.6 }));
}
function onward(ctx: Ctx, m: Mode, ok: boolean): void { void ctx.platform.ads.break().then(() => { if (m.kind === 'old') ctx.goto('play', m); else if (ok && s.day >= DAYS) ctx.goto('book'); else go(ctx); }); }
/** The way on after a look at the shop page. */
function after(ctx: Ctx, m: Mode, ok: boolean): void { if (m.kind === 'day' && ok && s.day >= DAYS) ctx.goto('book'); else if (m.kind === 'old') ctx.goto('book'); else onward(ctx, m, ok); }

const SFX = [...[0, 1, 2, 3, 4, 5].map((k) => 'open' + k), 'shut', 'put', 'yes', 'no', 'door', 'coin', 'heel', 'tap', 'won', 'lost', 'buy', 'stamp'];
export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {
    images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { afternoon: 'sfx/afternoon.wav', rain: 'sfx/rain.wav' },
    fonts: { num: 'fonts/num.ttf', title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B, Y.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    next: { kind: 'button', label: 'Next', keys: ['Tab', 'KeyX'] },
    undo: { kind: 'button', label: 'Back', keys: ['Backspace', 'KeyZ'] },
    swap: { kind: 'button', label: 'Swap', keys: ['KeyC'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    book: { controls: 'none', enter(ctx) { ctx.platform.mayLeave(true); book(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) { s = load(ctx); dress(ctx); sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); const m = (data ?? { kind: 'day', n: Math.min(s.day, 19) }) as Mode; if (m.kind !== 'night') ctx.platform.event('start', { kind: m.kind, day: s.day + 1 }); play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (e) => result(ctx, e), done: () => go(ctx) }); ctx.audio.music(play.day % 5 === 3 ? 'rain' : 'afternoon', { volume: 0.24 }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
  },
});
