// How each weapon feels when it bites: only what is seen, never what is counted. The halts stand with the moves in content/blows.ts.
// The sword is short and clean, the maul throws everything back and lets it come up slowly, the beam drives a thin jet straight through.

import type { Body } from '../types';
import { DEG } from '../types';

export interface Feel {
  /** Chips of a plain blow, their speed and size, and into how wide a fan they fly, in degrees. */
  chips: number; speed: number; size: number; fan: number;
  /** Seconds they fly: those of a thrust start behind the struck one and must come out above it to be seen. */
  long: number;
  /** Dust under the one who is struck. */
  dust: number;
  /** Degrees the struck one leans, and how quickly it comes up again. */
  lean: number; back: number;
  /** Degrees whoever was turned aside is thrown back. */
  turned: number;
  /** The finishing thrust: how far the victim leans, how many chips, how much nearer the eye comes (0 to 1). */
  end: { lean: number; chips: number; near: number };
}
const sword: Feel = { chips: 7, speed: 3.8, size: 1.1, fan: 110, long: 0.45, dust: 0, lean: 17, back: 12, turned: 14, end: { lean: 9, chips: 12, near: 0.11 } };
const FEELS: Record<string, Feel> = {
  sword,
  maul: { chips: 10, speed: 4.4, size: 1.7, fan: 170, long: 0.55, dust: 4, lean: 24, back: 6, turned: 20, end: { lean: 17, chips: 12, near: 0.14 } },
  pole: { chips: 8, speed: 6, size: 1, fan: 64, long: 0.7, dust: 0, lean: 12, back: 17, turned: 11, end: { lean: 6, chips: 10, near: 0.09 } },
  pendulum: { chips: 9, speed: 4, size: 1.4, fan: 140, long: 0.5, dust: 2, lean: 21, back: 8, turned: 17, end: { lean: 13, chips: 11, near: 0.12 } },
  'coat-stand': { chips: 7, speed: 4.4, size: 1.1, fan: 90, long: 0.55, dust: 0, lean: 14, back: 13, turned: 16, end: { lean: 8, chips: 10, near: 0.1 } },
  rule: { chips: 9, speed: 5.6, size: 1.3, fan: 60, long: 0.65, dust: 2, lean: 19, back: 8, turned: 18, end: { lean: 10, chips: 11, near: 0.1 } },
  plumb: { ...sword, chips: 5, speed: 4.6, size: 0.9, fan: 80, lean: 12, back: 15 },
  hook: { ...sword, chips: 5, size: 0.8, lean: 9, back: 17 },
  shears: { ...sword, chips: 5, size: 0.8, fan: 90, lean: 10, back: 17 },
};
export const feel = (arm: string | undefined): Feel => FEELS[arm ?? ''] ?? sword;

/** Which way a blow drives what it strikes, in degrees: a thrust straight on, a wide one also along its own way round. */
export function drives(by: Body, who: Body, path?: readonly number[]): number {
  return Math.atan2(who.x - by.x, who.z - by.z) * DEG + (path ? Math.sign(path[1] - path[0]) * 50 : 0);
}
/** The large ones hardly give way, the small light ones more than others. */
export const gives = (b: Body): number => (b.r > 0.8 ? 0.35 : b.tall < 1.55 ? 1.4 : 1);
/** Where the chips of a blow start and which way they fly. Out of one as broad as a house none would be seen: they spring back off its front. */
export function chips(by: Body, who: Body, at: { x: number; y: number; z: number }, to: number): { at: { x: number; y: number; z: number }; to: number; fan: number } {
  if (who.r < 1.8) return { at, to, fan: 1 };
  const d = Math.max(0.01, Math.hypot(by.x - who.x, by.z - who.z)), k = (who.r + 0.12) / d;
  return { at: { x: who.x + (by.x - who.x) * k, y: at.y, z: who.z + (by.z - who.z) * k }, to: to + 180, fan: 1.5 };
}
