// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/my-legs-your-aim.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'talk', 'door', 'lock', 'shot0', 'shot1', 'wind', 'dry', 'hurt', 'sit', 'rise', 'hit', 'tink', 'gone', 'fall', 'lit', 'throw', 'both', 'fine', 'fit'], mp3: ['won', 'lost'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { home: 'sfx/home.mp3', room: 'sfx/room.mp3', end: 'sfx/end.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
