// Shell Street with its tenants, the album of everybody who could live there, and the evening somebody knocks.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CELL, pic, room, sizeOf } from './art';
import { Board } from './board';
import { INK } from './look';
import { manner } from './moving';
import { SHELLS } from './rules';
import { again, friend, gift, keep, open, type Kept } from './state';
import { Page, langOf, say, sk, write } from './ui';
import { GOODS, HOMES, T, TENANTS } from './words';

const at = (i: number): [number, number] => { const r = Math.floor(i / 3), c = r % 2 ? 2 - (i % 3) : i % 3; return [(c - 1) * 226, 370 - r * 226]; };
export function street(ctx: Ctx, go: (where: 'home' | 'title' | 'street' | 'album') => void): Page {
  const p = new Page(ctx, 40).awake(), k = open(ctx), lang = langOf(ctx); p.text(0, 580, say(T.street, lang), 52, '#fff8ea', { font: 'title', room: 400, outline: { color: '#a63d28', width: 9 } });
  const card = (i: number): void => {
    const t = k.tenants[i], here = i === k.home, q = new Page(ctx, 120), h = k.ended ? 720 : 620; sheet = q; q.shade(0.5); q.panel(0, 0, 640, h); q.text(0, h / 2 - 62, say(HOMES[SHELLS[i].id][0], lang), 42, INK, { font: 'title', room: 560 }); q.image(t || here ? -100 : 0, h / 2 - 190, pic(ctx, `out.${i}.${k.painted[i]}`), 1.5); if (t) q.image(120, h / 2 - 205, pic(ctx, 't' + t.m), 1.25); if (here) { const a = q.image(120, h / 2 - 205, pic(ctx, 'peek'), 0.62); void a; }
    const y = h / 2 - 330; if (t) { q.text(0, y, say(TENANTS[i][0], lang), 32, '#a8482c', { font: 'title', room: 560 }); q.text(0, y - 78, manner(i, t, i + (k.album.length % 3), lang), 30, INK, { wrap: 560 }); } else q.text(0, y - 40, say(here ? T.here : T.empty, lang), 30, INK, { wrap: 560 }); if (k.best[i]) q.text(0, y - 146, say(T.best, lang, k.best[i]), 27, '#7a5a44');
    const shut = (): void => { q.kill(); sheet = null; }; if (k.ended && k.best[i]) q.button(0, -h / 2 + 162, 480, 84, say(T.again, lang), () => { again(k, i); keep(ctx, k); go('home'); }, 'sea', 30); q.button(0, -h / 2 + 66, 280, 82, say(T.back, lang), shut, 'side', 30); q.back = shut; q.point();
  };
  for (let i = 0; i < 12; i++) {
    const [x, y] = at(i), t = k.tenants[i], here = i === k.home, open_ = here || !!t || k.best[i] > 0, b = p.panel(x, y, 214, 212, 'slot'); b.alpha = open_ ? 1 : 0.5; const s = p.image(x - (t || here ? 26 : 0), y + 28, pic(ctx, `out.${i}.${k.painted[i]}`), 0.98); if (!open_) s.alpha = 0.28;
    if (t) { const a = p.image(x + 58, y - 4, pic(ctx, 't' + t.m), 0.66, 4); ctx.time.every(2.4 + i * 0.31, () => { if (a.alive) void a.tween({ y: y + 8 }, 0.14, 'out').then(() => { if (a.alive) void a.tween({ y: y - 4 }, 0.16, 'in'); }); }); } if (here) p.image(x + 56, y, pic(ctx, 'peek'), 0.36, 4);
    p.text(x, y - 82, open_ ? say(t && !here ? TENANTS[i][0] : HOMES[SHELLS[i].id][0], lang) : '？', 26, here ? '#a63d28' : '#5a3a2c', { room: 196 }); if (open_) p.spot(x, y, 206, 204, () => card(i), b);
  }
  p.button(-216, -556, 200, 88, `${k.album.length} / 55`, () => go('album'), 'side', 32); p.button(40, -556, 280, 100, say(T.go, lang), () => go('home'), 'main', 38); p.button(268, -556, 140, 88, say(T.back, lang), () => go('title'), 'side', 28); p.back = () => go('title'); p.first(p.size - 2); return p;
}
export let sheet: Page | null = null;
export const noSheet = (): void => { sheet?.kill(); sheet = null; };

export function album(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 40).awake(), k = open(ctx), lang = langOf(ctx); p.panel(0, 30, 690, 1130); p.text(0, 555, say(T.album, lang, k.album.length), 36, INK, { font: 'title', room: 600 });
  for (let i = 0; i < 11; i++) { const y = 480 - i * 93; p.image(-272, y, pic(ctx, `out.${i}.-1`), 0.52); for (let m = 0; m < 5; m++) { const x = -150 + m * 108; p.panel(x, y, 98, 86, 'slot'); if (k.album.includes(`${i}.${m}`)) p.image(x, y - 2, pic(ctx, 't' + m), 0.62); else p.text(x, y, '？', 28, '#a98358'); } }
  p.button(0, -590, 280, 80, say(T.back, lang), back, 'main', 32); p.back = back; return p;
}

/** Two cells empty, a knock, and the smallest neighbour of all, one size bigger. */
export class Ending {
  private step = -1; private page: Page; private text: { kill(): void }[] = []; private guest: Actor | null = null; private readonly lines: string[]; private wait = 0.8; private readonly k: Kept;
  constructor(private ctx: Ctx, private done: () => void) {
    const k = (this.k = open(ctx)), lang = langOf(ctx), s = SHELLS[11], c = 80, id = gift(k), who = say(TENANTS[0][0], lang), f = friend(k);
    ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'beach'), layer: -50 }); ctx.world.spawn({ x: 0, y: 190, image: room(ctx, 11, k.painted[11], c), layer: 0 }); const b = new Board(ctx, s, 0, 190, c, { place: () => undefined, away: () => undefined, tap: () => undefined, tell: () => undefined }, false); b.puts = k.all; b.draw(); const crab = ctx.world.spawn({ x: -230, y: -190, image: pic(ctx, 'happy'), layer: 16 }); crab.scaleX = crab.scaleY = 1.15;
    this.lines = [say(T.end1, lang), say(T.end2, lang), id ? say(T.end3, lang, who, say(GOODS[id][0], lang)) : say(T.end3b, lang, who), say(T.end4, lang), ...(f ? [say(T.photo, lang, lang === 0 ? say(GOODS[f][0], lang).replace(/^t/, 'T') : say(GOODS[f][0], lang))] : [])];
    this.page = new Page(ctx, 90).awake(); const a = this.page.panel(0, -430, 660, 210, 'card'); this.page.spot(0, -430, 660, 210, () => this.next(), a); this.next();
  }
  private next(): void {
    if (this.wait > 0 && this.step >= 0) return; const { ctx } = this; if (this.step === this.lines.length - 1) { this.k.ended = true; keep(ctx, this.k); this.done(); return; }
    this.step++; this.wait = 0.5; for (const a of this.text) a.kill(); const last = this.step === 3; this.text = [write(ctx, 0, -430, this.lines[this.step], last ? 40 : 33, INK, 96, { wrap: 590, font: last ? 'title' : 'text' })]; const t = this.text[0] as Actor; t.alpha = 0; void t.tween({ alpha: 1 }, 0.3);
    if (this.step === 1) { ctx.audio.play('knock'); this.wait = 1; }
    if (this.step === 2) { const m = this.k.tenants[0]?.m ?? 4, id = gift(this.k); this.guest = ctx.world.spawn({ x: 460, y: -190, image: pic(ctx, 't' + m), layer: 17 }); this.guest.scaleX = this.guest.scaleY = 1.5; void this.guest.tween({ x: 190 }, 1.1, 'out'); if (id) { const g = ctx.world.spawn({ x: 330, y: -210, image: pic(ctx, id), layer: 18 }); g.x = 560; const q = Math.min(1, 150 / (sizeOf(id)[0] * CELL)); g.scaleX = g.scaleY = q; void g.tween({ x: 40 }, 1.4, 'out').then(() => { if (g.alive) ctx.audio.play('put1'); }); } this.wait = 1.2; }
    if (this.step === 3) { ctx.audio.play('end', { volume: 0.8 }); for (let i = 0; i < 14; i++) ctx.time.after(i * 0.12, () => { const a = ctx.world.spawn({ x: ctx.random.range(-320, 320), y: 640, image: pic(ctx, 'mark' + (i % 4)), layer: 30 }); void a.tween({ y: -250 - ctx.random.range(0, 60), angle: 200 }, 2.6, 'in').then(() => a.kill()); }); }
    if (this.step === 4) { const id = friend(this.k)!; const f = sk.panel({ x: 0, y: 190, width: 430, height: 420, style: 'talk', layer: 60 }), a = ctx.world.spawn({ x: -70, y: 200, image: pic(ctx, 'happy'), layer: 62 }), b = ctx.world.spawn({ x: 100, y: 130, image: pic(ctx, id), layer: 63 }), bed = ctx.world.spawn({ x: 30, y: 260, image: pic(ctx, 'bed'), layer: 61 }); void f; void bed; a.scaleX = a.scaleY = 1; b.scaleX = b.scaleY = Math.min(1.4, 150 / (sizeOf(id)[0] * CELL)); ctx.audio.play('ready', { volume: 0.6 }); }
  }
  update(dt: number): void { this.wait -= dt; this.page.update(dt); }
  kill(): void { this.page.kill(); }
}
