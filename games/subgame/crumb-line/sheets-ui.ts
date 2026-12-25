// What lies over the blanket: the page before a picnic, how to play, a rest, and the end with the map of all smells.
import type { Ctx } from '../../../engine/api/core';
import { CELL, PAL, prepare } from './art';
import { H, KINDS, W, type Colony } from './colony';
import { PICNICS } from './meadow';
import { Panel } from './ui';
import { chalk, ground, sheet } from './view';
import { langOf, TEXT } from './words';

const VEIL = '#3f5a2a90';
/** Which ants come for the first time at this picnic. */
const fresh = (n: number): string[] => KINDS.filter((_, k) => k > 0 && (PICNICS[n].ants[k] ?? 0) > 0 && !PICNICS.slice(0, n).some((p) => (p.ants[k] ?? 0) > 0));
export function card(ctx: Ctx, n: number, go: () => void, out: () => void): Panel {
  const w = TEXT[langOf(ctx)], [name, text] = w.picnics[n], p = new Panel(ctx, 80, 0.4), kinds = fresh(n); prepare(ctx, [`mini${n + 1}`, ...kinds.map((k) => `ant-${k}-0`)]); p.veil(VEIL); p.plate(0, 0, 1110, 600, 'sheet'); p.picture(-262, 64, `mini${n + 1}`, 500, 309); p.text(24, 206, `${n + 1}　${name}`, 54, { font: 'title', color: PAL.cherry, align: 'left', fit: 500 }); const t = p.text(24, 0, text, 31, { color: PAL.ink, align: 'left', width: 490 }); t.y = 150 - t.height / 2; kinds.forEach((k, i) => { p.plate(84 + i * 150, -92, 132, 104, 'slip', 1); p.picture(84 + i * 150, -92, `ant-${k}-0`, 112, 85); });
  const start = (): void => { p.close(); go(); }; p.button(180, -222, 340, 96, 'main', start, w.start, langOf(ctx) === 'zh' ? 42 : 36); p.button(-420, -226, 160, 80, 'side', out, '←', 42); p.back = out; return p;
}
export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 100, 0.3), pics: [string, number, number][] = [['ant-plain-0', 84, 64], ['cloth', 80, 70], ['pen', 80, 70], ['mint', 78, 72], ['cake3', 84, 72]]; prepare(ctx, pics.map((q) => q[0])); p.veil(VEIL); p.plate(0, 0, 1140, 680, 'sheet'); p.text(0, 292, w.help, 50, { font: 'title', color: PAL.cherry, fit: 700 }); w.helpLines.forEach((t, i) => { const y = 200 - i * 94; p.picture(-486, y, ...pics[i]); p.text(-420, y, t, 29, { color: PAL.ink, align: 'left', width: 950 }); }); const done = (): void => { p.close(); back(); }; p.button(0, -284, 300, 78, 'main', done, w.close, 36); p.back = done; return p;
}
export function restSheet(ctx: Ctx, back: () => void, again: () => void, out: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.25), done = (): void => { ctx.platform.mayLeave(false); p.close(); back(); }; ctx.platform.mayLeave(true); prepare(ctx, ['granny-1', 'basket']); p.veil(VEIL); p.plate(0, 0, 820, 580, 'sheet'); p.picture(-250, 60, 'granny-1', 230, 254); p.picture(-250, -170, 'basket', 130); p.text(140, 212, w.pause, 54, { font: 'title', color: PAL.cherry, fit: 440 }); let sub: Panel | null = null; const show = (on: boolean): void => { p.open = on; for (const a of p.all) a.visible = on; };
  ([['main', w.resume, done], ['side', w.again, again], ['side', w.help, (): void => { show(false); sub = helpSheet(ctx, () => { sub = null; show(true); }); }], ['side', w.out, out]] as [string, string, () => void][]).forEach(([k, s, f], i) => p.button(140, 112 - i * 98, 430, 80, k, f, s, 33)); const own = p.update.bind(p); p.update = (dt: number): void => (sub ? sub.update(dt) : own(dt)); p.back = done; return p;
}
export interface End { good: boolean; head: string; lines: string[]; say?: string; stars: number; caps: number; cloth: number; hint?: number; hintText?: string }
export function endSheet(ctx: Ctx, c: Colony, e: End, buttons: [string, string, () => void][]): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.8), k = 0.6, x0 = -224, y0 = 78; prepare(ctx, ['cap', 'star', e.good ? 'boy-glad' : 'boy-oh', 'cake3', 'cake0', 'nest', 'bowl']); p.veil(VEIL); p.plate(0, 0, 1200, 700, 'sheet'); ground(ctx, c.g, e.cloth, x0, y0, k, 82, (a) => p.keep(a)); const s = c.s, sum = s.heat.map((v, i) => v + s.heatMine[i]), top = [...sum].sort((a, b) => b - a)[12] || 1, px = sheet(ctx, x0, y0, k, 88); chalk(px, sum, s.heat.map((v, i) => (s.heatMine[i] > v ? 1 : 0)), null, top);
  const at = (q: number[]): [number, number] => [x0 + (q[0] + 0.5 - W / 2) * CELL * k, y0 - (q[1] + 0.5 - H / 2) * CELL * k]; for (const q of s.nests) p.picture(...at(q), 'nest', 66, 63, 9); for (const q of c.g.bowls) p.picture(...at(q), 'bowl', 74, 63, 9); c.g.cakes.forEach((q, i) => p.picture(...at(q), s.cakes[i] > 0 ? 'cake3' : 'cake0', 86, 74, 9)); if (e.hint !== undefined && e.hint >= 0) { const [x, y] = at([e.hint % W, Math.floor(e.hint / W)]); for (let i = 0; i < 18; i++) p.keep(ctx.world.spawn({ x: x + Math.cos(i * 0.349) * 44, y: y + Math.sin(i * 0.349) * 44, shape: { kind: 'circle', radius: 4, color: PAL.cherry }, layer: 91 })); const low = y > y0, t = p.text(Math.max(-330, Math.min(-90, x)), y + (low ? -76 : 76), e.hintText!, 28, { color: PAL.cherry, fit: 520 }, 12); p.plate(t.x, t.y, t.width + 36, 48, 'slip', 11); }
  for (const [x, col, t] of [[-530, PAL.orange, w.mapReal], [-230, '#3e86be', w.mapMine]] as [number, string, string][]) { p.keep(ctx.world.spawn({ x, y: -150, shape: { kind: 'rect', width: 40, height: 18, color: col, radius: 8 }, layer: 82 })); p.text(x + 32, -150, t, 28, { color: PAL.ink, align: 'left', fit: 230 }); }
  p.text(352, 278, e.head, 46, { font: 'title', color: e.good ? PAL.cherry : '#5e7a3e', fit: 440 }); if (e.stars >= 0) for (let i = 0; i < 3; i++) { const a = p.picture(270 + i * 82, 204, 'star', 74); a.alpha = i < e.stars ? 1 : 0.18; } let y = e.stars >= 0 ? 134 : 206; if (e.say) { p.picture(222, 176, 'boy-oh', 84, 118); p.text(280, 186, e.say, 31, { color: PAL.ink, align: 'left', width: 260 }); y = 88; } for (const l of e.lines) { p.text(352, y, l, 32, { color: PAL.ink, fit: 420 }); y -= 50; } p.plate(352, -112, 300, 72, 'slip', 1); p.picture(246, -112, 'cap', 56); p.text(372, -112, `+${e.caps}`, 40, { color: PAL.ink });
  const bw = Math.min(330, 1140 / buttons.length - 18); buttons.forEach(([kind, t, f], i) => p.button((i - (buttons.length - 1) / 2) * (bw + 18), -262, bw, 90, kind, f, t, 34)); p.first = Math.max(0, buttons.findIndex((q) => q[0] === 'main')); return p;
}
