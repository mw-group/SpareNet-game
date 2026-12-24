// The sounds of the houses; sound-make.py computes them. What each one is for stands in art-tool/sound/briefs/put-it-back.json.
import type { Ctx } from '../../../engine/api/core';

const NAMES = ['tap', 'move', 'nope', 'step', 'land', 'hop', 'home', 'free', 'pick', 'down', 'rustle', 'mumble', 'sit', 'bark', 'meow', 'clatter', 'ring', 'chirp', 'chime', 'lamp', 'strike', 'snore', 'lift', 'wind', 'door', 'slide', 'rooster', 'smash', 'caught', 'morning', 'stamp', 'coin', 'learn', 'photo', 'band0', 'band1', 'band2', 'band3', 'band4'];
export const SOUNDS: Record<string, string> = Object.fromEntries(NAMES.map((n) => [n, `sfx/${n}.wav`]));
export function hear(ctx: Ctx, name: string, options?: { volume?: number; rate?: number }): void { ctx.audio.play(name, options); }
export interface Tune { set(share: number): void; soft(on: boolean): void; stop(): void }
const LOUD = [0.5, 0.26, 0.32, 0.3, 0.34];
/** The music follows the weight: a full bag has only the bass; every thing given back adds a player, the empty bag has them all. */
export function tune(ctx: Ctx, share = 0): Tune {
  let want = share, hush = false; const parts = LOUD.map((_, i) => ctx.audio.loop('band' + i, { volume: i ? 0 : LOUD[0] })), now = LOUD.map((v, i) => (i ? 0 : v)); let alive = true;
  ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { if (!alive) return; parts.forEach((p, i) => { const goal = (i === 0 || want >= i * 0.24 ? LOUD[i] : 0) * (hush ? 0.25 : 1); now[i] += (goal - now[i]) * Math.min(1, dt * 3); p.volume = now[i]; }); } });
  return { set: (k) => { want = k; }, soft: (on) => { hush = on; }, stop: () => { if (!alive) return; alive = false; for (const p of parts) p.stop(0.5); } };
}
