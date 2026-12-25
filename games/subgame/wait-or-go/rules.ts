// Line 3 without any drawing. Times are minutes of the timetable; the screen decides how long a minute lasts.
// A run can be told with small data: week, day, morning or evening, and when the door was shut and the pedal pressed.

export type Stop = 'dam' | 'pears' | 'bridge' | 'school' | 'post' | 'market' | 'clinic' | 'wharf' | 'spring' | 'fork' | 'station';
export const STOPS: Stop[] = ['dam', 'pears', 'bridge', 'school', 'post', 'market', 'clinic', 'wharf', 'spring', 'fork', 'station'];
/** How many stops the line has in each of the eight weeks. */
export const LENGTH = [6, 7, 8, 8, 9, 10, 10, 11];
export type Id = 'kiku' | 'kenta' | 'yoko' | 'gen' | 'aoi' | 'ryo' | 'sanpei' | 'maki' | 'shu' | 'tetsu' | 'captain' | 'chiyo' | 'lily' | 'okami' | 'wheel' | 'writer' | 'hayashi' | 'hikaru' | 'misaki' | 'grandpa' | 'twins' | 'vet' | 'cello' | 'bee';
export interface Person { id: Id; week: number; from: Stop; to: Stop; /** Minutes after the timetable he reaches his stop, and how late he may arrive; 9 = no hurry. */ am: number; amOk: number; pm: number; pmOk: number; /** One weekday (0 Monday) on which he comes at another time. */ odd?: number; by?: number }
const NO = 9, p = (id: Id, week: number, from: Stop, to: Stop, am: number, amOk: number, pm: number, pmOk: number, odd?: number, by?: number): Person => ({ id, week, from, to, am, amOk, pm, pmOk, odd, by });
export const PEOPLE: Person[] = [
  p('kiku', 1, 'dam', 'market', -1, NO, -0.8, 0.8), p('kenta', 1, 'pears', 'school', 0.9, 0.9, -0.5, 2.8, 0, 0.8), p('yoko', 1, 'dam', 'post', 0.35, 1, 0.5, NO), p('gen', 1, 'bridge', 'market', -1, 0.7, 1, NO, 3, 1.7), p('aoi', 1, 'pears', 'school', 0.5, 0.7, -0.5, 2.8), p('ryo', 1, 'school', 'market', 3, NO, -0.3, 1.6),
  p('sanpei', 2, 'dam', 'market', -1, 0.8, 2, NO, 2, 3), p('maki', 2, 'bridge', 'clinic', 0.4, 1, 0.6, NO, 1, 0.9), p('shu', 3, 'pears', 'clinic', 1.8, NO, -1, NO), p('tetsu', 3, 'school', 'wharf', -0.3, 0.8, 0.9, 2.8), p('captain', 4, 'post', 'wharf', -1, 1.2, -0.4, 1.6), p('chiyo', 4, 'dam', 'clinic', 0.6, 2.8, 0.5, NO, 4, -1),
  p('lily', 5, 'market', 'spring', -0.8, 1.6, 3, NO), p('okami', 5, 'bridge', 'spring', 0.5, 1.6, -0.6, NO, 0, 1), p('wheel', 6, 'post', 'clinic', 0.9, 1.6, 0.8, NO), p('writer', 6, 'market', 'fork', 3.4, NO, 3, NO), p('hayashi', 7, 'school', 'fork', -1, 1, -0.9, 1.6), p('hikaru', 7, 'clinic', 'fork', 1, NO, -0.5, 1, 2, 1), p('misaki', 8, 'pears', 'station', 0.4, 1, 0.6, NO), p('grandpa', 8, 'market', 'station', -0.6, 1, 0.7, NO, 4, 1.4),
  // Next year's newcomers.
  p('twins', 9, 'bridge', 'school', 0.7, 0.9, 0.3, NO, 2, 0.9), p('vet', 9, 'pears', 'wharf', -0.4, 1.2, 1.4, NO, 0, 1.2), p('cello', 9, 'post', 'station', 1.1, 1.6, -0.6, 2, 3, 1.3), p('bee', 9, 'dam', 'spring', -0.8, NO, 0.9, NO, 4, 2.4)];
export const person = (id: Id): Person => PEOPLE.find((q) => q.id === id)!;
/** Next year everybody has new habits: the same people, other numbers. */
export function nextYear(q: Person): Person { const k = PEOPLE.indexOf(q); const shift = [0.9, -1.2, 0.5, 1.4, -0.9, -2.2, 1.3, -0.8, -1.9, 0.8, 1.2, -1, 1.5, -0.9, -1.2, 0, 0, 0.8, -0.9, 1.3][k]; return shift === undefined ? q : { ...q, am: q.am + shift, pm: q.pm - shift * 0.6, odd: (k * 3 + 1) % 5, by: k % 4 === 3 ? undefined : k % 2 ? 1.2 : -1 }; }

export type Gear = 'step' | 'mirror' | 'book' | 'seat' | 'radio' | 'back' | 'gear' | 'heat';
export const GEARS: { id: Gear; price: number }[] = [{ id: 'step', price: 60 }, { id: 'mirror', price: 90 }, { id: 'book', price: 130 }, { id: 'seat', price: 170 }, { id: 'radio', price: 220 }, { id: 'back', price: 280 }, { id: 'gear', price: 420 }, { id: 'heat', price: 430 }];
export type Sky = 'clear' | 'rain' | 'snow';
/** What a week asks for: calibrated with check.mjs. */
export const NEED = [130, 180, 210, 250, 300, 315, 335, 345];
export const YEARNEED = [350, 335, 345, 355];

/** What the driver remembers about somebody. */
export interface Known { am: number; pm: number; odd: number; heard: boolean }
export interface Day { /** Week number from 1; 9 to 12 are the seasons of next year. */ week: number; day: number; eve: boolean; sky: Sky; gears: Gear[]; /** Minutes moved between the legs, by the leg's lower stop. */ shift: number[]; know: Partial<Record<Id, Known>>; /** A day of one's own: who comes. */ who?: Id[]; seed?: number }

export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const RIDE = 1.9, LEG = 3, OPENING = 0.12, FAR = 9;
export const PICK = 2, INTIME = 3, LATE = -4, LEFT = -2.5, WAIT = 0.6, SHAKE = 0.12, FARE = 1.5, GRACE = 0.4;
export interface Rider { id: Id; who: Person; from: number; to: number; /** When he reaches the stop. */ at: number; ok: number; state: 'away' | 'aboard' | 'home' | 'missed'; odd: boolean; /** Order of seats. */ seat: number; late: number; sleepy: boolean; ran: boolean }
export type News = { what: 'arrive' | 'board' | 'home' | 'late' | 'left' | 'shut' | 'gone' | 'end' | 'open'; id?: Id; v?: number };
export const lengthOf = (week: number): number => LENGTH[Math.min(8, week) - 1];
export const team = (d: Day): Person[] => (d.who ? d.who.map(person) : PEOPLE.filter((q) => q.week <= d.week).map((q) => (d.week > 8 ? nextYear(q) : q)));

export class Trip {
  t = -0.5; k = 0; phase: 'stop' | 'shut' | 'road' | 'end' = 'stop'; readonly stops: Stop[]; readonly sched: number[] = []; readonly riders: Rider[] = []; score = 0; money = 0; busy = 0; way = 0; hurry = 0; shutFor = 0; news: News[] = []; readonly d: Day; now: Rider | null = null; waited = 0;
  readonly counts = { picked: 0, home: 0, late: 0, left: 0, unseen: 0, wait: 0, shake: 0 }; private seats = 0; private leaving: Rider[] = []; readonly lateAt: number[] = [];
  constructor(d: Day) {
    this.d = d; const n = lengthOf(d.week), line = STOPS.slice(0, n); this.stops = d.eve ? [...line].reverse() : line; let at = 0; const slow = d.sky === 'snow' ? 1.05 : 1; for (let j = 0; j < n; j++) { this.sched.push(at); const a = line.indexOf(this.stops[j]), leg = d.eve ? a - 1 : a; at += (LEG + (d.shift[leg] ?? 0)) * slow; }
    const roll = dice((d.seed ?? 0) * 7919 + d.week * 1000 + d.day * 10 + (d.eve ? 1 : 0) + 5);
    for (const w of team(d)) { const a = this.stops.indexOf(d.eve ? w.to : w.from), b = this.stops.indexOf(d.eve ? w.from : w.to), r = (roll() - 0.5) * 0.44, s = roll(); if (a < 0 || b < 0) continue; const odd = !d.eve && w.odd === d.day; this.riders.push({ id: w.id, who: w, from: a, to: b, at: this.sched[a] + (d.eve ? w.pm : w.am) + (odd ? w.by! : 0) + r + (d.sky === 'rain' ? 0.15 : 0), ok: (d.eve ? w.pmOk : w.amOk) + GRACE, state: 'away', odd, seat: -1, late: 0, sleepy: d.eve && s < 0.16 && b - a > 1, ran: false }); }
  }
  has(g: Gear): boolean { return this.d.gears.includes(g); }
  get aboard(): Rider[] { return this.riders.filter((q) => q.state === 'aboard'); }
  get late(): number { return this.t - this.sched[this.k]; }
  /** How far ahead somebody who runs is seen. */
  get sight(): number { return (this.has('mirror') ? 1.15 : 0.8) + (this.has('radio') ? 0.5 : 0); }
  get slow(): number { return (this.has('step') ? 0.18 : 0.22) - (this.has('back') ? 0.05 : 0); }
  get soft(): number { return (this.has('seat') ? 0.65 : 1) * (this.has('heat') ? 0.7 : 1); }
  get top(): number { return this.has('gear') ? 0.15 : 0.1; }
  /** Those on their way to this stop, near enough to be seen. */
  get running(): Rider[] { return this.phase === 'road' || this.phase === 'end' ? [] : this.riders.filter((q) => q.state === 'away' && q.from === this.k && q.at > this.t && q.at - this.t <= this.sight).sort((a, b) => a.at - b.at); }
  get waiting(): Rider[] { return this.riders.filter((q) => q.state === 'away' && q.from === this.k && q.at <= this.t && q !== this.now); }
  /** Those the driver expects because he knows their habits, with the time he thinks they come. */
  expected(): { r: Rider; at: number }[] { return this.riders.filter((q) => q.state === 'away' && q.from === this.k && q.at > this.t && !this.running.includes(q)).map((r) => ({ r, at: this.guess(r) })).filter((q): q is { r: Rider; at: number } => q.at !== null && q.at > this.t - 0.3).sort((a, b) => a.at - b.at); }
  guess(r: Rider): number | null { const k = this.d.know[r.id], w = r.who, need = this.has('book') ? 2 : 3; if (!k || (this.d.eve ? k.pm : k.am) < need) return null; const odd = !this.d.eve && w.odd === this.d.day && (k.heard || k.odd >= (this.has('book') ? 1 : 2)); return this.sched[r.from] + (this.d.eve ? w.pm : w.am) + (odd ? w.by! : 0); }
  get quiet(): boolean { return this.phase === 'stop' && this.busy <= 0 && !this.waiting.length && !this.leaving.length; }
  close(): boolean { if (!this.quiet) return false; this.phase = 'shut'; this.shutFor = 0.25; this.news.push({ what: 'shut' }); return true; }
  open(): boolean { if (this.phase !== 'shut') return false; this.phase = 'stop'; this.busy = 0.05; this.news.push({ what: 'open' }); return true; }
  wake(id: Id): void { const r = this.riders.find((q) => q.id === id); if (r?.sleepy) { r.sleepy = false; this.score += 1; } }
  step(dt: number): void {
    if (this.phase === 'end') return; this.t += dt;
    if (this.phase === 'road') {
      const slow = this.d.sky === 'snow' ? 1.05 : 1; this.way += (dt / (RIDE * slow)) * (1 + this.hurry * this.top); if (this.hurry > 0) { const over = this.hurry * this.top - 0.05, c = over > 0 ? SHAKE * this.aboard.length * (over / 0.05) * this.soft * (dt / RIDE) : 0; this.score -= c; this.counts.shake += c; }
      if (this.way >= 1) { this.way = 0; this.k++; this.lateAt[this.k] = this.late; this.phase = 'stop'; this.news.push({ what: 'arrive' }); this.leaving = this.aboard.filter((q) => q.to === this.k); this.busy = OPENING; for (const q of this.leaving) { q.late = this.late; if (this.late > q.ok) { this.score += LATE; this.counts.late++; } else { this.score += INTIME; this.counts.home++; } } }
      return;
    }
    if (this.phase === 'shut') { this.shutFor -= dt; if (this.shutFor <= 0) { for (const q of this.riders) if (q.state === 'away' && q.from === this.k) { q.state = 'missed'; if (q.at - this.t <= this.sight) { this.score += LEFT; this.counts.left++; this.news.push({ what: 'left', id: q.id }); } else this.counts.unseen++; } this.phase = 'road'; this.way = 0; this.now = null; this.news.push({ what: 'gone' }); } return; }
    if (this.busy > 0) { this.busy -= dt; if (this.busy > 0) return; if (this.now) { const q = this.now; q.state = 'aboard'; q.seat = this.seats++; this.score += PICK; this.money += FARE; this.counts.picked++; this.now = null; this.news.push({ what: 'board', id: q.id }); } }
    const off = this.leaving.shift(); if (off) { off.state = 'home'; this.busy = off.sleepy ? 0.35 : 0.08; this.news.push({ what: this.late > off.ok ? 'late' : 'home', id: off.id }); return; }
    if (this.k === this.stops.length - 1) { this.phase = 'end'; this.news.push({ what: 'end' }); return; }
    const next = this.waiting.sort((a, b) => a.at - b.at)[0]; if (next) { this.now = next; this.busy = this.slow; next.ran = next.at > this.sched[this.k] - 0.2 && next.at > this.t - 0.3; return; }
    if (this.t > this.sched[this.k]) { const c = WAIT * this.aboard.length * dt; this.score -= c; this.counts.wait += c; this.waited += dt; }
  }
}
/** What a run teaches the driver. */
export function learn(t: Trip, know: Partial<Record<Id, Known>>): Id[] {
  const got: Id[] = []; for (const q of t.riders) { if (q.state === 'missed' && q.seat < 0 && q.at - t.t > 99) continue; const k = (know[q.id] ??= { am: 0, pm: 0, odd: 0, heard: false }), need = t.has('book') ? 2 : 3; if (q.state === 'home' || q.state === 'missed') { if (t.d.eve) { if (++k.pm === need) got.push(q.id); } else if (q.odd) { k.odd++; if (k.odd === 2 && !k.heard) got.push(q.id); } else if (++k.am === need && !got.includes(q.id)) got.push(q.id); } } return got;
}
/** Who gives himself away tonight: somebody aboard whose other day is tomorrow. */
export const chatter = (t: Trip): Id | null => { if (!t.d.eve) return null; const k = (t.d.day + 1) % 5, l = t.riders.filter((q) => q.who.odd === k && !t.d.know[q.id]?.heard); return l.length ? l[0].id : null; };

// ───────── A driver, for the checking script and the front page ─────────
export interface Mind { rule: 'all' | 'none' | 'count'; /** Minutes times people he will spend. */ limit: number; /** Uses what he knows; how often he acts without thinking. */ memory: number; slip: number; hurry: number; /** Minutes that pass before he presses. */ react?: number }
export class Bot {
  readonly m: Mind; readonly roll: () => number; private kept = new Map<string, boolean>(); private still = 0; private was = 0;
  constructor(m: Mind, roll: () => number) { this.m = m; this.roll = roll; }
  /** Whether to go on standing here for the next one. */
  private want(t: Trip, id: string, at: number, sure: boolean): boolean {
    const key = t.k + id; if (!this.kept.has(key)) { const slip = this.roll() < this.m.slip, n = t.aboard.length, w = Math.max(0, at - Math.max(t.t, t.sched[t.k])); let y = this.m.rule === 'all' ? true : this.m.rule === 'none' ? false : w * n <= this.m.limit * (0.7 + 0.6 * this.roll()); if (this.m.rule === 'count' && y) { const tight = t.aboard.filter((q) => q.ok < FAR && q.to > t.k).some((q) => { const late = at + t.slow - t.sched[t.k]; return late > q.ok + 0.25 * (q.to - t.k) && t.late <= q.ok + 0.2 * (q.to - t.k); }); if (tight && this.roll() < 0.75) y = false; } if (slip) y = !y; if (!sure && this.roll() > this.m.memory) y = false; this.kept.set(key, y); } return this.kept.get(key)!;
  }
  step(t: Trip): void {
    if (t.phase === 'road') { const n = t.aboard.filter((q) => q.ok < FAR && q.to > t.k), late = t.t - t.sched[t.k]; t.hurry = this.m.hurry && late > 0.5 && n.length ? (late > 0.8 && n.some((q) => late > q.ok - 0.4 && late < q.ok + 0.5) && n.length * 3 > t.aboard.length ? 1 : 0.5) : 0; return; }
    if (!t.quiet) { this.still = 0; this.was = t.t; return; } const r = t.running[0]; if (r && this.want(t, r.id, r.at, true)) return; const e = t.expected().filter((q) => q.at - t.t < 2.5)[0]; if (e && this.want(t, e.r.id + '?', e.at, false) && t.t < e.at + 0.5) return; if (t.t < t.sched[t.k]) return; this.still += t.t - this.was; this.was = t.t; if (this.still >= (this.m.react ?? 0.2)) { this.still = 0; t.close(); }
  }
}
export function drive(d: Day, m: Mind, roll: () => number): Trip { const t = new Trip(d), b = new Bot(m, roll); let guard = 0; while (t.phase !== 'end' && guard++ < 40000) { b.step(t); t.step(0.02); } return t; }
export const skyOf = (week: number, day: number): Sky => (week === 4 && day % 2 === 1 ? 'rain' : week === 7 && day >= 1 ? 'snow' : week === 10 && day % 2 ? 'rain' : week === 12 && day !== 2 ? 'snow' : 'clear');

// ───────── A day of one's own ─────────
export interface Puzzle { who: Id[]; sky: Sky; gears: Gear[]; day: number; /** The most points lost by waiting, or none. */ left?: number; late?: number; score?: number }
const z = (who: string, sky: Sky, day: number, goal: Partial<Puzzle>, gears: Gear[] = []): Puzzle => ({ who: who.split(' ') as Id[], sky, day, gears, ...goal });
/** Twelve set days: who comes, what the sky does, what has to come out of it. */
export const PUZZLES: Puzzle[] = [
  z('kiku kenta yoko gen aoi ryo sanpei maki', 'clear', 1, { left: 1, score: 50 }),
  z('kenta aoi kiku tetsu yoko maki', 'clear', 0, { late: 0, left: 0 }),
  z('gen kiku sanpei tetsu captain hayashi yoko grandpa', 'clear', 1, { late: 0, left: 0 }),
  z('kenta aoi yoko maki chiyo okami wheel hikaru', 'rain', 2, { left: 0, late: 0 }),
  z('ryo shu writer sanpei lily hikaru kiku chiyo', 'clear', 2, { left: 4, score: 38 }),
  z('gen aoi kenta yoko captain misaki grandpa hayashi maki tetsu', 'clear', 3, { late: 0, left: 1 }),
  z('kiku kenta yoko gen aoi ryo sanpei maki shu tetsu captain chiyo', 'snow', 1, { score: 88 }),
  z('kiku yoko sanpei chiyo kenta aoi shu misaki', 'clear', 4, { left: 1, late: 1 }),
  z('writer ryo shu lily kenta sanpei wheel hikaru okami maki', 'clear', 0, { left: 4, late: 1 }, ['step', 'back', 'gear']),
  z('gen captain hayashi grandpa tetsu yoko aoi misaki maki kiku', 'rain', 1, { late: 0, left: 1 }, ['gear']),
  z('kiku kenta yoko gen aoi ryo sanpei maki shu tetsu captain chiyo lily okami', 'clear', 1, { score: 98 }, ['step', 'mirror']),
  z('kiku kenta yoko gen aoi ryo sanpei maki shu tetsu captain chiyo lily okami wheel writer hayashi hikaru misaki grandpa', 'clear', 1, { score: 120 }, ['step', 'mirror', 'back', 'seat', 'gear', 'radio', 'heat']),
];
