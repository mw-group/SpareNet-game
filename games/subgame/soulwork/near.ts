// Whose files are there. A body from a file keeps a large picture on the graphics card, so only those are fetched that the hero can come upon soon or
// that can be seen from here; the others are let go after a while. Weapons and clothes are there only while he has them on.

import type { Ctx } from '../../../engine/api/core';
import type { Stage3D } from '../../../engine/api/stage3d';
import { ALWAYS, FIGURES, MODELS, PEOPLE } from './models';
import { FAMILY } from './family';
import { AWAKE, STOREY } from './world';
import type { Area, Ground, Spot } from './types';

/** Foes move and are drawn within AWAKE metres and a STOREY (world.ts), those of an area of which one sees only the rock within 26 and more as soon as its way in is near, people within 60. A run of two seconds before that their files are sent for. */
const AHEAD = 13, AWAY = 34, FOLK = 60;
/** Seconds between two looks round, and how long a file that is not needed stays. */
const EVERY = 0.2, STAYS = 6, FEW = 2;

/** The files of a foe. */
export const filesOf = (kind: string): string[] => (kind === 'household' ? FAMILY.filter((n) => MODELS[n]) : FIGURES[kind] ? [FIGURES[kind].model, FIGURES[kind].twin, ...(FIGURES[kind].arms ?? [])].filter((n): n is string => !!n) : []);
export const folkOf = (who: string): string[] => (PEOPLE[who] ? [PEOPLE[who].model] : []);
export const heldOf = (names: (string | undefined)[]): string[] => names.map((n) => 'held-' + n).filter((n) => MODELS[n]);
/** The files of the clothes he has on, of those that have one. */
export const wearOf = (worn: Record<string, string | null | undefined>): string[] => ['head', 'body', 'arms', 'legs'].map((n) => 'wear-' + worn[n]).filter((n) => MODELS[n]);
/** Somebody who may be needed: `far` for a foe of whose area one sees only the rock, `folk` for people, who are seen from any height. */
export interface Who { files: string[]; at: Spot; far?: boolean; folk?: boolean }
export const wanted = (q: Who, h: Spot): boolean => Math.hypot(q.at.x - h.x, q.at.z - h.z) < (q.folk ? FOLK : q.far ? AWAY : AWAKE) + AHEAD && (!!q.folk || Math.abs(q.at.y - h.y) < STOREY + 3);
/** People stay where they are: beyond BESIDE metres only those are sent for who could be seen from where he is or from RIM metres round him, that is about a second before they come into view. */
const BESIDE = 25, RIM = 7;
export function seen(q: Who, h: Spot, ground: Ground): boolean {
  const dx = q.at.x - h.x, dz = q.at.z - h.z, d = Math.hypot(dx, dz) || 1; if (!q.folk || (d < BESIDE && Math.abs(q.at.y - h.y) < 8)) return true;
  const at = (x: number, y: number, z: number): Spot => ({ x, y, z }), free = (a: Spot, b: Spot): boolean => ground.ray(a, b, 0, false, true) >= 1;
  return [[0, 0], [RIM, 0], [-RIM, 0], [0, RIM], [0, -RIM]].some(([x, z]) => ((!x && !z) || free(at(h.x, h.y + 1.2, h.z), at(h.x + x, h.y + 1.2, h.z + z)))
    && [0, -2.5, 2.5].some((k) => [0.4, 2.4].some((y) => free(at(h.x + x, h.y + 2.2, h.z + z), at(q.at.x + dz / d * k, q.at.y + y, q.at.z - dx / d * k)))));
}
/** What has to be there before the first picture of a play at this place: he is not kept waiting for what stands farther away than BESIDE. */
const close = (q: Who, h: Spot): boolean => wanted(q, h) && Math.hypot(q.at.x - h.x, q.at.z - h.z) < BESIDE && Math.abs(q.at.y - h.y) < 8;
export function first(areas: Area[], hero: Spot, worn: Record<string, string | null | undefined>): string[] {
  const at = (a: readonly number[]): Spot => ({ x: a[0], y: a[1], z: a[2] });
  const all = areas.flatMap((a): Who[] => [...a.foes.map((f) => ({ files: filesOf(f.kind), at: at(f.at) })), ...a.people.map((p) => ({ files: folkOf(p.who), at: at(p.at), folk: true }))]);
  return [...new Set([...all.filter((q) => close(q, hero)).flatMap((q) => q.files), ...heldOf([worn.right ?? undefined, worn.left ?? undefined]), ...wearOf(worn)])];
}

export class Near {
  private have = new Set<string>(); private last = new Map<string, number>(); private busy = false; private wait = 0; private time = 0; private again = new Map<string, number>(); private calm = false; private over = false; private look: { all: Who[]; next: number; want: Set<string>; close: Set<string> } | null = null; private getting = '';
  private ctx: Ctx; private stage: Stage3D; private lets: (file: string) => boolean;
  constructor(ctx: Ctx, stage: Stage3D, lets: (file: string) => boolean) { this.ctx = ctx; this.stage = stage; this.lets = lets; }

  has(files: string[]): boolean { return files.every((n) => ALWAYS.includes(n) || this.have.has(n)); }
  /** He has been set down elsewhere: what is not needed there goes at once. Waits until everything close to him is there, or could not be had; not for ever. */
  async settle(): Promise<void> { for (const n of this.have) this.last.set(n, this.time - STAYS - 1); this.calm = false; this.wait = 0; this.look = null; for (let i = 0; i < 240 && !this.calm; i++) await this.ctx.time.wait(0.05); }
  /** Notes down files that were loaded with the play. */
  there(files: string[]): void { for (const n of files) { this.have.add(n); this.last.set(n, this.time); } }
  /** Whether an area that goes has to leave this file alone. */
  keeps(file: string): boolean { return this.have.has(file); }

  /** The play is left: nothing more is asked for. */
  stop(): void { this.over = true; }
  update(dt: number, all: () => Who[], hero: Spot, held: string[], ground?: Ground): void {
    this.time += dt; if (!this.look) { if ((this.wait -= dt) > 0) return; this.wait = EVERY; this.look = { all: all(), next: 0, want: new Set(), close: new Set(held) }; }
    // To look for one of the people takes up to thirty rays: only so many of them in one frame.
    const o = this.look; for (let folk = 0; o.next < o.all.length && folk < FEW; o.next++) { const q = o.all[o.next]; if (!wanted(q, hero)) continue; if (q.folk && ground) folk++; if (!ground || seen(q, hero, ground)) for (const n of q.files) { o.want.add(n); if (close(q, hero)) o.close.add(n); } }
    if (o.next < o.all.length) return; this.look = null; const { want, close: by } = o; for (const n of held) want.add(n); for (const n of want) this.last.set(n, this.time);
    const lacks = (n: string): boolean => !ALWAYS.includes(n) && !this.have.has(n) && (this.again.get(n) ?? 0) <= this.time, next = [...by].find(lacks) ?? [...want].find(lacks); this.calm = !(next && by.has(next)) && !by.has(this.getting); if (this.busy) return;
    const old = [...this.have].find((n) => this.time - this.last.get(n)! > STAYS); if (old) void this.leave(old); else if (next) void this.fetch(next);
  }
  /** Whoever is made of it is taken off the stage first (`lets`, false if an area itself has need of the file); what was taken off is gone with the end of the frame, and only then may the file go: a wait may be over in the frame it began in, three are not. Whoever noted it down again meanwhile (`there`, the last pictures) keeps it. */
  private async leave(file: string): Promise<void> {
    this.busy = true; this.have.delete(file);
    try { if (this.lets(file)) { for (let i = 0; i < 3; i++) await this.ctx.time.wait(0.01); if (!this.over && !this.have.has(file)) this.ctx.release([file]); } } finally { this.busy = false; this.wait = 0; }
  }
  /** One file at a time, made ready on the stage in a frame of its own. */
  private async fetch(file: string): Promise<void> {
    this.busy = true; this.getting = file;
    try {
      await this.ctx.load([file]); await this.ctx.time.wait(0.01); if (this.over) return;
      // A file that did not come is only missed here. It is forgotten, and asked for again later.
      try { this.stage.add(file, { visible: false }).remove(); await this.ctx.time.wait(0.01); if (this.over) return; this.have.add(file); this.last.set(file, this.time); this.wait = 0; } catch { this.ctx.release([file]); this.again.set(file, this.time + 4); }
    } finally { this.busy = false; this.getting = ''; }
  }
}
