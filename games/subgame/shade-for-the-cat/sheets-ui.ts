// The sheets that lie over a page: how to play, the album of sleeping cats, the end of the summer.
import type { Ctx } from '../../../engine/api/core';
import { NAMES, PAL, POSES, prepare } from './art';
import { ALL, memory, poses } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90), pics: [string, number, number][] = [['sun', 84, 84], ['stool', 80, 64], ['tofu-0-cool0', 132, 88], ['crate', 74, 74], ['sesame-1', 132, 88]]; prepare(ctx, [...pics.map((q) => q[0]), 'tofu-0', 'tofu-0-cool1']);
  p.veil('#1d2b5a99'); p.plate(0, 0, 1080, 680, 'sheet'); p.text(0, 292, w.help, 46, { color: PAL.red, font: 'title', fit: 700 });
  w.helpLines.forEach((t, i) => { const y = 206 - i * 98; if (i === 2) { p.picture(-440, y, 'tofu-0', 132, 88, 3); p.picture(-440, y, 'tofu-0-cool1', 132, 88); } p.picture(-440, y, ...pics[i]); p.text(-345, y, t, 27, { color: PAL.ink, width: 840, align: 'left' }); });
  const done = (): void => { p.close(); back(); }; p.button(0, -286, 280, 76, 'main', done, w.close, 32); p.back = done; return p;
}
export function albumSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], mem = memory(ctx), p = new Panel(ctx, 90); p.veil('#1d2b5a99'); p.plate(0, 0, 1200, 690, 'sheet'); p.text(0, 300, w.album, 44, { color: PAL.red, font: 'title', fit: 700 }); p.text(0, 248, w.albumLine(poses(mem), ALL), 25, { color: PAL.ink, fit: 1120 });
  NAMES.forEach((n, r) => { const y = 150 - r * 160; p.text(-500, y + 24, w.cats[n], 32, { color: PAL.red, fit: 170 }); p.text(-500, y - 26, w.traits[n], 21, { color: PAL.ink, width: 176 }); for (let i = 0; i < POSES; i++) { const x = -354 + i * 124, seen = mem.seen[n] & (1 << i); p.plate(x, y, 118, 122, seen ? 'empty' : 'faint', 1); if (seen) { prepare(ctx, [`${n}-${i}`]); p.picture(x, y, `${n}-${i}`, 112, 75); } else p.text(x, y, '?', 40, { color: '#ffffff', font: 'title' }); } });
  const done = (): void => { p.close(); back(); }; p.button(0, -298, 260, 68, 'main', done, w.close, 30); p.back = done; return p;
}
export function noteSheet(ctx: Ctx, title: string, line: string, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 90, 0.5); prepare(ctx, NAMES.map((n) => `${n}-arch`)); p.veil('#1d2b5a99'); p.plate(0, 0, 860, 540, 'sheet'); NAMES.forEach((n, i) => p.picture(-200 + i * 200, 168, `${n}-arch`, 176, 118)); p.text(0, 60, title, 50, { color: PAL.red, font: 'title', fit: 760 }); p.text(0, -50, line, 28, { color: PAL.ink, width: 740 }); const done = (): void => { p.close(); back(); }; p.button(0, -194, 300, 84, 'main', done, w.close, 34); p.back = done; return p;
}
