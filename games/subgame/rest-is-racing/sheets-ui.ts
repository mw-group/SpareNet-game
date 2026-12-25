// What lies over the picture: how to run, a stop, and the strip of a finished race beside an older one.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { Band, clock } from './band';
import { clockAt, NOVA, snowAt, type Course, type Race } from './race';
import type { End, Setup } from './store';
import { memory } from './store';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 100, 0.3), pics = ['brake', 'sun', 'soup', 'led', 'moon', 'fox']; prepare(ctx, pics); p.veil('#120f2acc'); p.plate(0, 0, 1140, 676, 'sheet'); p.text(0, 280, w.help, 52, { font: 'title', fit: 800 }); w.helpLines.forEach((t, i) => { const x = i % 2 ? 30 : -530, y = 158 - Math.floor(i / 2) * 152; p.plate(x + 48, y, 92, 92, 'pale', 2); p.picture(x + 48, y, pics[i], 72, 72); const a = p.text(x + 110, y, t, 29, { align: 'left', width: 390 }); if (a.height > 146) { const s = 146 / a.height; a.scaleX = a.scaleY = s; a.x = x + 110 + (a.width * s) / 2; } }); const done = (): void => { p.close(); back(); }; p.button(0, -280, 320, 88, 'main', done, w.close, 38); p.back = done; return p;
}
export function restSheet(ctx: Ctx, back: () => void, again: () => void, out: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.25), leave = (f: () => void) => (): void => { p.close(); f(); }; ctx.platform.mayLeave(true); p.veil('#120f2aaa'); p.plate(0, 0, 780, 540, 'sheet'); p.text(0, 196, w.pause, 52, { font: 'title', fit: 600 }); let sub: Panel | null = null; const show = (on: boolean): void => { p.open = on; for (const a of p.all) a.visible = on; };
  p.button(0, 78, 660, 104, 'main', leave(back), w.resume, 42); p.button(-170, -50, 320, 98, 'side', (): void => { show(false); sub = helpSheet(ctx, () => { sub = null; show(true); }); }, w.help, 32); p.button(170, -50, 320, 98, 'side', again, w.again, 32); p.button(0, -170, 660, 98, 'side', out, w.out, 34); const own = p.update.bind(p); p.update = (dt: number): void => (sub ? sub.update(dt) : own(dt)); p.back = leave(back); return p;
}
export function endSheet(ctx: Ctx, r: Race, e: End, c: Course, set: Setup, buttons: [string, string, () => void][], out: () => void): Panel {
  const w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 80, 0.6), free = c.limit > 900, seed = Math.floor(r.s.t * 10); p.veil('#120f2a88'); p.plate(0, 10, 1160, 664, 'sheet'); prepare(ctx, ['coin', 'nova', 'led']); p.text(0, 290, e.last ? w.end[0] : e.won ? w.won[r.s.leads.length && seed % 5] : w.late[seed % 3], 50, { font: 'title', fit: 1000 });
  const t = p.text(e.prize ? -150 : 0, 224, free ? w.hours(e.time.toFixed(1)) : w.time(e.time.toFixed(1), `${c.limit}`), 38, { color: e.won ? PAL.pale : '#ff9d7a', fit: 560 }); void t; if (e.prize) { p.picture(176, 224, 'coin', 48); p.text(214, 224, w.earn(e.prize), 34, { align: 'left', color: PAL.gold, fit: 320 }); }
  const all = free ? e.time : Math.max(c.limit, e.time), strip = (y: number, h: number, pieces: { at: number; run: boolean }[], time: number, name: string, ring: number): void => { const b = new Band(ctx, 46, y, 900, h, 86, (q) => snowAt(c, q), free ? 1e4 : c.limit, c.start, 999, h > 80, all * 1.05); b.draw(time, pieces, 0, ring); for (const a of b.all) p.keep(a); p.text(-482, y, name, 28, { fit: 130 }); };
  const show = !e.won && e.worst >= 0 && (e.misses > 1 || set.kind !== 'race'); strip(130, 106, r.s.pieces, e.time, w.ours, show ? e.worst : -1); const nova = set.kind === 'race' && m.nova.includes(set.n); if (nova) strip(34, 60, NOVA[set.n].map((at, i) => ({ at, run: i % 2 === 0 })), c.nova, w.hers, -1); else if (e.old) strip(34, 60, e.old.pieces, e.old.time, w.yours, -1); p.text(46, nova || e.old ? -16 : 52, w.strip, 26, { color: '#b9b0e0', fit: 900 });
  let y = nova || e.old ? -72 : -10; const say = (s: string, color: string = PAL.pale): void => { const a = p.text(0, y, s, 30, { color, fit: 1040 }); void a; y -= 48; }; if (e.last) say(w.end[1], PAL.gold); if (e.nova) say(w.novaWon, PAL.gold); else if (set.kind === 'race' && e.won && !nova) say(w.novaIs(`${c.nova}`), '#b9b0e0'); if (e.led >= 0 && set.kind !== 'race' || e.led > 0) say(w.newLead(w.dogs[e.led][0]), PAL.ice); if (show) say(w.worst(clock(clockAt(c, e.worst))), PAL.gold); if (y > -160) { const q = p.text(50, y - 14, w.nova[(seed + set.n) % 8], 30, { fit: 860 }); p.picture(q.x - (q.width * q.scaleX) / 2 - 60, y - 14, 'nova', 84); }
  p.button(-480, -262, 110, 96, 'side', out, '←', 44); buttons.forEach(([k, l, f], i) => p.button(i ? 330 : -90, -262, 400, 100, k, f, l, 38)); p.first = buttons[0][0] === 'main' ? 1 : 2; p.back = out; return p;
}
