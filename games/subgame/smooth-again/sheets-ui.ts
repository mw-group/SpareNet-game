// What lies over the ice: the poster of the evening before the doors open, how to play, a break, and the ticket at the end.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { crowd, EVENINGS } from './evenings';
import { H, W } from './rink';
import { hear } from './sounds';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

export type Row = [string, string];
const VEIL = '#0b1c2cb8';
/** The poster of one evening, a small plan of the rink with old Song's line, and what is new. */
export function nightCard(ctx: Ctx, n: number, go: () => void, out: () => void): Panel {
  const w = TEXT[langOf(ctx)], t = w.nights[n], e = EVENINGS[n], p = new Panel(ctx, 80, 0.4); prepare(ctx, [`card${n + 1}`, 'song', 'skate']); p.veil(VEIL); p.plate(0, 0, 1080, 610, 'sheet'); p.plate(-322, 74, 376, 304, 'navy', 1); p.picture(-322, 76, `card${n + 1}`, 360, 288); p.plate(-466, 254, 84, 84, 'main', 6); p.text(-466, 256, `${n + 1}`, 48, { color: PAL.white }, 8);
  p.text(-90, 232, t.name, 62, { font: 'title', color: PAL.coral, align: 'left', fit: 590 }); const a = p.text(-90, 0, t.fresh, 29, { color: PAL.navy, align: 'left', width: 612 }); a.y = 176 - a.height / 2;
  if (e.zones.length) { const cx = 30, cy = -96, k = 12; p.plate(cx, cy, W * k + 16, H * k + 16, 'slot', 1); p.keep(ctx.world.spawn({ x: cx, y: cy, shape: { kind: 'rect', width: W * k, height: H * k, color: PAL.white, radius: 8 }, layer: 83 })); e.zones.forEach((z, i) => { const c = z.call === 'blue' ? '#2f6fd0' : PAL.coral; let x: number, y: number; if (z.box) { x = (z.box[0] + z.box[2]) / 2 - W / 2; y = H / 2 - (z.box[1] + z.box[3]) / 2; const s = p.keep(ctx.world.spawn({ x: cx + x * k, y: cy + y * k, shape: { kind: 'rect', width: (z.box[2] - z.box[0]) * k, height: (z.box[3] - z.box[1]) * k, color: c, radius: 6 }, layer: 84 })); s.alpha = 0.6; } else { x = 0; y = 0; const s = p.keep(ctx.world.spawn({ x: cx, y: cy, shape: { kind: 'circle', radius: z.ring![2] * k, color: c }, layer: 85 })); s.alpha = 0.75; } if (e.zones.length > 1) p.text(cx + x * k, cy + y * k, `${i + 1}`, 34, { color: PAL.navy }, 7); }); p.picture(218, -96, 'song', 100, 106); const b = p.text(282, 0, t.line, 27, { color: PAL.navy, align: 'left', width: 230 }); b.y = -96; }
  else { p.picture(-60, -100, 'skate', 60); p.text(-14, -100, w.crowd(crowd(e)), 34, { color: PAL.navy, align: 'left' }); }
  const start = (): void => { p.close(); go(); }; p.button(-322, -226, 376, 92, 'main', start, w.open, 42); p.button(414, -240, 180, 70, 'tab', out, '←', 38); p.back = out; return p;
}
export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 100, 0.3), pics = ['star', 'skate', 'song', 'drop', 'bell']; prepare(ctx, pics); p.veil(VEIL); p.plate(0, 0, 1080, 660, 'sheet'); p.text(0, 278, w.help, 46, { font: 'title', color: PAL.coral, fit: 700 }); w.helpLines.forEach((t, i) => { const y = 188 - i * 92; p.plate(-458, y, 76, 76, i % 2 ? 'teal' : 'navy', 1); p.picture(-458, y + 2, pics[i], 56); p.text(-400, y, t, 28, { color: PAL.navy, align: 'left', width: 880 }); }); const done = (): void => { p.close(); back(); }; p.button(0, -278, 300, 76, 'main', done, w.close, 34); p.back = done; return p;
}
export function restSheet(ctx: Ctx, back: () => void, again: () => void, out: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.25), done = (): void => { ctx.platform.mayLeave(false); p.close(); back(); }; ctx.platform.mayLeave(true); p.veil(VEIL); p.plate(0, 0, 560, 580, 'sheet'); p.plate(0, 220, 560, 100, 'teal', 1); p.text(0, 220, w.pause, 48, { font: 'title', color: PAL.white, fit: 480 }); let sub: Panel | null = null; const show = (on: boolean): void => { p.open = on; for (const a of p.all) a.visible = on; };
  ([['main', w.resume, done], ['side', w.again, again], ['side', w.help, (): void => { show(false); sub = helpSheet(ctx, () => { sub = null; show(true); }); }], ['side', w.stop, out]] as [string, string, () => void][]).forEach(([k, s, f], i) => p.button(0, 104 - i * 102, 440, 82, k, f, s, 32)); const own = p.update.bind(p); p.update = (dt: number): void => (sub ? sub.update(dt) : own(dt)); p.back = done; return p;
}
export interface End { good: boolean; head: string; score?: number; need?: number; rows: Row[]; marks?: number; coins?: number; have?: number; note?: string; card: number; name?: string; shape?: (x: number, y: number) => boolean }
/** A big entrance ticket, its stub torn off at the right with the number on it. */
export function endSheet(ctx: Ctx, e: End, buttons: [string, string, () => void][]): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.7), stub = e.score !== undefined; prepare(ctx, [`card${e.card}`, 'skate', 'coin', 'star']); p.veil(VEIL); p.plate(0, 50, 1140, 500, 'sheet'); if (e.shape) { p.plate(-404, 70, 300, 236, 'teal', 1); for (let gy = 0; gy < 24; gy++) for (let gx = 0, from = -1; gx <= 40; gx++) { const on = gx < 40 && e.shape(gx / 2 + 0.25 - W / 2, gy / 2 + 0.25 - H / 2); if (on && from < 0) from = gx; if (!on && from >= 0) { p.keep(ctx.world.spawn({ x: -404 + ((from + gx) / 4 - W / 2) * 14, y: 70 - (gy / 2 + 0.25 - H / 2) * 14, shape: { kind: 'rect', width: (gx - from) * 7, height: 7.4, color: PAL.cream }, layer: 84 })); from = -1; } } } else { p.picture(-404, 70, `card${e.card}`, 300, 240); if (!e.good) p.all[p.all.length - 1].alpha = 0.55; } p.text(-404, -92, e.name ?? w.nights[e.card - 1].name, 30, { color: PAL.navy, fit: 300 });
  p.text(-222, 238, e.head, 46, { font: 'title', color: e.good ? PAL.coral : PAL.teal, align: 'left', fit: stub ? 462 : 740 }); const wide = stub ? 470 : 700; e.rows.forEach(([a, b], i) => { const y = stub ? 168 - i * 50 : 130 - i * 90; p.text(-222, y, a, stub ? 29 : i ? 38 : 56, { color: PAL.navy, align: 'left', fit: b ? wide - 130 : wide }); if (b) p.text(-222 + wide, y, b, 29, { color: PAL.navy, align: 'right' }); });
  if (stub) {
    p.plate(424, 50, 292, 500, e.good ? 'main' : 'teal', 1); for (let i = 0; i < 12; i++) p.keep(ctx.world.spawn({ x: 268, y: 280 - i * 42, shape: { kind: 'circle', radius: 8, color: '#17324a' }, layer: 83 })); p.text(424, 176, `${e.score}`, 124, { color: PAL.white }); p.text(424, 78, w.need(e.need!), 30, { color: PAL.cream }); if (e.coins !== undefined) { p.picture(330, -40, 'coin', 58); p.text(446, -40, `+${e.coins}`, 44, { color: PAL.white }); p.text(424, -108, w.total(e.have!), 26, { color: PAL.cream, fit: 260 }); }
    if (e.marks !== undefined && e.marks >= 0) w.skates.forEach((t, i) => { const on = !!(e.marks! & (1 << i)), x = -146 + i * 156, a = p.picture(x, -62, 'skate', 62), b = p.text(x, -112, t, 25, { color: PAL.navy, fit: 150 }); a.alpha = on ? 1 : 0.18; b.alpha = on ? 1 : 0.6; if (on) p.picture(x + 32, -38, 'star', 28, 28, 6); }); if (e.note) p.text(-222, -168, e.note, 27, { color: PAL.teal, align: 'left', fit: 476 });
  }
  const bw = Math.min(330, 1130 / buttons.length - 18); buttons.forEach(([k, t, f], i) => p.button((i - (buttons.length - 1) / 2) * (bw + 18), -278, bw, 88, k, f, t, 32)); p.first = Math.max(0, buttons.findIndex((q) => q[0] === 'main')); void hear; return p;
}
