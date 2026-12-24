// Around the pots: the shelf, a bigger spoon, the notebook, asking people, the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, pic } from './art';
import { biggerSpoon, spoonName, tenths } from './cook';
import { POND, SPOONS, half } from './rules';
import { load, store } from './state';
import { Page, write } from './ui';
import { POT, QUESTIONS, T, langOf, say } from './words';

export type Go = (what: 'shelf' | 'book' | 'ask' | 'title' | 'cook', data?: number) => void;
/** Flat colour and dots behind every page. */
export const back = (ctx: Ctx, no: number): Actor => ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'bg.' + no), layer: -60 });
const coins = (ctx: Ctx, p: Page, n: number): void => { p.image(-316, 596, pic(ctx, 'coin'), 0.85); p.text(-286, 596, String(n), 34, PAL.ink, { align: 'left' }); };

export function shelf(ctx: Ctx, go: Go): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 20).awake(), now = Math.min(11, Math.floor(k.done / 2)); back(ctx, 3); p.text(0, 584, say(T.pots, lang), 46, PAL.ink, { font: 'title', room: 420 }); coins(ctx, p, k.coins); const s0 = p.image(300, 520, pic(ctx, 'spoon.' + k.spoon), 0.42, 3); s0.angle = 28;
  for (let i = 0; i < 12; i++) {
    const x = ((i % 3) - 1) * 226, y = 392 - Math.floor(i / 3) * 232, open = i * 2 <= k.done, b = p.panel(x, y, 212, 216, open ? (i === now && k.done < 24 ? 'main' : 'paper') : 'dull', 0); const a = p.image(x, y + 22, pic(ctx, 'pot.' + i), 0.29, 3); if (!open) { a.alpha = 0.22; p.image(x, y + 20, pic(ctx, 'lock'), 1, 5); }
    p.text(x, y - 76, say(POT[i].name, lang), 25, open ? PAL.ink : '#7c88a0', { room: 196 }); if (k.stamps.includes(i)) { const m = p.image(x + 74, y + 74, pic(ctx, 'stamp'), 0.42, 6); m.angle = -10; } else if (i * 2 + 1 < k.done) p.image(x + 80, y + 82, pic(ctx, 'tick'), 0.7, 6); else if (i === now && k.done % 2) p.image(x + 80, y + 82, pic(ctx, 'dot'), 0.6, 6);
    if (open) p.spot(x, y, 212, 216, () => go('cook', i), b);
  }
  if (k.done >= 6) p.text(0, -472, say(T.stamp, lang), 24, PAL.ink, { room: 660 });
  const list: [string, () => void][] = [[say(T.book, lang), () => go('book')]]; if (k.ended) list.push([say(T.ask, lang), () => go('ask')]); list.push([say(T.back, lang), () => go('title')]);
  list.forEach(([t, fn], i) => { const w = list.length > 2 ? 222 : 300; p.button((i - (list.length - 1) / 2) * (w + 14), -560, w, 80, t, fn, 'side', 28); }); p.back = () => go('title'); p.first(now); if (ctx.input.device !== 'touch') p.point(); return p;
}

/** Offered when the money is there; nothing is said about it before. */
export function shop(ctx: Ctx, done: () => void): Page | null {
  const lang = langOf(ctx), k = load(ctx), n = biggerSpoon(k); if (!n) return null; const p = new Page(ctx, 100); p.shade(0.55); p.panel(0, 20, 620, 760); p.text(0, 342, say(T.shop, lang), 44, PAL.ink, { font: 'title', room: 560 });
  const a = p.image(-130, 90, pic(ctx, 'spoon.' + k.spoon), 0.8, 4), b = p.image(110, 90, pic(ctx, 'spoon.' + n), 1, 4); a.angle = -10; b.angle = 8; a.alpha = 0.55; p.text(0, -168, `${spoonName(n, lang)}　${SPOONS[k.spoon].size} → ${SPOONS[n].size}`, 32, PAL.ink, { room: 560 }); p.text(0, -218, say(T.shopLine, lang, SPOONS[n].size), 25, '#4b5a80', { wrap: 540 });
  p.button(130, -302, 270, 92, '', () => { k.coins -= SPOONS[n].price; k.spoon = n; store(ctx, k); ctx.audio.play('buy'); p.kill(); done(); }, 'main'); p.image(66, -301, pic(ctx, 'coin'), 0.9, 6); p.text(100, -300, `${SPOONS[n].price}  ${say(T.buy, lang)}`, 30, PAL.ink, { align: 'left', room: 150 }); p.button(-150, -302, 240, 92, say(T.later, lang), () => { p.kill(); done(); }, 'side', 30); p.first(0); if (ctx.input.device !== 'touch') p.point(); return p;
}

export function book(ctx: Ctx, go: Go): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 20).awake(); back(ctx, 8); p.text(0, 584, say(T.book, lang), 46, PAL.ink, { font: 'title' }); p.panel(0, 30, 690, 1010, 'paper'); let any = false;
  for (let i = 0; i < 12; i++) { const n = k.notes[i], y = 492 - i * 82; if (i) p.keep(ctx.world.spawn({ x: 0, y: y + 41, layer: 22, shape: { kind: 'rect', width: 640, height: 2.5, color: '#b9c6da' } })); if (!n) continue; any = true; p.image(-296, y, pic(ctx, `b.${i}.0`), 1.2, 4); const one = (v: number): string => (i === POND ? say(T.fishes, lang, v) : tenths(v, lang)); p.text(-256, y + 16, say(POT[i].name, lang), 24, '#c0432f', { align: 'left', room: 560 }); p.text(-256, y - 16, say(T.note, lang, n[0], one(n[1]), one(n[2])), 24, PAL.ink, { align: 'left', room: 580 }); }
  if (!any) p.text(0, 40, say(T.empty, lang), 30, '#4b5a80'); p.button(0, -560, 300, 80, say(T.back, lang), () => go('shelf'), 'main', 30); p.back = () => go('shelf'); if (ctx.input.device !== 'touch') p.point(); return p;
}

/** The player's own small survey. Nothing about anybody is kept, only two counts for each question. */
export function survey(ctx: Ctx, go: Go, at: number): Page {
  const lang = langOf(ctx), k = load(ctx), p = new Page(ctx, 20).awake(), q = QUESTIONS[at], c = k.ask[at] ?? [0, 0], n = c[0] + c[1]; back(ctx, 6); p.text(0, 584, say(T.ask, lang), 44, PAL.ink, { font: 'title', room: 660 }); p.text(0, 512, say(T.askHow, lang), 25, PAL.ink, { wrap: 640 }); p.panel(0, 396, 660, 116, 'paper'); p.text(0, 397, say(q[0], lang), 38, PAL.ink, { font: 'title', room: 610 });
  for (const i of [0, 1]) { const x = i ? 172 : -172; p.button(x, -230, 320, 150, say(q[i + 1], lang), () => { c[i]++; k.ask[at] = c; store(ctx, k); ctx.audio.play(i ? 'bean1' : 'bean0'); go('ask', at); }, i ? 'main' : 'on', 38); for (let j = 0; j < Math.min(60, c[i]); j++) { const s = 44; p.keep(ctx.world.spawn({ x: (i ? 40 : -40) + (i ? 1 : -1) * (j % 6) * s, y: 40 + Math.floor(j / 6) * s * 0.62 - 90, layer: 23, shape: { kind: 'circle', radius: 13, color: i ? PAL.sun : PAL.mint } })); } }
  if (n) { const s = c[1] / n, h = half(n) / 100, w = 600, x = (v: number): number => -w / 2 + w * Math.max(0, Math.min(1, v)); p.panel(0, 268, 660, 96, 'paper', 0); p.keep(ctx.world.spawn({ x: (x(s - h) + x(s + h)) / 2, y: 276, layer: 23, shape: { kind: 'rect', width: Math.max(8, x(s + h) - x(s - h)), height: 32, color: PAL.pink, radius: 6 } })); p.keep(ctx.world.spawn({ x: x(s), y: 276, layer: 24, shape: { kind: 'rect', width: 6, height: 40, color: '#d9476a' } })); p.text(-300, 240, say(q[1], lang), 24, PAL.ink, { align: 'left', room: 200 }); p.text(200, 240, say(q[2], lang), 24, PAL.ink, { room: 200 }); p.text(0, 240, `${tenths(Math.max(0, s - h) * 100, lang)} – ${tenths(Math.min(1, s + h) * 100, lang)}`, 24, '#c0432f'); }
  p.text(0, -344, say(T.asked, lang, n) + (n >= 10 ? '　' + say(T.askWho, lang) : ''), 26, PAL.ink, { room: 650 }); p.button(-172, -436, 320, 78, say(T.askNext, lang), () => go('ask', (at + 1) % QUESTIONS.length), 'side', 28); p.button(172, -436, 320, 78, say(T.askClear, lang), () => { delete k.ask[at]; store(ctx, k); go('ask', at); }, 'side', 28); p.button(0, -560, 300, 80, say(T.back, lang), () => go('shelf'), 'side', 30); p.back = () => go('shelf'); if (ctx.input.device !== 'touch') p.point(); return p;
}

/** The soup day: everybody of the twelve pots at one long table. */
export function ending(ctx: Ctx, done: () => void): Page {
  const lang = langOf(ctx), p = new Page(ctx, 20).awake(); back(ctx, 11); ctx.audio.play('feast'); for (let i = 0; i < 12; i++) { const x = ((i % 4) - 1.5) * 172, y = 470 - Math.floor(i / 4) * 150, a = p.image(x, y - 60, pic(ctx, `g.${i}.1`), 0.7, Math.floor(i / 4)); a.alpha = 0; ctx.time.after(0.4 + i * 0.22, () => { if (!a.alive) return; ctx.audio.play(i % 2 ? 'bean1' : 'bean0'); void a.tween({ y, alpha: 1 }, 0.35, 'back'); }); }
  p.image(0, -110, pic(ctx, 'pot.11'), 0.72, 8); p.panel(0, -404, 670, 220, 'paper', 9); p.keep(write(ctx, 0, -352, say(T.end1, lang), 34, PAL.ink, 40, { font: 'title', wrap: 620 })); p.keep(write(ctx, 0, -442, say(T.end2, lang), 25, '#4b5a80', 40, { wrap: 610 })); ctx.time.after(3.6, () => { p.button(0, -574, 320, 84, say(T.back, lang), done, 'main', 32); if (ctx.input.device !== 'touch') p.point(); }); return p;
}
