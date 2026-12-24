// The law of the old house, without pictures: two cars on one cable, no motor. The heavier side sinks, and all that the
// player has is a brake, water for the higher car, and the doors.
export type Kind = 'student' | 'lady' | 'man' | 'baker' | 'grandpa' | 'piano' | 'milk' | 'balloon' | 'traveler' | 'cat' | 'dog' | 'landlady';
export interface Rider { id: number; kind: Kind; kg: number; from: number; to: number; /** Second of arrival. */ at: number; /** Seconds until the stairs look better. */ wait: number; left: number; spilled?: boolean }
/** What the money has bought, as numbers. */
export interface Kit { pour: number; seats: number; brake: number; door: number }
export const seatsOf = (k: Kind): number => (k === 'piano' ? 2 : 1);
export const FAST = 3.2, STILL = 25, SOFT = 2;
export interface Car { riders: Rider[]; water: number; busy: number }
export type News = { what: 'in' | 'out' | 'walk' | 'come'; rider: Rider; car: number; tip?: number } | { what: 'stop'; grade: number } | { what: 'open' | 'close' | 'spill' | 'bump' | 'drain' | 'still' };

export class Lift {
  readonly n: number;
  readonly kit: Kit;
  /** Floor of car 0; car 1 hangs at the mirrored one. */
  a = 0;
  v = 0;
  time = 0;
  cars: Car[] = [{ riders: [], water: 0, busy: 0 }, { riders: [], water: 0, busy: 0 }];
  waiting: Rider[] = [];
  coming: Rider[] = [];
  state: 'run' | 'align' | 'stop' | 'open' = 'stop';
  grade = 2;
  /** The hands of the player. */
  go = false;
  pour = false;
  wish = false;
  used = 0;
  home = 0;
  walked = 0;
  tips = 0;
  /** Rides in which no water was needed and somebody arrived. */
  dry = 0;
  news: News[] = [];
  private align = 0;
  private off = 0;
  private wet = false;
  private calm = 0;
  constructor(n: number, kit: Kit, riders: Rider[] = []) { this.n = n; this.kit = kit; this.coming = [...riders].sort((p, q) => p.at - q.at); }
  at(c: number): number { return c ? this.n - 1 - this.a : this.a; }
  floor(c: number): number { return Math.round(this.at(c)); }
  get high(): number { return this.a > (this.n - 1) / 2 ? 0 : 1; }
  weight(c: number): number { return this.cars[c].riders.reduce((s, r) => s + r.kg, 0) + this.cars[c].water; }
  /** Positive when car 0 is pulled up. */
  get pull(): number { return this.weight(1) - this.weight(0); }
  get tank(): number { return this.kit.seats * 140 + 60; }
  free(c: number): number { return this.kit.seats - this.cars[c].riders.reduce((s, r) => s + seatsOf(r.kind), 0); }
  fits(c: number, r: Rider): boolean { return this.free(c) >= seatsOf(r.kind) && !(r.kind === 'cat' && this.cars[c].riders.some((q) => q.kind === 'dog')) && !(r.kind === 'dog' && this.cars[c].riders.some((q) => q.kind === 'cat')); }
  door(): void { if (this.state === 'stop') this.open(); else if (this.state === 'align' || (this.state === 'run' && !this.go)) this.wish = true; else if (this.state === 'open') this.shut(); }
  private open(): void { this.state = 'open'; this.wish = false; this.cars.forEach((c) => { c.busy = this.kit.door * 0.6; }); this.news.push({ what: 'open' }); }
  private shut(): void { this.state = 'stop'; this.news.push({ what: 'close' }); }
  get idle(): boolean { return this.state === 'open' && this.cars.every((c, i) => !this.leaves(i) && !this.enters(i)); }
  private leaves(i: number): Rider | undefined { return this.cars[i].riders.find((r) => r.to === this.floor(i)); }
  private enters(i: number): Rider | undefined { return this.waiting.find((r) => r.from === this.floor(i) && this.fits(i, r)); }
  step(dt: number): void { for (let l = dt; l > 1e-9; l -= 1 / 120) this.tick(Math.min(1 / 120, l)); }
  private tick(dt: number): void {
    this.time += dt;
    while (this.coming.length && this.coming[0].at <= this.time) { const r = this.coming.shift()!; this.waiting.push(r); this.news.push({ what: 'come', rider: r, car: -1 }); }
    for (const r of [...this.waiting]) { r.left -= dt; if (r.left <= 0) { this.waiting.splice(this.waiting.indexOf(r), 1); this.walked++; this.news.push({ what: 'walk', rider: r, car: -1 }); } }
    if (this.pour) { const c = this.cars[this.high], add = Math.min(this.kit.pour * dt, this.tank - c.water); if (add > 0) { c.water += add; this.used += add; this.wet = true; } }
    if (this.go && this.state !== 'run' && this.state !== 'align') { if (this.state === 'open') this.shut(); this.state = 'run'; this.calm = 0; }
    if (this.state === 'run') this.run(dt);
    else if (this.state === 'align') { this.align -= dt; const to = Math.round(this.a), left = Math.max(0, this.align); this.a = to + this.off * Math.min(1, left / 0.25 > 1 ? 1 : left / 0.25); if (this.align <= 0) { this.a = to; this.settled(); } }
    else if (this.state === 'open') this.cars.forEach((c, i) => { c.busy -= dt; if (c.busy > 0) return; const out = this.leaves(i); if (out) { this.exit(i, out); c.busy = this.kit.door; return; } const r = this.enters(i); if (r) { this.waiting.splice(this.waiting.indexOf(r), 1); c.riders.push(r); c.busy = this.kit.door; this.news.push({ what: 'in', rider: r, car: i }); } });
  }
  private exit(i: number, r: Rider): void { const c = this.cars[i], tip = Math.max(0, [0, 2, 3][this.grade] - (r.spilled ? 2 : 0)); c.riders.splice(c.riders.indexOf(r), 1); this.home++; this.tips += tip; if (!this.wet) this.dry++; this.news.push({ what: 'out', rider: r, car: i, tip }); }
  private spill(): void { let any = false; for (const c of this.cars) for (const r of c.riders) if (r.kind === 'milk' && !r.spilled) { r.spilled = true; any = true; } if (any) this.news.push({ what: 'spill' }); }
  private run(dt: number): void {
    const d = this.pull, sum = Math.max(120, this.weight(0) + this.weight(1) + 200);
    if (this.go) {
      if (Math.abs(d) >= STILL) this.v += (d / sum) * 2.6 * dt; else { this.v -= Math.sign(this.v) * Math.min(Math.abs(this.v), 0.5 * dt); if (!this.v && (this.calm += dt) > 0.35) { this.calm = -2; this.news.push({ what: 'still' }); } }
      this.v = Math.max(-FAST, Math.min(FAST, this.v));
    } else {
      if (Math.abs(this.v) > SOFT) this.spill();
      this.v -= Math.sign(this.v) * Math.min(Math.abs(this.v), this.kit.brake * dt);
      if (!this.v) { this.off = this.a - Math.round(this.a); const o = Math.abs(this.off); this.grade = o <= 0.17 ? 2 : o <= 0.34 ? 1 : 0; this.align = [2, 1, 0.25][this.grade]; this.state = 'align'; this.news.push({ what: 'stop', grade: this.grade }); return; }
    }
    this.a += this.v * dt; const end = this.n - 1;
    if (this.a < 0 || this.a > end) { if (Math.abs(this.v) > 0.05) { if (Math.abs(this.v) > SOFT) this.spill(); this.news.push({ what: 'bump' }); } this.a = this.a < 0 ? 0 : end; this.v = 0; }
  }
  private settled(): void { this.state = 'stop'; this.off = 0; const low = this.cars[1 - this.high]; if (low.water > 0) { low.water = 0; this.news.push({ what: 'drain' }); } if (!this.cars[this.high].water) this.wet = false; if (this.wish) this.open(); }
}
