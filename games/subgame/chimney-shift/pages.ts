// The mornings, the evenings, the album and the chimneys of other villages.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, sky } from './art';
import { INK, PAL } from './look';
import { EMPTY, PAIRS, PLATE, PRICES, SKY, dayRules, helpersAt, keep, type Day, type Kit } from './rules';
import { Page, langOf, load, say, store, type Line } from './ui';
import { END, HELPSAY, KIDS, MORNING, NESTS, PHOTO, SKIES, T, TROUBLE } from './words';

export interface Pair { i: number; d: number; sum: number }
export interface Save { begun: boolean; day: number; spent: number; left: number; feathers: number; kit: Kit; helper: number; duo: boolean; plates: number[]; seen: string[]; snap: object | null; flight: number; ended: boolean; solo: number[]; two: number[]; pair: Pair | null; days: number }
export const FRESH: Save = { begun: false, day: 1, spent: 0, left: 0, feathers: 0, kit: { ...EMPTY }, helper: -1, duo: false, plates: [], seen: [], snap: null, flight: -1, ended: false, solo: PAIRS.map(() => 0), two: PAIRS.map(() => 0), pair: null, days: 0 };
export const open = (ctx: Ctx): Save => load(ctx, FRESH);
/** How many of the fifteen have learned to fly. */
export const flown = (k: Save): number => (k.ended ? 15 : Math.min(12, Math.floor((k.day - 1) / 6) * 3 - (k.flight >= 0 && k.flight < 4 ? 3 : 0)));
export const today = (k: Save): ReturnType<typeof dayRules> => dayRules(Math.min(30, k.day), k.helper);
const put = (ctx: Ctx, x: number, y: number, n: string, layer: number, s = 1): Actor => { const a = ctx.world.spawn({ x, y, image: pic(ctx, n), layer }); a.scaleX = a.scaleY = s; return a; };
/** The chimney with both birds on it, as the background of a page. */
export function roof(ctx: Ctx, nest: number, weather: string, x: number, s = 1, age = 1): Actor[] { sky(ctx, weather); const b = [0, 1].map((i) => { const a = put(ctx, x + (i ? 66 : -66) * s, -38 * s - 20, `sit.${i}.${i ? 0 : 1}`, 6, s); if (i) a.scaleX = -s; return a; }); put(ctx, x, -304 * s - 10, 'chimney.' + nest, 3, 0.96 * s); put(ctx, x, -90 * s - 20, 'nest.0', 4, s); put(ctx, x, -104 * s - 20, 'nest.1', 8, s); for (let i = 0; i < 3; i++) put(ctx, x + (i * 52 - 52) * s, (age < 3 ? -82 : -62) * s - 20, age < 3 ? 'egg.0' : `chick.${age < 4 ? 0 : age < 6 ? 1 : 2}.0`, 7, s); return b; }

export class Morning {
  private page: Page | null = null; private birds: Actor[]; private age = 0; private k: Save; readonly lang; private pick: number;
  constructor(readonly ctx: Ctx, private to: (scene: string) => void) {
    this.k = open(ctx); this.lang = langOf(ctx); const k = this.k, r = today(k); if (k.helper >= 0 && !helpersAt(k.day).includes(k.helper)) k.helper = -1; this.pick = k.helper; ctx.audio.loop('village', { volume: 0.35 }); this.birds = roof(ctx, r.nest, r.weather, -400, 0.92, r.age); this.draw(-1);
  }
  private draw(first: number): void {
    const { ctx, k, lang } = this, r = today(k), at = this.page?.place ?? 0, shown = this.page?.shown ?? false; this.page?.kill(); const p = (this.page = new Page(ctx, 40)); p.awake(); const [who, line] = MORNING[k.day - 1];
    p.panel(-350, 274, 540, 132, 'card'); p.text(-350, 302, `${say(T.day, lang, k.day)}　${say(NESTS[r.nest], lang)}`, 36, INK, { font: 'title', room: 500 }); p.image(-560, 246, pic(ctx, SKY[k.day - 1] === 'hot' || SKY[k.day - 1] === 'fair' ? 'sun' : SKY[k.day - 1] === 'wind' ? 'wind' : 'cloud'), 0.55); p.text(-515, 246, say(SKIES[r.weather], lang), 26, INK, { align: 'left', room: 130 }); p.image(-350, 246, pic(ctx, 'food.0'), 0.7); p.text(-318, 246, say(T.need, lang, r.need), 26, INK, { align: 'left', room: 210 });
    if (k.left) { p.panel(-350, 178, 400, 46, 'note'); p.text(-350, 178, say(T.left, lang, k.left), 24, PAL.good, { room: 370 }); }
    // Who has something to say this morning.
    p.panel(250, 262, 640, 156, 'note'); p.image(-4, 262, pic(ctx, who === 'K' ? 'ke' : who === 'Y' ? 'sit.0.0' : 'sit.1.0'), who === 'K' ? 0.68 : 0.62); p.text(316, r.age === 1 && r.nest ? 286 : 262, say(line, lang), 27, INK, { wrap: 460 }); if (r.age === 1 && r.nest) p.text(316, 212, say(TROUBLE[r.nest], lang), 24, PAL.soft, { room: 470 });
    // The feathers and what they buy.
    p.image(-36, 140, pic(ctx, 'feather'), 0.8); p.text(-6, 140, String(k.feathers), 34, INK, { align: 'left', outline: { color: '#fff8e8', width: 6 } }); (['crop', 'wing', 'down'] as const).forEach((n, i) => { const x = 30 + i * 214, lv = k.kit[n], full = lv >= 4, cost = PRICES[lv], can = !full && k.feathers >= cost; p.button(x, 12, 204, 208, '', () => { if (full) return; if (k.feathers < cost) { this.short(cost); return; } k.feathers -= cost; k.kit[n]++; k.spent += cost; store(ctx, k); ctx.audio.play('buy', { volume: 0.6 }); this.draw(i); }, can ? 'gold' : 'side'); p.image(x, 72, pic(ctx, n), 0.85); p.text(x, 18, say(T[n], lang), 27, INK, { room: 188 }); p.text(x, -16, say(T[n + 'Say'], lang), 24, PAL.soft, { room: 188 }); for (let d = 0; d < 4; d++) p.keep(ctx.world.spawn({ x: x - 36 + d * 24, y: -44, layer: 45, shape: { kind: 'circle', radius: 8, color: d < lv ? PAL.madder : PAL.track } })); p.text(x, -72, full ? say(T.owned, lang) : String(cost), 26, full ? PAL.good : can ? INK : PAL.soft); });
    const list = helpersAt(k.day); if (list.length) { p.panel(244, -170, 640, 140, 'card'); list.forEach((h, i) => { const x = 244 + (i - (list.length - 1) / 2) * 77, on = k.helper === h; p.button(x, -146, 72, 72, '', () => { k.helper = on ? -1 : h; this.pick = h; k.snap = null; store(ctx, k); this.draw(3 + i); }, on ? 'gold' : 'side'); p.image(x, -146, pic(ctx, 'kid.' + [0, 1, 4, 5, 6, 8, 9, 10][h]), 0.4); }); p.text(244, -210, say(k.helper >= 0 ? HELPSAY[k.helper] : T.helper, lang), 25, INK, { room: 600 }); }
    const n = p.size; p.button(400, -290, 330, 104, say(T.fly, lang), () => this.to('day'), 'main', 40); p.button(110, -296, 210, 78, say(T.album, lang), () => this.to('album'), 'side', 28); p.button(-560, -308, 130, 66, say(T.back, lang), () => this.to('title'), 'side', 25); p.back = () => this.to('title'); p.first(first >= 0 ? first : at || n); if (ctx.input.device !== 'touch' || shown) p.point();
  }
  private short(cost: number): void { const { ctx } = this; ctx.audio.play('no', { volume: 0.5 }); const p = this.page!, a = p.panel(244, -106, 420, 50, 'note', 6), t = p.text(244, -106, `${say(T.poor, this.lang)} ${this.k.feathers}/${cost}`, 25, PAL.madder, { room: 390 }); t.layer = 60; ctx.time.after(1.4, () => { if (a.alive) a.kill(); if (t.alive) t.kill(); }); }
  update(dt: number): void { this.age += dt; this.birds.forEach((b, i) => { b.y += Math.cos(this.age * 1.8 + i) * dt * 2.4; }); this.page?.update(dt); }
  kill(): void { this.page?.kill(); }
}

/** The end of a day, over the nest at dusk. Writes the save and says where to go. */
export function evening(ctx: Ctx, day: Day, k: Save, go: (scene: string) => void): Page {
  const lang = langOf(ctx), p = new Page(ctx, 200), pair = k.pair, ok = day.enough, gain = Math.max(0, day.feathers); k.snap = null; k.days++; p.shade(0.25); p.panel(210, 0, 780, 620); let title: Line, line = '', next = 'morning', label: Line = T.tomorrow;
  if (pair) { pair.sum += day.fed; title = NESTS[PAIRS[pair.i][1]]; line = `${pair.d + 1}/3`; if (pair.d >= 2) { const l = k.duo ? k.two : k.solo, best = pair.sum > l[pair.i]; l[pair.i] = Math.max(l[pair.i], pair.sum); title = T.record; line = `${pair.sum}　${say(T.best, lang, l[pair.i])}${best ? '！' : ''}`; k.pair = null; next = 'pairs'; label = T.ok; } else { pair.d++; next = 'day'; } }
  else { k.feathers += gain; if (ok) { title = T.enough; const was = today(k); if (was.age === 6) { k.flight = was.nest; next = was.nest === 4 ? 'south' : 'first'; label = T.jump; } k.day = Math.min(30, k.day + 1); k.left = 0; } else { title = T.hungry; k.left = keep(day.fed); label = T.sameday; } } store(ctx, k);
  p.text(210, 238, say(title, lang), 44, INK, { font: 'title', room: 720 }); if (line) p.text(210, 180, line, 32, PAL.soft);
  const rows: [string, string, string, number][] = [['food.0', pair ? say(T.trips, lang) : '', pair ? String(day.fed) : say(T.fed, lang, day.fed, day.r.need), 1], ['egg.0', '', say(day.coldest > 75 ? T.warm : day.coldest < 40 ? T.cool : T.mild, lang), 0.9], ['crow.0', '', `${say(T.pecks, lang)}　${day.pecked}/${day.pecked + day.stolen}`, 0.62], ['fly.0.1.1', '', `${say(T.trips, lang)}　${day.trips.length}`, 0.36]]; rows.forEach(([im, , text, s], i) => { const y = 108 - i * 62; p.image(-60, y, pic(ctx, im), s); p.text(0, y, text, 30, INK, { align: 'left', room: 500 }); });
  const y = -156; if (!pair) { p.image(120, y, pic(ctx, 'feather'), 0.9); p.text(160, y, `+${gain}`, 44, PAL.good, { align: 'left', font: 'title' }); if (!ok) p.text(390, y, say(T.left, lang, k.left), 25, PAL.soft, { room: 300 }); }
  const best = k.feathers >= Math.min(...(['crop', 'wing', 'down'] as const).map((n) => PRICES[k.kit[n]] ?? 9e9)); p.button(210, -240, 400, 92, say(label, lang), () => go(next), 'main', 36); if (best && !pair && next === 'morning') p.image(440, -240, pic(ctx, 'feather'), 0.8); return p;
}

export class Album {
  private page: Page | null = null; private k: Save; readonly lang; private at = -1;
  constructor(readonly ctx: Ctx, private back: () => void) { this.k = open(ctx); this.lang = langOf(ctx); sky(ctx, 'dusk'); ctx.audio.loop('village', { volume: 0.25 }); this.draw(0); }
  private draw(first: number): void {
    const { ctx, k, lang } = this, n = flown(k), shown = this.page?.shown ?? false; this.page?.kill(); const p = (this.page = new Page(ctx, 40)); p.awake(); p.panel(0, 6, 1230, 690); p.text(-400, 312, say(T.album, lang), 40, INK, { font: 'title' }); p.text(0, 312, say(T.albumSay, lang, n), 27, PAL.soft); p.image(430, 312, pic(ctx, 'feather'), 0.7); p.text(458, 312, String(k.feathers), 30, INK, { align: 'left' });
    for (let i = 0; i < 15; i++) { const nest = Math.floor(i / 3), x = (nest - 2) * 238, y = 196 - (i % 3) * 148, on = i < n; p.button(x, y, 206, 138, '', () => { if (on) { this.at = i; this.draw(i); } }, this.at === i ? 'gold' : 'side'); if (on) { p.image(x, y + 18, pic(ctx, 'kid.' + i), 0.7); p.text(x, y - 50, say(KIDS[i], lang), 25, INK, { room: 180 }); } else { p.image(x, y + 6, pic(ctx, Math.floor((k.day - 1) / 6) === nest ? 'egg.1' : 'egg.0'), 1).alpha = 0.45; } }
    for (let q = 0; q < 5; q++) { const x = (q - 2) * 238, done = k.plates.includes(q), can = n > q * 3; if (done) { p.panel(x, -222, 200, 52, 'gold', 1); p.text(x, -221, say(NESTS[q], lang), 25, INK, { room: 180 }); } else if (can) { p.button(x, -222, 200, 56, `${say(T.plates, lang)}　${PLATE}`, () => { if (k.feathers < PLATE) { ctx.audio.play('no', { volume: 0.5 }); return; } k.feathers -= PLATE; k.plates.push(q); store(ctx, k); ctx.audio.play('buy', { volume: 0.6 }); this.draw(0); }, k.feathers >= PLATE ? 'coral' : 'dull', 24); } else p.text(x, -222, say(NESTS[q], lang), 24, PAL.soft, { room: 190 }); }
    p.text(-70, -292, this.at >= 0 ? say(PHOTO[this.at], lang) : say(T.plateSay, lang), 27, INK, { room: 760 }); p.button(490, -292, 200, 74, say(T.back, lang), this.back, 'main', 30); p.back = this.back; p.first(first); if (shown) p.point();
  }
  update(dt: number): void { this.page?.update(dt); }
  kill(): void { this.page?.kill(); }
}

export class Pairs {
  private page: Page | null = null; private k: Save; readonly lang;
  constructor(readonly ctx: Ctx, private to: (scene: string) => void) { this.k = open(ctx); this.lang = langOf(ctx); sky(ctx, 'storm'); ctx.audio.loop('village', { volume: 0.25 }); this.draw(0); }
  private draw(first: number): void {
    const { ctx, k, lang } = this, shown = this.page?.shown ?? false; this.page?.kill(); const p = (this.page = new Page(ctx, 40)); p.awake(); p.text(0, 304, say(T.others, lang), 46, '#fff8e8', { font: 'title', room: 700, outline: { color: INK, width: 8 } });
    PAIRS.forEach(([a, b], i) => { const x = ((i % 5) - 2) * 240, y = i < 5 ? 130 : -90, best = (k.duo ? k.two : k.solo)[i], go = k.pair?.i === i; p.button(x, y, 226, 206, '', () => { if (!go) k.pair = { i, d: 0, sum: 0 }; k.snap = null; store(ctx, k); this.to('day'); }, best ? 'gold' : 'side'); p.image(x - 46, y + 36, pic(ctx, 'chimney.' + a), 0.25); p.image(x + 46, y + 36, pic(ctx, 'chimney.' + b), 0.25); p.text(x, y - 34, `${say(NESTS[a], lang)} + ${say(NESTS[b], lang)}`, 24, INK, { room: 210 }); p.text(x, y - 72, go ? `${k.pair!.d + 1}/3　${k.pair!.sum}` : best ? say(T.best, lang, best) : '—', 25, PAL.soft, { room: 200 }); });
    p.button(-230, -280, 220, 78, say(T.solo, lang), () => { k.duo = false; store(ctx, k); this.draw(10); }, k.duo ? 'side' : 'main', 29); p.button(10, -280, 220, 78, say(T.duo, lang), () => { k.duo = true; store(ctx, k); this.draw(11); }, k.duo ? 'main' : 'side', 29); p.button(280, -280, 220, 78, say(T.album, lang), () => this.to('album'), 'side', 28); p.button(520, -280, 180, 78, say(T.back, lang), () => this.to('title'), 'side', 28); p.back = () => this.to('title'); p.first(first); if (shown) p.point();
  }
  update(dt: number): void { this.page?.update(dt); }
  kill(): void { this.page?.kill(); }
}

export class Ending {
  private age = 0; private page: Page; private birds: { a: Actor; x: number; y: number }[] = []; private at = -1; private lines: Actor[] = [];
  constructor(readonly ctx: Ctx, private done: () => void) { sky(ctx, 'dusk'); const w = ctx.screen.full.width / 2; for (let i = 0; i < 5; i++) put(ctx, (i - 2) * 250, -330 - (i % 2) * 24, 'chimney.' + i, 3, 0.62); for (let i = 0; i < 5; i++) put(ctx, (i - 2) * 250, -204 - (i % 2) * 24, 'nest.1', 4, 0.6); for (let i = 0; i < 17; i++) { const row = Math.ceil(i / 2), a = put(ctx, 0, 0, i < 2 ? `fly.${i}.1.0` : 'young.0', 10, i < 2 ? 0.7 : 0.6); this.birds.push({ a, x: -w - 100 - row * 62, y: 60 + (i % 2 ? 1 : -1) * row * 20 }); } put(ctx, 510, -176, 'ke', 12, 0.8); this.page = new Page(ctx, 40); this.page.awake(); ctx.audio.play('end', { volume: 0.6 }); }
  update(dt: number): void {
    this.age += dt; this.birds.forEach((b, i) => { b.a.x = b.x + this.age * 118; b.a.y = b.y + 40 + this.age * 5 + Math.sin(this.age * 2 + i) * 5; b.a.setImage(pic(this.ctx, i < 2 ? `fly.${i}.${[0, 1, 2, 1][Math.floor(this.age * 5 + i) % 4]}.0` : `young.${Math.floor(this.age * 5 + i) % 2}`)); }); const lang = langOf(this.ctx), n = Math.min(2, Math.floor(this.age / 5)); if (n !== this.at) { this.at = n; this.lines.forEach((a) => a.kill()); this.lines = [this.page.panel(0, 280, 1100, n === 2 ? 110 : 90, 'card'), this.page.text(0, 281, say(END[n], lang), n === 2 ? 52 : 30, INK, { room: 1040, ...(n === 2 ? { font: 'title' } : {}) })]; if (n === 2) { this.page.button(0, -290, 400, 90, say(T.others, lang), this.done, 'main', 30); if (this.ctx.input.device !== 'touch') this.page.point(); } } this.page.update(dt);
  }
  kill(): void { this.page.kill(); }
}
