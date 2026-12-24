// Sounds are computed by sound/make.py. What each one is for stands in art-tool/sound/briefs/pocket-echo.json.
import type { Ctx } from '../../../engine/api/core';
export const SOUNDS: Record<string, string> = Object.fromEntries([...[0, 1, 2, 3, 4, 5].flatMap((i) => ['v' + i, 'e' + i]), 'tap', 'dull', 'undo', 'sleep', 'right', 'odd', 'home', 'star1', 'star2', 'star3', 'clap', 'take', 'wind', 'page'].map((n) => [n, `sfx/${n}.wav`]));
/** The player's six shouts, and the smaller voice that gives them back. */
export class Voices {
  constructor(private ctx: Ctx) {}
  shout(i: number, volume = 0.8): void { this.ctx.audio.play('v' + i, { volume }); }
  echo(i: number, distant = false): void { this.ctx.audio.play('e' + i, { volume: distant ? 0.45 : 0.85 }); }
}
