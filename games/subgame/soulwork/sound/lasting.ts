// The long sounds of the game, each of which comes back by itself. A file that could not be fetched (the network was gone for a
// moment), or a ninth voice where the engine has room for eight, gives a loop that stays silent for good: here it is asked for again.
// They fall silent while the page is hidden, where the game stands still and nobody would turn them down.

import type { Ctx, Loop } from '../../../../engine/api/core';

/** Seconds until a loop that does not sound is asked for again, and in which it rises then. */
const AGAIN = 6, RISES = 1;

class Lasting implements Loop {
  private in: Loop; private t = 0; private rise = 1; private dead = false;
  constructor(private readonly home: Lastings, private readonly name: string, private vol: number, private speed: number) { this.in = this.ask(vol); }
  private ask(volume: number): Loop { return this.home.ctx.audio.loop(this.name, { volume: this.home.hidden ? 0 : volume, rate: this.speed }); }
  get playing(): boolean { return !this.dead && this.in.playing; }
  get volume(): number { return this.vol; }
  set volume(v: number) { this.vol = v; this.tune(); }
  get rate(): number { return this.speed; }
  set rate(v: number) { this.speed = v; this.in.rate = v; }
  tune(): void { this.in.volume = this.home.hidden ? 0 : this.vol * this.rise; }
  stop(fade?: number): void { if (this.dead) return; this.dead = true; this.home.all.delete(this); this.in.stop(fade); }
  update(dt: number): void {
    if (this.in.playing) { this.t = 0; if (this.rise < 1) { this.rise = Math.min(1, this.rise + dt / RISES); this.tune(); } return; }
    if ((this.t += dt) < AGAIN) return; this.t = 0; this.rise = 0; this.in.stop(); this.in = this.ask(0);
  }
}

export class Lastings {
  readonly all = new Set<Lasting>(); hidden = false;
  constructor(readonly ctx: Ctx) { if (typeof document !== 'undefined' && document.addEventListener) document.addEventListener('visibilitychange', this.seen); }
  loop(name: string, opts: { volume?: number; rate?: number } = {}): Loop { const q = new Lasting(this, name, opts.volume ?? 1, opts.rate ?? 1); this.all.add(q); return q; }
  update(dt: number): void { for (const q of this.all) q.update(dt); }
  private seen = (): void => { this.hidden = document.visibilityState === 'hidden'; for (const q of this.all) q.tune(); };
  end(): void { if (typeof document !== 'undefined' && document.removeEventListener) document.removeEventListener('visibilitychange', this.seen); }
}
