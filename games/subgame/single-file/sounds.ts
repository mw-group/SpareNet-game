// The sounds of Single File. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/single-file.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'bonk1', 'bonk2', 'bonk3', 'ouch1', 'ouch2', 'ouch3', 'heal', 'undo', 'learn', 'swap', 'leave1', 'leave2', 'leave3', 'send', 'twice'], mp3: ['lamp', 'won', 'lost', 'flag', 'sit'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { road: 'sfx/road.mp3', big: 'sfx/big.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
