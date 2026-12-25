// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/left-on-the-tram.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'step', 'pick', 'slip', 'undo', 'bell', 'cord', 'sew', 'stamp', 'door', 'hook', 'rain'], mp3: ['home'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { walk: 'sfx/walk.mp3', seat: 'sfx/seat.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
