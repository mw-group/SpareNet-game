// The sheets that lie over a season: how to play, a rest, the end with its picture of all days, the account book.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import type { Past } from './rules';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90), pics: [string, number, number][] = [['bowl0', 62, 62], ['giant', 62, 82], ['nest1', 58, 42], ['load-stone', 80, 40], ['load-wood', 80, 40], ['work1', 76, 76]]; prepare(ctx, pics.map((q) => q[0])); p.veil('#3a2c24b0'); p.plate(0, 0, 1140, 690, 'sheet'); p.text(0, 300, w.help, 46, { color: '#c8562a', font: 'title', fit: 700 });
  w.helpLines.forEach((t, i) => { const y = 218 - i * 86; p.picture(-492, y, ...pics[i]); p.text(-426, y, t, 27, { color: PAL.ink, width: 940, align: 'left' }); }); const done = (): void => { p.close(); back(); }; p.button(0, -298, 280, 74, 'main', done, w.close, 32); p.back = done; return p;
}
export function restSheet(ctx: Ctx, back: () => void, again: () => void, out: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90), done = (): void => { ctx.platform.mayLeave(false); p.close(); back(); }; ctx.platform.mayLeave(true); prepare(ctx, ['giant-shut']); p.veil('#3a2c2490'); p.plate(0, 0, 720, 560, 'sheet'); p.picture(-230, -10, 'giant-shut', 190, 250); p.text(110, 200, w.pause, 48, { color: '#c8562a', font: 'title', fit: 400 }); let sub: Panel | null = null; const all = (on: boolean): void => { p.open = on; for (const a of p.all) a.visible = on; };
  const help = (): void => { all(false); sub = helpSheet(ctx, () => { all(true); sub = null; }); }; ([['main', w.resume, done], ['side', w.again, again], ['side', w.help, help], ['side', w.road, out]] as [string, string, () => void][]).forEach(([k, s, f], i) => p.button(110, 108 - i * 90, 400, 76, k, f, s, 29)); const own = p.update.bind(p); p.update = (dt: number): void => (sub ? sub.update(dt) : own(dt)); p.back = done; return p;
}
export interface End { win: boolean; head: string; why?: string; past: Past[]; days: number; left: number; keep: number; sealed: boolean; grain: number; note?: string; duo?: boolean }
/** All days in one picture: what I put out upwards in yellow, what they put out in blue, dots for what the day was worth. */
export function endSheet(ctx: Ctx, e: End, buttons: [string, string, () => void][]): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.6), n = e.past.length, gave = e.past.map((d, i) => ({ ...d, i })), dear = gave.reduce((a, b) => (b.price > a.price ? b : a), gave[0]), waste = gave.filter((d) => d.led === 0).reduce((a, d) => a + Math.max(0, d.mine - d.his - 1), 0); prepare(ctx, ['seal', 'grain', e.win ? 'giant-glad' : 'giant', 'man']); p.veil('#3a2c2470'); p.plate(0, 6, 1120, 672, 'sheet'); p.picture(-452, 208, e.win ? 'giant-glad' : 'giant', 124, 164);
  p.text(-350, e.why ? 268 : 238, e.head, 44, { color: '#c8562a', font: 'title', align: 'left', fit: 760 }); if (e.why) p.text(-350, 208, e.why, 28, { color: PAL.ink, align: 'left', fit: 780 });
  const x0 = -500, wide = 1000, step = Math.min(62, wide / Math.max(1, n)), base = -28, top = Math.max(6, ...gave.map((d) => Math.max(d.mine, d.his))), k = 128 / top; p.plate(0, 44, 1040, 200, 'slip', 1); const start = x0 + (wide - step * n) / 2;
  for (const d of gave) { const x = start + step * (d.i + 0.5), bw = step * 0.34; if (d === dear && n > 1) p.keep(ctx.world.spawn({ x, y: 46, shape: { kind: 'rect', width: step, height: 178, color: '#fbe0a0', radius: 8 }, layer: 82 })); for (const s of [0, 1]) { const v = Math.max(3, (s ? d.his : d.mine) * k); p.keep(ctx.world.spawn({ x: x + (s ? 0.5 : -0.5) * (bw + 2), y: base + v / 2, shape: { kind: 'rect', width: bw, height: v, color: s ? PAL.theirs : PAL.mine, radius: 3 }, layer: 83 })); } const y = base + Math.min(136, d.price * k); p.keep(ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 4.5, color: PAL.ink }, layer: 84 })); }
  p.text(-500, -88, n > 1 ? w.dear(dear.i + 1, dear.mine, dear.his) : '', 27, { color: PAL.ink, align: 'left', fit: e.duo ? 1000 : 660 }); if (!e.duo) p.text(-500, -132, waste ? w.waste(waste) : w.tight, 27, { color: PAL.ink, align: 'left', fit: 660 });
  if (!e.duo) { if (e.win) { const s = p.picture(250, -92, 'seal', 54); s.alpha = e.sealed ? 1 : 0.22; p.text(290, -92, e.sealed ? w.seal : w.sealNo(e.keep), 26, { color: PAL.ink, align: 'left', width: 230 }); } p.picture(250, -150, 'grain', 46); p.text(290, -150, e.grain ? w.grain(e.grain) : (e.note ?? ''), 28, { color: e.grain ? '#a8701a' : PAL.ink, align: 'left', fit: 230 }); p.text(-500, -176, w.left(e.left) + (e.note && e.grain ? `　${e.note}` : ''), 27, { color: PAL.ink, align: 'left', fit: 700 }); }
  const bw = Math.min(330, 1010 / buttons.length - 20); buttons.forEach(([kind, t, f], i) => p.button((i - (buttons.length - 1) / 2) * (bw + 20), -258, bw, 82, kind, f, t, 30)); p.first = Math.max(0, buttons.findIndex((q) => q[0] === 'main')); return p;
}
/** The account book: what its pages tell, and how the elder has been paying. */
export function bookSheet(ctx: Ctx, past: Past[], pages: number, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90), n = Math.min(8, past.length); prepare(ctx, ['book', 'up', 'downward', 'man']); p.veil('#3a2c24a0'); p.plate(0, 0, 940, 600, 'sheet'); p.picture(-390, 236, 'book', 70); p.text(20, 238, w.account, 44, { color: '#c8562a', font: 'title', fit: 700 }); p.text(0, 142, pages ? w.worthHow : w.noPage, 28, { color: PAL.ink, width: 840 });
  w.pages.forEach((t, i) => { const y = 62 - i * 48, on = i < pages; p.plate(-404, y, 40, 40, on ? 'done' : 'slot', 1); p.text(-404, y, `${i + 1}`, 26, { color: on ? PAL.ink : '#8d8269' }); const a = p.text(-368, y, t, 27, { color: PAL.ink, align: 'left', fit: 800 }); a.alpha = on ? 1 : 0.5; });
  if (pages >= 4 && n) { p.plate(0, -196, 880, 62, 'slip', 1); p.text(-420, -196, w.habit(n), 25, { color: PAL.ink, align: 'left', fit: 420 }); past.slice(-n).forEach((d, i) => { const off = d.his - d.price, x = 40 + i * 48; if (Math.abs(off) < 1) p.text(x, -196, '=', 30, { color: PAL.ink }); else p.picture(x, -196, off > 0 ? 'up' : 'downward', 32); }); }
  const done = (): void => { p.close(); back(); }; p.button(0, -258, 260, 66, 'main', done, w.close, 30); p.back = done; return p;
}
