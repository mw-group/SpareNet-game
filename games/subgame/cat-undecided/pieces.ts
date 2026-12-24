// The Cat Has Not Decided, parts used by several scenes: cards, what stands on them, the pages that explain.
import type { Actor } from '../../../engine/api/core';
import { CREAM, INK } from './art';
import { FAINT, L, Panel, type Stage } from './kit';
import type { Card } from './rules';
import { COLUMN, FEATURE, FLOOR, HAN } from './words';

export const nameOf = (s: Stage, kind: number): string => kind < 7 ? s.pick(FEATURE[kind]) : kind < 20 ? s.pick(COLUMN).replace('#', s.lang === 'zh' ? HAN[kind - 10] : String(kind - 9)) : s.pick(FLOOR).replace('#', s.lang === 'zh' ? HAN[kind - 20] : String(kind - 19));
export const iconOf = (s: Stage, shape: { cols: number; rows: number }, kind: number): string => kind < 7 ? s.art.need('ic-' + kind) : s.art.grid(shape.cols, shape.rows, kind);
/** Middle of card i of n. */
export const place = (i: number, n: number): [number, number] => { const a = n > 5 ? Math.ceil(n / 2) : n, r = i < a ? 0 : 1, m = r ? n - a : a; return [((r ? i - a : i) - (m - 1) / 2) * 140, n > 5 ? (r ? -566 : -396) : -480]; };

/** One question as a card: 128 by 158. */
export class Face {
  readonly parts: Actor[]; readonly x: number; readonly y: number;
  private s: Stage; private back: Actor; private icon: Actor; private word: Actor; private look = '';
  constructor(s: Stage, shape: { cols: number; rows: number }, card: Card, x: number, y: number, layer: number = L.hud) {
    this.s = s; this.x = x; this.y = y;
    const t = nameOf(s, card.kind);
    this.back = s.sheet(x, y, 128, 156, layer); this.icon = s.ctx.world.spawn({ x: x, y: y + 22, image: iconOf(s, shape, card.kind), layer: layer + 1 }); this.word = s.text(x, y - 50, t, Math.min(28, 108 / s.wide(t)), INK, layer + 1);
    this.parts = [this.back, this.icon, this.word];
  }
  /** on, off (used), plain */
  set(look: 'on' | 'off' | ''): void {
    if (look === this.look) return; this.look = look;
    this.back.setImage(this.s.art.sheet(128, 156, look === 'on' ? '#ffc24d' : look === 'off' ? '#3d2d47' : CREAM));
    this.icon.alpha = this.word.alpha = look === 'off' ? 0.28 : 1; const d = look === 'on' ? 8 : 0;
    this.back.y = this.y + d; this.icon.y = this.y + 22 + d; this.word.y = this.y - 50 + d; this.word.visible = look !== 'off'; this.icon.alpha = look === 'off' ? 0.35 : 1;
  }
  hit(x: number, y: number): boolean { return Math.abs(x - this.x) < 68 && Math.abs(y - this.y) < 82; }
  kill(): void { for (const a of this.parts) if (a.alive) a.kill(); }
}

/** Help in four pages. */
export function showHelp(s: Stage, done: () => void): void {
  let page = 0;
  const open = (): void => {
    const p = new Panel(s, 660, 880, s.say('help')), on = L.panel + 1, y = 110;
    const room = (mask: number, dark: boolean, x: number, k: number, tail = -1): void => { const a = s.ctx.world.spawn({ x: x, y: y, image: s.art.room(mask, dark), layer: on }); a.scaleX = a.scaleY = k; p.add(a); if (tail >= 0 && !dark) { const t = s.pic('tail-' + tail, x + 4, y - 72 * k, on + 1, k * 1.1); p.add(t); } };
    const pic = (n: string, x: number, v: number, k = 1): void => { p.add(s.pic(n, x, v, on + 2, k)); };
    if (page === 0) { room(1, false, -190, 1.05, 0); room(66, true, 0, 1.05); room(9, false, 190, 1.05, 0); pic('ic-0', 0, y + 146, 0.9); }
    if (page === 1) { pic('cat-0-smug', 0, y, 1.5); pic('yes', -200, y, 1.3); pic('no', 200, y, 1.3); }
    if (page === 2) { room(1, false, -230, 0.8, 0); room(5, false, -90, 0.8, 0); room(2, false, 90, 0.8, 0); room(66, false, 230, 0.8, 0); for (const x of [-230, -90]) pic('yes', x + 36, y - 34, 0.8); for (const x of [90, 230]) pic('no', x + 36, y - 34, 0.8); }
    if (page === 3) { room(10, false, -112, 1.3, 3); room(4, true, 112, 1.3); pic('flap-h', 0, y - 64, 1.2); for (const x of [-60, -20, 30, 74]) pic(x > 0 ? 'paw-light' : 'paw', x, y - 20, 0.9); }
    p.text(0, -130, s.fold(s.say('help' + (page + 1)), 33, 570), 33);
    p.text(0, -270, `${page + 1} / 4`, 28, 'center', FAINT);
    p.button(-155, -360, 280, 96, page ? s.say('back') : s.say('ok'), 'dark', 'prev', () => { p.close(); if (page) { page--; open(); } else done(); });
    p.button(155, -360, 280, 96, page < 3 ? '' : s.say('ok'), 'red', page < 3 ? 'next' : 'ok', () => { p.close(); if (page < 3) { page++; open(); } else done(); }, page < 3 ? 'i-next' : undefined);
  };
  s.first = 'next';
  open();
}
