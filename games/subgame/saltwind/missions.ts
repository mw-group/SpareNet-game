// The twelve jobs of the flying club, and the rules of a trip: rings, landings, parcels, stars. No pictures here.

import { Plane, type End, type Hands, type PlaneId, type V3, type Wind } from './flight';
import { field, ground, type FieldId } from './world';

export type Sky = 'noon' | 'morning' | 'evening' | 'dusk' | 'night' | 'rain' | 'storm';
export interface Weather { sky: Sky; wind: Wind }
export type Step =
  /** Be in the air, this high above the ground. */
  | { kind: 'rise'; above: number; tip: string }
  /** Fly through rings, one after the other. */
  | { kind: 'rings'; r: number; at: V3[]; tip: string }
  /** Land on a field and stop there. */
  | { kind: 'land'; field: FieldId; tip: string }
  /** Let parcels fall into a circle on the ground. */
  | { kind: 'drop'; x: number; z: number; r: number; tip: string }
  | { kind: 'quit' }
  | { kind: 'weather'; to: Weather; seconds: number };
export interface MissionDef {
  id: string; plane: PlaneId; weather: Weather;
  start: { field: FieldId; end?: 0 | 1 } | { at: V3; heading: number; speed: number };
  steps: Step[];
  /** Seconds for the star of the quick. */
  par: number;
}
const wind = (from: number, speed: number, rough: number): Wind => ({ from, speed, rough });

export const MISSIONS: MissionDef[] = [
  { id: 'first', plane: 'clover', weather: { sky: 'noon', wind: wind(90, 1, 0) }, start: { field: 'anchor' }, par: 100,
    steps: [{ kind: 'rise', above: 30, tip: 'takeoff' }, { kind: 'rings', r: 50, at: [[1000, 90, 0], [1650, 130, 180], [2050, 160, 700], [1900, 160, 1350]], tip: 'rings' }] },
  { id: 'light', plane: 'clover', weather: { sky: 'morning', wind: wind(60, 2, 0.1) }, start: { field: 'anchor' }, par: 200,
    steps: [{ kind: 'rise', above: 30, tip: 'takeoff2' }, { kind: 'rings', r: 45, at: [[950, 90, 60], [1430, 95, -260], [1080, 95, -640], [640, 95, -380]], tip: 'round' }, { kind: 'land', field: 'anchor', tip: 'home' }] },
  { id: 'soft', plane: 'clover', weather: { sky: 'noon', wind: wind(90, 2, 0) }, start: { at: [-2100, 150, 0], heading: 90, speed: 34 }, par: 85,
    steps: [{ kind: 'land', field: 'anchor', tip: 'approach' }] },
  { id: 'mail', plane: 'clover', weather: { sky: 'morning', wind: wind(40, 3, 0.15) }, start: { field: 'anchor' }, par: 165,
    steps: [{ kind: 'rise', above: 30, tip: 'mail' }, { kind: 'land', field: 'sands', tip: 'sands' }] },
  { id: 'meadow', plane: 'clover', weather: { sky: 'noon', wind: wind(300, 3, 0.2) }, start: { at: [-1500, 380, 1300], heading: 335, speed: 42 }, par: 185,
    steps: [{ kind: 'drop', x: -2380, z: 3300, r: 70, tip: 'drop' }, { kind: 'land', field: 'meadow', tip: 'plateau' }] },
  { id: 'needles', plane: 'pepper', weather: { sky: 'evening', wind: wind(200, 2, 0.1) }, start: { at: [1560, 130, -1500], heading: 195, speed: 58 }, par: 110,
    steps: [{ kind: 'rings', r: 34, at: [[1330, 90, -2650], [1200, 80, -3170], [1220, 80, -3610], [1420, 100, -4150], [1900, 110, -4250], [2060, 95, -3820], [1900, 80, -3500], [1740, 85, -3120], [1640, 110, -2650]], tip: 'needles' }] },
  { id: 'combs', plane: 'clover', weather: { sky: 'noon', wind: wind(20, 3, 0.25) }, start: { at: [420, 190, 1700], heading: 20, speed: 40 }, par: 105,
    steps: [{ kind: 'land', field: 'combs', tip: 'valley' }] },
  { id: 'cargo', plane: 'walnut', weather: { sky: 'evening', wind: wind(350, 4, 0.2) }, start: { field: 'cinder' }, par: 220,
    steps: [{ kind: 'rise', above: 30, tip: 'cargo' }, { kind: 'land', field: 'meadow', tip: 'high' }] },
  { id: 'quiet', plane: 'clover', weather: { sky: 'noon', wind: wind(120, 3, 0.1) }, start: { at: [-2400, 470, -1300], heading: 60, speed: 42 }, par: 190,
    steps: [{ kind: 'quit' }, { kind: 'land', field: 'anchor', tip: 'quiet' }] },
  { id: 'rain', plane: 'clover', weather: { sky: 'rain', wind: wind(10, 7, 0.6) }, start: { at: [-2600, 220, -500], heading: 80, speed: 42 }, par: 100,
    steps: [{ kind: 'land', field: 'anchor', tip: 'cross' }] },
  { id: 'night', plane: 'walnut', weather: { sky: 'night', wind: wind(70, 3, 0.15) }, start: { at: [2300, 300, 2600], heading: 60, speed: 55 }, par: 120,
    steps: [{ kind: 'land', field: 'lantern', tip: 'lights' }] },
  { id: 'storm', plane: 'pepper', weather: { sky: 'dusk', wind: wind(230, 5, 0.3) }, start: { field: 'anchor', end: 1 }, par: 330,
    steps: [{ kind: 'rise', above: 30, tip: 'medicine' }, { kind: 'land', field: 'cinder', tip: 'cinder' }, { kind: 'weather', to: { sky: 'storm', wind: wind(260, 8, 0.8) }, seconds: 12 }, { kind: 'rise', above: 30, tip: 'back' }, { kind: 'land', field: 'anchor', tip: 'before' }] },
];

export interface Parcel { p: V3; v: V3; open: number; /** Where it came down, and how far from the middle of the circle. */ down: boolean; miss: number }
export type News =
  | { kind: 'ring'; n: number; of: number } | { kind: 'step'; step: Step | null } | { kind: 'touch'; sink: number; strip: boolean }
  | { kind: 'let' } | { kind: 'parcel'; miss: number; good: boolean } | { kind: 'quit' } | { kind: 'weather'; to: Weather; seconds: number }
  | { kind: 'end'; end: End } | { kind: 'done' };
export interface Result { stars: number; seconds: number; quick: boolean; careful: boolean; sink: number | null; miss: number | null; /** Points for the ranking. */ score: number }

/** One flight, with a mission or free. */
export class Trip {
  readonly plane: Plane;
  weather: Weather;
  at = 0; ring = 0; seconds = 0; tries = 0;
  /** Hardest landing so far and the best parcel. */
  sink: number | null = null; miss: number | null = null;
  parcels: Parcel[] = [];
  result: Result | null = null;
  news: News[] = [];
  private mark: string | null = null;
  private stood = 0;

  readonly def: MissionDef | null;

  constructor(def: MissionDef | null, plane: PlaneId, weather: Weather, start?: MissionDef['start']) {
    this.def = def;
    this.plane = new Plane(plane);
    this.weather = weather;
    const s = start ?? def!.start;
    if ('at' in s) { this.plane.place(s.at, s.heading, s.speed); this.plane.power = 0.6; } else this.plane.park(field(s.field), s.end ?? 0);
    if (def) { this.enter(); this.keep(); }
  }
  get step(): Step | null { return this.def ? this.def.steps[this.at] ?? null : null; }
  /** The point to fly to next, if the job has one. */
  get goal(): V3 | null {
    const s = this.step;
    if (!s) return null;
    if (s.kind === 'rings') return s.at[this.ring];
    if (s.kind === 'land') { const f = field(s.field); return [f.x, f.y, f.z]; }
    if (s.kind === 'drop') return [s.x, ground(s.x, s.z).y, s.z];
    return null;
  }

  tick(h: Hands): void {
    const p = this.plane;
    if (p.end || this.result) return;
    const before: V3 = [...p.p];
    p.step(h, this.weather.wind);
    this.seconds += 1 / 60;
    if (p.touch) {
      const t = p.touch; p.touch = null;
      if (!p.end) { this.sink = Math.max(this.sink ?? 0, t.sink); this.news.push({ kind: 'touch', sink: t.sink, strip: t.onStrip }); }
    }
    if (p.end) { this.news.push({ kind: 'end', end: p.end }); return; }
    for (const q of this.parcels) this.fall(q);
    const s = this.step;
    if (!s) return;
    if (s.kind === 'rise') { if (!p.onGround && p.above > s.above) this.next(); }
    else if (s.kind === 'rings') {
      if (through(before, p.p, s.at[this.ring], s.r)) {
        this.ring++;
        this.news.push({ kind: 'ring', n: this.ring, of: s.at.length });
        if (this.ring >= s.at.length) this.next(); else if (this.ring % 3 === 0) this.keep();
      }
    } else if (s.kind === 'land') {
      const on = p.onGround ? ground(p.p[0], p.p[2]).field : null;
      this.stood = on?.id === s.field && p.speed < 2 ? this.stood + 1 : 0;
      if (this.stood > 20) this.next();
    }
  }

  /** Let a parcel go. */
  drop(): boolean {
    const p = this.plane;
    if (p.onGround || this.step?.kind !== 'drop' || this.parcels.some((q) => !q.down)) return false;
    this.parcels.push({ p: [p.p[0], p.p[1] - 1.4, p.p[2]], v: [...p.v], open: 0, down: false, miss: 0 });
    this.news.push({ kind: 'let' });
    return true;
  }
  private fall(q: Parcel): void {
    if (q.down) return;
    const dt = 1 / 60, w = this.plane.windAt(this.weather.wind);
    q.open = Math.min(1, q.open + dt / 0.9);
    const k = 0.05 + q.open * 1.5;
    q.v = [q.v[0] + (w[0] - q.v[0]) * k * dt, q.v[1] - 9.81 * dt - (q.v[1] + 0) * k * dt * 1.0, q.v[2] + (w[2] - q.v[2]) * k * dt];
    q.p = [q.p[0] + q.v[0] * dt, q.p[1] + q.v[1] * dt, q.p[2] + q.v[2] * dt];
    const g = ground(q.p[0], q.p[2]), s = this.step;
    if (q.p[1] > g.y) return;
    q.p[1] = g.y; q.down = true;
    if (s?.kind !== 'drop') return;
    q.miss = Math.hypot(q.p[0] - s.x, q.p[2] - s.z);
    const good = q.miss <= s.r;
    this.miss = Math.min(this.miss ?? 9999, q.miss);
    this.news.push({ kind: 'parcel', miss: q.miss, good });
    if (good) this.next();
  }

  private next(): void { this.at++; this.ring = 0; this.stood = 0; this.enter(); if (!this.result) this.keep(); }
  private enter(): void {
    for (;;) {
      const s = this.step;
      if (s?.kind === 'quit') { this.plane.engine = false; this.news.push({ kind: 'quit' }); this.at++; continue; }
      if (s?.kind === 'weather') { this.weather = s.to; this.news.push({ kind: 'weather', to: s.to, seconds: s.seconds }); this.at++; continue; }
      break;
    }
    if (this.step) { this.news.push({ kind: 'step', step: this.step }); return; }
    const quick = this.seconds <= this.def!.par, careful = this.tries === 0 && (this.sink ?? 0) < 1.8 && (this.miss ?? 0) < 45;
    const score = Math.round(1000 + Math.max(0, this.def!.par * 1.5 - this.seconds) * 10 + (this.sink === null ? 300 : Math.max(0, 3 - this.sink) * 200) + (this.miss === null ? 0 : Math.max(0, 70 - this.miss) * 5) - this.tries * 200);
    this.result = { stars: 1 + (quick ? 1 : 0) + (careful ? 1 : 0), seconds: this.seconds, quick, careful, sink: this.sink, miss: this.miss, score: Math.max(100, score) };
    this.news.push({ kind: 'done' });
  }

  /** Remember this moment; `again` comes back to it after a mishap. */
  private keep(): void { this.mark = JSON.stringify({ plane: this.plane.save(), at: this.at, ring: this.ring, seconds: this.seconds, weather: this.weather, sink: this.sink, miss: this.miss }); }
  again(): void {
    if (!this.mark) return;
    const { plane, ...rest } = JSON.parse(this.mark);
    Object.assign(this, rest);
    this.plane.load_(plane);
    this.parcels = []; this.stood = 0; this.tries++;
    if (this.step) this.news.push({ kind: 'step', step: this.step });
  }
}

/** Whether the way from a to b leads through a ring; it may be flown from either side and from any direction. */
export function through(a: V3, b: V3, c: V3, r: number): boolean {
  // The ring is as good as a ball a little flatter than its rim: the nearest point of the way counts.
  const d: V3 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = d[0] ** 2 + d[1] ** 2 + d[2] ** 2 || 1;
  const t = Math.min(1, Math.max(0, ((c[0] - a[0]) * d[0] + (c[1] - a[1]) * d[1] + (c[2] - a[2]) * d[2]) / l));
  return Math.hypot(a[0] + d[0] * t - c[0], a[1] + d[1] * t - c[1], a[2] + d[2] * t - c[2]) < r * 0.92;
}
