// What lies over the map: the page before a night, how to play, a rest, and the morning's reckoning.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import type { Night } from './river';
import { hear } from './sounds';
import { Panel } from './ui';
import { langOf, TEXT } from './words';

const VEIL = '#12224099', WHO = [0, 0, 1, 0, 0, 1, 1, 2, 2, 2, 2, 3];
export function introCard(ctx: Ctx, night: Night, n: number, title: string, go: () => void, out: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.4), who = n < 0 ? 0 : WHO[n], text = n < 0 ? [night.gates?.length ? w.traits.gates : '', night.bridge !== undefined ? w.traits.bridge : '', night.fog ? w.traits.fog : '', night.pair ? w.traits.pair : ''].filter(Boolean).slice(0, 3).join('\n') || w.traits.plain : w.list[n][1]; prepare(ctx, [`rider${who}`, 'lamp']); p.veil(VEIL); p.plate(0, 10, 1060, 580, 'sheet'); p.plate(-360, 60, 230, 270, 'pale', 1); p.picture(-360, 56, `rider${who}`, 214, 238); p.text(-360, -104, w.riders[who], 30, { fit: 200, color: PAL.blue });
  p.text(-210, 214, title || w.night(n + 1), 32, { align: 'left', color: PAL.blue, fit: 640 }); p.text(-210, 146, n < 0 ? w.asks(night.need, night.n) : w.list[n][0], 62, { font: 'title', align: 'left', fit: 660 }); if (n >= 0) { p.picture(-190, 66, 'lamp', 48); p.text(-154, 66, w.asks(night.need, night.n), 34, { align: 'left', fit: 600, color: PAL.red }); } const a = p.text(-210, 0, text, 31, { align: 'left', width: 660 }); a.y = 22 - a.height / 2; if (n >= 0) p.text(-210, a.y - a.height / 2 - 40, w.list[n][2], 29, { align: 'left', fit: 660, color: PAL.blue });
  const start = (): void => { hear(ctx, 'ride'); p.close(); go(); }; p.button(120, -204, 400, 100, 'main', start, w.start, 42); p.button(-430, -208, 130, 84, 'side', out, '←', 42); p.back = out; return p;
}
export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 100, 0.3), pics = ['bags', 'drop', 'horse', 'duck', 'lamp']; prepare(ctx, pics); p.veil(VEIL); p.plate(0, 0, 1180, 690, 'sheet'); p.text(0, 292, w.help, 52, { font: 'title', fit: 700 }); w.helpLines.forEach((t, i) => { const y = 204 - i * 98; p.picture(-520, y, pics[i], 72); p.text(-460, y, t, 29, { align: 'left', width: 1010 }); }); const done = (): void => { p.close(); back(); }; p.button(0, -288, 300, 78, 'main', done, w.close, 34); p.back = done; return p;
}
export function restSheet(ctx: Ctx, back: () => void, again: () => void, out: () => void, story: boolean): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.25), done = (): void => { ctx.platform.mayLeave(false); p.close(); back(); }; ctx.platform.mayLeave(true); prepare(ctx, ['folk3', 'lamp']); p.veil(VEIL); p.plate(0, 0, 840, 580, 'sheet'); p.plate(-250, -10, 250, 330, 'pale', 1); p.picture(-250, -26, 'folk3', 220, 245); p.picture(-250, 210, 'lamp', 96); p.text(140, 212, w.pause, 56, { font: 'title', fit: 440 }); let sub: Panel | null = null; const show = (on: boolean): void => { p.open = on; for (const a of p.all) a.visible = on; };
  ([['main', w.resume, done], ...(story ? [['side', w.again, again]] : []), ['side', w.help, (): void => { show(false); sub = helpSheet(ctx, () => { sub = null; show(true); }); }], ['side', w.out, out]] as [string, string, () => void][]).forEach(([k, s, f], i) => p.button(150, 112 - i * 98, 440, 80, k, f, s, 33)); const own = p.update.bind(p); p.update = (dt: number): void => (sub ? sub.update(dt) : own(dt)); p.back = done; return p;
}
export interface End { won: boolean; saved: number; need: number; wasted: number; lamps: number; gates: boolean; coins: number; extra: string; gift: number; seed: number }
export function endSheet(ctx: Ctx, e: End, buttons: [string, string, () => void][]): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 80, 0.7), last = e.extra === 'end', head = last ? w.ended[0] : e.won ? w.won[e.seed % w.won.length] : w.fail[e.seed % w.fail.length]; prepare(ctx, ['lamp', 'dark', 'coin', 'flags', 'rider0', 'rider1', 'rider2', 'rider3', ...(e.gift >= 0 ? [`gift${e.gift}`] : [])]); p.veil('#12224066'); p.plate(0, 20, 1080, 560, 'sheet'); p.text(0, 236, head, 54, { font: 'title', fit: 960 }); if (e.won && !last) hear(ctx, 'coins', { volume: 0.5 });
  if (last) { [0, 1, 2, 3].forEach((k) => p.picture(-300 + k * 200, 104, `rider${k}`, 150, 167)); p.text(0, -52, w.ended[1], 31, { width: 900 }); }
  else {
    p.text(-150, 158, w.kept(e.saved, e.need), 36, { fit: 620, color: e.won ? PAL.blue : PAL.red }); p.text(-150, 106, w.wasted(e.wasted), 30, { fit: 620 }); if (e.lamps) [w.lamps[0], w.lamps[1], e.gates ? w.lamps[2] : w.lamps[3]].forEach((t, i) => { const x = -390 + i * 240, on = !!(e.lamps & (1 << i)); p.picture(x, 18, on ? 'lamp' : 'dark', 88); p.text(x, -52, t, 28, { fit: 226, color: on ? PAL.ink : PAL.blue }); }); else { p.picture(-150, 10, e.won ? 'lamp' : 'flags', e.won ? 100 : 160, e.won ? 100 : 118); }
    if (e.coins) { p.plate(382, 130, 220, 90, 'pale', 1); p.picture(320, 130, 'coin', 58); p.text(404, 130, `+${e.coins}`, 44); } if (e.gift >= 0) { p.plate(382, -6, 250, 156, 'pale', 1); p.picture(382, 14, `gift${e.gift}`, 104); p.text(382, -62, w.gifts[e.gift][0], 27, { fit: 230 }); hear(ctx, 'gift'); } if (e.extra) p.text(0, -108, e.extra, 31, { color: PAL.blue, fit: 900 }); else if (e.gift >= 0) p.text(0, -108, w.newGift, 31, { color: PAL.blue, fit: 900 });
  }
  const bw = Math.min(330, 1000 / buttons.length - 18); buttons.forEach(([kind, l, f], i) => p.button((i - (buttons.length - 1) / 2) * (bw + 18), -196, bw, 92, kind, f, l, 34)); p.first = Math.max(0, buttons.findIndex((q) => q[0] === 'main')); return p;
}
