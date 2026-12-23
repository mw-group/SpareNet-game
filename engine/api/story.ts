// Middle engine API: story module (version 0, under review)
//
// Talking and choosing: visual novels, adventure games, and the story parts of any other game.
// Adds a dialogue box that types text out line by line, speaker names, portraits and choices to the core.
// What the story is, and what a choice leads to, stays in game code: `await` the calls one after another.

import type { Color, Ctx } from './core';

/** Start the module for the current scene. Call it in the scene's `enter`. */
export function story(ctx: Ctx, opts?: StoryOpts): Story {
  return ctx.use<Story>('story', opts);
}

export interface StoryOpts {
  /** Letters per second while a line types out. Default 40. 0 shows lines at once. */
  speed?: number;
  /** Colour of the box. Default '#101425e6'. */
  color?: Color;
  /** Colour of the text. Default '#ffffff'. */
  ink?: Color;
  /** Colour of the speaker's name. Default '#ffd54a'. */
  nameInk?: Color;
  /** Font for all story text (a name from assets.fonts). */
  font?: string;
  /** Button actions that move the story on, besides tapping the screen. Default: every button action of the game. */
  advance?: string[];
}

/** One thing said. A plain string is a line without a speaker. */
export type Line = string | {
  text: string;
  /** Who speaks. */
  name?: string;
  /** Picture of the speaker (a name from assets.images), or null to take the picture on that side away. */
  portrait?: string | null;
  /** Side the portrait stands on. Default 'left'. */
  side?: 'left' | 'right';
};

export interface Story {
  /**
   * Show lines one after another. The player taps (or presses a button) to finish the typing of a line
   * and again to go on. Resolves when the last line was read; the box then hides itself.
   * The rest of the game keeps running meanwhile: hold your own actors still if they should wait.
   */
  say(lines: Line | Line[]): Promise<void>;
  /**
   * Offer two to four answers, with an optional line above them. Resolves to the index of the one picked.
   * Picked by a tap or a click, or without them: the arrow keys, W and S, the game's first stick action or
   * the gamepad's cross move a mark, any button action of the game (or Enter, Space) takes the marked row.
   * `pick` and `pickSlot` work the same way.
   */
  choose(options: string[], prompt?: Line): Promise<number>;
  /** Whether a line, a choice, a list or a page is on screen. */
  readonly busy: boolean;
  /** Take both portraits away. */
  clear(): void;

  /**
   * A list over the whole screen, for menus with up to six rows. Resolves to the index picked,
   * or to -1 when the player took the `back` row (shown only when `back` is given).
   * Rows named in `dead` are shown dimmed and cannot be picked; the mark skips them.
   * Escape or Backspace take the `back` row.
   */
  pick(options: string[], opts?: { title?: string; back?: string; dead?: boolean[] }): Promise<number>;
  /**
   * Long text in a panel over the whole screen, page by page: a letter, a case file, a chapter opening.
   * The text is cut into pages by the module; a blank line starts a new paragraph. Tapping the right
   * part (or a button, Enter, Space, the right arrow, the stick to the right) turns forward, tapping the
   * left part (or the left arrow, the stick to the left) turns back; after the last page it closes.
   */
  read(text: string, opts?: { title?: string }): Promise<void>;
  /** What was said so far, oldest first (the newest 200): lines read and answers picked. Plain data. */
  readonly log: readonly Said[];
  /** Put a log back, for example from a save. */
  setLog(log: Said[]): void;
  /** Show the log in the same paged panel, opened at its end. */
  showLog(opts?: { title?: string }): Promise<void>;

  /**
   * Several places to save in, on top of ctx.save. `key` separates two sets in one game. Default count 3.
   * Each place holds whatever plain data the game gives it, a label the game writes ("Chapter 2, the inn")
   * and the moment it was written.
   */
  slots<T>(count?: number, key?: string): Slots<T>;
  /**
   * Let the player choose a place. Resolves to its index, or to -1 for `back`.
   * With `empty: 'dead'` (for loading) empty places cannot be picked.
   * `none` is the label of an empty place, default '-'. Asking before writing over a full one is the game's part.
   */
  pickSlot<T>(slots: Slots<T>, opts?: { title?: string; back?: string; none?: string; empty?: 'dead' | 'ok' }): Promise<number>;
}

export interface Said { name?: string; text: string }

export interface Slot<T> {
  label: string;
  /** Milliseconds since 1970, as from Date.now(). */
  at: number;
  data: T;
}

export interface Slots<T> {
  readonly count: number;
  get(index: number): Slot<T> | null;
  put(index: number, label: string, data: T): void;
  erase(index: number): void;
}
