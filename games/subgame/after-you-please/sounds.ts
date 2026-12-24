// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/after-you-please.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'card', 'undo', 'step1', 'step2', 'step3', 'block', 'laugh1', 'laugh2', 'laugh3', 'mat', 'door', 'lamp', 'tea', 'bell', 'talk1', 'talk2', 'talk3', 'buy'], mp3: ['won', 'lost'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { evening: 'sfx/evening.mp3', street: 'sfx/street.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
