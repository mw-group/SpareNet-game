// Tide Solitaire, one playing card. Number and suit stand in the upper and in the lower half, so a
// card that is half hidden can be read too.

import type { Actor } from '../../../engine/api/core';
import { Group, type Stage } from './kit';
import { BLACK_SUIT, CARD_H, CARD_W, look, RANKS, RED_SUIT, suit, type Part } from './look';
import { isRed, PEARL, rankOf, suitOf } from './rules';

export class Card extends Group {
  /** Lies over the face of a card that is covered or wet. */
  private dim: Actor;
  private blue: Actor;

  constructor(s: Stage, card: number, x: number, y: number, layer: number, tags: string[] = []) {
    const face: Part[] = [['r', 0, -3, CARD_W, CARD_H, '#8a97a8', 12], ['r', 0, 0, CARD_W, CARD_H, '#d9e0e8', 12], ['r', 0, 0, CARD_W - 4, CARD_H - 4, '#ffffff', 11]];
    if (card !== PEARL) for (const dy of [CARD_H / 4 - 1, -CARD_H / 4 + 1]) face.push(...suit(suitOf(card), 26, dy, 1.08));
    super(s.ctx, face, x, y, layer, tags);
    if (card === PEARL) {
      const art = new Group(s.ctx, look('shell'), x, y, layer);
      this.add(art);
    } else for (const dy of [CARD_H / 4 - 1, -CARD_H / 4 + 1]) {
      const rank = RANKS[rankOf(card)];
      const a = s.text(x, y, rank, rank === '10' ? 41 : 52, isRed(card) ? RED_SUIT : BLACK_SUIT, layer);
      this.parts.push({ a: a, x: rank === '10' ? -23 : -22, y: dy, angle: 0 });
    }
    this.dim = s.box(x, y, CARD_W, CARD_H, '#5b6b80', layer, 12);
    this.blue = s.box(x, y, CARD_W, CARD_H, '#1f8fc4', layer, 12);
    for (const a of [this.dim, this.blue]) { a.alpha = 0; this.parts.push({ a: a, x: 0, y: 0, angle: 0 }); }
    this.at(x, y);
  }

  mark(covered: boolean, wet: boolean): void {
    this.dim.alpha = covered && !wet ? 0.22 : 0;
    this.blue.alpha = wet ? 0.34 : 0;
  }
}
