// Just Warm Enough, parts used by several scenes: music and the pages that explain.

import type { Ctx } from '../../../engine/api/core';
import { GOLD } from './art';
import { L, Panel, type Stage } from './kit';

let playing = '';
export function music(ctx: Ctx, name = 'night'): void {
  if (playing === name) return;
  playing = name;
  ctx.audio.music(name, { volume: name === 'night' ? 0.42 : 0.6, fade: 1.4 });
}

export function showHelp(s: Stage, done: () => void): void {
  let page = 0;
  const open = (): void => {
    const p = new Panel(s, 660, 760, s.say('help')), y = 126, on = L.panel + 2;
    /** A little cup of the game with its number. */
    const cup = (x: number, t: number, k = 0.72, thick = false, v = y): void => { const w = s.ctx.world.spawn({ x: x, y: v, image: s.art.water(t), layer: on + 1 }); w.scaleX = w.scaleY = k; p.add(s.pic(thick ? 'cup-thick' : 'cup', x, v, on, k), w, s.num(x, v, String(t), 40, on + 2)); };
    const mark = (x: number, text: string): void => { p.add(s.num(x, y, text, 54, on, GOLD)); };
    if (page === 0) { cup(-210, 96); mark(-105, '+'); cup(0, 40); mark(105, '='); cup(210, 68); }
    else if (page === 1 || page === 2) {
      const mid = { t: 48 * 1024, a: { t: 56 * 1024, a: { t: 0, from: 96 }, b: { t: 0, from: 16 }, tile: 0 as const }, b: { t: 0, from: 40 }, tile: 0 as const };
      if (page === 1) { const w = 330, h = 220; p.add(s.ctx.world.spawn({ x: 0, y: y - 8, image: s.art.tree('tree-help', [mid], w, h, 30), layer: on })); for (const l of s.art.leaves(mid, 0, -h / 2 + 4, w * 0.8, h - 30 * 1.6 - 8, 30)) p.add(s.num(l.x, y - 8 + l.y, String(l.t), 30, on + 1)); }
      else { cup(0, 48, 1); p.add(s.ctx.world.spawn({ x: 0, y: y, image: s.art.share(99, mid), layer: on + 1 })); }
    } else { for (const [x, n] of [[-210, 'mat-stove'], [0, 'mat-ice']] as [number, string][]) { p.add(s.pic(n, x, y, on - 1, 0.86)); p.add(s.num(x, y, n === 'mat-ice' ? '−8' : '+8', 56, on + 1)); } cup(210, 64, 0.8, true); }
    p.text(0, -96, s.fold(s.say('help' + (page + 1)), 32, 570), 32);
    p.text(0, -206, `${page + 1} / 4`, 28, 'center', GOLD);
    p.button(-150, -296, 270, 92, page ? s.say('back') : s.say('ok'), 'dark', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(150, -296, 270, 92, page < 3 ? '' : s.say('ok'), 'red', page < 3 ? 'next' : 'ok', () => { p.close(); if (page < 3) { page++; open(); } else done(); }, page < 3 ? 'i-next' : undefined);
  };
  s.first = 'next';
  open();
}
