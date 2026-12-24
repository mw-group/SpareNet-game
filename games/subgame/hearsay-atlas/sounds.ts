// The sounds of the Hearsay Atlas. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/hearsay-atlas.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'lift', 'lay', 'back', 'step1', 'step2', 'step3', 'step4', 'wade', 'empty', 'vague', 'stamp', 'wrong', 'caught', 'doubt', 'talk1', 'talk2', 'talk3'], mp3: ['out', 'dark', 'whole', 'thread'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { quay: 'sfx/quay.mp3', isle: 'sfx/isle.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
