// Everything that opens over the pond: guests, the basket, the tub, kept songs, ripple scores.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { INK, PAL } from './look';
import type { Pool } from './pond';
import { EVEN, FEED, REEDS, SCORES, SEATS, earned, seatPrice } from './rules';
import { store_, type Save } from './save';
import { Page, langOf, say, type Line } from './ui';
import { GUEST, HABIT, NAMES, T, TOAD } from './words';

const coins = (ctx: Ctx, p: Page, k: Save, x: number, y: number): void => { p.image(x - 34, y, pic(ctx, 'fly'), 2, 5); p.text(x, y, String(k.flies), 32, INK, { align: 'left' }); };
export function hello(ctx: Ctx, k: Save, away: number, shut: () => void): Page {
  const lang = langOf(ctx), p = new Page(ctx, 200), n = Math.min(13, k.night); p.shade(0.35); p.panel(0, 0, 900, 440); p.image(-290, 10, pic(ctx, 'guest.' + n), 1.15); p.text(130, 156, `${say(T.night, lang, k.night + 1)}　${say(GUEST[n][0], lang)}`, 34, INK, { room: 560 }); p.text(130, 52, say(GUEST[n][1], lang), 29, INK, { wrap: 520 }); if (away > 0) { p.text(130, -66, `${say(T.away, lang)}　+${away}`, 24, PAL.good, { wrap: 540 }); } p.button(130, -162, 300, 72, say(T.ok, lang), shut, 'main', 32); p.back = shut; if (ctx.input.device !== 'touch') p.point(); return p;
}
/** After the song. Writes the save. */
export function after(ctx: Ctx, k: Save, done: boolean, volume: number, go: (ended: boolean) => void): Page {
  const lang = langOf(ctx), p = new Page(ctx, 200), n = Math.min(13, k.night), gain = earned(volume, done), last = done && n === 13; k.flies += gain; k.volume = volume; k.raised = 0; k.nights++; p.shade(0.35); p.panel(0, 0, 900, 480); p.image(-290, 20, pic(ctx, 'guest.' + n), 1.15); p.text(130, 180, say(done ? T.done : T.almost, lang), 44, done ? PAL.good : INK, { font: 'title' }); const l: Line = done ? GUEST[n][2] : TOAD[[3, 1, 4, 5][k.fails % 4]];
  p.text(130, 74, say(l, lang), 28, INK, { wrap: 520 }); if (!done) p.image(-290, -150, pic(ctx, 'toad'), 0.8, 5); if (done) p.image(80, -56, pic(ctx, 'gift.' + n), 1.05); p.image(done ? 190 : 90, -56, pic(ctx, 'fly'), 2.2); p.text(done ? 220 : 120, -56, '+' + gain, 38, INK, { align: 'left', font: 'title' });
  if (done) { k.night = Math.min(14, n + 1); k.gifts = Math.max(k.gifts, n + 1); k.fails = 0; if (n === 10 && !k.owned.includes(10)) k.owned.push(10); if (n === 11 && !k.owned.includes(11)) k.owned.push(11); if (last) k.ended = true; } else k.fails++; store_(ctx, k); ctx.audio.play(done ? 'good' : 'nearly', { volume: 0.55 }); p.button(130, -170, 340, 84, say(done ? T.next : T.again, lang), () => go(last), 'main', 32); if (ctx.input.device !== 'touch') p.point(); return p;
}
export class Basket {
  private p: Page | null = null;
  constructor(private ctx: Ctx, private k: Save, private pool: Pool, private shut: () => void) { this.draw(0); }
  private draw(first: number): void {
    const { ctx, k } = this, lang = langOf(ctx), shown = this.p?.shown ?? ctx.input.device !== 'touch'; this.p?.kill(); const p = (this.p = new Page(ctx, 200)); p.awake(); p.shade(0.35); p.panel(0, 0, 900, 470); p.text(-280, 186, say(T.shop, lang), 38, INK, { font: 'title' }); coins(ctx, p, k, 330, 186); const n = k.owned.filter((v) => v < SEATS).length;
    const item = (i: number, icon: string, name: Line, what: Line, price: number, lv: number, max: number, buy: () => void): void => { const x = (i - 1) * 284, full = lv >= max, can = !full && k.flies >= price; p.button(x, 10, 266, 270, '', () => { if (full) return; if (k.flies < price) { ctx.audio.play('no', { volume: 0.5 }); t.kill(); t = p.text(0, -160, say(T.poor, lang), 26, PAL.madder); return; } k.flies -= price; buy(); store_(ctx, k); ctx.audio.play('buy', { volume: 0.6 }); this.pool.refresh(); this.draw(i); }, can ? 'gold' : 'side'); p.image(x, 90, pic(ctx, icon), 1.1); p.text(x, 24, say(name, lang), 28, INK, { room: 244 }); p.text(x, -14, say(what, lang), 24, PAL.soft, { room: 244 }); for (let d = 0; d < max; d++) p.keep(ctx.world.spawn({ x: x + (d - (max - 1) / 2) * 20, y: -50, layer: 205, shape: { kind: 'circle', radius: 7, color: d < lv ? PAL.good : PAL.track } })); p.text(x, -90, full ? say(T.full, lang) : String(price), 30, INK); };
    let t = p.text(0, -160, '', 26); item(0, 'seat', T.seat, T.seatSay, seatPrice(n), n - 2, SEATS - 2, () => { const v = [2, 3, 4, 5, 6, 7, 8, 9].find((q) => !k.owned.includes(q))!; k.owned.push(v); }); item(1, 'mosquito', T.feed, T.feedSay, FEED[k.feed] ?? 0, k.feed, 4, () => k.feed++); item(2, 'reed', T.reed, T.reedSay, REEDS[k.reed] ?? 0, k.reed, 3, () => k.reed++); p.button(0, -196, 260, 64, say(T.back, lang), this.shut, 'main', 28); p.back = this.shut; p.first(first); if (shown) p.point();
  }
  update(dt: number): void { this.p?.update(dt); } kill(): void { this.p?.kill(); }
}
/** Raises a frog again, warmer or cooler, and sets the water of the whole pond. */
export class Tub {
  private p: Page | null = null; private who = 0; private to = EVEN; private note = '';
  constructor(private ctx: Ctx, private k: Save, private pool: Pool, private shut: () => void) { this.who = k.owned.reduce((a, b) => (Math.abs(k.periods[b] - EVEN) > Math.abs(k.periods[a] - EVEN) ? b : a)); this.draw(0); }
  private draw(first: number): void {
    const { ctx, k } = this, lang = langOf(ctx), shown = this.p?.shown ?? ctx.input.device !== 'touch'; this.p?.kill(); const p = (this.p = new Page(ctx, 200)); p.awake(); p.shade(0.35); p.panel(0, 0, 1080, 640); p.image(-450, 262, pic(ctx, 'tub'), 0.9); p.text(-390, 262, say(T.tub, lang), 38, INK, { font: 'title', align: 'left' }); p.text(300, 262, say(T.raises, lang, 2 - k.raised), 26, PAL.soft, { room: 400 });
    const l = k.owned, w = 1000 / 12; l.forEach((v, i) => { const x = -500 + w * (i + 0.5), on = v === this.who; p.button(x, 150, w - 8, 134, '', () => { this.who = v; this.note = ''; this.draw(i); }, on ? 'gold' : 'side'); p.image(x, 172, pic(ctx, `frog.${v}.0`), 0.56); const off = (k.periods[v] - EVEN) / 0.4, bar = (c: string, wd: number, dx: number): Actor => p.keep(ctx.world.spawn({ x: x + dx, y: 112, layer: 206, shape: { kind: 'rect', width: wd, height: 9, color: c, radius: 4 } })); bar(PAL.track, 62, 0); bar('#5a5870', 3, 0); bar(Math.abs(off) < 0.09 ? PAL.good : PAL.madder, 11, Math.max(-26, Math.min(26, off * 30))); });
    p.text(0, 52, `${say(NAMES[this.who], lang)}　${say(HABIT[this.who], lang)}`, 27, INK, { room: 1000 }); const axis = (y: number, v: number, fn: (d: number) => void): void => { p.image(-486, y, pic(ctx, 'therm'), 0.62); p.text(-412, y, say(T.warm, lang), 26, '#c04a30'); p.text(232, y, say(T.cool, lang), 26, '#2c6488'); p.keep(ctx.world.spawn({ x: -80, y, layer: 203, shape: { kind: 'rect', width: 380, height: 14, color: PAL.track, radius: 7 } })); p.keep(ctx.world.spawn({ x: -80, y, layer: 204, shape: { kind: 'rect', width: 5, height: 34, color: '#5a5870' } })); p.keep(ctx.world.spawn({ x: -80 + v * 190, y, layer: 206, shape: { kind: 'circle', radius: 17, color: PAL.madder } })); p.button(-316, y, 62, 62, '−', () => fn(-1), 'side', 34); p.button(156, y, 62, 62, '+', () => fn(1), 'side', 34); };
    const n = l.length, set = (d: number): void => { this.to = Math.max(0.8, Math.min(1.6, Math.round((this.to + d * 0.05) * 100) / 100)); this.note = ''; this.draw(d < 0 ? n : n + 1); }; axis(-28, (this.to - EVEN) / 0.4, set); const can = k.raised < 2; p.button(402, -28, 230, 78, say(T.raise, lang), () => { if (!can) { ctx.audio.play('no', { volume: 0.5 }); return; } k.raised++; k.periods[this.who] = Math.round((this.to + (ctx.random.next() + ctx.random.next() - 1) * 0.016) * 1000) / 1000; store_(ctx, k); ctx.audio.play('tub', { volume: 0.6 }); this.pool.refresh(); this.note = `${say(NAMES[this.who], lang)}　${say(T.secs, lang, k.periods[this.who].toFixed(2))}`; this.draw(n + 2); }, can ? 'main' : 'dull', 29); p.text(0, -92, this.note || say(T.even, lang), 25, this.note ? PAL.good : PAL.soft, { room: 900 });
    if (k.night >= 5) { p.text(-500, -152, say(T.water, lang), 28, INK, { align: 'left', font: 'title' }); axis(-200, (k.warm - 1) / 0.3, (d) => { k.warm = Math.max(0.7, Math.min(1.3, Math.round((k.warm + d * 0.05) * 100) / 100)); store_(ctx, k); this.pool.refresh(); this.draw(d < 0 ? n + 3 : n + 4); }); p.text(382, -200, say(T.secs, lang, (EVEN * k.warm).toFixed(2)), 34, INK, { font: 'title' }); } p.button(0, -274, 260, 66, say(T.back, lang), this.shut, 'main', 28); p.back = this.shut; p.first(first); if (shown) p.point();
  }
  update(dt: number): void { this.p?.update(dt); } kill(): void { this.p?.kill(); }
}
export class Songs {
  private p: Page | null = null;
  constructor(private ctx: Ctx, private k: Save, private pool: Pool, private shut: () => void) { this.draw(0); }
  private draw(first: number): void {
    const { ctx, k } = this, lang = langOf(ctx), shown = this.p?.shown ?? ctx.input.device !== 'touch'; this.p?.kill(); const p = (this.p = new Page(ctx, 200)); p.awake(); p.shade(0.35); p.panel(0, 0, 1080, 600); p.text(0, 252, say(T.songs, lang), 38, INK, { font: 'title' });
    for (let i = 0; i < 12; i++) { const s = k.songs[i], x = ((i % 4) - 1.5) * 256, y = 140 - Math.floor(i / 4) * 136; p.button(x, y, 242, 122, '', () => { if (s) { k.warm = s.warm; this.pool.sit(s.seats); this.pool.refresh(); this.shut(); } else { const now = this.pool.seated(); if (now.length < 2) { ctx.audio.play('no', { volume: 0.5 }); return; } k.songs[i] = { seats: now, warm: k.warm, name: this.pool.heardNow() }; store_(ctx, k); ctx.audio.play('good', { volume: 0.4 }); this.draw(i); } }, s ? 'gold' : 'side'); if (s) { s.seats.slice(0, 5).forEach(([v], q) => p.image(x - 76 + q * 38, y + 22, pic(ctx, `frog.${v}.0`), 0.36)); p.text(x, y - 32, s.name, 25, INK, { room: 220 }); } else { p.text(x, y + 14, say(T.empty, lang), 25, PAL.soft); p.text(x, y - 22, say(T.keep, lang), 24, INK, { room: 220 }); } }
    p.button(0, -250, 260, 66, say(T.back, lang), this.shut, 'main', 28); p.back = this.shut; p.first(first); if (shown) p.point();
  }
  update(dt: number): void { this.p?.update(dt); } kill(): void { this.p?.kill(); }
}
/** Twenty scores as numbers, then one of them as ripples alone, for twelve seconds and over again. */
export class Sheets {
  private p: Page | null = null; private at = -1; private t = 0; private dots: { x: number; y: number; when: number; last: number }[] = []; private n = 0;
  constructor(private ctx: Ctx, private k: Save, only: number, private pick: (n: number) => void, private shut: () => void) { if (only >= 0) this.watch(only); else this.list(); }
  private list(): void { const { ctx, k } = this, lang = langOf(ctx); this.p?.kill(); const p = (this.p = new Page(ctx, 200)); p.shade(0.35); p.panel(0, 0, 1080, 600); p.text(-240, 252, say(T.score, lang), 38, INK, { font: 'title' }); p.text(300, 252, say(T.solved, lang, k.solved.filter(Boolean).length), 26, PAL.soft); for (let i = 0; i < 20; i++) { const x = ((i % 5) - 2) * 204, y = 158 - Math.floor(i / 5) * 98, on = k.solved[i]; p.button(x, y, 190, 84, String(i + 1), () => this.watch(i), on ? 'gold' : 'side', 34); if (on) p.image(x + 62, y + 4, pic(ctx, 'tick'), 0.7, 5); } p.button(0, -252, 260, 66, say(T.back, lang), this.shut, 'main', 28); p.back = this.shut; if (ctx.input.device !== 'touch') p.point(); }
  private watch(n: number): void {
    const { ctx } = this, lang = langOf(ctx), s = SCORES[n]; this.p?.kill(); const p = (this.p = new Page(ctx, 200)); this.at = n; this.t = 0; p.shade(0.55); p.panel(0, 20, 1120, 560, 'slot'); p.text(0, 268, `${say(T.sheet, lang, n + 1)}　${say(T.sheetSay, lang)}`, 27, '#fff8e4', { room: 1060 }); const frogs: number[] = []; s.sizes.forEach((l, q) => l.forEach((c, j) => { for (let i = 0; i < c; i++) frogs.push((j / s.parts[q] + q * 0.37) % 1); })); const order = frogs.map((_, i) => (i * 7 + n * 3) % frogs.length), seen = new Set(order); this.dots = frogs.map((when, i) => { const at = seen.size === frogs.length ? order[i] : i, cols = Math.min(5, frogs.length), row = Math.floor(at / cols), rows = Math.ceil(frogs.length / cols); return { x: ((at % cols) - (cols - 1) / 2) * 196 + (row % 2 ? 40 : -20), y: 30 - (row - (rows - 1) / 2) * 180, when, last: -1 }; });
    p.button(-150, -304, 280, 76, say(T.sing, lang), () => { this.pick(n); }, 'gold', 30); p.button(170, -304, 240, 76, say(T.back, lang), () => { this.at = -1; this.list(); }, 'side', 28); p.back = () => { this.at = -1; this.list(); }; if (ctx.input.device !== 'touch') p.point();
  }
  update(dt: number): void { this.p?.update(dt); if (this.at < 0) return; this.t += dt; this.n = this.t / EVEN; this.dots.forEach((d) => { const c = Math.floor(this.n - d.when); if (c > d.last && c >= 0) { d.last = c; const p = this.p!, a = p.keep(this.ctx.world.spawn({ x: d.x, y: d.y, image: pic(this.ctx, 'ripple'), layer: 202 })); a.scaleX = a.scaleY = 0.12; void a.tween({ scaleX: 0.95, scaleY: 0.95, alpha: 0 }, 1.1).then(() => { if (a.alive) a.kill(); }); } }); }
  kill(): void { this.p?.kill(); }
}
