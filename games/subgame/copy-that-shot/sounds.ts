// The sounds of the lane; sound-make.py computes them.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['throw', 'swish', 'rim', 'spin', 'board', 'bounce', 'lid', 'sheet', 'ohno', 'stroke', 'made', 'wipe', 'won', 'lost', 'coin', 'learn', 'tap', 'move', 'nope', 'radio', 'drums', 'dial', 'grid'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
/** Somebody's radio at an open window; with four lines on the ground it changes the station. */
export function radio(ctx: Ctx): { tense(on: boolean): void; stop(): void } { let l = ctx.audio.loop('radio', { volume: 0.26 }), now = false; return { tense: (on) => { if (on === now) return; now = on; l.stop(0.3); hear(ctx, 'dial', { volume: 0.4 }); l = ctx.audio.loop(on ? 'drums' : 'radio', { volume: on ? 0.34 : 0.26 }); }, stop: () => l.stop(0.4) }; }
