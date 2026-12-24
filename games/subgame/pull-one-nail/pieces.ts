// Pull One Nail, parts used by several scenes: music, help, the choice of rope, the small frame on the wall.

import type { Actor, Ctx } from '../../../engine/api/core';
import { WALLS } from './art';
import { L, Panel, type Stage } from './kit';
import { load, ropes, store } from './progress';

let playing = '';
export function music(ctx: Ctx, name = 'stairwell'): void {
  if (playing === name) return;
  playing = name;
  ctx.audio.music(name, { volume: name === 'stairwell' ? 0.4 : 0.55, fade: 1.2 });
}
export const wall = (s: Stage, n: number): Actor => s.pic('wall-' + (n % WALLS), 0, 0, L.back);

export function showHelp(s: Stage, done: () => void): void {
  let page = 0;
  const open = (): void => {
    const p = new Panel(s, 660, 600, s.say('help'));
    p.text(0, 110, s.say('help' + (page + 1)), 32);
    // A little drawing for every page, made of the pieces of the game.
    const y = -70, on = L.panel + 2;
    const chips = [['step-0r', 'step-1r'], ['step-0r', 'step-0l'], ['step-0r', 'step-1r', 'step-0l', 'step-1l'], ['spool']][page];
    if (page === 2) p.add(s.pic('cross', 0, y + 62, on));
    chips.forEach((c, i) => { const a = s.pic(c, (i - (chips.length - 1) / 2) * 74, y, on, 1.5); if (page === 2 && (c === 'step-0r' || c === 'step-0l')) a.alpha = 0.35; p.add(a); });
    if (page === 2) p.parts[p.parts.length - 5].visible = false;
    p.add(s.text(0, -152, `${page + 1} / 4`, 24, '#7a675a', on));
    p.button(-150, -225, 270, 86, page ? s.say('back') : s.say('ok'), 'wood', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(150, -225, 270, 86, page < 3 ? `${page + 2} ›` : s.say('ok'), 'teal', page < 3 ? 'next' : 'ok', () => { p.close(); if (page < 3) { page++; open(); } else done(); });
  };
  s.first = 'next';
  open();
}

/** Swatches of the ropes; a tap ties the next picture with it. */
export function ropeRow(s: Stage, p: Panel, y: number, chosen: (n: number) => void): void {
  const save = load(s.ctx), have = ropes(save), marks: Actor[] = [];
  p.text(0, y + 62, s.say('yourRope'), 26, 'center', '#7a675a');
  const now = Math.min(save.rope, have - 1);
  for (let i = 0; i < 5; i++) {
    const x = (i - 2) * 104, face = s.sheet(x, y, 88, 72, L.panel + 1, i < have ? '#fff6dc' : '#c9b795');
    const ring = s.pic('tick', x + 34, y + 28, L.panel + 3, 0.8); ring.visible = i === now; marks.push(ring); p.add(ring);
    if (i >= have) { p.add(face, s.pic('lock', x, y + 2, L.panel + 2, 0.75)); continue; }
    const bits: Actor[] = [];
    for (let k = 0; k < 9; k++) { const a = s.pic('rope-' + i, x - 26 + k * 6.6, y + 12 * Math.sin(k * 0.8), L.panel + 2); a.scaleX = 1.05; a.scaleY = 1.5; a.angle = 42 * Math.cos(k * 0.8); bits.push(a); }
    p.add(...s.tappable([face, ...bits], 'rope' + i, 88, 72, () => { const q = load(s.ctx); q.rope = i; store(s.ctx, q); marks.forEach((m, j) => { m.visible = j === i; }); chosen(i); }));
  }
}
