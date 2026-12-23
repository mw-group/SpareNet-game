// The shelf with the player's boxes: open one, begin a new one, empty one.
import type { Ctx } from '../../../engine/api/core';
import { pixels } from '../../../engine/api/pixels';
import type { Kept } from './box';
import { Ground, H, W } from './ground';
import { HOMES, PLANTS } from './beings';
import { CELL, PAL } from './look';
import { paint, PH, PW } from './paint';
import { Panel, still } from './panel';
import { hear } from './sounds';
import { STARTS } from './starts';
import { STARTS_T, UI, type Lang } from './words';

export const SLOTS = 6;
export function shelf(ctx: Ctx, lang: Lang, put: (m: Panel) => void): void {
  const kept = Array.from({ length: SLOTS }, (_, i) => ctx.save.get<Kept | null>('box' + i, null));
  // The very first time there is nothing to choose from: straight into the first box.
  if (kept.every((k) => !k) && !ctx.save.get('guided', false)) { ctx.goto('play', { slot: 0, start: 'bed' }); return; }
  const m = new Panel(ctx), tap = (fn: () => void) => (): void => { hear(ctx, 'tap'); fn(); };
  ctx.world.spawn({ x: 0, y: 0, image: 'room', size: { width: 1280, height: 720 }, layer: -70 });
  m.title(0, 306, UI.shelf[lang], 46);
  kept.forEach((k, i) => {
    const x = -400 + (i % 3) * 400, y = 130 - Math.floor(i / 3) * 280, w = 330, h = (w * H) / W;
    m.board(x, y, 384, 262, 'panel'); const parts = [m.board(x, y + 24, w + 6, h + 6, 'slot', 1)];
    if (k) {
      const g = new Ground(); g.unpack(k.ground); const p = pixels(ctx, { x, y: y + 24, width: w, height: h, cols: PW, rows: PH, layer: 64, smooth: true }); paint(g, p.data); p.paint(); m.keep(p.actor); inside(ctx, m, k, x, y + 24, w / (W * CELL));
      m.text(x - 156, y - 84, UI.box[lang].replace('#', String(i + 1)), 22, PAL.ink, 'left'); m.text(x + 98, y - 84, UI.living[lang].replace('#', String(k.guests.length)), 20, PAL.soft, 'right');
    } else { m.text(x, y + 24, '+', 70, PAL.soft); m.text(x, y - 84, UI.fresh[lang], 22); }
    m.area(x, y, 378, 256, tap(() => (k ? ctx.goto('play', { slot: i }) : choose(ctx, lang, i, put))), parts);
    if (k) m.button(x + 136, y - 84, 60, 46, 'side', tap(() => { void ctx.ui.dialog({ title: UI.throwIt[lang], buttons: [UI.no[lang], UI.yes[lang]], back: 0 }).then((n) => { if (n === 1) { ctx.save.set('box' + i, null); ctx.goto('shelf'); } }); }), '×', 26);
  });
  m.button(-520, 306, 170, 64, 'side', tap(() => ctx.goto('title')), UI.back[lang], 24); m.back = tap(() => ctx.goto('title'));
  put(m);
}
/** Houses, trees and flowers of a kept box, small. */
function inside(ctx: Ctx, m: Panel, k: Kept, x: number, y: number, s: number): void {
  const at = (sheet: string, frame: number, bx: number, foot: number, w: number, h: number, layer: number): void => { m.keep(still(ctx, x + Math.max(w * 0.46 - (W * CELL) / 2, Math.min((W * CELL) / 2 - w * 0.46, (bx - W / 2) * CELL)) * s, y + (H / 2 - foot) * CELL * s + (h * s) / 2, sheet, frame, w * s, h * s, layer)); };
  for (const [n, bx, by, long] of k.homes) { const q = HOMES[n]; if (q.group === 'bridge') m.keep(ctx.world.spawn({ x: x + (bx - W / 2) * CELL * s, y: y + (H / 2 - by) * CELL * s, image: 'bridge', size: { width: long * CELL * s, height: q.size * CELL * s }, layer: 66 })); else at('builds', q.frame, bx, by, q.size * CELL, q.size * CELL, 65); }
  for (const [n, bx, by, g, , size] of k.plants) {
    const q = PLANTS[n], tree = q.sheet === 'trees', h = Math.min(q.high * CELL * (size / 100) * (tree ? 1.29 : 1.4) * (0.12 + 0.88 * Math.sqrt(g / 100)), tree ? by * CELL : 1e9);
    if (q.id !== 'lily' && q.id !== 'weed') at(q.sheet, q.frame, bx, by, tree ? (h * 200) / 230 : (h * 72) / 96, h, tree ? 67 : 68);
  }
}
function choose(ctx: Ctx, lang: Lang, slot: number, put: (m: Panel) => void): void {
  const m = new Panel(ctx, 80), back = (): void => { hear(ctx, 'tap'); ctx.goto('shelf'); };
  m.shade(); m.board(0, 0, 620, 640); m.title(0, 250, UI.how[lang], 36);
  STARTS.forEach((s, i) => m.button(0, 164 - i * 84, 420, 74, i ? 'side' : 'main', () => { hear(ctx, 'tap'); ctx.goto('play', { slot, start: s }); }, STARTS_T[s][lang], 27));
  m.button(0, -262, 240, 62, 'side', back, UI.back[lang], 24); m.back = back; put(m);
}
