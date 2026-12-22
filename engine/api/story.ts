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
  /** Offer two to four answers, with an optional line above them. Resolves to the index of the one picked. */
  choose(options: string[], prompt?: Line): Promise<number>;
  /** Whether a line or a choice is on screen. */
  readonly busy: boolean;
  /** Take both portraits away. */
  clear(): void;
}
