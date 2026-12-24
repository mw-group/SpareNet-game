// What lies around a morning: the shelf after closing, the evening with its shop, the bread book, the letters, the long table.
import type { Actor, Ctx } from '../../../engine/api/core';
import { JH, PAL, PEOPLE, dough, live, pic } from './art';
import { BRICKS, CHAPTERS, JARS, KINDS, breadOf, type Jar, type Kind, type Want } from './rules';
import { face } from './kitchen';
import { load, store, type Kept, type Shown } from './state';
import { Page } from './ui';
import { BREAD, CARDS, CHAPTER, ENDING, JAR, KIND, LETTERS, T, WANT, WANTHOW, WEATHER, langOf, say, type Lang } from './words';

export function backdrop(ctx: Ctx, table = true): void {
  ctx.world.spawn({ x: 0, y: 218, image: pic(ctx, 'sky'), layer: -60 }); ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'room'), layer: -40 });
  if (table) { const t = ctx.world.spawn({ x: 0, y: -430, image: pic(ctx, 'table'), layer: -30 }); t.scaleX = t.scaleY = 1.06; }
}
/** A jar that only stands there. */
export function still(ctx: Ctx, no: number, mem: Kind[], grown: number, x: number, y: number, s: number, layer: number): Actor[] {
  const at = (image: string, dy: number, l: number): Actor => { const a = ctx.world.spawn({ x, y: y + dy * s, image, layer: layer + l }); a.scaleX = a.scaleY = s; return a; };
  return [at(pic(ctx, 'jar.back'), JH / 2 - 8, 0), at(live(ctx, 'still.' + no, dough(mem, grown, no * 3 + 1)), JH / 2 - 7, 0.02), at(pic(ctx, 'jar.' + no), JH / 2 - 8, 0.04)];
}
const small = (p: Page, x: number, y: number, name: string, s: number): Actor => p.image(x, y, pic(p.ctx, name), s, 5);
function bits(p: Page, mem: Kind[], x: number, y: number, s = 0.8): void { for (let i = 0; i < 8; i++) { const k = mem[i - (8 - mem.length)]; const a = small(p, x + (i - 3.5) * 28 * s, y, k ? 'bit.' + k : 'bit.0', s); if (i === 0 && k) a.alpha = 0.55; } }

// ───────── After closing ─────────

export class Shelf {
  private t = 0; private n = 0; private last = false; private total: Actor; private sum = 0; readonly page: Page; private lang: Lang;
  constructor(private ctx: Ctx, private s: Shown, private next: () => void) {
    backdrop(ctx); const lang = (this.lang = langOf(ctx)), p = (this.page = new Page(ctx, 40));
    p.panel(0, 124, 680, 932); p.text(0, 540, say(T.close, lang), 46, PAL.brick, { font: 'title' }); p.text(0, 488, say(CHAPTER[s.chapter], lang), 28, '#8a6440');
    for (const y of [330, 160, -10]) p.keep(ctx.world.spawn({ x: 0, y: y - 52, layer: 41, shape: { kind: 'rect', width: 630, height: 12, color: '#c9945c', radius: 4 } }));
    this.total = p.text(0, -118, '0', 54, PAL.ink, { font: 'title' });
    if (!s.loaves.length) this.n = 0;
  }
  private put(i: number): void {
    const { ctx, s, page: p, lang } = this, l = s.loaves[i], per = Math.max(4, Math.ceil(s.loaves.length / 3)), row = Math.floor(i / per), in2 = Math.min(per, s.loaves.length - row * per), g = Math.min(150, 636 / per), x = ((i % per) - (in2 - 1) / 2) * g, y = 334 - row * 170, a = p.image(x, y + 60, pic(ctx, 'loaf.' + face(l)), Math.min(1.25, g / 120), 4);
    const best = s.best.includes(l); a.alpha = 0; void a.tween({ y: y - 14, alpha: best ? 1 : 0.62 }, 0.3, 'out'); ctx.audio.play('set', { volume: 0.5 });
    p.text(x, y - 74, String(l.score), 29, best ? PAL.ink : '#a89070'); p.text(x, y + 36, l.miss === 0 ? say(T.just, lang) : (l.miss > 0 ? '+' : '−') + Math.abs(l.miss), 24, l.miss === 0 ? PAL.brick : '#8a6440', { room: g - 6 });
    if (best) { this.sum += l.score; const need = CHAPTERS[s.chapter].need; this.total.setText(need ? say(T.total, lang, this.sum, need) : String(this.sum)); }
  }
  private word(): void {
    const { ctx, s, page: p, lang } = this, c = CHAPTERS[s.chapter]; this.last = true;
    const text = s.chapter === 12 ? (s.stamp ? T.cardDone : T.freeHow) : s.done ? T.done : s.missing === 'points' ? T.short : s.missing === 'seven' ? T.none7 : T.miss;
    const a = p.text(0, -212, say(text, lang, Math.max(1, c.need - s.total)), 30, s.done ? '#6a7a34' : PAL.brick, { wrap: 600 }); a.scaleX = a.scaleY = 0.9; void a.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'back');
    ctx.audio.play(s.done ? 'done' : 'soon', { volume: 0.8 });
    p.text(0, -290, say(T.sold, lang, s.earned, s.spent) + (s.gift ? '　' + say(T.gift, lang, s.gift) : ''), 26, PAL.ink, { room: 640 });
    s.fresh.slice(0, 3).forEach((b, i) => { small(p, -230 + i * 220, -388, 'loaf.' + b, 0.8); p.text(-230 + i * 220, -442, say(BREAD[b], lang), 25, PAL.ink, { room: 205, outline: { color: '#f8ebcf', width: 5 } }); });
    p.button(0, -544, 360, 84, say(T.next, lang), this.next, 'main', 36); p.awake(); if (ctx.input.device !== 'touch') p.point();
  }
  update(dt: number): void {
    this.t += dt; const fast = this.ctx.input.pointer.pressed || this.ctx.input.pressed('bake') || this.ctx.input.pressed('go');
    if (this.last) { this.page.update(dt); return; }
    if (fast) this.t = 9; while (this.n < this.s.loaves.length && (this.t > 0.4 + this.n * 0.34)) this.put(this.n++);
    if (this.n >= this.s.loaves.length && (this.t > 1 + this.n * 0.34)) this.word();
  }
}

// ───────── The evening ─────────

const jarCount = (k: Kept): number => k.jars.filter((j) => j.no !== 6).length;
export function evening(ctx: Ctx, open: (what: 'evening' | 'split' | 'book' | 'letters' | 'morning' | 'title', from?: number) => void, focus = -1): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 40).awake(), c = CHAPTERS[k.chapter], free = k.chapter === 12;
  // Coins and day.
  p.panel(0, 582, 690, 76, 'slip'); p.text(-320, 582, say(T.evening, lang), 34, PAL.brick, { font: 'title', align: 'left' }); p.text(60, 582, say(T.day, lang, k.day), 28, '#8a6440'); small(p, 210, 582, 'coin', 0.95); p.text(240, 582, String(k.coins), 34, PAL.ink, { align: 'left' });
  // Tomorrow.
  const tall = 262; p.panel(0, 400, 690, tall, 'card'); p.text(-315, 498, say(free ? T.free : T.order, lang), 26, '#8a6440', { align: 'left' }); p.text(-315, 452, say(CHAPTER[k.chapter], lang), 38, PAL.ink, { font: 'title', align: 'left', room: 420 });
  small(p, 292, 476, k.weather, 0.75); p.text(240, 476, say(WEATHER[k.weather], lang).split(/[：:]/)[0], 26, '#8a6440', { room: 120 }).x = 212;
  p.text(-315, 396, say(T.best, lang, c.best) + (c.need ? '　' + say(T.total, lang, '—', c.need).replace(/^.*?—[^0-9]*/, '') : '　' + say(T.record, lang, k.record)), 28, PAL.ink, { align: 'left', room: 620 });
  const wants: [Want | 'early', number][] = [...(Object.entries(c.wants ?? {}) as [Want, number][])]; if (c.early) wants.push(['early', c.early]);
  if (free) p.text(0, 332, say(T.freeHow, lang), 26, '#8a6440', { room: 640 });
  wants.forEach(([w, n], i) => { const x = -300 + i * 215; small(p, x, 334, w, 0.95); p.text(x + 28, 346, `${say(WANT[w], lang)} ×${n}`, 26, PAL.ink, { align: 'left', room: 150 }); if (w !== 'early') p.text(x + 28, 316, say(WANTHOW[w], lang), 24, '#8a6440', { align: 'left', room: 150 }); });
  if (!wants.length && !free) { const after = Object.keys(CHAPTERS[k.chapter + 1]?.wants ?? {}) as Want[]; if (after.length) p.text(-315, 334, say(T.after, lang) + after.map((w) => say(WANT[w], lang)).join(lang === 'en' ? ', ' : '、'), 26, '#8a6440', { align: 'left', room: 630 }); else if (k.fails > 2 && k.note) p.text(0, 334, say(T.note, lang, say(JAR[k.note.no], lang), k.note.miss), 26, PAL.brick, { room: 630 }); }
  else if (k.fails > 2 && k.note) p.text(0, 288, say(T.note, lang, say(JAR[k.note.no], lang), k.note.miss), 24, PAL.brick, { room: 640 });
  // Two things to buy.
  const n = jarCount(k), goods: { name: string; price: number; img: string; buy: () => void }[] = [];
  if (n < 6) goods.push({ name: say(T.jarFor, lang, say(JAR[n], lang)), price: JARS[n].price, img: 'jar.' + n, buy: () => { k.jars.push({ no: n, mem: ['w', 'w', 'w'] }); } });
  if (k.brick < 2 && k.chapter >= 2) goods.push({ name: say(k.brick ? T.b2 : T.b1, lang), price: BRICKS[k.brick + 1].price, img: 'oven', buy: () => { k.brick++; } });
  goods.forEach((g, i) => {
    const y = 178 - i * 148, can = k.coins >= g.price; p.panel(0, y, 690, 136, 'card'); small(p, -272, y, g.img, g.img === 'oven' ? 0.36 : 0.6);
    p.text(-208, y, g.name, 28, PAL.ink, { align: 'left', wrap: 300 }).x = -208 + 150; small(p, 128, y, 'coin', 0.8); p.text(152, y, String(g.price), 30, can ? PAL.ink : '#b09a7c', { align: 'left' });
    p.button(278, y, 112, 76, say(T.buy, lang), () => { if (load(ctx).coins < g.price) { ctx.audio.play('dry', { volume: 0.5 }); return; } k.coins -= g.price; g.buy(); store(ctx, k); ctx.audio.play('buy'); open('evening', i); }, can ? 'on' : 'dull', 28);
  });
  if (!goods.length) { p.panel(0, 170, 690, 90, 'card'); p.text(0, 170, say(T.allBought, lang), 28, '#8a6440', { room: 640 }); }
  // The jars as they stand, and what they would bake.
  k.jars.forEach((j, i) => { const m = k.jars.length, g = Math.min(118, 690 / m), x = (i - (m - 1) / 2) * g; still(ctx, j.no, j.mem, 0.55, x, -276, Math.min(0.92, g / 128), 4); const b = breadOf(j.mem); const t = p.text(x, -300, say(BREAD[b < 0 ? 16 : b], lang), 24, PAL.ink, { wrap: g + 4 }); if (t.height > 64) t.scaleX = t.scaleY = 0.86; t.y = -290 - t.height / 2; });
  const row = -440, tools: [string, () => void, boolean][] = [[say(T.book, lang), () => open('book'), true], [say(T.letters, lang), () => open('letters'), true]]; if (k.chapter >= 7) tools.push([say(T.split, lang), () => { if (k.split !== k.day) open('split'); else ctx.audio.play('dry', { volume: 0.4 }); }, k.split !== k.day]);
  if (free) tools.push([say(T.rank, lang), () => ctx.platform.rank.show(), true]);
  tools.forEach(([t, fn, on], i) => p.button((i - (tools.length - 1) / 2) * (684 / tools.length), row, 684 / tools.length - 14, 70, t, fn, on ? 'side' : 'dull', 27)); if (k.read < Math.min(11, k.chapter)) small(p, (1 - (tools.length - 1) / 2) * (684 / tools.length) + 684 / tools.length / 2 - 24, row + 30, 'coin', 0.6);
  p.button(0, -548, 420, 92, say(T.tomorrow, lang), () => open('morning'), 'main', 38); p.back = () => open('title');
  p.first(focus >= 0 ? focus : goods.length + tools.length); if (ctx.input.device !== 'touch') p.point();
  return p;
}
/** Copying one jar's eight spoons into another. */
export function split(ctx: Ctx, back: () => void): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 60).awake(); let from = -1; p.panel(0, 60, 690, 1010); p.text(0, 516, say(T.split, lang), 44, PAL.brick, { font: 'title' }); p.text(0, 432, say(T.splitHow, lang), 27, PAL.ink, { wrap: 620 });
  const list = k.jars, marks: Actor[] = [];
  list.forEach((j, i) => {
    const y = 330 - i * 100, a = p.panel(0, y, 640, 90, 'slip', 1); marks.push(p.text(262, y, '', 26, PAL.brick)); small(p, -280, y, 'jar.' + j.no, 0.4); p.text(-244, y, say(JAR[j.no], lang), 29, PAL.ink, { align: 'left', room: 170 }); bits(p, j.mem, 60, y, 0.95);
    p.spot(0, y, 640, 90, () => { if (from < 0) { from = i; marks[i].setText(say(T.from, lang)); return; } if (from === i) { from = -1; marks[i].setText(''); return; } if (j.no === 6) return; j.mem = [...list[from].mem]; k.split = k.day; store(ctx, k); ctx.audio.play('pour'); back(); }, a);
  });
  p.button(0, -560, 320, 76, say(T.back, lang), back, 'side', 30); p.back = back; if (ctx.input.device !== 'touch') p.point(); return p;
}
export function book(ctx: Ctx, back: () => void): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 60).awake(); p.panel(0, 50, 700, 1130); p.text(0, 572, say(T.book, lang), 42, PAL.brick, { font: 'title' }); p.text(0, 524, say(T.ruleBook, lang, Object.keys(k.book).filter((i) => +i < 16).length), 26, '#8a6440');
  const NEED = ['w4', 'w6', 'r4', 'r6', 'g4', 'g6', 'c4', 'c6', 'w4r4', 'w3r3g2', 'w2r2g2c2', 'g4c3', 'r4g4', 'c4r3', 'r5w3', 'g4r2w1c1'];
  for (let i = 0; i < 16; i++) {
    const x = -255 + (i % 4) * 170, y = 420 - Math.floor(i / 4) * 246, have = k.book[i], hid = i === 15 && have === undefined; p.panel(x, y - 14, 160, 234, have === undefined ? 'hole' : 'slip', 1);
    const a = small(p, x, y + 44, 'loaf.' + i, 1); if (have === undefined) a.alpha = 0.16; p.text(x, y - 24, hid ? '?' : say(BREAD[i], lang), 25, PAL.ink, { wrap: 154 }).y = y - 26;
    if (!hid) { const m = [...NEED[i].matchAll(/([wrgc])(\d)/g)], g = m.length > 2 ? 38 : 56; m.forEach((q, n) => { const z = x + (n - (m.length - 1) / 2) * g; small(p, z - 8, y - 78, 'bit.' + q[1], 0.66); p.text(z + 10, y - 78, q[2], 24, '#8a6440'); }); }
    if (have !== undefined) p.text(x, y - 110, say(T.bestOf, lang, have), 24, PAL.brick, { room: 150 });
  }
  p.button(0, -578, 320, 72, say(T.back, lang), back, 'side', 30); p.back = back; if (ctx.input.device !== 'touch') p.point(); return p;
}
export function letters(ctx: Ctx, back: () => void, at = -1): Page {
  const lang = langOf(ctx), k = load(ctx), top = Math.min(11, k.chapter), cards = k.ended, n = top + 1 + (cards ? 1 : 0), i = at < 0 ? (cards ? n - 1 : top) : (at + n) % n, p = new Page(ctx, 60).awake(); k.read = Math.max(k.read, top); store(ctx, k);
  const go = (d: number): void => { p.kill(); turned?.(letters(ctx, back, i + d)); };
  p.panel(0, 60, 690, 960);
  if (cards && i === n - 1) {
    p.text(0, 484, say(T.cards, lang), 42, PAL.brick, { font: 'title' }); const all = k.stamps.length >= 20;
    p.text(0, 330, all ? say(T.cardAll, lang) : say(CARDS[k.card % 20][1], lang), 33, PAL.ink, { wrap: 580 }); if (!all) { p.text(0, 432, say(T.card, lang, (k.card % 20) + 1), 26, '#8a6440'); p.button(0, 208, 260, 64, say(T.skip, lang), () => { do k.card++; while (k.stamps.includes(k.card % 20)); store(ctx, k); go(0); }, 'side', 27); }
    for (let c = 0; c < 20; c++) { const a = small(p, -240 + (c % 5) * 120, 84 - Math.floor(c / 5) * 118, 'stamp', 1.05); if (!k.stamps.includes(c)) a.alpha = 0.22; p.text(a.x, a.y - 30, String(c + 1), 24, '#8a6440'); }
  } else {
    p.text(0, 484, say(T.letterNew, lang), 40, PAL.brick, { font: 'title' }); p.text(0, 432, say(CHAPTER[i], lang), 27, '#8a6440'); small(p, 0, 270, 'p.gran', 1.45);
    const t = p.text(0, 0, say(LETTERS[i], lang), 40, PAL.ink, { wrap: 580 }); t.y = 100 - t.height / 2; if (i === 10) KINDS.forEach((q, c) => { small(p, -210 + c * 140, -300, 'bag.' + q, 0.62); p.text(-210 + c * 140, -364, say(KIND[q], lang), 24, '#8a6440'); }); else small(p, 220, -330, 'letter', 1.1);
  }
  if (n > 1) { p.button(-250, -500, 150, 80, '‹', () => go(-1), 'side', 44); p.button(250, -500, 150, 80, '›', () => go(1), 'side', 44); }
  p.button(0, -500, 300, 80, say(T.back, lang), back, 'main', 30); p.back = back; p.first(n > 1 ? 2 + (cards && i === n - 1 && k.stamps.length < 20 ? 1 : 0) : 0); if (ctx.input.device !== 'touch') p.point(); return p;
}
/** Set by the scene: the page that takes the place of the one that was turned. */
export let turned: ((p: Page) => void) | null = null;
export const onTurn = (fn: typeof turned): void => { turned = fn; };

// ───────── The long table ─────────

export class Ending {
  private t = 0; private step = -1; private text: Actor | null = null; private bg: { kill(): void } | null = null; readonly page: Page; private lang: Lang; private glow: Actor;
  constructor(private ctx: Ctx, private leave: () => void) {
    backdrop(ctx, false); this.lang = langOf(ctx); this.page = new Page(ctx, 90); const ids = Object.keys(PEOPLE).filter((i) => i !== 'gran');
    const s = (n: string, x: number, y: number, l: number, k = 1): Actor => { const a = ctx.world.spawn({ x, y, image: pic(ctx, n), layer: l }); a.scaleX = a.scaleY = k; return a; };
    this.glow = s('glow', 0, 0, -20, 7); ids.forEach((id, i) => { const back = i < 3, a = s('p.' + id, back ? (i - 1) * 200 : (i - 4.5) * 178, back ? 30 : -66, back ? -12 : -10, back ? 1.05 : 1.2), y = a.y; a.alpha = 0; a.y = y - 30; void ctx.time.wait(0.5 + i * 0.35).then(() => a.tween({ alpha: 1, y }, 0.5, 'out')); });
    s('table', 0, -330, -5, 1.12); [3, 15, 1, 7, 9, 5, 11, 0].forEach((b, i) => { const a = s('loaf.' + b, -262 + (i % 4) * 176 + (i > 3 ? 20 : 0), -240 - Math.floor(i / 4) * 86, 0 + i * 0.1, 1.15); a.alpha = 0; void ctx.time.wait(3 + i * 0.16).then(() => a.tween({ alpha: 1 }, 0.4)); });
    const j: Jar = { no: 6, mem: ['g', 'r', 'g', 'w', 'g', 'r', 'g', 'c'], own: null, place: 'table', scent: 0 }; still(ctx, 6, j.mem, 0.95, 0, -480, 1.05, 3); ctx.audio.play('feast');
  }
  update(dt: number): void {
    this.t += dt; this.glow.alpha = 0.6 + 0.1 * Math.sin(this.t * 1.3); const { ctx, lang } = this, i = Math.floor((this.t - 1.5) / 6);
    if (this.step <= ENDING.length && (ctx.input.pointer.pressed || ctx.input.pressed('bake') || ctx.input.pressed('go')) && this.t > 1.5) this.t = 1.5 + (i + 1) * 6;
    const n = Math.floor((this.t - 1.5) / 6); this.page.update(dt); if (n <= this.step || n < 0 || this.step > ENDING.length) return; this.step = n; this.text?.kill(); this.bg?.kill();
    const last = n >= ENDING.length, y = 470; const t = (this.text = ctx.world.spawn({ x: 0, y, layer: 52, text: { text: say(last ? T.end : ENDING[n], lang), size: last ? 46 : 34, color: PAL.ink, font: last ? 'title' : 'text', align: 'center', width: 620 } }));
    this.bg = this.page.panel(0, y, 684, t.height + 60, 'card', -40); t.alpha = 0; void t.tween({ alpha: 1 }, 0.6);
    if (last) { this.step = 99; this.page.text(0, y - t.height / 2 - 66, say(T.thanks, lang), 28, PAL.ink, { outline: { color: '#f8ebcf', width: 6 } }); this.page.button(0, -574, 360, 84, say(T.back, lang), this.leave, 'main', 34); this.page.awake(); }
  }
}
