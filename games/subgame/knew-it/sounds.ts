// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/knew-it.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'put', 'page', 'write', 'miss', 'knew', 'caught', 'laugh', 'talk', 'rub', 'buy'], mp3: ['won', 'lost', 'row', 'lostrow'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { evening: 'sfx/evening.mp3', lobby: 'sfx/lobby.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
