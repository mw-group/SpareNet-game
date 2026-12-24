// The sheets that lie over the picture: how to play, and the switches.
import type { Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { keep, memory } from './store';
import { Panel } from './ui';
import { TEXT, langOf } from './words';

export function helpSheet(ctx: Ctx, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 70), pics = ['row0a', 'ring8', 'stone-2', 'zed', 'can']; prepare(ctx, pics);
  p.veil('#040c1eb0'); p.plate(0, 0, 660, 1010, 'sheet'); p.text(0, 420, w.help, 52, { color: PAL.amber, font: 'title', fit: 560 });
  w.helpLines.forEach((t, i) => { const y = 286 - i * 146; p.picture(-248, y, pics[i], [100, 78, 112, 56, 76][i], [94, 78, 96, 60, 76][i]); p.text(56, y, t, 27, { color: PAL.cream, width: 440, align: 'left' }).x = 56; });
  p.button(0, -424, 320, 84, 'main', () => { p.close(); back(); }, w.close, 34); p.back = () => { p.close(); back(); };
  return p;
}
export function switches(ctx: Ctx, p: Panel, y: number): void {
  const t = TEXT[langOf(ctx)], m = memory(ctx), a = (): string => `${t.music}  ${m.music ? t.on : t.off}`, b = (): string => `${t.hand}  ${m.left ? t.left : t.right}`;
  const one = p.button(-126, y, 236, 78, 'side', () => { m.music = !m.music; keep(ctx); music(ctx); one.parts[1].setText(a()); }, a(), 27), two = p.button(126, y, 236, 78, 'side', () => { m.left = !m.left; keep(ctx); two.parts[1].setText(b()); }, b(), 27);
}
export function music(ctx: Ctx): void { ctx.audio.music(memory(ctx).music ? 'night' : null, { volume: 0.22, fade: 0.8 }); }
