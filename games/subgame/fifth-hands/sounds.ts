// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/fifth-hands.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'talk', 'horn', 'page', 'teach', 'tree', 'wall', 'hive', 'ditch', 'fell', 'clear', 'years', 'arrow', 'gong', 'rope', 'fire', 'pile', 'crumble', 'steps', 'bees', 'knock', 'house', 'good', 'soft', 'tablet'], mp3: [] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { home: 'sfx/home.mp3', play: 'sfx/play.mp3', end: 'sfx/end.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
