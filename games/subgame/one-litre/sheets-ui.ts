// The sheets that lie over a page: how to drive, and the end of a road with the four drivers' lines.
import type { Ctx } from '../../../engine/api/core';
import { outline, PAL, prepare } from './art';
import { LINES, type Driver } from './lines';
import { ROADS } from './roads';
import { hear } from './sounds';
import { keep, memory } from './store';
import type { Track } from './truck';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90), pics: [string, number, number][] = [['pedal-on', 104, 72], ['drop', 60, 63], ['truck-00', 132, 64], ['badge', 72, 72], ['clock', 60, 60], ['barrel', 66, 82]]; prepare(ctx, pics.map((q) => q[0]));
  p.veil('#0c1a20a0'); p.plate(0, 0, 1100, 690, 'sheet'); p.text(0, 300, w.help, 44, { color: PAL.blue, font: 'title', fit: 700 });
  w.helpLines.forEach((t, i) => { const y = 218 - i * 88; if (i === 4) { p.plate(-450, y, 116, 60, 'glass', 1); outline(ctx, 'help-road', 104, 40, (u) => 0.5 + 0.4 * Math.sin(u * 9), [[0.5, 0.68]], '#8fa9ad', '#52707a'); p.picture(-450, y + 4, 'help-road', 104, 40); p.keep(ctx.world.spawn({ x: -478, y: y + 8, shape: { kind: 'circle', radius: 9, color: PAL.amber }, layer: 96 })); } else p.picture(-450, y, ...pics[i]); if (i === 3) p.text(-450, y, '40', 32, { color: PAL.ink }); p.text(-364, y, t, 26, { color: PAL.ink, width: 870, align: 'left' }); });
  const done = (): void => { p.close(); back(); }; p.button(0, -298, 280, 72, 'main', done, w.close, 31); p.back = done; return p;
}
export interface End { road: number; ok: boolean; dry?: boolean; sec: number; left: number; got: number; qin: boolean; better: number; burnt: [number, number][]; track: Track; all: boolean; shop: boolean }
let shown = 0;
export function resultSheet(ctx: Ctx, e: End): Panel {
  const w = TEXT[langOf(ctx)], mem = memory(ctx), r = ROADS[e.road], p = new Panel(ctx, 80, 0.5), W = 760, X = 150, len = e.track.len; prepare(ctx, ['barrel', 'tick', 'drop', 'clock']); p.veil('#0c1a2088'); p.plate(0, 0, 1180, 690, 'sheet');
  p.text(-40, 292, e.ok ? w.arrived : e.dry ? w.dry : w.half, 46, { color: e.ok ? PAL.blue : PAL.ink, font: 'title', fit: 1000 });
  // The two things asked for, side by side, each with its own colour.
  if (!e.dry) { const a = p.text(-250, 226, w.leftLine(e.left, r.need), 30, { color: e.left >= r.need ? PAL.green : PAL.red, fit: 440 }), b = p.text(250, 226, w.timeLine(Math.round(e.sec), r.time), 30, { color: e.sec <= r.time ? PAL.green : PAL.red, fit: 440 }); void a; void b; } else p.text(0, 226, w.shortLine(r.need), 28, { color: PAL.ink, fit: 900 }).setText(e.track.len - 1 > 0 ? `${((e.burnt.length ? e.burnt[e.burnt.length - 1][1] : 0) / 1000).toFixed(1)} / ${(len / 1000).toFixed(1)} ${w.km}` : '');
  // The road, and under it who burnt where.
  const n = `end${++shown}`; let lo = 1e9, hi = -1e9; for (let x = 0; x <= len; x += 20) { lo = Math.min(lo, e.track.height(x)); hi = Math.max(hi, e.track.height(x)); } outline(ctx, n, W, 70, (u) => (e.track.height(u * len) - lo) / (hi - lo), r.zones.map((z) => [z.from / len, z.to / len] as [number, number]), '#a9bcbc', '#7d9698'); p.picture(X, 156, n, W, 70, 3);
  const rows: { who: Driver | 'you'; burn: [number, number][]; ml: string }[] = [{ who: 'you', burn: e.burnt, ml: e.dry ? '—' : String(1000 - e.left) }, ...(['qin', 'hui', 'feng'] as Driver[]).map((d) => ({ who: d, burn: LINES[e.road][d].burn, ml: String(LINES[e.road][d].used) }))];
  const names: Record<string, ReturnType<Panel['plate']>[]> = {}, paint = (): void => { for (const d of ['qin', 'hui', 'feng'] as Driver[]) names[d][1].alpha = mem.flags === d ? 1 : 0; };
  rows.forEach((q, i) => { const y = 92 - i * 54; p.plate(X, y, W, 30, 'row'); for (const [a, b] of q.burn) { const x0 = X - W / 2 + (W * a) / len, x1 = Math.max(x0 + 3, X - W / 2 + (W * Math.min(b, len)) / len); p.keep(ctx.world.spawn({ x: (x0 + x1) / 2, y, shape: { kind: 'rect', width: x1 - x0, height: 26, color: q.who === 'you' ? '#ee8a1a' : '#e8b878' }, layer: 84 })); }
    if (q.who !== 'you') { const d = q.who; names[d] = [p.plate(-410, y, 300, 48, 'card', 1), p.plate(-410, y, 300, 48, 'chosen', 1.5)]; p.spot(-410, y, 300, 50, () => { mem.flags = mem.flags === d ? '' : d; keep(ctx); paint(); }); } p.text(-540, y, w.who[q.who], q.who === 'you' ? 28 : 24, { color: PAL.ink, align: 'left', fit: 190 }); p.text(-276, y, q.ml, 26, { color: q.who === 'you' ? '#b05a08' : PAL.ink, align: 'right' }); }); paint(); p.text(X, -114, w.flagsTip, 23, { color: '#4c6066', fit: W });
  // Into the barrel, and what somebody has to say.
  p.picture(-500, -190, 'barrel', 92, 114); const pour = p.text(-428, -168, w.poured(0), 29, { color: '#b05a08', align: 'left', fit: 400 }); let k = 0; const run = (): void => { if (!pour.alive) return; k = Math.min(1, k + 0.05); pour.setText(w.poured(Math.round(e.got * k))); if (k < 1) ctx.time.after(0.05, run); }; pour.setText(w.poured(e.got)); pour.x = -428 + pour.width / 2; pour.setText(w.poured(0)); ctx.time.after(0.4, () => { hear(ctx, 'pour'); run(); }); p.text(-428, -206, e.better > 0 ? w.better(e.better) : w.barrel(mem.barrel), 25, { color: e.better > 0 ? PAL.green : PAL.ink, align: 'left', fit: 400 });
  const who: Driver = e.qin ? 'qin' : (['feng', 'hui', 'qin'] as Driver[])[(e.road + (mem.tries[e.road] ?? 0)) % 3], line = e.qin ? w.talk.qin[2] : who === 'qin' ? w.talk.qin[e.road % 2] : w.talk[who][(mem.tries[e.road] ?? 0) % w.talk[who].length]; prepare(ctx, [`truck-${who}`]); p.plate(270, -188, 560, 92, 'glass', 1); p.picture(66, -186, `truck-${who}`, 124, 60); p.text(330, e.qin ? -170 : -188, line, 24, { color: '#ffffff', width: 400 }); if (e.qin) p.text(330, -208, w.beat, 24, { color: '#ffd487', fit: 400 });
  const again = (): void => ctx.goto('play', { road: e.road }), last = e.road + 1 >= ROADS.length, y = -288; if (e.ok) { p.first = 3; p.button(330, y, 400, 82, 'main', () => (e.all ? ctx.goto('roads', { end: true }) : last ? ctx.goto('roads') : ctx.goto('play', { road: e.road + 1 })), last ? w.roads : w.next, 34); p.button(-20, y, 260, 82, 'side', again, w.again, 28); } else { p.first = 3; p.button(330, y, 400, 82, 'main', again, w.again, 34); p.button(-20, y, 260, 82, 'side', () => ctx.goto('roads'), w.roads, 28); } p.button(-340, y, 340, 82, e.shop ? 'warm' : 'side', () => ctx.goto('yard'), w.yard, 30); p.back = () => ctx.goto('roads'); return p;
}
export function noteSheet(ctx: Ctx, title: string, line: string, back: () => void): Panel { const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90, 0.5); prepare(ctx, ['kang', 'truck-00', 'wheel']); p.veil('#0c1a20a0'); p.plate(0, 0, 860, 520, 'sheet'); p.picture(0, 160, 'kang', 130); p.text(0, 50, title, 46, { color: PAL.blue, font: 'title', fit: 760 }); p.text(0, -56, line, 28, { color: PAL.ink, width: 760 }); const done = (): void => { p.close(); back(); }; p.button(0, -190, 300, 84, 'main', done, w.close, 34); p.back = done; return p; }
