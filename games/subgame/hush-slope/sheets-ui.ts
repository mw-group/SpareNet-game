// What lies over the hill: the page before a day, how to play, a rest, and the evening's count.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import type { Plan } from './slope';
import { hear } from './sounds';
import { memory } from './store';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

const VEIL = '#16293f8c', WHO = [0, 1, 0, 1, 2, 0, 2, 2, 1, 3, 3, 0, 4, 3, 4];
export function introCard(ctx: Ctx, plan: Plan, n: number, mode: string, go: () => void, out: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.35), m = memory(ctx), k = n < 0 ? 0 : WHO[n] > 2 + m.gear.team ? 0 : WHO[n], story = n >= 0; prepare(ctx, [`team${k}`, 'heart', 'sun']); p.veil(VEIL); p.plate(0, 20, 640, 860, 'sheet');
  p.text(0, 396, story ? w.hill(n + 1) : w.more, 30, { color: '#5f7690' }); p.text(0, 328, story ? w.list[n][0] : w[mode as 'snow'][0], 66, { font: 'title', fit: 580 }); p.plate(0, 126, 560, 280, 'pale', 1); p.picture(-150, 122, `team${k}`, 208, 250); const q = p.text(110, 128, w.talk[k][(n + 15) % 3], 34, { width: 280 }); if (q.height > 220) q.scaleX = q.scaleY = 220 / q.height; p.text(-150, -24, w.team[k][0], 28, { color: '#5f7690', fit: 240 });
  const a = p.text(0, -120, story ? w.list[n][1] : w[mode as 'snow'][1], 34, { width: 560 }); if (a.height > 150) a.scaleX = a.scaleY = 150 / a.height; p.text(0, -232, w.goal(plan.need, plan.lost, plan.steps), 31, { fit: 580, color: PAL.red }); const start = (): void => { hear(ctx, 'step'); p.close(); go(); }; p.button(70, -336, 420, 104, 'main', start, w.start, 44); p.button(-226, -336, 124, 104, 'side', out, '←', 44); p.back = out; return p;
}
export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 100, 0.3), pics = ['steps', 'crack', 'hard-0', 'whistle', 'snow1-0', 'undo']; prepare(ctx, pics); p.veil(VEIL); p.plate(0, 0, 690, 1180, 'sheet'); p.text(0, 524, w.help, 58, { font: 'title', fit: 600 }); w.helpLines.forEach((t, i) => { const y = 412 - i * 156; p.picture(-280, y, pics[i], 78); const a = p.text(-222, y, t, 31, { align: 'left', width: 530 }); if (a.height > 146) { const s = 146 / a.height; a.scaleX = a.scaleY = s; a.x = -222 + (a.width * s) / 2; } }); const done = (): void => { p.close(); back(); }; p.button(0, -520, 340, 92, 'main', done, w.close, 38); p.back = done; return p;
}
export function restSheet(ctx: Ctx, back: () => void, again: () => void, out: () => void, ask: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.25), leave = (f: () => void) => (): void => { ctx.platform.mayLeave(false); p.close(); f(); }; ctx.platform.mayLeave(true); prepare(ctx, ['tea']); p.veil(VEIL); p.plate(0, 0, 600, 900, 'sheet'); p.picture(0, 356, 'tea', 110); p.text(0, 262, w.pause, 58, { font: 'title', fit: 520 }); let sub: Panel | null = null; const show = (on: boolean): void => { p.open = on; for (const a of p.all) a.visible = on; };
  ([['main', w.resume, leave(back)], ['side', w.ask, leave(ask)], ['side', w.again, again], ['side', w.help, (): void => { show(false); sub = helpSheet(ctx, () => { sub = null; show(true); }); }], ['side', w.out, out]] as [string, string, () => void][]).forEach(([k, s, f], i) => p.button(0, 150 - i * 122, 460, 102, k, f, s, 38)); const own = p.update.bind(p); p.update = (dt: number): void => (sub ? sub.update(dt) : own(dt)); p.back = leave(back); return p;
}
export interface End { won: boolean; kept: number; need: number; faces: number[]; lamps: number; coins: number; notes: string[]; word: string; face?: number; last: boolean; seed: number }
export function endSheet(ctx: Ctx, e: End, buttons: [string, string, () => void][], out: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.7), head = e.last ? w.endLine[0] : e.won ? w.won[e.seed % w.won.length] : w.dark[e.seed % w.dark.length]; prepare(ctx, ['lamp', 'dark', 'fire', 'coat', 'heart', ...e.faces.map((f) => `lost${f}`)]); p.veil('#16293fb0'); p.plate(0, 10, 670, 1010, 'sheet'); let h = p.text(0, 440, head, 52, { font: 'title' }); if (h.width > 600) { const one = h.width < 860; p.drop(h); h = p.text(0, 440, head, 48, { font: 'title', ...(one ? { fit: 600 } : { width: 600 }) }); } if (h.height > 130) h.scaleX = h.scaleY = 130 / h.height; if (e.won) hear(ctx, 'coins', { volume: 0.4 });
  p.plate(0, 240, 600, 230, 'pale', 1); p.picture(0, 200, 'fire', 104); e.faces.forEach((f, i) => { const s = i % 2 ? 1 : -1, k = Math.floor(i / 2) + 1; const d = e.faces.length > 4 ? 76 : 86; p.picture(s * (12 + k * d), 236, `lost${f}`, d + 16, (d + 16) * 1.2); }); p.text(0, 88, w.kept(e.kept, e.need), 36, { fit: 600, color: e.won ? PAL.ink : PAL.red });
  let y = 32; if (e.last) { const a = p.text(0, y, w.endLine[1], 31, { width: 600 }); a.y = y - a.height / 2 + 16; y -= a.height + 12; } for (const n of e.notes) { const a = p.text(0, y, n, 30, { width: 600, color: '#46617d' }); a.y = y - a.height / 2 + 16; y -= a.height + 8; } if (e.word && !e.last) { const a = p.text(0, y, `“${e.word}”`, 34, { width: 560 }); a.y = y - 6 - a.height / 2 + 16; y -= a.height + 14; }
  if (e.lamps) w.lamps.forEach((t, i) => { const x = (i - 1) * 206, on = !!(e.lamps & (1 << i)); p.picture(x, -196, on ? 'lamp' : 'dark', 88); p.text(x, -264, t, 27, { fit: 198, color: on ? PAL.ink : '#5f7690' }); }); if (e.coins) { p.picture(-60, -326, 'heart', 50); p.text(24, -326, `+${e.coins}`, 44); }
  const bw = 236; p.button(-262, -424, 100, 100, 'side', out, '←', 44); buttons.forEach(([kind, l, f], i) => p.button(-76 + i * (bw + 12) + (i ? 14 : 0), -424, i ? 262 : bw, 100, kind, f, l, 36)); p.first = 2; p.back = out; return p;
}
