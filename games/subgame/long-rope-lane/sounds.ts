// The sounds at the rope and the twelve songs; sound-make.py computes them.
import type { Ctx } from '../../../engine/api/core';

const NAMES = 'slap high hop duck trip fooled clap whoosh point cheer place hide nope tap move stick bell meow win aww buy grow street'.split(' ');
export const SOUNDS: Record<string, string> = { ...Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`])), ...Object.fromEntries(Array.from({ length: 12 }, (_v, i) => ['song' + i, `sfx/song${i}.mp3`])) };
/** The song of a lane, 44 bars long. */
export const songOf = (lane: number): string => 'song' + lane;
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
