// The waltz in four parts and the noises of rugs and guests are worked out by make-sounds.mjs; the rest is borrowed for
// now, see borrowed.md.
import type { Ctx } from '../../../engine/api/core';

const MADE = ['waltz-band', 'waltz-reed', 'waltz-bells', 'waltz-fiddle', 'pull1', 'pull2', 'pull-low', 'roll', 'pin1', 'pin2', 'pin3', 'post', 'wall', 'soft', 'hic1', 'hic2', 'hic3', 'hic4', 'oh1', 'oh2', 'oh3', 'smash', 'strike', 'great'];
const LENT: Record<string, string> = { tap: 'tap.wav', nope: 'nope.wav', coin: 'coin.wav', buy: 'buy.wav', bell: 'bell.mp3', lamp: 'lamp.wav', step1: 'step1.wav', step2: 'step2.wav', step3: 'step3.wav', step4: 'step4.wav' };
export const SOUNDS: Record<string, string> = { ...Object.fromEntries(MADE.map((n) => [n, `sfx/${n}.wav`])), ...Object.fromEntries(Object.entries(LENT).map(([n, f]) => [n, 'sfx/' + f])) };
/** Sounds with several takes: name1, name2 and so on. */
const TAKES: Record<string, number> = { step: 4, pull: 2, pin: 3, hic: 4, oh: 3 };
const last: Record<string, number> = {};
export function hear(ctx: Ctx, name: string, o?: { volume?: number; rate?: number }): void {
  const n = TAKES[name];
  if (n) name += (last[name] = ((last[name] ?? 0) % n) + 1);
  if (SOUNDS[name]) ctx.audio.play(name, o);
}

/** The gramophone: with fewer guests in the room fewer instruments play, and at last only the fiddle. */
export interface Waltz { crowd(share: number): void; stop(): void; tick(dt: number): void }
const PARTS: [string, number, number][] = [['waltz-fiddle', 0, 0.3], ['waltz-band', 0.12, 0.42], ['waltz-reed', 0.36, 0.26], ['waltz-bells', 0.6, 0.26]];
export function waltz(ctx: Ctx, share: number, loud = 1): Waltz {
  let want = share, on = true;
  const loops = PARTS.map(([n, from, v]) => ({ from, v: v * loud, now: 0, l: ctx.audio.loop(n, { volume: 0.001 }) }));
  return {
    crowd: (s) => { want = s; }, stop: () => { on = false; },
    tick: (dt) => { for (const p of loops) { const w = on && want >= p.from ? p.v : 0; if (Math.abs(w - p.now) < 0.002) continue; p.now += (w - p.now) * Math.min(1, dt * 1.8); p.l.volume = Math.max(0.0001, p.now); } },
  };
}
