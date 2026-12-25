// What lies over the street: how to drive, a stop at the kerb, and the tracks of a ride with its count.
import type { Ctx } from '../../../engine/api/core';
import { PAL, put, trace } from './art';
import { prepare } from './art';
import type { Call, Node } from './city';
import { MapView } from './map';
import { hear } from './sounds';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

const VEIL = '#1f4a4399';
export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 100, 0.3), pics = ['helm0', 'helm1', 'call0', 'shut', 'arrow', 'dot0']; prepare(ctx, pics); p.veil(VEIL); p.plate(0, 0, 1120, 668, 'sheet'); p.text(0, 276, w.help, 54, { font: 'title', fit: 800 }); w.helpLines.forEach((t, i) => { const x = i % 2 ? 40 : -510, y = 150 - Math.floor(i / 2) * 148; p.picture(x + 42, y, pics[i], i === 5 ? 44 : 76, i === 5 ? 44 : i === 4 ? 64 : 76); const a = p.text(x + 96, y, t, 30, { align: 'left', width: 380 }); if (a.height > 140) { const s = 140 / a.height; a.scaleX = a.scaleY = s; a.x = x + 96 + (a.width * s) / 2; } }); const done = (): void => { p.close(); back(); }; p.button(0, -272, 320, 88, 'main', done, w.close, 38); p.back = done; return p;
}
export function restSheet(ctx: Ctx, back: () => void, again: () => void, map: () => void, out: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.25), leave = (f: () => void) => (): void => { p.close(); f(); }; ctx.platform.mayLeave(true); prepare(ctx, ['tea']); p.veil(VEIL); p.plate(0, 0, 860, 560, 'sheet'); p.picture(-300, 190, 'tea', 100); p.text(20, 196, w.pause, 52, { font: 'title', fit: 480 }); let sub: Panel | null = null; const show = (on: boolean): void => { p.open = on; for (const a of p.all) a.visible = on; };
  ([['main', w.resume, leave(back)], ['side', w.again, again], ['side', w.map, map], ['side', w.help, (): void => { show(false); sub = helpSheet(ctx, () => { sub = null; show(true); }); }], ['side', w.out, out]] as [string, string, () => void][]).forEach(([k, s, f], i) => (i ? p.button(-196 + ((i - 1) % 2) * 392, -66 - Math.floor((i - 1) / 2) * 116, 372, 98, k, f, s, 34) : p.button(0, 62, 764, 104, k, f, s, 42))); const own = p.update.bind(p); p.update = (dt: number): void => (sub ? sub.update(dt) : own(dt)); p.back = leave(back); return p;
}
export interface End { won: boolean; lost: boolean; time: number; limit: number; hits: number; gold: number; track: number[]; framed: boolean; notes: string[]; word: string; last: boolean; seed: number; call: Call; to: Node | null }
/** The ride once more from right above: white the front's track, red the tail's, gold where they lie in one. */
export function endSheet(ctx: Ctx, e: End, buttons: [string, string, () => void][], out: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.6); p.veil('#1f4a43b0'); p.plate(0, 0, 1180, 684, 'sheet'); const S = 1.12, m = new MapView(ctx, p, -300, 26, S, e.call, [], e.to), n = e.track.length / 4; if (n > 3) { put(ctx, 'trace', trace(e.track, 474 * S, 510 * S, (x, y) => [(x + 37) * S, (469 - y) * S])); p.picture(-300, 26, 'trace', 474 * S, 510 * S, 5); }
  prepare(ctx, ['star', 'clock', 'lamp']); const how = p.text(-300, -302, w.how, 26, { fit: 520 }); void how; const x = 300; const head = e.last ? w.end[0] : e.lost ? w.scratch : e.won ? w.won[e.hits ? 1 + (e.seed % 4) : e.seed % 5] : w.late[e.seed % 3], h = p.text(x, 276, head, 46, { font: 'title', fit: 540 }); void h; if (!e.won) hear(ctx, 'late');
  let y = 216; const row = (t: string, c: string = PAL.black, size = 34): void => { const a = p.text(x, y, t, size, { width: 520, color: c }); a.y = y - a.height / 2 + 14; y -= a.height + 10; }; if (!e.lost) row(e.limit ? w.time(Math.round(e.time), e.limit) : w.secs(Math.round(e.time)), e.won ? PAL.black : PAL.red, 38); row(e.hits ? w.hits(e.hits) : w.clean); if (e.gold >= 0) row(w.gold(Math.round(e.gold * 100)), '#8a5f00'); if (e.framed) row(w.framed, PAL.red, 30); if (e.last) row(w.end[1], PAL.black, 30); for (const t of e.notes) row(t, '#2f6b5d', 30); if (!e.last && y > -90) { y -= 10; const t = `“${e.word}”`, a = p.text(x, y, t, 32, { color: '#5a5148' }); if (a.width > 620) { p.drop(a); row(t, '#5a5148', 32); } else { if (a.width > 530) a.scaleX = a.scaleY = 530 / a.width; a.y = y - 6; } }
  p.button(74, -276, 92, 96, 'side', out, '←', 44); buttons.forEach(([k, l, f], i) => p.button(i ? 446 : 232, -276, i ? 230 : 190, 96, k, f, l, 34)); p.first = 2; p.back = out; let t = 0; const own = p.update.bind(p); p.update = (dt: number): void => { t += dt; if (n > 3) { const k = Math.min(n - 1, Math.floor((Math.min(1, t / 4) ** 0.9) * (n - 1))); m.truck({ x: e.track[k * 4], y: e.track[k * 4 + 1], a: 0, b: 0, v: 0, d: 0, e: 0 }, false); } own(dt); }; return p;
}
