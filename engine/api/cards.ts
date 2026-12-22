// Middle engine API: cards module (version 0, under review)
//
// Card games: solitaire, memory, deck builders, simple battlers.
// Adds cards that carry the game's own data, piles that lay their cards out (deck, hand, table,
// discard), animated moving, dealing and flipping, and tap and drag input to the core.
// The rules of the game stay in game code.

import type { Color, Ctx, Off } from './core';

/** Start the module for the current scene. Call it in the scene's `enter`. `T` is what one card stands for. */
export function cards<T>(ctx: Ctx, opts: CardsOpts<T>): Cards<T> {
  return ctx.use<Cards<T>>('cards', opts);
}

export interface CardsOpts<T> {
  /** Size of one card in pixels. */
  width: number;
  height: number;
  /** What a card looks like when its face shows. Called again whenever refresh() is used. */
  face(data: T): CardLook;
  /** What every card looks like from behind. */
  back: CardLook;
  /** Seconds a move between piles takes. Default 0.25. */
  moveTime?: number;
  /** Seconds a flip takes. Default 0.2. */
  flipTime?: number;
  /** Called when the player taps a card (press and release without dragging). */
  onTap?(card: Card<T>): void;
  /** Whether the player may pick this card up and drag it. Default: no card can be dragged. */
  canDrag?(card: Card<T>): boolean;
  /**
   * Called when a dragged card is let go. `over` is the pile under it, or null. Move the card here if the
   * drop is allowed; a card that was not moved slides back to where it came from.
   */
  onDrop?(card: Card<T>, over: Pile<T> | null): void;
}

/** A card face or back: a rounded rectangle with an optional picture and texts. */
export interface CardLook {
  color: Color;
  /** Colour of the edge. Without it the card has no edge. */
  border?: Color;
  /** Picture in the middle (a name from assets.images), scaled to fit. */
  image?: string;
  /** Large text in the middle. */
  text?: string;
  /** Small text in the top-left corner, for example a rank or a cost. */
  corner?: string;
  /** Small text along the bottom, for example a name. */
  caption?: string;
  /** Colour of the texts. Default '#1d2233'. */
  ink?: Color;
  /** Font for the texts (a name from assets.fonts). */
  font?: string;
}

export interface PileDef {
  /** Centre of the pile in world coordinates. */
  x: number;
  y: number;
  /**
   * How the cards lie: 'stack' on top of each other, 'row' side by side, 'column' overlapping downward,
   * 'fan' like a hand of cards, 'grid' in rows of `cols`.
   */
  layout: 'stack' | 'row' | 'column' | 'fan' | 'grid';
  /** Distance between neighbouring cards in pixels. Defaults: stack 0.5, row and grid card size + 12, column 32, fan 0.7 of the card width. */
  gap?: number;
  /** Row and fan squeeze together so they never get wider than this. */
  maxWidth?: number;
  /** Cards per row for 'grid'. Default 4. */
  cols?: number;
  /** Whether cards arriving here show their face. Without it they keep the side they had. */
  faceUp?: boolean;
  /** Draw order of the pile; cards inside are ordered by position. Default 0. */
  layer?: number;
}

export interface Pile<T> {
  readonly name: string;
  /** The cards from bottom (first) to top (last). */
  readonly cards: readonly Card<T>[];
  readonly top: Card<T> | null;
  readonly size: number;
}

export interface Card<T> {
  /** The game's own data for this card. Change it, then call refresh(). */
  data: T;
  /** Name of the pile the card is in. */
  readonly pile: string;
  readonly faceUp: boolean;
  /** Whether the card is on its way between piles or turning over. */
  readonly moving: boolean;
  /** Turn the card over with an animation. With `faceUp` it turns only if it shows the other side. */
  flip(faceUp?: boolean): Promise<void>;
  /** Draw the face again after `data` changed. */
  refresh(): void;
  /** Lift or tint the card to show it is selected, playable and so on. */
  mark(on: boolean): void;
}

export interface Cards<T> {
  /** Create a pile. An empty pile is invisible; draw a placeholder yourself when you want one. */
  pile(name: string, def: PileDef): Pile<T>;
  /** Look up a pile by name. */
  at(name: string): Pile<T>;
  /** Create cards on top of a pile, without animation. */
  add(pile: string, items: T[], faceUp?: boolean): Card<T>[];
  /** Move a card to another pile (on top, or at `index`). Resolves when it has arrived. */
  move(card: Card<T>, to: string, opts?: MoveOpts): Promise<void>;
  /** Move the top `count` cards of one pile to another, one after the other. Resolves with the cards moved. */
  deal(from: string, to: string, count: number, opts?: MoveOpts & { gap?: number }): Promise<Card<T>[]>;
  /** Shuffle a pile in place. */
  shuffle(pile: string): void;
  /** Take a card out of the game. */
  remove(card: Card<T>): void;
  /** Stop or allow tapping and dragging, for example while the opponent plays. */
  locked: boolean;
  /** Resolves when no card is moving or turning. */
  settled(): Promise<void>;
  /** Called after every finished move. */
  onMoved(fn: (card: Card<T>, from: string, to: string) => void): Off;
}

export interface MoveOpts {
  /** Side shown on arrival. Without it the pile's own setting decides. */
  faceUp?: boolean;
  /** Position in the target pile, 0 is the bottom. Default: on top. */
  index?: number;
  /** Seconds the move takes. Default: the module's moveTime. */
  seconds?: number;
}
