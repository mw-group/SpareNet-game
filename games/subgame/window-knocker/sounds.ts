// The sounds of the street; sound-make.py computes them. What each one is for stands in art-tool/sound/briefs/window-knocker.json.
import type { Ctx } from '../../../engine/api/core';

/** What awake people play. All parts are equally long and begin together, so the street puts its own tune together. */
export const PARTS = ['p-brush', 'p-pan', 'p-foot', 'p-horn', 'p-goose', 'p-disc'] as const;
/** Which part each of the ten people adds to. */
export const PLAYS = [0, 3, 1, 4, 2, 2, 5, 0, 2, 1];
const NAMES = ['tap', 'move', 'nope', 'knock0', 'knock1', 'knock2', 'knock3', 'knock4', 'wake', 'wake-l', 'chime', 'cry', 'bell', 'win', 'coin', 'whistle', 'tip', 'run', 'snore', 'dawn', ...PARTS];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
export interface Loop { loud(v: number): void; stop(): void }
/** A loop whose loudness glides to what is asked of it. */
export function loop(ctx: Ctx, name: string, loud: number): Loop { const a = ctx.audio.loop(name, { volume: loud }); let want = loud, now = loud, alive = true; ctx.world.spawn({ x: 0, y: 0, update: (_s, dt) => { if (!alive) return; now += (want - now) * Math.min(1, dt * 5); a.volume = now; } }); return { loud: (v) => { want = v; }, stop: () => { if (!alive) return; alive = false; a.stop(0.3); } }; }
export interface Band { set(count: number[]): void; stop(): void }
/** All parts at once, silent until somebody plays them. */
export function band(ctx: Ctx): Band { const all = PARTS.map((p) => loop(ctx, p, 0)); return { set: (n) => all.forEach((q, i) => q.loud(n[i] ? Math.min(0.5, 0.2 + 0.06 * n[i]) : 0)), stop: () => { for (const q of all) q.stop(); } }; }
