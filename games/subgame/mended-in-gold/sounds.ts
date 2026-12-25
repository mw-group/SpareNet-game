// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/mended-in-gold.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'step', 'talk', 'hit-cut', 'hit-stab', 'hit-smash', 'hit-ring', 'block', 'ouch', 'crack', 'loose', 'strike', 'line', 'scrape', 'fall'], mp3: ['hit-fire', 'hit-cold', 'burn', 'mend', 'give', 'won', 'lost', 'bell', 'gold-cut', 'gold-stab', 'gold-smash', 'gold-fire', 'gold-cold', 'gold-ring'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { camp: 'sfx/camp.mp3', fight: 'sfx/fight.mp3', great: 'sfx/great.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
