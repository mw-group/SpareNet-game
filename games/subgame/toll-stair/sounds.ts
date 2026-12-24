// The sounds of the Toll Stair. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/toll-stair.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'hit1', 'hit2', 'hit3', 'hit4', 'guard', 'heal', 'ouch1', 'ouch2', 'ouch3', 'page', 'lay', 'give', 'fresh', 'slot', 'horn', 'bell'], mp3: ['step', 'door', 'open', 'fall', 'burn', 'found', 'lost'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { top: 'sfx/top.mp3', stairs: 'sfx/top.mp3', deep: 'sfx/deep.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
