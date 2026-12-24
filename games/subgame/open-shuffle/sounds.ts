// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/open-shuffle.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'tick', 'move', 'nope', 'card', 'flip', 'wish', 'out', 'mark', 'learn'], mp3: ['gather', 'star', 'three', 'happy', 'sad', 'won', 'lost'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { evening: 'sfx/evening.mp3', stall: 'sfx/stall.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
