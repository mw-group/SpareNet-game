// Clothesline Yard: the title on its lines, the twenty lanes as washing, the stall, the cards, and the way between them.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { C, PICTURES, need } from './art';
import { Play, Row, type Mode } from './play';
import { LAYER, Sheet, dress, load, store, write, type Store } from './ui';
import { FOLK, GOODS, LANES, PRICES, pay, type Day } from './yard';
import { GOOD, LANE, NAME, T, TALK, TITLE, langOf, say } from './words';

let sheet: Sheet | null = null, play: Play | null = null, s: Store, line: Row | null = null, clock = 0;
const open = (ctx: Ctx): Sheet => { sheet?.kill(); return (sheet = new Sheet(ctx)); };
const wall = (ctx: Ctx, n: number): void => { need(ctx, ['yard-' + n]); ctx.world.spawn({ x: 0, y: 0, image: 'yard-' + n, size: { width: 600, height: 1000 }, layer: LAYER.back }); };
const hour = (): number => Math.min(4, Math.floor(Math.min(s.at, 19) / 4));
const SOFT = '#56608a';

// ───────── The title ─────────
function title(ctx: Ctx): void {
  s = load(ctx); dress(ctx); play = null; clock = 0; const lang = langOf(ctx); wall(ctx, hour()); need(ctx, ['rope', 'peg', 'sill', 'cat', ...[0, 1, 2, 3, 4].map((i) => 'cloth-' + i)]);
  const rows = TITLE[lang], zh = lang === 'zh', gap = zh ? 160 : lang === 'ja' ? 142 : 122, k = zh ? 1.42 : lang === 'ja' ? 1.06 : 0.76; let count = 0;
  rows.forEach((row, r) => {
    const y = zh ? 390 : 432 - r * gap, letters = [...row], w = Math.min(112 * k + 4, 512 / letters.length);
    ctx.world.spawn({ x: 0, y, image: 'rope', size: { width: 560, height: 15 }, layer: 2 + r * 4 });
    letters.forEach((c, i) => {
      const x = (i - (letters.length - 1) / 2) * w, n = count++ % 5, all = [ctx.world.spawn({ x, y: y - 58 * k, image: 'cloth-' + n, size: { width: 112 * k, height: 132 * k }, layer: 3 + r * 4 }), write(ctx, x, y - 60 * k, c, 74 * k, n === 2 || n === 4 ? C.ink : '#ffffff', 4 + r * 4, { font: 'title' }), ctx.world.spawn({ x: x - 38 * k, y: y - 2, image: 'peg', size: { width: 20, height: 34 }, layer: 5 + r * 4 }), ctx.world.spawn({ x: x + 38 * k, y: y - 2, image: 'peg', size: { width: 20, height: 34 }, layer: 5 + r * 4 })];
      for (const a of all) { const to = a.y; a.y = to + 30; a.alpha = 0; ctx.time.after(0.06 * count, () => { void a.tween({ y: to, alpha: 1 }, 0.25, 'back'); }); }
    });
  });
  line = new Row(ctx, lang === 'en' ? 66 : zh ? 130 : 118, 0.98, [4, 1, 6, 3, 8, 2, 7, 5, 1, 0], Array<boolean>(10).fill(false)); line.quick = 3;
  // What the neighbours gave stands on the sill.
  ctx.world.spawn({ x: 0, y: -446, image: 'sill', size: { width: 560, height: 74 }, layer: LAYER.hud }); const got = Math.floor(s.at / 2);
  for (let i = 0; i < got; i++) { need(ctx, ['gift-' + FOLK[i]]); ctx.world.spawn({ x: -244 + i * 50, y: -396 + (i % 2) * 3, image: 'gift-' + FOLK[i], size: { width: 58, height: 64 }, layer: LAYER.hud + 1 }); }
  if (got < 8) ctx.world.spawn({ x: 180, y: -394, image: 'cat', size: { width: 130, height: 80 }, layer: LAYER.hud + 1 });
  menu(ctx); ctx.audio.music('morning', { volume: 0.34 });
}
function menu(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx);
  const under = p.text(0, -56, say(T.under, lang), 21, C.ink); p.panel(0, -56, under.width + 36, under.height + 20, 'quiet', -1);
  p.button(0, -146, 330, 78, say(T.start, lang), () => (s.at < 20 ? ctx.goto('play', { kind: 'lane', n: s.at }) : ctx.goto('lanes')), 'main', 32);
  const l: [string, () => void, string][] = [[say(T.lanes, lang), () => ctx.goto('lanes'), 'side'], [say(T.today, lang), () => today(ctx), 'side'], [say(T.slow, lang), () => ctx.goto('play', { kind: 'slow' }), 'quiet'], [say(T.help, lang), () => help(ctx, () => menu(ctx)), 'quiet']];
  l.forEach(([t, fn, st], i) => p.button(i % 2 ? 128 : -128, -232 - Math.floor(i / 2) * 72, 244, 58, t, fn, st, 22));
}

// ───────── The lanes: four pieces of washing on each of five lines ─────────
function lanes(ctx: Ctx): void {
  s = load(ctx); dress(ctx); play = null; line = null; wall(ctx, hour()); need(ctx, ['rope', 'peg', 'flower', 'flower-none', 'coin', 'b-back', 'cat']); board(ctx); ctx.audio.music('morning', { volume: 0.32 });
}
function board(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), now = Math.min(s.at, 19);
  p.panel(0, 430, 512, 74, 'quiet', -1); p.text(-236, 431, say(T.lanes, lang), 28, C.ink, { align: 'left', font: 'title', room: 300 }); p.image(150, 432, 'coin', 46); p.text(176, 431, String(s.coins), 27, C.ink, { align: 'left' });
  LANES.forEach((l, n) => {
    const r = Math.floor(n / 4), c = n % 4, y = 356 - r * 134, x = -189 + c * 126, on = n <= s.at, im = on ? `wear-${(n * 3 + r) % 4}-${(n + r) % 5}` : `wear-${(n * 3 + r) % 4}-off`; need(ctx, [im]);
    if (!c) p.image(0, y, 'rope', 560, 15, -5);
    const a = p.image(x, y - 46, im, n === now ? 124 : 108, n === now ? 119 : 104, -3); if (on) p.image(x, y - 1, 'peg', 20, 34, -2);
    p.text(x, y - 50, String(n + 1), n === now ? 38 : 30, on ? '#ffffff' : SOFT, { font: 'title', ...(on ? { outline: { color: C.ink, width: 7 } } : {}) });
    if (s.best[n] !== undefined) { p.image(x + 34, y - 82, s.flowers.includes(n) ? 'flower' : 'flower-none', 40, 40, 1); }
    if (on) { p.key(x, y - 48, 116, 116, () => ctx.goto('play', { kind: 'lane', n }), a); if (n === now) p.first(p.count - 1); }
    void l;
  });
  p.panel(0, -338, 512, 66, 'blue', -1); p.text(0, -338, `${now + 1}  ${say(LANE[now], lang)}`, 25, C.ink, { room: 480 });
  p.key(-226, -424, 66, 66, () => ctx.goto('title'), p.image(-226, -424, 'b-back', 76)); p.back = () => ctx.goto('title');
  p.button(-62, -424, 218, 64, say(T.stall, lang), () => stall(ctx, () => board(ctx)), 'side', 23); p.button(162, -424, 200, 64, say(T.today, lang), () => today(ctx, () => board(ctx)), 'quiet', 21);
  if (s.at >= 20 && !s.seen.over) { s.seen.over = true; store(ctx, s); const q = open(ctx); q.shade(); q.panel(0, 40, 460, 430); need(ctx, FOLK.map((f) => 'gift-' + f)); FOLK.forEach((f, i) => q.image(-176 + (i % 5) * 88, 172 - Math.floor(i / 5) * 86, 'gift-' + f, 72, 79)); q.text(0, 6, say(T.over, lang), 27, C.ink, { font: 'title', width: 400 }); q.text(0, -66, say(T.overHow, lang), 20, SOFT, { width: 400 }); q.button(0, -132, 220, 60, say(T.close, lang), () => board(ctx), 'main'); q.back = () => board(ctx); }
}
function stall(ctx: Ctx, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx); p.shade(); p.panel(0, 0, 516, 800); need(ctx, ['coin', 'bright', 'rope', ...GOODS.filter((g) => g !== 'basket')]);
  p.text(-224, 352, say(T.stall, lang), 32, C.ink, { align: 'left', font: 'title', room: 300 }); p.image(150, 353, 'coin', 46); p.text(176, 352, String(s.coins), 27, C.ink, { align: 'left' });
  GOODS.forEach((g, i) => {
    const y = 248 - i * 126, own = s.own.includes(g), price = PRICES[g]; if (i) p.panel(0, y + 63, 470, 3, 'strip'); p.image(-194, y, g === 'basket' ? 'bright' : g, 92);
    p.text(-134, y + 32, say(GOOD[g][0], lang), 24, C.ink, { align: 'left' }); p.text(-14, y - 16, say(GOOD[g][1], lang), 18, SOFT, { width: 244, align: 'left' });
    if (own) p.text(178, y, say(T.have, lang), 24, C.green);
    else { p.image(150, y + 32, 'coin', 34); p.text(170, y + 32, String(price), 24, C.ink, { align: 'left' }); if (s.coins >= price) p.button(178, y - 18, 124, 52, say(T.buy, lang), () => { s.coins -= price; s.own.push(g); store(ctx, s); ctx.audio.play('coin', { volume: 0.7 }); ctx.platform.event('buy', { what: g }); stall(ctx, back); }, 'main', 21); else p.text(178, y - 18, say(T.poor, lang, price - s.coins), 20, '#c0392f', { room: 120 }); }
  });
  p.button(0, -352, 220, 58, say(T.close, lang), back, 'quiet'); p.back = back;
}
function help(ctx: Ctx, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx), d = ctx.input.device; p.shade(); p.panel(0, 10, 510, 800); need(ctx, ['pulley', 'sock-1-down', 'sock-1-up', 'pop', 'hand']);
  p.text(0, 362, say(T.help, lang), 34, C.ink, { font: 'title' });
  p.image(-186, 250, 'pulley', 92); p.image(-208, 100, 'sock-1-down', 66, 80); p.image(-166, 82, 'sock-1-up', 66, 80); p.image(-186, -60, 'pop', 116); p.text(-186, -60, '+90', 27, C.ink, { font: 'title' }); p.image(-186, -206, 'hand', 78, 89);
  [T.h1, T.h2, T.h3, d === 'touch' ? T.touch : d === 'pad' ? T.pad : T.keys].forEach((l, i) => p.text(52, 250 - i * 152, say(l, lang), i === 3 && d !== 'touch' ? 18 : 21, C.ink, { width: 356, align: 'left' }));
  p.button(0, -328, 220, 60, say(T.yes, lang), back, 'main'); p.back = back;
}
const dayName = (): string => { const d = new Date(); return `${d.getFullYear()}-${('0' + (d.getMonth() + 1)).slice(-2)}-${('0' + d.getDate()).slice(-2)}`; };
function today(ctx: Ctx, back: () => void = () => menu(ctx)): void {
  const p = open(ctx), lang = langOf(ctx), day = dayName(), who = FOLK[[...day].reduce((v, c) => v * 7 + c.charCodeAt(0), 3) % 10], b = s.days[day]; p.shade(); p.panel(0, 20, 470, 560); need(ctx, ['who-' + who]);
  p.image(0, 200, 'who-' + who, 144); p.text(0, 104, say(NAME[who], lang), 27, C.ink, { font: 'title' }); p.text(0, 62, day, 21, SOFT); p.text(0, -14, say(T.day, lang), 21, C.ink, { width: 400 });
  if (b !== undefined) p.text(0, -86, say(T.record, lang, b), 25, C.red);
  p.button(0, -146, 260, 68, say(T.start, lang), () => ctx.goto('play', { kind: 'day', day }), 'main', 27); p.button(0, -220, 200, 50, say(T.close, lang), back, 'quiet', 21); p.back = back;
}

// ───────── Over a washing day ─────────
function shut(ctx: Ctx): void { sheet?.kill(); sheet = null; ctx.platform.mayLeave(false); }
function pause(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), m = play!.mode; ctx.platform.mayLeave(true); p.shade(); p.panel(0, 20, 420, 520);
  p.text(0, 226, say(T.paused, lang), 34, C.ink, { font: 'title', room: 370 }); if (m.kind === 'lane') p.text(0, 176, `${m.n + 1}  ${say(LANE[m.n], lang)}`, 21, SOFT, { room: 370 });
  p.button(0, 108, 310, 70, say(T.resume, lang), () => shut(ctx), 'main', 27); p.back = () => shut(ctx);
  p.button(0, 24, 310, 60, say(T.help, lang), () => help(ctx, () => pause(ctx)), 'side', 23);
  if (m.kind === 'slow') p.button(0, -54, 310, 60, say(T.done, lang), () => ctx.goto('title'), 'quiet', 22);
  else { p.button(0, -54, 310, 60, say(T.quit, lang), () => { s.day = null; store(ctx, s); ctx.goto('play', m); }, 'quiet', 22); p.button(0, -132, 310, 60, m.kind === 'lane' ? say(T.map, lang) : say(T.title, lang), () => ctx.goto(m.kind === 'lane' ? 'lanes' : 'title'), 'quiet', 22); }
}
/** A washing tag on a string. */
function result(ctx: Ctx, d: Day): void {
  const m = play!.mode, lang = langOf(ctx), who = play!.who, lane = play!.lane; s.day = null; const n = m.kind === 'lane' ? m.n : -1, ok = d.pairs >= lane.goal, avg = Math.round(d.score / d.pulled), first = n >= 0 && n === s.at && ok, coins = n >= 0 ? pay(n, ok) : 0;
  let flower = false;
  if (n >= 0) { s.coins += coins; if (ok) { s.best[n] = Math.max(s.best[n] ?? 0, d.pairs); if (avg >= lane.fine) { flower = true; if (!s.flowers.includes(n)) s.flowers.push(n); } if (first) s.at++; } }
  else if (m.kind === 'day') { const was = s.days[m.day]; if (was === undefined || d.pairs > was) s.days[m.day] = d.pairs; for (const k of Object.keys(s.days).sort().slice(0, -30)) delete s.days[k]; if (m.day === dayName()) ctx.platform.rank.submit(d.pairs, 'day'); }
  store(ctx, s); ctx.platform.event(ok ? 'level_pass' : 'level_fail', { kind: m.kind, lane: n + 1, pairs: d.pairs, average: avg, most: d.most });
  const gift = first && n % 2 === 1, p = open(ctx), H = gift ? 700 : 600, top = H / 2 - 10; ctx.platform.mayLeave(true); need(ctx, ['pulley', 'coin', 'flower', 'flower-none', `who-${who}-glad`, 'gift-' + who]);
  p.shade(0.45); p.panel(0, top + 100, 6, 200, 'strip', -1); p.panel(0, -10, 470, H); p.image(0, top - 22, 'pulley', 44);
  p.image(-156, top - 104, `who-${who}${ok ? '-glad' : ''}`, 116); p.text(68, top - 82, say(ok ? T.won : T.lost, lang), 26, C.ink, { font: 'title', width: 300 }); p.text(68, top - 146, say(TALK[who][ok ? 2 : 0], lang), 19, SOFT, { width: 300 });
  p.text(0, top - 226, lane.goal ? `${d.pairs} / ${lane.goal}` : say(T.pairs, lang, d.pairs), 60, ok ? C.red : SOFT, { font: 'title', room: 420 });
  const y = top - 300; p.text(-196, y, say(T.most, lang), 21, SOFT, { align: 'left' }); p.text(170, y, say(d.most === 1 ? T.pair : T.pairs, lang, d.most), 24, C.ink, { room: 120 }); p.text(-196, y - 42, say(T.points, lang), 21, SOFT, { align: 'left' }); p.text(170, y - 42, String(avg), 24, C.ink);
  if (n >= 0) { p.image(-176, y - 94, flower ? 'flower' : 'flower-none', 50); p.text(-138, y - 94, say(flower ? T.flower : T.forFlower, lang, lane.fine), 20, flower ? C.red : SOFT, { align: 'left', room: 214 }); p.image(120, y - 94, 'coin', 40); p.text(142, y - 94, '+' + coins, 24, C.ink, { align: 'left' }); } else if (m.kind === 'day') p.text(0, y - 94, say(T.record, lang, s.days[m.day]), 23, C.red);
  if (gift) { p.panel(0, y - 176, 420, 92, 'blue'); p.image(-150, y - 172, 'gift-' + who, 82, 90); p.text(52, y - 176, say(T.gift, lang, say(NAME[who], lang)), 21, C.ink, { width: 270 }); }
  const by = -10 - H / 2 + 56, back = (): void => ctx.goto(n >= 0 ? 'lanes' : 'title');
  p.button(-114, by, 206, 66, say(n >= 0 ? T.map : T.title, lang), back, 'quiet', 23); p.back = back;
  if (first && s.at < 20) p.button(114, by, 206, 66, say(T.next, lang), () => { void ctx.platform.ads.break().then(() => ctx.goto('play', { kind: 'lane', n: s.at })); }, 'main', 25); else p.button(114, by, 206, 66, say(T.again, lang), () => { void ctx.platform.ads.break().then(() => ctx.goto('play', m)); }, 'main', 25); p.first(1);
  ctx.audio.play(ok ? 'won' : 'lost', { volume: 0.7 }); if (flower) ctx.time.after(0.9, () => ctx.audio.play('flower', { volume: 0.5 })); if (gift) ctx.time.after(1.4, () => ctx.audio.play('gift', { volume: 0.5 }));
}

const SFX = [...[1, 2, 3, 4, 5].map((k) => 'click' + k), 'clap', ...Array.from({ length: 12 }, (_, i) => 'pair' + i), 'air', 'gust', 'drip', 'clip', 'flip', 'tap', 'won', 'lost', 'coin', 'gift', 'flower'];
export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: {
    images: PICTURES, sounds: Object.fromEntries(SFX.map((n) => [n, `sfx/${n}.wav`])), music: { morning: 'sfx/morning.wav' },
    fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' } },
  },
  // In this order a gamepad has them on A, X, B, Y.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'arrows' },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter', 'NumpadEnter'] },
    one: { kind: 'button', label: '1', keys: ['Digit1', 'KeyQ'] },
    undo: { kind: 'button', label: 'Back', keys: ['Backspace', 'KeyZ'] },
    two: { kind: 'button', label: '2', keys: ['Digit2', 'KeyE'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter(ctx) { title(ctx); }, update(_ctx, dt) { dt = Math.min(dt, 0.1); clock += dt; if (line) { line.update(dt); if (clock > 2.6) { clock = 0; line.shift(1); line.goal = 0; } else if (clock > 1.2) line.goal = 1; } sheet?.update(dt); } },
    lanes: { controls: 'none', enter(ctx) { ctx.platform.mayLeave(true); lanes(ctx); }, update(_ctx, dt) { sheet?.update(dt); } },
    play: {
      controls: 'none',
      enter(ctx, data) { s = load(ctx); dress(ctx); sheet?.kill(); sheet = null; line = null; const m = (data ?? { kind: 'lane', n: Math.min(s.at, 19) }) as Mode; play = new Play(ctx, s, m, { pause: () => pause(ctx), end: (d) => result(ctx, d) }); },
      update(_ctx, dt) { dt = Math.min(dt, 0.1); const was = !sheet; if (sheet) sheet.update(dt); play?.update(dt, was); },
    },
  },
});
