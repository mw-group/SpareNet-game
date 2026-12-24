// The law of a road that is one car wide, without pictures. Metres and seconds; up the mountain is forward.
export type Kind = 'car' | 'bus' | 'timber' | 'sheep' | 'bike';
export const KINDS: Record<Kind, { v: number; len: number }> = { car: { v: 9, len: 10 }, bus: { v: 8, len: 16 }, timber: { v: 6.5, len: 21 }, sheep: { v: 2.2, len: 16 }, bike: { v: 6, len: 5 } };
export const GO = 11, BACK = 2.5, LEN = 10, IN = 3.5, TOP = 1400;
/** The twelve bays that were always there. */
export const NATURE = [80, 190, 330, 410, 560, 640, 760, 860, 1010, 1080, 1230, 1320];
/** The old road on the other side of the mountain. */
export const OLD = [70, 160, 300, 390, 520, 610, 760, 850, 940];
export interface Car { id: number; kind: Kind; x: number; v: number; /** come: down; back: up to its bay; wait: in its bay. */ state: 'come' | 'back' | 'wait'; bay: number; past: boolean; sulk: number }
export interface Plan { at: number; kind: Kind }
export type News = { what: 'thanks' | 'meet' | 'yield' | 'forced' | 'bay' | 'there'; car?: number };
export class Lane {
  readonly len: number;
  readonly bays: number[];
  readonly from: number;
  t = 0;
  x = 0;
  v = 0;
  /** The bay it drives to by itself, -1 none. */
  to = -1;
  /** Has to go back as far as this bay, -1 not. */
  forced = -1;
  inBay = true;
  thanks = 0;
  backs = 0;
  done = false;
  cars: Car[] = [];
  news: News[] = [];
  plan: Plan[];
  private next = 0;
  private id = 1;
  /** `bays` are sorted here; the yard at the foot counts as one. */
  constructor(len: number, bays: number[], plan: Plan[], from = Math.min(TOP + 40, len + 160)) { this.len = len; this.bays = [0, ...bays.filter((b) => b < from - 20)].sort((a, b) => a - b); this.plan = plan; this.from = from; while (this.next < plan.length && plan[this.next].at < 0) { const p = plan[this.next++], x = from + p.at * KINDS[p.kind].v; if (x > 110) this.add(p.kind, x); } }
  private add(kind: Kind, x: number): void { this.cars.push({ id: this.id++, kind, x, v: KINDS[kind].v, state: 'come', bay: -1, past: false, sulk: 0 }); }
  below(x: number): number { let b = 0; for (const q of this.bays) if (q <= x + 0.01) b = q; return b; }
  above(x: number): number { return this.bays.find((q) => q >= x - 0.01) ?? this.from; }
  /** The bay after the one the player stands in or drives towards; the end of the trip counts too. */
  ahead(x = this.x): number { return Math.min(this.len, this.bays.find((q) => q > x + IN) ?? this.len); }
  /** go: 1 forward, -1 back, 0 nothing. */
  step(dt: number, go: number): void {
    if (this.done) return; this.t += dt; while (this.next < this.plan.length && this.plan[this.next].at <= this.t) this.add(this.plan[this.next++].kind, this.from);
    // ───── the player ─────
    if (go) this.to = -1; const was = this.x;
    if (this.forced >= 0) { this.v = -BACK; this.x = Math.max(this.forced, this.x - BACK * dt); this.backs += was - this.x; if (this.x <= this.forced) { this.forced = -1; this.v = 0; this.settle(); } }
    else {
      let want = go > 0 ? GO : go < 0 ? -BACK : 0; const stop = (this.v * this.v) / 24;
      // Nobody has to hit a bay by a hair: whoever lets go shortly before one rolls into it.
      if (!go && this.to < 0 && this.v > 0.5) { const b = this.ahead(this.x - IN); if (b - this.x > -1 && b - this.x < stop + 9) this.to = b; }
      if (this.to >= 0) { const d = this.to - this.x; want = Math.abs(d) < 0.15 ? 0 : d > 0 ? Math.min(GO, Math.max(1.2, Math.sqrt(Math.max(0, d) * 22))) : -Math.min(BACK, Math.max(0.6, -d * 4)); if (Math.abs(d) < 0.15) { this.x = this.to; this.to = -1; this.v = 0; } }
      const a = want > this.v ? 9 : 14; this.v += Math.max(-a * dt, Math.min(a * dt, want - this.v)); if (this.v < 0 && this.v < -BACK) this.v = -BACK; this.x = Math.max(0, this.x + this.v * dt); if (this.v < 0) this.backs += was - this.x;
    }
    const at = this.bays.some((b) => Math.abs(b - this.x) < IN) && Math.abs(this.v) < 3 && !this.cars.some((c) => c.state === 'wait' && Math.abs(c.bay - this.x) < IN * 2); if (at && !this.inBay) this.news.push({ what: 'bay' }); this.inBay = at;
    // ───── everybody who comes down, the lowest first ─────
    this.cars.sort((a, b) => a.x - b.x); const list = this.cars.filter((c) => c.kind !== 'bike');
    for (const c of this.cars) {
      const K = KINDS[c.kind]; if (c.kind === 'bike') { c.x -= K.v * dt; c.v = K.v; if (!c.past && c.x < this.x) c.past = true; continue; }
      const i = list.indexOf(c), low = list[i - 1], high = list[i + 1], gap = c.x - this.x - (K.len + LEN) / 2;
      if (c.state === 'back') { const d = c.bay - c.x; c.x += Math.min(d, BACK * 1.25 * dt); c.v = -BACK; if (d <= 0.05) { c.state = 'wait'; c.v = 0; } else if (high && high.state !== 'wait' && high.x - c.x < (KINDS[high.kind].len + K.len) / 2 + 2) { c.state = 'come'; c.sulk = 1; } continue; }
      if (c.state === 'wait') { if (this.x > c.bay + 8 || this.x < c.bay - 150) { const q = list.some((o) => o !== c && Math.abs(o.x - c.x) < (KINDS[o.kind].len + K.len) / 2 + 3); if (!q) { c.state = 'come'; c.past = this.x > c.x; } } continue; }
      let v = K.v; if (low && low.state !== 'wait') { const g = c.x - low.x - (K.len + KINDS[low.kind].len) / 2; if (g < 12) v = Math.min(v, Math.max(0, low.state === 'back' ? 0 : low.v + (g - 5) * 0.8)); if (g < 1.5) v = 0; }
      if (!c.past && c.x > this.x && !this.inBay) {
        if (gap < 24 && gap >= 0) v = Math.min(v, Math.max(0, (gap - 3) * 0.7)); if (gap < 7 && this.v > 0) { this.x -= this.v * dt; this.v = 0; this.to = -1; }
        if (gap < 7 && this.forced < 0) this.meet(c, high);
      }
      c.v += Math.max(-14 * dt, Math.min(6 * dt, v - c.v)); c.x -= Math.max(0, c.v) * dt;
      if (!c.past && c.x < this.x - 2) { c.past = true; if (this.inBay) { this.thanks++; this.news.push({ what: 'thanks', car: c.id }); } }
    }
    this.cars = this.cars.filter((c) => c.x > -40); if (this.x >= this.len) { this.x = this.len; this.done = true; this.news.push({ what: 'there' }); }
  }
  private settle(): void { this.inBay = true; }
  private meet(c: Car, high?: Car): void {
    const mine = this.x - this.below(this.x), b = this.above(c.x), his = b - c.x, free = !this.cars.some((o) => o.state === 'wait' && o.bay === b) && b < this.from;
    const room = !high || high.state === 'wait' || high.x - c.x > his * 4 + 20; this.news.push({ what: 'meet', car: c.id });
    if (c.kind === 'car' && !c.sulk && free && room && his < mine) { c.state = 'back'; c.bay = b; this.news.push({ what: 'yield', car: c.id }); }
    else { this.forced = this.below(this.x - 0.5); this.to = -1; this.v = 0; this.news.push({ what: 'forced', car: c.id }); }
  }
  copy(): Lane { const o = Object.create(Lane.prototype) as Lane; Object.assign(o, this); o.cars = this.cars.map((c) => ({ ...c })); o.news = []; return o; }
}
