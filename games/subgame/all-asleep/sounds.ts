// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/all-asleep.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'puff', 'yawn', 'thud', 'never', 'wake1', 'wake2', 'wake3', 'hoot', 'cake', 'land', 'step1', 'step2', 'page', 'flute', 'song', 'buy'], mp3: ['sleep1', 'sleep2', 'all', 'won', 'lost', 'sweet', 'stamp'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { wood: 'sfx/wood.mp3', home: 'sfx/home.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
