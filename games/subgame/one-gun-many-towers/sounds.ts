// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/one-gun-many-towers.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'talk', 'put', 'take', 'turn', 'go', 'shot', 't-bend', 't-heavy', 't-frost', 't-fork', 't-fire', 't-back', 'hit', 'seed', 'through', 'rock', 'fine', 'huh', 'mend'], mp3: ['won', 'lost'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { home: 'sfx/home.mp3', field: 'sfx/field.mp3', end: 'sfx/end.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
