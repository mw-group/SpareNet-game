// The three endings, five pictures each (docs/SHOTS.md): one file for a picture, made to its seconds, with what the
// world has anyway laid beside it. Stop the Ear before the first picture; this takes its place until the title.
//
//   const shots = new Shots(ctx);
//   shots.show('given', 1);     // as the picture begins to come, the ink included
//   shots.update(dt);           // every frame, also while nothing changes; it stands still when it is not called
//   shots.stop();               // after the last picture, or when it is skipped
//   const hand = shots.hold();  // while a hand is kept on the pin, the nail or the other one's hand; hand.stop() when it lets go
import type { Ctx, Loop, Track } from '../../../../engine/api/core';
import { hear, SOUNDS } from '../sounds';

export type End = 'given' | 'cut' | 'stood';
interface Shot { file?: string; /** It begins with the second look of the picture, which may take its time to be built, and so many seconds into the file. */ second?: number; volume?: number; /** What is played besides: second, name, volume, rate. */ also?: [at: number, name: string, volume: number, rate?: number][]; /** An air of the world that lies under it. */ air?: [name: string, volume: number] }
export const SHOTS: Record<End, Shot[]> = {
  given: [{ file: 'end-lead' }, { file: 'end-houses', second: 1.8 }, { file: 'end-footstep' }, { file: 'end-nests' }, { file: 'end-bowls' }],
  cut: [{ file: 'end-chain' }, { file: 'end-away' }, { file: 'end-tilt' }, { file: 'end-scales' }, { file: 'end-one-more' }],
  // The third is the street as it always was, and nothing is laid over it.
  stood: [{ file: 'end-wind-stops' }, { file: 'end-needle', also: [[1.3, 'horn', 0.55]] }, { air: ['air-street', 0.65], also: [[0.9, 'home-again', 0.4], [3.4, 'street-far', 0.6]] }, { file: 'end-far-wind' }, { file: 'end-cools' }],
};
/** Everything they need; ctx.load it before the first picture. */
export const SHOT_FILES = (end: End): string[] => { const names = new Set(SHOTS[end].flatMap((s) => [s.file, s.air?.[0], ...(s.also ?? []).map((a) => a[1])])); return Object.keys(SOUNDS).filter((n) => names.has(n) || names.has(n.replace(/\d+$/, ''))); };
/** Seconds an air needs to come and to go: as long as the ink. */
const INK = 1.2;

export class Shots {
  private now: Track | null = null; private air: Loop | null = null; private level = 0; private aim = 0; private going: { loop: Loop; from: number; t: number } | null = null;
  private t = 0; private due: NonNullable<Shot['also']> = [];
  constructor(private readonly ctx: Ctx) {}

  /** The picture before it may ring on under the new one, as long as the ink runs. */
  show(end: End, n: number): void {
    const s = SHOTS[end][n - 1]; if (!s) return; this.now?.stop(INK); this.now = null; this.waits = null; if (s.file) { if (s.second) this.waits = s; else this.starts(s); }
    if (this.air) { this.going?.loop.stop(); this.going = { loop: this.air, from: this.level, t: 0 }; this.air = null; }
    if (s.air) { this.air = this.ctx.audio.loop(s.air[0], { volume: 0 }); this.aim = s.air[1]; this.level = 0; }
    this.t = 0; this.due = [...(s.also ?? [])];
  }
  /** The picture has changed to its second look, and the ink begins to run. */
  turns(): void { if (this.waits) this.starts(this.waits); this.waits = null; }
  private waits: Shot | null = null;
  private starts(s: Shot): void { this.now = this.ctx.audio.track(s.file!, { volume: s.volume ?? 1, from: s.second ?? 0 }); }
  update(dt: number): void {
    this.t += dt;
    if (this.air) this.air.volume = this.level = this.aim * Math.min(1, this.t / INK);
    if (this.going) { this.going.t += dt; const k = 1 - this.going.t / INK; if (k > 0) this.going.loop.volume = this.going.from * k; else { this.going.loop.stop(); this.going = null; } }
    this.due = this.due.filter(([at, name, volume, rate = 1]) => { if (at > this.t) return true; hear(this.ctx, name, { volume, rate }); return false; });
  }
  hold(): { stop(): void } { const q = this.ctx.audio.track('end-hold', { volume: 0.8 }); return { stop: () => q.stop(0.15) }; }
  stop(): void { this.waits = null; this.now?.stop(0.4); this.now = null; this.air?.stop(); this.air = null; this.going?.loop.stop(); this.going = null; this.due = []; }
}
