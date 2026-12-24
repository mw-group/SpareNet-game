// The sheets that lie over the picture: how to play, and the switch for the music.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { music } from './sounds';
import { keep, memory } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 70), pics: [string, number, number][] = [['wheel', 100, 100], ['go', 118, 83], ['door', 84, 88], ['water', 84, 88], ['student-calm', 80, 100]]; prepare(ctx, pics.map((q) => q[0]));
  p.veil('#2b1c3ab0'); p.plate(0, 0, 676, 1090, 'sheet'); p.text(0, 462, w.help, 48, { color: PAL.wine, font: 'title', fit: 560 });
  w.helpLines.forEach((t, i) => { const y = 326 - i * 158; p.picture(-248, y, ...pics[i]); const a = p.text(62, y, t, 28, { color: PAL.ink, width: 456, align: 'left' }); a.x = 62; });
  p.button(0, -464, 320, 88, 'main', () => { p.close(); back(); }, w.close, 34); p.back = () => { p.close(); back(); };
  return p;
}
export function musicButton(ctx: Ctx, p: Panel, y: number): void { const w = TEXT[langOf(ctx)], m = memory(ctx), t = (): string => `${w.music}  ${m.music ? w.on : w.off}`, b = p.button(0, y, 470, 78, 'side', () => { m.music = !m.music; keep(ctx); music(ctx); b.parts[1].setText(t()); }, t(), 29); }
