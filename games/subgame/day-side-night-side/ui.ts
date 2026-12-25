// Small helpers for all pages: pictures by name, texts that fit, the look of the plates, the help sheet, music on or off.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, nine, pic, plate, sizeOf } from './art';
import { Desk, type Hot, type Sheet } from './desk';
import { hear, tune, type Tune } from './sounds';
import { load, store } from './store';
import { HELPS, W, say, type T3 } from './words';

export const L = { color: PAL.cream };
export const theme = (font = 'text') => ({ font, ink: PAL.ink, plate, nine, hear });
export const fit = (a: Actor, room: number, left?: number): Actor => { if (a.width > room) { a.scaleX = a.scaleY = room / a.width; if (left !== undefined) a.x = left + room / 2; } return a; };
/** A paragraph from the left edge, made smaller when it is too high. */
export const para = (s: Sheet, left: number, y: number, t: string, size: number, w: number, h: number, color: string = PAL.ink): Actor => { const a = s.text(left, y, t, size, { width: w, align: 'left', color }); if (a.height > h) a.scaleX = a.scaleY = h / a.height; a.x = left + (a.width * a.scaleX) / 2; return a; };
export const image = (ctx: Ctx, n: string, x: number, y: number, k = 1, layer = 0): Actor => { const { w, h } = sizeOf(n), f = ctx.screen.full; if (w > 1500 && k === 1 && !x && !y) k = Math.max(1, f.width / w, f.height / h); return ctx.world.spawn({ x, y, image: pic(ctx, n), size: { width: w * k, height: h * k }, layer }); };
export const icon = (ctx: Ctx, s: Sheet, n: string, x: number, y: number, size: number, up = 3): Actor => { const { w, h } = sizeOf(n), k = size / Math.max(w, h); return s.pic(pic(ctx, n), x, y, w * k, h * k, up); };
/** A bar that fills from the left. */
export class Bar { private fill: Actor; constructor(ctx: Ctx, s: Sheet, kind: string, private x: number, y: number, private w: number, h: number) { s.pic(plate(ctx, 'bar-back', w + 8, h + 8), x, y, w + 8, h + 8, 1); this.fill = s.pic(plate(ctx, kind, w, h), x, y, w, h, 2); } set(u: number): void { const k = Math.max(0, Math.min(1, u)); this.fill.visible = k > 0.005; this.fill.scaleX = Math.max(0.01, k); this.fill.x = this.x - (this.w * (1 - k)) / 2; } }
export function switchMusic(ctx: Ctx, s: Sheet, x: number, y: number, now: Tune): Hot { const label = (): string => `${say(ctx, W.music)}  ${say(ctx, load(ctx).sound ? W.on : W.off)}`, b = s.button(x, y, 460, 84, 'side', label(), () => { const k = load(ctx); k.sound = !k.sound; store(ctx, k); tune(ctx, k.sound, now); b.parts[1].setText(label()); }, { size: 30, ...L }); return b; }
export function helpSheet(desk: Desk, ctx: Ctx): void { const s = desk.over(PAL.ink, 0.5); s.back = () => s.close(); s.plate('paper', 0, 0, 1180, 660); s.text(0, 264, say(ctx, W.help), 46, { font: 'head' }); HELPS.forEach(([n, t], i) => { const y = 166 - i * 92; icon(ctx, s, n, -500, y, 74); para(s, -436, y, say(ctx, t), 29, 960, 80); }); s.button(0, -264, 280, 90, 'main', say(ctx, W.ok), () => s.close(), { size: 36, ...L }); }
export function ask(desk: Desk, ctx: Ctx, head: string, t: T3, yes: () => void): void { const q = desk.over(PAL.ink, 0.5); q.back = () => q.close(); q.plate('paper', 0, 0, 900, 420); fit(q.text(0, 116, head, 40, { font: 'head' }), 800); q.text(0, 28, say(ctx, t), 29, { width: 780 }); q.button(-150, -104, 260, 90, 'side', say(ctx, W.no), () => q.close(), { size: 32, ...L }); q.button(150, -104, 260, 90, 'main', say(ctx, W.yes), yes, { size: 32, ...L }); }
