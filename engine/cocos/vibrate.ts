// A short shake of the device in the player's hand: the app, a phone's browser, or a gamepad with motors.
// Whether the player wants it at all is the platform's setting; this file only knows how to do it.

import type { Strength } from '../api/core';

/** Milliseconds of each strength for a browser or a gamepad. The app has its own three kinds. */
const MS: Record<Strength, number> = { light: 12, medium: 25, heavy: 50 };
const POWER: Record<Strength, number> = { light: 0.3, medium: 0.6, heavy: 1 };
/** Shakes closer together than this are dropped, so a busy game cannot make the device buzz without end. */
const GAP = 40;

interface Shell { postMessage(text: string): void }
interface Motor { playEffect?(type: string, opts: Record<string, number>): Promise<unknown> }

function shell(): Shell | null {
  return typeof window === 'undefined' ? null : (window as { NendoryShell?: Shell }).NendoryShell ?? null;
}

function motors(): Motor[] {
  if (typeof navigator === 'undefined' || !navigator.getGamepads) return [];
  const found: Motor[] = [];
  try {
    for (const pad of navigator.getGamepads()) {
      const m = (pad as unknown as { vibrationActuator?: Motor } | null)?.vibrationActuator;
      if (m && typeof m.playEffect === 'function') found.push(m);
    }
  } catch { /* gamepads are not allowed here */ }
  return found;
}

/** True when a shake can be felt here: in the app, in a browser that can shake the phone, or with a gamepad that has motors. */
export function canVibrate(): boolean {
  return !!shell() || (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') || motors().length > 0;
}

let last = 0;

export function vibrate(strength: Strength) {
  const now = Date.now();
  if (now - last < GAP) return;
  last = now;
  const app = shell();
  if (app) { try { app.postMessage(JSON.stringify({ mw: 'vibrate', data: { strength } })); } catch { /* the app is gone */ } }
  else if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') { try { navigator.vibrate(MS[strength]); } catch { /* not allowed here */ } }
  for (const m of motors()) {
    void m.playEffect!('dual-rumble', { duration: MS[strength] * 4, strongMagnitude: POWER[strength], weakMagnitude: POWER[strength] })?.catch?.(() => { /* this pad cannot */ });
  }
}
