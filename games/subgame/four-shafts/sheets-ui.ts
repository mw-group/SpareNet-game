// The sheets that lie over the loom: how to weave, choosing yarn, cutting a cloth off, a cloth that is done.
import type { Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { PAL, prepare, yarnBall } from './art';
import { hear } from './sounds';
import { HOOKS, keep, memory, type Item } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';
import { CUTS, weave, YARNS } from './yarn';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90), pics: [string, number, number][] = [['heald1', 62, 70], ['foot0', 84, 56], ['shuttle', 110, 28], ['done', 48, 48], ['hand', 54, 64], ['compare', 52, 52]]; prepare(ctx, pics.map((q) => q[0])); p.veil('#2b314890'); p.plate(0, 0, 1120, 690, 'sheet'); p.text(0, 302, w.help, 46, { color: PAL.madder, font: 'title', fit: 700 }); w.helpLines.forEach((t, i) => { const y = 218 - i * 88; p.picture(-466, y, ...pics[i]); p.text(-378, y, t, 27, { color: PAL.ink, width: 890, align: 'left' }); }); const done = (): void => { p.close(); back(); }; p.button(0, -300, 280, 72, 'main', done, w.close, 31); p.back = done; return p;
}
export interface End { yarn: number; opened?: 'free' | 'four' | 'sixteen' | 'charts'; n: number; chart: boolean; next: number; all: boolean; again(): void }
/** Lies over the loom only; the two cloths beside it stay in sight, there is nothing between them any more. */
export function endSheet(ctx: Ctx, e: End): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.4), x = 236, rows = [e.yarn >= 0, !!e.opened, e.all].filter(Boolean).length, H = 250 + rows * 92 + (e.all ? 70 : 0); p.plate(x, 0, 740, H, 'sheet'); let y = H / 2 - 62; p.text(x, y, e.chart ? w.chartDone : w.done, 44, { color: PAL.madder, font: 'title', fit: 680 }); y -= 92;
  if (e.yarn >= 0) { prepare(ctx, [`yarn${e.yarn}`]); const a = p.picture(x - 250, y, `yarn${e.yarn}`, 78); a.scaleX = a.scaleY *= 0.4; void a.tween({ scaleX: a.scaleX / 0.4, scaleY: a.scaleY / 0.4 }, 0.5, 'back'); p.text(x + 40, y, w.got(w.yarns[e.yarn]), 31, { color: PAL.ink, fit: 480 }); y -= 88; }
  if (e.opened) { const t = p.text(x, y, w.opened[e.opened], 27, { color: PAL.ink, width: 640 }); p.plate(x, y, 680, t.height + 24, 'next'); y -= 92; } if (e.all) { p.text(x, y - 26, `${w.endTitle}\n${w.endLine}`, 24, { color: PAL.ink, width: 690 }); }
  const by = -H / 2 + 64, to = e.chart ? 'charts' : 'samples'; if (e.next >= 0 && !e.opened) { p.button(x + 150, by, 330, 84, 'main', () => ctx.goto('loom', { sample: e.next }), w.next, 33); p.button(x - 170, by, 260, 84, 'side', () => ctx.goto(to), w.board, 28); } else { p.button(x + 130, by, 330, 84, 'main', () => ctx.goto(to), e.chart ? w.charts : w.board, 31); p.button(x - 180, by, 250, 84, 'side', e.again, w.again, 28); } p.back = () => ctx.goto(to); return p;
}
export function dyeSheet(ctx: Ctx, slots: string[], yarns: string[], put: (slot: number, c: string) => void, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.2), list = [...new Set(yarns)]; let at = 0; p.veil('#2b314850'); p.plate(-300, 0, 640, 690, 'sheet'); p.text(-300, 304, w.dye, 42, { color: PAL.madder, font: 'title', fit: 500 }); const x0 = -300 - ((slots.length - 1) * 130) / 2, balls = slots.map((c, i) => p.picture(x0 + i * 130, 206, yarnBall(ctx, c), 92)), rim = p.plate(x0, 206, 116, 116, 'next', 2); prepare(ctx, ['heald0', 'foot0']);
  slots.forEach((_, i) => { p.spot(x0 + i * 130, 206, 122, 122, () => { at = i; rim.x = x0 + i * 130; }, [balls[i]]); if (slots.length > 2) p.picture(x0 + i * 130 + 38, 164, i < 2 ? 'heald0' : 'foot0', 34, i < 2 ? 40 : 24, 6); });
  list.forEach((c, i) => { const x = -554 + (i % 7) * 85, y = 88 - Math.floor(i / 7) * 88, a = p.picture(x, y, yarnBall(ctx, c), 72); p.spot(x, y, 82, 84, () => { put(at, c); balls[at].setImage(yarnBall(ctx, c)); }, [a]); }); const done = (): void => { p.close(); back(); }; p.button(-300, -292, 260, 76, 'main', done, w.close, 31); p.back = done; return p;
}
/** What a cloth becomes, as a picture. */
export function madeOf(ctx: Ctx, name: string, item: Item, color: (warp: boolean, v: number) => string, cut: number, size = 130, fine = 7): string { const n = Math.ceil((size * 2) / fine); paint(ctx).write(name, weave(item.d, color, n, n, fine, CUTS[cut], cut === 4 || cut === 0 ? 0.12 : 0.05), { width: size, height: size }); return name; }
export const colorOf = (item: Item) => (warp: boolean, v: number): string => item.dye[warp || item.dye.length < 5 ? v : v] ?? item.dye[0];
export function cutSheet(ctx: Ctx, item: Item, color: (warp: boolean, v: number) => string, loose: boolean, hanging: number, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.2), mem = memory(ctx), full = hanging >= HOOKS; p.veil('#2b314890'); p.plate(0, 0, 980, 700, 'sheet'); p.text(0, 304, w.cutWhat, 46, { color: PAL.madder, font: 'title', fit: 700 }); if (full || loose) { const t = p.text(0, 236, full ? w.full : w.cutLoose, 26, { color: '#8a3a24', fit: 800 }); void t; }
  if (!full) CUTS.forEach((_, i) => { if (loose && i !== 5) return; const k = loose ? 1 : i % 3, x = -290 + k * 290, y = loose ? 0 : 132 - Math.floor(i / 3) * 224, a = p.picture(x, y + 14, madeOf(ctx, `cut${i}`, item, color, i, 150), 150), t = p.text(x, y - 82, w.cuts[i], 27, { color: PAL.ink, fit: 240 }), b = p.plate(x, y, 262, 212, 'side', 2); p.spot(x, y, 262, 212, () => { hear(ctx, 'snip'); mem.wall.push({ d: item.d, dye: [color(true, 0), color(true, 1), color(false, 0), color(false, 1)], cut: i }); mem.visits++; keep(ctx); ctx.platform.event('made', { cut: i }); ctx.goto('shop'); }, [a, t, b]); }); const done = (): void => { p.close(); back(); }; p.button(0, -292, 260, 72, full || loose ? 'main' : 'side', done, w.close, 29); p.back = done; return p;
}
void YARNS;
