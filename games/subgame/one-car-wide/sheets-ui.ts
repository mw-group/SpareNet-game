// The sheets that lie over a page: how to drive, and what is said at the door.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { hear } from './sounds';
import { canDig, keep, memory } from './store';
import { DIG, TRIPS } from './trips';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90), pics: [string, number, number][] = [['car0', 104, 68], ['sign', 44, 78], ['thanks', 74, 74], ['bus', 120, 70], ['bike', 56, 70], ['down', 54, 54]]; prepare(ctx, pics.map((q) => q[0])); p.veil('#0a1026b0'); p.plate(0, 0, 1120, 690, 'sheet'); p.text(0, 300, w.help, 48, { color: PAL.lamp, font: 'title', fit: 700 });
  w.helpLines.forEach((t, i) => { const y = 218 - i * 88; p.picture(-464, y, ...pics[i]); p.text(-376, y, t, 26, { color: PAL.cream, width: 890, align: 'left' }); }); const done = (): void => { p.close(); back(); }; p.button(0, -298, 280, 72, 'main', done, w.close, 31); p.back = done; return p;
}
export interface End { trip: number; daily: boolean; old: boolean; cargo: number; ok: boolean; sec: number; time: number; thanks: number; got: number; clean: boolean; all: boolean; stops: number }
export function resultSheet(ctx: Ctx, e: End): Panel {
  const w = TEXT[langOf(ctx)], mem = memory(ctx), p = new Panel(ctx, 80, 0.5); prepare(ctx, [`person${e.cargo}`, `parcel${e.cargo}`, `drawing${e.cargo}`, 'thanks', 'thanks-off', 'clock']); p.veil('#0a102699'); p.plate(0, 0, 1000, 660, 'sheet'); p.picture(-350, 120, `person${e.cargo}`, 230, 260); p.picture(-404, -44, `parcel${e.cargo}`, 92);
  p.text(110, 270, e.ok ? w.arrived : w.late, 54, { color: e.ok ? PAL.lamp : PAL.cream, font: 'title', fit: 680 }); const say = e.trip === 11 && e.ok ? `${w.replies[11]}\n${w.monk[0]}${e.stops}${w.monk[1]}` : w.replies[e.cargo]; p.text(120, 180, say, 29, { color: PAL.cream, width: 660 }); p.text(120, 94, w.time(e.sec, e.time), 32, { color: e.ok ? '#a8e0b0' : '#ffb0a0', fit: 640 });
  // Everybody who said thank you on the way lights up once more, from the foot to the top.
  const n = Math.min(12, e.thanks), step = 46, x0 = 120 - ((n - 1) * step) / 2; for (let i = 0; i < n; i++) { const a = p.picture(x0 + i * step, 34, 'thanks', 46); a.alpha = 0; ctx.time.after(0.3 + i * 0.16, () => { if (a.alive) { a.alpha = 1; hear(ctx, 'thanks', { volume: 0.35, rate: 1 + i * 0.05 }); } }); } p.text(120, n ? -16 : 26, `${w.thanks(e.thanks)}${!e.ok && e.thanks > 1 ? `  ${w.half}` : ''}`, 27, { color: PAL.cream, fit: 660 }); const have = Math.min(DIG, mem.thanks); for (let i = 0; i < DIG; i++) p.picture(-40 + i * 34, -66, i < have ? 'thanks' : 'thanks-off', 34); p.picture(-92, -66, 'thanks', 1).alpha = 0; p.text(258, -66, `${have} / ${DIG}`, 26, { color: PAL.lamp, align: 'left' }); prepare(ctx, ['spade']); p.picture(-92, -66, 'spade', 52, 58);
  if (e.clean) { const a = p.picture(-270, -110, `drawing${e.cargo}`, 116); a.angle = 6; p.text(150, -130, w.clean, 25, { color: PAL.lamp, width: 620 }); }
  const last = e.trip === TRIPS.length - 1, y = -262, again = (): void => ctx.goto('play', e.trip >= 0 ? { trip: e.trip } : { daily: true, old: e.old }), shop = (): void => ctx.goto('shop', e.all ? { end: true } : undefined); void canDig; void keep; if (e.ok) { p.button(250, y, 380, 88, 'main', () => (e.trip >= 0 && !last ? ctx.goto('play', { trip: e.trip + 1 }) : shop()), e.trip >= 0 && !last ? w.next : w.shop, 34); p.button(-40, y, 180, 88, 'side', again, w.again, 26); if (e.trip >= 0 && !last) p.button(-300, y, 300, 88, 'side', shop, w.shop, 28); } else { p.button(250, y, 380, 88, 'main', again, w.again, 34); p.button(-120, y, 300, 88, 'side', shop, w.shop, 28); } p.back = shop; return p;
}
export function noteSheet(ctx: Ctx, title: string, line: string, back: () => void): Panel { const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90, 0.5); prepare(ctx, ['temple', 'person11']); p.veil('#0a1026b0'); p.plate(0, 0, 900, 600, 'sheet'); p.picture(-40, 178, 'temple', 200, 178); p.picture(110, 142, 'person11', 96, 108); p.text(0, 48, title, 52, { color: PAL.lamp, font: 'title', fit: 760 }); p.text(0, -74, line, 28, { color: PAL.cream, width: 800 }); const done = (): void => { p.close(); back(); }; p.button(0, -226, 300, 84, 'main', done, w.close, 34); p.back = done; return p; }
