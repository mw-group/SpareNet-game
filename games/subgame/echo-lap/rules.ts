// Echo Lap, the race: one car, three laps, and every lap that was driven comes back as a car of its own. No pictures here.
// Along the lap everything is in metres; across it in points of the screen, 0 is the middle of the picture.

export const STEP = 1 / 60, WIDE = 150, CAR = 9;
/** Metres behind an echo in which its wind carries. */
export const WIND: [number, number] = [CAR + 0.5, 34];
export const HOLD = 8, TOGETHER = 3;

/** A plate at the side of the road. Only an echo that rolls over it moves what belongs to it. */
export interface Plate { at: number; side: number; key: number }
/** A piece with two ways: the short one at `side`, shut unless an echo has opened it, and the cobbled one. */
export interface Split { kind: 'gate' | 'bridge' | 'mill' | 'table'; at: number; len: number; side: number; key: number; slow: number }
export interface Track {
  name: string; long: number; laps: number;
  /** Bends: height in points, how many in a lap, where they begin. */
  bends: [number, number, number][];
  plates?: Plate[]; splits?: Split[];
  /** Three ways of the same length. */
  forks?: [number, number][]; tunnels?: [number, number][]; pools?: [number, number][]; crates?: [number, number][];
  salt?: boolean; dark?: boolean; wind?: boolean; old?: boolean; keep?: boolean;
  /** Seconds that are enough, and those of a lovely run. */
  limit: number; fine: number;
  /** The presses that pay best: lap and plate. */
  best: [number, number][];
  land: number; pay: number;
}

export interface Kit { /** Bought parts: engine, tyres, body, gears, each 0 to 2. */ parts: number[]; gear: string[] }
export const level = (k: Kit): number => k.parts.reduce((a, b) => a + b, 0);
export const topSpeed = (k: Kit): number => 32 * 1.02 ** level(k);

const TAU = Math.PI * 2;
export const middle = (t: Track, s: number): number => { let x = 0; for (const [a, n, p] of t.bends) x += a * Math.sin(TAU * (n * s / t.long + p)); return x; };
export const slope = (t: Track, s: number): number => { let x = 0; for (const [a, n, p] of t.bends) x += a * TAU * n / t.long * Math.cos(TAU * (n * s / t.long + p)); return x; };
/** How sharp the road bends, about -1 to 1; positive when it turns to the right. */
export const bend = (t: Track, s: number): number => { let x = 0; for (const [a, n, p] of t.bends) { const w = TAU * n / t.long; x -= a * w * w * Math.sin(TAU * (n * s / t.long + p)); } return Math.max(-1, Math.min(1, x / 0.1)); };
export const inside = (s: number, at: number, len: number): boolean => s >= at && s < at + len;
/** Half the width of the road. */
export function half(t: Track, s: number): number {
  let w = t.salt ? 235 : WIDE;
  for (const [a, l] of t.tunnels ?? []) { const d = Math.max(a - s, s - a - l); if (d < 24) w = Math.min(w, 56 + (WIDE - 56) * Math.max(0, d) / 24); }
  for (const q of t.splits ?? []) { const d = Math.max(q.at - s, s - q.at - q.len); if (d < 20) w = Math.max(w, 172 - (172 - w) * Math.max(0, d) / 20); }
  for (const [a, l] of t.forks ?? []) { const d = Math.max(a - s, s - a - l); if (d < 20) w = Math.max(w, 190 - (190 - w) * Math.max(0, d) / 20); }
  return w;
}
/** Ways between islands at this place: middle and half width, measured from the middle of the road. */
export function ways(t: Track, s: number): [number, number][] | null {
  for (const q of t.splits ?? []) if (inside(s, q.at, q.len)) return [[-94, 62], [94, 62]];
  for (const [a, l] of t.forks ?? []) if (inside(s, a, l)) return [[-128, 46], [0, 46], [128, 46]];
  return null;
}

/** A lap as it was driven: place, side, and the steps at which a plate was pressed. */
export interface Lap { s: number[]; x: number[]; press: [number, number][]; time: number }
export interface Echo { lap: Lap; no: number; lead: number; s: number; x: number; on: boolean; i: number; aside: number; passed: boolean }
export type News =
  | { type: 'lap'; lap: number; time: number } | { type: 'wind'; on: boolean } | { type: 'pass'; no: number } | { type: 'bump'; what: 'echo' | 'gate' | 'crate'; no: number }
  | { type: 'press'; plate: number; no: number } | { type: 'open'; split: number } | { type: 'through'; split: number; saved: number } | { type: 'splash'; pool: number } | { type: 'over'; time: number };

export class Race {
  readonly t: Track; readonly kit: Kit; readonly laps: Lap[] = []; echoes: Echo[] = [];
  s = 0; x = 0; v = 24; lap = 0; step = 0; time = 0; over = false;
  /** Seconds in the wind, seconds of the swing after passing, of the slowdown after a bump. */
  draft = 0; swing = 0; hurt = 0; slip = 0; private lately = 0; shoved = false;
  /** For every key the times at which echoes pressed it, for every split until when it stays open. */
  hits: number[][] = []; until: number[] = []; turned = 0; way = -1;
  wet: { s: number; x: number; lap: number }[] = [];
  bumps = 0; passes = 0; presses = 0; saved = 0; rides = 0; forkWays: number[] = []; opened = new Set<number>(); bell = 1; gone = false;
  private cur: Lap = { s: [], x: [], press: [], time: 0 }; private news: News[] = []; private guest: Lap | null; private windy = false;

  constructor(t: Track, kit: Kit, guest: Lap | null = null) { this.t = t; this.kit = kit; this.guest = guest; this.until = (t.splits ?? []).map(() => -1); this.x = middle(t, 0); this.start(); }
  has(g: string): boolean { return this.kit.gear.includes(g); }
  get hold(): number { return HOLD + (this.has('hinge') ? 3 : 0); }

  private start(): void {
    this.echoes = this.laps.map((l, i) => ({ lap: l, no: i + 1, lead: (this.lap === 1 ? 1 : 0.8) + (this.laps.length - 1 - i), s: 0, x: 0, on: true, i: 0, aside: 0, passed: false }));
    // The old grey echo of the bridge comes for two laps, the lap that was kept for all.
    if (this.guest && (!this.t.old || this.lap < 2)) this.echoes.push({ lap: this.guest, no: 0, lead: (this.lap ? 1 : 0.4) + this.lap * 0.9 + 0.9, s: 0, x: 0, on: true, i: 0, aside: 0, passed: false });
    for (const e of this.echoes) this.follow(e, 0);
  }
  private follow(e: Echo, tick: number): void {
    const n = tick + Math.round(e.lead / STEP), was = e.i; e.on = n < e.lap.s.length; e.i = Math.min(n, e.lap.s.length - 1); e.s = e.lap.s[e.i]; e.x = e.lap.x[e.i];
    for (const [at, p] of e.lap.press) if (at <= n && (at > was || tick === 0) && e.on) this.pressed(p, e.no);
  }
  /** An echo has rolled over a plate. */
  private pressed(p: number, no: number): void {
    const key = this.t.plates![p].key; (this.hits[p] ??= []).push(this.time); this.news.push({ type: 'press', plate: p, no: no });
    this.t.splits?.forEach((q, i) => {
      if (q.key !== key) return;
      if (q.kind === 'table') { this.turned++; return; }
      if (q.kind === 'bridge') { const all = this.t.plates!.map((o, j) => o.key === key ? j : -1).filter((j) => j >= 0); if (!all.every((j) => (this.hits[j] ?? []).some((h) => this.time - h <= TOGETHER))) return; }
      this.until[i] = this.time + this.hold; this.news.push({ type: 'open', split: i });
    });
  }
  /** Whether the short way can be used now. A mill lets through most of the time; the table turns with every press. */
  free(i: number): boolean {
    const q = this.t.splits![i]; if (q.kind === 'table') return this.turned % 4 === 1 || this.turned % 4 === 3;
    if (this.until[i] > this.time) return true; return q.kind === 'mill' && !this.sweeps(this.time);
  }
  /** The sails stand across the short way for 2.6 of every 6 seconds. */
  sweeps(time: number): boolean { return (time % 6) < 2.6; }
  /** Calls the next echo ahead aside, once a race. */
  ring(): boolean { if (!this.bell || !this.has('bell')) return false; let e: Echo | null = null; for (const o of this.echoes) if (o.on && o.s > this.s && o.s - this.s < 60 && (!e || o.s < e.s)) e = o; if (!e) return false; e.aside = 2; this.bell--; return true; }
  echoX(e: Echo): number { return e.x + (e.aside > 0 ? Math.sin(Math.min(1, (2 - e.aside) * 4, e.aside * 4) * Math.PI / 2) * 95 * (e.x > middle(this.t, e.s) ? 1 : -1) : 0); }

  /** One step of a sixtieth second. `want` is where across the picture the hand holds the car. */
  tick(want: number): News[] {
    this.news = []; if (this.over) return this.news;
    const t = this.t, dt = STEP, m = middle(t, this.s), parts = this.kit.parts; this.time += dt; this.step++;
    for (const e of this.echoes) { if (e.aside > 0) e.aside -= dt; this.follow(e, this.step); }
    // Across
    const reach = this.slip > 0 ? 170 : 560; if (this.slip > 0) this.slip -= dt;
    let to = Math.max(-reach * dt, Math.min(reach * dt, (want - this.x) * Math.min(1, dt * 11)));
    this.x += to; to = 0; const w = half(t, this.s), all = ways(t, this.s);
    if (all) { if (this.way < 0) { this.way = all.reduce((b, q, i) => Math.abs(this.x - m - q[0]) < Math.abs(this.x - m - all[b][0]) ? i : b, 0); this.enter(); } const q = all[this.way], lim = q[1] - 26, o = this.x - m; if (Math.abs(o - q[0]) > lim) { const go = q[0] + Math.sign(o - q[0]) * lim; this.x += Math.max(-900 * dt, Math.min(900 * dt, m + go - this.x)); } }
    else { this.way = -1; const lim = w + 44; if (Math.abs(this.x - m) > lim) this.x = m + Math.sign(this.x - m) * lim; }
    const off = this.x - m, k = bend(t, this.s), grass = !all && Math.abs(off) > w - 14;
    // Wind behind an echo
    let windy = false, beside = false, crash: Echo | null = null;
    for (const e of this.echoes) { if (!e.on) continue; const d = e.s - this.s, dx = Math.abs(this.echoX(e) - this.x); if (d > WIND[0] && d < WIND[1] && dx < 46) windy = true; if (d > -1 && d < WIND[0] + 6 && dx < 130 && !e.passed) beside = true; if (d > CAR + 4) e.passed = false; if (d > 0.8 && d < CAR && dx < 50 && this.hurt <= 0) crash = e; }
    if (windy) { this.draft += dt; this.rides += dt; this.lately = 0.9; } else { if (beside && this.draft >= (parts[0] > 1 ? 0.25 : 0.4)) this.lately = 0.4; this.lately -= dt; if (this.lately <= 0) this.draft = 0; }
    if (windy !== this.windy) { this.windy = windy; this.news.push({ type: 'wind', on: windy }); }
    // Speed
    let top = topSpeed(this.kit) * (1 - 0.17 * Math.min(1, Math.abs(k)));
    if (grass && parts[1] < 2) top *= 0.8;
    if (windy || beside && this.lately > 0 && this.draft >= (parts[0] > 1 ? 0.25 : 0.4)) top *= 1.14; else if (t.wind) top *= 0.88;
    if (this.swing > 0) { this.swing -= dt; top *= 1.1; }
    for (let i = 0; i < (t.splits ?? []).length; i++) { const q = t.splits![i]; if (inside(this.s, q.at, q.len) && this.way !== (q.side < 0 ? 0 : 1)) top *= q.slow; }
    if (t.salt && this.track(this.laps, 34)) top *= 1.05;
    if (this.has('chalk') && this.lap >= 2 && this.track(this.laps.slice(0, 1), 34)) top *= 1.04;
    if (this.slip > 0) top *= 0.92;
    if (this.hurt > 0) this.hurt -= dt;
    this.v += Math.max(-22 * dt, Math.min((this.has('wheels') ? 13 : 9) * dt * (this.hurt > 0 ? 0.4 : 1), top - this.v));
    if (crash) { this.lately = 0; this.draft = 0; if (parts[2] > 1 && !this.shoved) { this.shoved = true; crash.aside = 1.2; this.hurt = 0.4; } else { this.v = Math.max(8, this.v * 0.7); this.hurt = 0.8; this.bumps++; this.news.push({ type: 'bump', what: 'echo', no: crash.no }); } }
    const was = this.s; this.s += this.v * dt * (1 + 0.05 * k * Math.max(-1, Math.min(1, off / WIDE)));
    for (const e of this.echoes) if (e.on && !e.passed && e.s > was - 0.001 && this.s >= e.s && was < e.s + 0.6) { e.passed = true; this.passes++; this.news.push({ type: 'pass', no: e.no }); if (this.draft >= (parts[0] > 1 ? 0.25 : 0.4) && this.lately > 0) this.swing = 1.5; }
    // Plates, pools, crates
    t.plates?.forEach((p, i) => { if (was < p.at && this.s >= p.at && Math.abs(this.x - plateX(t, i)) < 58) { this.cur.press.push([this.cur.s.length, i]); this.presses++; this.v = parts[3] > 1 ? Math.max(this.v * 0.72, 9) : 9.4; this.news.push({ type: 'press', plate: i, no: -1 }); } });
    t.pools?.forEach(([a, o], i) => { if (was < a && this.s >= a && Math.abs(off - o) < 60) { this.v *= 0.86; this.wet.push({ s: a, x: o > 0 ? o - 118 : o + 118, lap: this.lap }); this.news.push({ type: 'splash', pool: i }); } });
    for (const q of this.wet) if (q.lap < this.lap && was < q.s && this.s >= q.s && Math.abs(off - q.x) < 62) this.slip = 0.9;
    t.crates?.forEach(([a, o], i) => { if (was < a && this.s >= a && Math.abs(off - o) < 58) { this.v *= 0.5; this.hurt = 0.5; this.bumps++; this.news.push({ type: 'bump', what: 'crate', no: i }); } });
    this.cur.s.push(this.s); this.cur.x.push(this.x);
    if (this.s >= t.long) this.line();
    return this.news;
  }
  /** On a line that these laps have drawn. */
  private track(laps: Lap[], near: number): boolean { for (const l of laps) { const q = at(l, this.s); if (Math.abs(q - this.x) < near) return true; } return false; }
  /** Drives into one of the ways. */
  private enter(): void {
    const t = this.t, i = (t.splits ?? []).findIndex((q) => inside(this.s, q.at, q.len)); if (i < 0) { this.forkWays[this.lap] = this.way; return; }
    const q = t.splits![i], short = q.side < 0 ? 0 : 1; if (this.way !== short) return;
    if (this.free(i)) { const s = q.len / topSpeed(this.kit) * (1 / q.slow - 1); this.saved += s; this.opened.add(i); this.news.push({ type: 'through', split: i, saved: s }); }
    else { this.way = 1 - short; this.v = Math.min(this.v, 9); this.hurt = 0.6; this.bumps++; this.news.push({ type: 'bump', what: 'gate', no: i }); }
  }
  private line(): void {
    const time = this.cur.s.length * STEP; this.cur.time = time; this.laps.push(this.cur); this.news.push({ type: 'lap', lap: this.lap, time: time });
    this.cur = { s: [], x: [], press: [], time: 0 }; this.lap++; this.s -= this.t.long; this.step = 0; this.shoved = false;
    if (this.lap >= this.t.laps) { this.over = true; this.news.push({ type: 'over', time: this.time }); this.echoes = []; return; }
    if (this.laps.length > 7) this.laps.shift(); this.start();
  }
}
/** Where a lap was, across the picture, at this place. */
export function at(l: Lap, s: number): number { let lo = 0, hi = l.s.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (l.s[m] < s) lo = m + 1; else hi = m; } return l.x[lo]; }
/** Plates lie half on the verge, so that nobody takes one by accident. */
export const plateX = (t: Track, i: number): number => { const p = t.plates![i]; return middle(t, p.at) + p.side * (half(t, p.at) - 8); };
