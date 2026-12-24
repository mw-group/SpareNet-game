// The sheets that lie over the picture: how to play, and the switch for the music.
import type { Ctx } from '../../../engine/api/core';
import { PAL } from './art';
import { keep, memory } from './store';
import { Panel } from './ui';
import { TEXT, langOf, pick } from './words';

export function helpSheet(ctx: Ctx, free: boolean, back: () => void): Panel {
  const w = TEXT[langOf(ctx)], p = new Panel(ctx, 70), lines = (free ? w.helpFree : w.helpLines).map((t) => pick(ctx, t)), wide = 720;
  p.veil('#1a242c80'); p.plate(0, 0, wide + 60, 500, 'sheet'); p.text(0, 206, w.help, 34, { color: PAL.ink, font: 'title' });
  const all = lines.map((t) => p.text(0, 0, t, 20, { color: PAL.ink, width: wide - 60, align: 'left' })), high = all.reduce((s, a) => s + a.height + 13, 0), k = Math.min(1, 335 / high); let y = 172;
  for (const a of all) { a.scaleX = a.scaleY = k; a.x = -(wide - 60) / 2 + 22 + (a.width * k) / 2; y -= (a.height * k) / 2; a.y = y; p.keep(ctx.world.spawn({ x: -(wide - 60) / 2, y: y + (a.height * k) / 2 - 12 * k, shape: { kind: 'circle', radius: 5, color: PAL.coral }, layer: 74 })); y -= (a.height * k) / 2 + 13 * k; }
  p.button(0, -208, 240, 52, 'main', () => { p.close(); back(); }, w.close, 22); p.back = () => { p.close(); back(); };
  return p;
}
export function musicButton(ctx: Ctx, p: Panel, x: number, y: number, w: number, h: number): void {
  const t = TEXT[langOf(ctx)], m = memory(ctx), say = (): string => `${t.music}: ${m.music ? t.on : t.off}`, b = p.button(x, y, w, h, 'side', () => { m.music = !m.music; keep(ctx); music(ctx); b.parts[1].setText(say()); }, say(), 18);
}
export function music(ctx: Ctx): void { ctx.audio.music(memory(ctx).music ? 'afternoon' : null, { volume: 0.26, fade: 0.8 }); }
