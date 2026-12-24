// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/far-is-big.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'shot1', 'shot2', 'wall1', 'wall2', 'pop1', 'pop2', 'pop3', 'pop4', 'thud1', 'thud2', 'dent1', 'dent2', 'back', 'ouch1', 'ouch2', 'ouch3', 'step1', 'step2', 'step3', 'step4', 'buy', 'row'], mp3: ['grow', 'won', 'lost', 'stamp'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { room: 'sfx/room.mp3', hall: 'sfx/hall.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
