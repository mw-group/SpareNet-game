// One Thing Apart, the musicians as they are seen: four things and a face laid on each other, how they walk, hop and look.

import type { Actor } from '../../../engine/api/core';
import { L, type Stage } from './kit';
import type { Man } from './rules';

/** Feet are this far below the middle of the pictures. */
const FEET = 86;
export type Mood = '' | '-glad' | '-hmm';

export class Figure {
  x = 0; y = 0; k = 1;
  /** Where it is walking to. */
  tx = 0; ty = 0; tk = 1;
  /** Hangs on the hand. */
  held = false;
  /** Stands on a sheet: this layer instead of the one by depth. */
  layer = -1;
  lift = 0;
  /** A little hop, counted down in seconds. */
  hop = 0;
  readonly m: Man;
  private s: Stage;
  private body: Actor; private hat: Actor; private tool: Actor; private pet: Actor; private spare: Actor | null = null;
  private halo: Actor;
  private mood: Mood = '';
  private back = 0;
  private hats: number;
  private walk = 0;
  private seed: number;

  constructor(s: Stage, m: Man, x: number, y: number, k: number, number = -1) {
    this.s = s; this.m = m; this.x = this.tx = x; this.y = this.ty = y; this.k = this.tk = k;
    const [hat, coat, tool, pet] = m.look;
    this.hats = hat; this.seed = hat * 27 + coat * 9 + tool * 3 + pet;
    this.halo = s.pic('halo', x, y, L.men); this.halo.visible = false;
    this.body = s.ctx.world.spawn({ x: x, y: y, image: s.art.need('body-' + coat), layer: L.men, tags: number >= 0 ? ['man' + number] : [] }); this.tool = s.pic('tool-' + tool, x, y, L.men); this.hat = s.pic('hat-' + hat, x, y, L.men); this.pet = s.pic('pet-' + pet, x, y, L.men);
    if (m.then !== undefined) this.spare = s.pic('spare-' + m.then, x, y, L.men);
    this.tick(0);
  }
  get parts(): Actor[] { return [this.halo, this.body, this.tool, this.hat, this.pet, ...(this.spare ? [this.spare] : [])]; }
  kill(): void { for (const a of this.parts) a.kill(); }
  to(x: number, y: number, k: number): void { this.tx = x; this.ty = y; this.tk = k; }
  feel(mood: Mood, seconds = 0): void { if (mood !== this.mood) { this.mood = mood; this.body.setImage(this.s.art.need(`body-${this.m.look[1]}${mood}`)); } this.back = seconds; }
  ring(kind: '' | 'halo' | 'halo-pick'): void { this.halo.visible = !!kind; if (kind) this.halo.setImage(this.s.art.need(kind)); }
  /** Puts the other hat on, or the first one again. */
  change(other: boolean): void { if (this.m.then === undefined || !this.spare) return; const [on, off] = other ? [this.m.then, this.m.look[0]] : [this.m.look[0], this.m.then]; if (this.hats === on) return; this.hats = on; this.hat.setImage(this.s.art.need('hat-' + on)); this.spare.setImage(this.s.art.need('spare-' + off)); }
  /** The middle of the chest, where strings are tied. */
  get chest(): [number, number] { return [this.x, this.y + (this.lift + 58) * this.k]; }
  hit(x: number, y: number, room: number): boolean { return Math.abs(x - this.x) < room && y > this.y - 12 && y < this.y + 176 * this.k; }

  tick(dt: number): void {
    const near = 1 - Math.exp(-dt * (this.held ? 26 : 11)), dx = this.tx - this.x, dy = this.ty - this.y, far = Math.hypot(dx, dy);
    this.x += dx * near; this.y += dy * near; this.k += (this.tk - this.k) * near;
    this.lift += ((this.held ? 16 : 0) - this.lift) * Math.min(1, dt * 14);
    this.walk = far > 6 && !this.held ? this.walk + dt * 13 : 0;
    this.hop = Math.max(0, this.hop - dt);
    if (this.back > 0 && (this.back -= dt) <= 0) this.feel('');
    const now = this.s.ctx.time.now, up = this.lift + (far > 6 && !this.held ? 9 * Math.abs(Math.sin(this.walk)) : 0) + 26 * Math.sin(Math.min(1, this.hop / 0.28) * Math.PI), breath = 1 + 0.012 * Math.sin(now * 2.2 + this.seed), lean = this.held ? 5 * Math.sin(now * 6) : 0;
    const deep = (this.held ? L.held : L.men) + (this.held ? 0 : Math.round((400 - this.y) / 30)), base = this.layer >= 0 ? this.layer : deep, y = this.y + (FEET + up) * this.k;
    // In a crowd everybody is small: the pet, which counts as much as the hat, shrinks less.
    const pet = Math.min(1.35, Math.max(1, 1.15 / this.k));
    [this.body, this.tool, this.hat, this.pet].forEach((a, i) => { a.x = this.x; a.y = i === 3 ? this.y + FEET * this.k + up * this.k * 0.5 : y + (i === 2 ? (breath - 1) * 120 * this.k : 0); a.scaleX = this.k; a.scaleY = this.k * (i === 0 ? breath : 1); a.angle = lean; a.layer = base; });
    this.pet.x += 30 * (1 - pet) * this.k; this.pet.y += 87 * (pet - 1) * this.k; this.pet.scaleX = this.pet.scaleY = this.k * pet;
    if (this.spare) { this.spare.x = this.x - 40 * this.k; this.spare.y = this.y + (up + 40) * this.k; this.spare.scaleX = this.spare.scaleY = this.k * 0.9; this.spare.layer = base; this.spare.angle = lean; }
    this.halo.x = this.x; this.halo.y = this.y - 2 * this.k; this.halo.scaleX = this.halo.scaleY = this.k; this.halo.layer = base;
  }
}
