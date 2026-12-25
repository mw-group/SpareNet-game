// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/talk-them-home.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'talk', 'key', 'dark', 'found', 'row', 'scrape', 'page', 'storm', 'bell'], mp3: ['won'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { home: 'sfx/song.mp3', night: 'sfx/night.mp3', end: 'sfx/end.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
