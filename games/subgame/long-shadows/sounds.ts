// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/long-shadows.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'step', 'talk', 'pick', 'hit', 'ouch', 'gone', 'buy'], mp3: ['bell', 'won', 'lost'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { city: 'sfx/city.mp3', day: 'sfx/day.mp3', night: 'sfx/night.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
