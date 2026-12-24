// The sounds. Borrowed for now (borrowed.md); what each should be stands in art-tool/sound/briefs/way-back.json.
import type { Ctx } from '../../../engine/api/core';

const names = { wav: ['tap', 'move', 'nope', 'put', 'take', 'crow', 'undo', 'page', 'buy', 'step1', 'step2', 'step3', 'step4'], mp3: ['wind', 'mule', 'door', 'home', 'pin', 'thanks'] };
export const SOUNDS: Record<string, string> = Object.fromEntries(Object.entries(names).flatMap(([end, all]) => all.map((n) => [n, `sfx/${n}.${end}`])));
export const MUSIC: Record<string, string> = { road: 'sfx/road.mp3', hut: 'sfx/hut.mp3' };
export const hear = (ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void => ctx.audio.play(name, options);
