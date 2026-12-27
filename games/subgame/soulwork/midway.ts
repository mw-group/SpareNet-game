// The rules go on in whole steps of STEP seconds, the picture whenever the screen asks for one. For the time of a picture everything that moves by the
// rules stands between where it was one step ago and where it is now; before the next step it is back at its true place. The rules never see it.

import type { Body, Spot } from './types';
import { STEP } from './types';
import type { Ride } from './walk';
import type { World } from './world';

/** Metres of one step beyond which nothing went there: it was set down there. The fastest fall is 0.57. */
const SET = 0.7;
/** The same for a lift, in parts of its way. */
const JUMP = 0.2;

interface Was { step: number; x: number; y: number; z: number; face: number; lift: number; t: number; stance: string; move: string; way: string; nx: number; ny: number; nz: number }
const mix = (a: number, b: number, k: number): number => a + (b - a) * k;

export class Midway {
  private step = 0;
  private spots = new WeakMap<Spot, Was>();
  private lifts = new Map<string, [was: number, now: number]>();
  private now = 0;
  /** The lift he stands on: the eye goes by where it is on its way. */
  private ride: { ride: Ride; was: number; now: number } | null = null;
  /** What stands elsewhere just now, and its true place. */
  private moved: { b: Spot & Partial<Body>; x: number; y: number; z: number; face?: number; lift?: number; t?: number }[] = [];
  private shown: { w: World; now: number; lifts: Map<string, number>; ride: Ride | null; k: number } | null = null;

  private each(w: World, f: (b: Spot & Partial<Body>) => void): void {
    f(w.hero); const { foes } = w; for (let i = 0; i < foes.length; i++) f(foes[i]);
    const shots = w.parts.flying() as readonly Spot[]; for (let i = 0; i < shots.length; i++) f(shots[i]);
  }

  /** Just before a step of the rules. */
  before(w: World): void {
    this.step++; this.now = w.now;
    this.each(w, (b) => {
      let q = this.spots.get(b); if (!q) this.spots.set(b, q = { step: 0, x: 0, y: 0, z: 0, face: 0, lift: 0, t: 0, stance: '', move: '', way: '', nx: 0, ny: 0, nz: 0 });
      q.step = this.step; q.x = b.x; q.y = b.y; q.z = b.z; q.face = b.face ?? 0; q.lift = b.lift ?? 0; q.t = b.t ?? 0; q.stance = b.stance ?? ''; q.move = b.move ?? ''; q.way = b.way ?? '';
    });
    this.lifts.clear(); w.lifts.forEach((k, id) => this.lifts.set(id, [k, k])); const { ride } = w.walk; this.ride = ride ? { ride, was: ride.k, now: ride.k } : null;
  }
  /** Just after it. */
  after(w: World): void {
    this.each(w, (b) => { const q = this.spots.get(b); if (q) { q.nx = b.x; q.ny = b.y; q.nz = b.z; } });
    w.lifts.forEach((k, id) => { const q = this.lifts.get(id); if (q) q[1] = k; }); if (this.ride) this.ride.now = this.ride.ride.k;
  }

  /** For the picture: `k` of the way from the step before to the last one. What has been set down elsewhere since, or in that step, stands where it is. */
  show(w: World, k: number): void {
    this.back(); if (!this.step || k >= 1) return; k = Math.max(0, k);
    this.each(w, (b) => {
      const q = this.spots.get(b); if (!q || q.step !== this.step || q.nx !== b.x || q.ny !== b.y || q.nz !== b.z || Math.hypot(b.x - q.x, b.y - q.y, b.z - q.z) > SET) return;
      this.moved.push({ b, x: b.x, y: b.y, z: b.z, face: b.face, lift: b.lift, t: b.t });
      b.x = mix(q.x, b.x, k); b.y = mix(q.y, b.y, k); b.z = mix(q.z, b.z, k);
      if (b.face !== undefined) { const d = ((((b.face - q.face) % 360) + 540) % 360) - 180; if (Math.abs(d) < 45) b.face -= d * (1 - k); }
      if (b.lift !== undefined && Math.abs(b.lift - q.lift) < SET) b.lift = mix(q.lift, b.lift, k);
      // Its seconds in a move as well, but never across the beginning of another one.
      if (b.t !== undefined && b.t > q.t && b.stance === q.stance && b.move === q.move && b.way === q.way) b.t = mix(q.t, b.t, k);
    });
    const lifts = new Map<string, number>();
    this.lifts.forEach(([was, now], id) => { if (was !== now && w.lifts.get(id) === now && Math.abs(now - was) < JUMP) { lifts.set(id, now); w.lifts.set(id, mix(was, now, k)); } });
    const r = this.ride, { ride } = w.walk, on = r && ride === r.ride && ride.k === r.now && Math.abs(r.now - r.was) < JUMP ? ride : null;
    this.shown = { w, now: w.now, lifts, ride: on, k: on?.k ?? 0 }; if (on && r) on.k = mix(r.was, r.now, k); if (w.now > this.now && w.now - this.now < STEP * 1.5) w.now = mix(this.now, w.now, k);
  }
  /** Everything to its true place, to the last digit. */
  back(): void {
    const s = this.shown; if (!s) return; this.shown = null;
    for (let i = 0; i < this.moved.length; i++) { const q = this.moved[i], { b } = q; b.x = q.x; b.y = q.y; b.z = q.z; if (q.face !== undefined) b.face = q.face; if (q.lift !== undefined) b.lift = q.lift; if (q.t !== undefined) b.t = q.t; }
    this.moved.length = 0; s.lifts.forEach((k, id) => s.w.lifts.set(id, k)); s.w.now = s.now; if (s.ride) s.ride.k = s.k;
  }
}
