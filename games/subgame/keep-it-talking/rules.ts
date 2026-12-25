// The rules without any picture: fourteen things that make a noise, three houses, twenty-four nights, two listeners. A night
// moves in steps of any length and takes one small order per person, so a second machine could send the same orders later.

export interface Thing { id: string; loud: number; work: number; delay: number; span: number; from: number; plug?: boolean; hold?: boolean; end?: [seconds: number, loud: number]; at: [floor: number, x: number][] }
/** `at`: floor (0 is the lowest) and metres, in the two-storey house, the bungalow and the narrow house. */
export const THINGS: Thing[] = [
  { id: 'radio', loud: 20, work: 1, delay: 0, span: 24, from: 1, plug: true, at: [[0, 2], [0, 1.7], [1, 1.4]] },
  { id: 'kettle', loud: 34, work: 3, delay: 10, span: 9, from: 1, at: [[0, 10], [0, 8.6], [0, 7]] },
  { id: 'fish', loud: 9, work: 4, delay: 0, span: 50, from: 1, at: [[0, 6], [0, 5.2], [2, 4.2]] },
  { id: 'chair', loud: 14, work: 1.5, delay: 0, span: 16, from: 1, at: [[1, 3], [0, 10.3], [1, 2.1]] },
  { id: 'beans', loud: 22, work: 2, delay: 0, span: 6, from: 2, at: [[1, 11], [0, 17.2], [0, 7.7]] },
  { id: 'box', loud: 17, work: 3, delay: 0, span: 22, from: 3, at: [[1, 9], [0, 15.5], [2, 6.3]] },
  { id: 'washer', loud: 26, work: 3, delay: 3, span: 30, from: 5, plug: true, end: [7, 46], at: [[0, 12], [0, 10.3], [1, 8.4]] },
  { id: 'basin', loud: 12, work: 1, delay: 0, span: 28, from: 7, at: [[1, 8], [0, 14.6], [0, 5.6]] },
  { id: 'sewing', loud: 30, work: 0, delay: 0, span: 0, from: 9, hold: true, at: [[1, 5], [0, 12], [2, 3.5]] },
  { id: 'corn', loud: 28, work: 2, delay: 6, span: 9, from: 11, at: [[0, 9], [0, 7.7], [1, 6.3]] },
  { id: 'gram', loud: 24, work: 4, delay: 0, span: 30, from: 13, at: [[1, 0], [0, 7.7], [0, 0]] },
  { id: 'fan', loud: 13, work: 1, delay: 0, span: 40, from: 15, plug: true, at: [[0, 4], [0, 3.4], [2, 2.8]] },
  { id: 'train', loud: 16, work: 2, delay: 0, span: 22, from: 18, at: [[1, 7], [0, 13.8], [1, 4.9]] },
  { id: 'typer', loud: 27, work: 0, delay: 0, span: 0, from: 20, hold: true, at: [[1, 1], [0, 8.6], [0, 0.7]] },
];
/** `stair`: where the stairs stand; one flight costs as much as `climb` metres. */
export const HOUSES = [{ wide: 13, floors: 2, stair: 0, climb: 5 }, { wide: 18, floors: 1, stair: 0, climb: 5 }, { wide: 8.6, floors: 3, stair: 4.2, climb: 5 }];
export type Sky = 'dark' | 'thunder' | 'snow';
export const SKY: Record<Sky, number> = { dark: 15, thunder: 3, snow: 25 };
export interface Night { no: number; secs: number; low: number; high: number; sky: Sky[]; house: number; from: number; at?: [number, number][]; when?: number[]; only?: number[] }
const N = (no: number, secs: number, low: number, high: number, ...sky: Sky[]): Night => ({ no: no, secs: secs, low: low, high: high, sky: sky, house: Math.floor((no - 1) / 8), from: no });
const D = 'dark', T = 'thunder', S = 'snow';
export const NIGHTS: Night[] = [N(1, 75, 23, 57), N(2, 80, 25, 59), N(3, 85, 32, 65), N(4, 90, 34, 67, D), N(5, 95, 40, 73), N(6, 100, 44, 76, T), N(7, 105, 46, 78, D), N(8, 115, 48, 80, D, T),
  N(9, 90, 48, 79), N(10, 95, 50, 81, S), N(11, 100, 52, 83), N(12, 105, 54, 84, T), N(13, 110, 56, 86, D), N(14, 115, 58, 87, S), N(15, 120, 60, 89, D, S), N(16, 130, 62, 91, D, T),
  N(17, 100, 62, 90), N(18, 105, 64, 92, T), N(19, 110, 66, 94, D), N(20, 115, 68, 95, S), N(21, 120, 70, 97, T, S), N(22, 130, 72, 99, D, S), N(23, 140, 74, 100, D, T), N(24, 155, 77, 103, D, T, S)];
export const STEPS = 12, TURNS = 3, UP = 2.2, DOWN = 9, LONG = 2.5, GRACE = 2, HUSH = 8, FLASH = 2;
/** What coins buy, twice each: quicker feet, quicker hands, longer springs, new tricks against habit. */
export const SHOP = [{ id: 'socks', cost: [30, 90] }, { id: 'gloves', cost: [25, 75] }, { id: 'springs', cost: [40, 110] }, { id: 'tricks', cost: [50, 130] }] as const;
export interface Kit { socks: number; gloves: number; springs: number; tricks: number }
export const BARE: Kit = { socks: 0, gloves: 0, springs: 0, tricks: 0 };
export const WALK = 3;
export const coinsOf = (steps: number, turns: number): number => Math.min(35, 8 + (STEPS - steps) + 5 * (TURNS - turns));
/** The two lines for as many people as are awake. */
export function lines(n: Night, people: number): [number, number] {
  const late = n.no > 20 && n.no <= 24, k = people === 1 ? (n.house === 2 ? 0.54 : 0.58) : people === 3 ? 1.12 : people === 4 ? (late ? 1.15 : 1.2) : 1, low = Math.round(n.low * k);
  return [low, low + n.high - n.low + (people === 4 && late ? 4 : 0)];
}
/** When the weather comes, spread over the night. */
export const skies = (n: Night): { kind: Sky; at: number }[] => n.sky.map((k, i) => ({ kind: k, at: n.when?.[i] ?? n.secs * (n.sky.length === 1 ? 0.48 : n.sky.length === 2 ? [0.3, 0.68][i] : [0.22, 0.48, 0.72][i]) }));
export const usable = (n: Night): number[] => n.only ?? THINGS.map((_, i) => i).filter((i) => THINGS[i].from <= n.from);

/** What one person wants: walk by hand (`dx`), go to a floor, press, switch off, or an errand: walk there and do it. */
export interface Order { dx: number; floor: number; press: boolean; off: boolean; errand: { thing: number; off: boolean } | { floor: number; x: number } | null }
export const idle = (): Order => ({ dx: 0, floor: 0, press: false, off: false, errand: null });
export interface Person { x: number; f: number; climb: number; to: number; busy: number; work: number; order: Order; face: number; walking: boolean; done: boolean }
export type Happening = { kind: 'on' | 'off' | 'over' | 'begun'; thing: number; who?: number } | { kind: 'step' | 'back' | 'turn' | 'dark' | 'light' | 'thunder' | 'flash' | 'snow' | 'thaw' | 'morning' | 'lost' };

export class Watch {
  t = 0; steps = 0; turns = 0; loud = 0; low: number; high: number; list: number[]; at: [number, number][];
  /** Seconds a thing still sounds, seconds until it begins, how used to it they are, and its whole length. */
  left = THINGS.map(() => 0); wait = THINGS.map(() => 0); habit = THINGS.map(() => 1); whole = THINGS.map(() => 1); people: Person[] = [];
  over: '' | 'morning' | 'empty' | 'furry' = ''; dark = 0; snow = 0; thunder = 0; calm = 0; private down = 0; private upt = 0; private grace = 0;
  /** Loudness of every whole second, for the polite note afterwards; the lowest and highest seen. */
  heard: number[] = []; sum = 0; most = 0; plan: { kind: Sky; at: number }[]; flashed = 0; private due = 0;
  constructor(readonly night: Night, readonly count: number, readonly kit: Kit = BARE) {
    const h = HOUSES[night.house]; [this.low, this.high] = lines(night, count); this.list = usable(night); this.at = night.at ?? THINGS.map((t) => t.at[night.house]); this.plan = skies(night);
    for (let i = 0; i < count; i++) this.people.push({ x: Math.min(h.wide - 1, h.wide * (0.2 + 0.2 * i)), f: h.floors > 1 && i % 2 ? 1 : 0, climb: 0, to: -1, busy: -1, work: 0, order: idle(), face: 1, walking: false, done: false });
    this.left[0] = HUSH; this.whole[0] = HUSH;
  }
  get speed(): number { return WALK * (1 + 0.12 * this.kit.socks); }
  work(i: number): number { return THINGS[i].work * (1 - 0.2 * this.kit.gloves); }
  span(i: number): number { return THINGS[i].span * (1 + 0.12 * this.kit.springs); }
  private get less(): number { return [0.8, 0.85, 0.9][this.kit.tricks]; }
  on(i: number): boolean { return this.left[i] > 0 || this.wait[i] > 0; }
  /** How loud a thing would be now. */
  voice(i: number): number { const t = THINGS[i]; return (t.end && this.left[i] <= t.end[0] ? t.end[1] : t.loud) * this.habit[i]; }
  near(p: Person): number { let best = -1, far = 0.75; if (p.to >= 0) return -1; for (const i of this.list) if (this.at[i][0] === p.f) { const d = Math.abs(this.at[i][1] - p.x); if (d < far) { far = d; best = i; } } return best; }
  /** Metres from a person to a place, stairs counted. */
  way(p: { x: number; f: number }, f: number, x: number): number { const h = HOUSES[this.night.house]; return p.f === f ? Math.abs(p.x - x) : Math.abs(p.x - h.stair) + Math.abs(x - h.stair) + h.climb * Math.abs(p.f - f); }

  private use(i: number): void { this.whole[i] = this.span(i); if (THINGS[i].delay) this.wait[i] = THINGS[i].delay; else this.left[i] = this.whole[i]; }
  private stop(i: number): void { if (this.on(i) || THINGS[i].hold) { this.left[i] = 0; this.wait[i] = 0; this.habit[i] = Math.max(0.35, this.habit[i] * this.less); } }
  private live(p: Person, who: number, dt: number, out: Happening[]): void {
    const h = HOUSES[this.night.house], o = p.order, e = o.errand; p.walking = false; let dx = o.dx, goal: number | null = null, press = o.press, off = o.off;
    if (dx || o.floor || (e === null && press)) { if (e) o.errand = null; }
    const want = p.to >= 0 ? -1 : o.errand && 'thing' in o.errand ? this.at[o.errand.thing][0] : o.errand ? o.errand.floor : o.floor ? Math.max(0, Math.min(h.floors - 1, p.f + o.floor)) : p.f;
    if (p.to >= 0) { const s = Math.sign(p.to - p.f), v = (this.speed / h.climb) * dt; p.climb += v; p.walking = true; if (p.climb >= 1) { p.f += s; p.climb = 0; p.to = -1; p.x = h.stair; } this.drop(p); return; }
    if (want !== p.f) { goal = h.stair; if (Math.abs(p.x - h.stair) < 0.05) { p.to = p.f + Math.sign(want - p.f); p.climb = 0; this.drop(p); return; } }
    else if (o.errand && !dx) goal = 'thing' in o.errand ? this.at[o.errand.thing][1] : o.errand.x;
    if (goal !== null) { const d = goal - p.x, v = this.speed * dt; if (Math.abs(d) <= v) { p.x = goal; if (o.errand && !('thing' in o.errand) && want === p.f) o.errand = null; } else { p.x += Math.sign(d) * v; p.face = Math.sign(d); p.walking = true; } }
    else if (dx) { const x = Math.max(0, Math.min(h.wide, p.x + dx * this.speed * dt)); p.walking = x !== p.x; p.x = x; p.face = Math.sign(dx); }
    if (p.walking) { this.drop(p); return; }
    const er = o.errand; let i = -1;
    if (er && 'thing' in er) { if (Math.abs(p.x - this.at[er.thing][1]) > 0.05 || p.f !== this.at[er.thing][0]) return; i = er.thing; if (er.off) { off = true; press = false; } else press = true; } else i = this.near(p);
    if (i < 0) { this.drop(p); return; }
    if (off) { if (this.on(i)) { this.stop(i); out.push({ kind: 'off', thing: i, who: who }); } o.errand = null; o.off = false; return; }
    if (!press) { this.drop(p); p.done = false; return; }
    const t = THINGS[i], mine = p.busy === i;
    if (!mine) { if (p.done && !er) return; if (this.on(i) || (t.plug && this.dark > 0) || this.people.some((q) => q !== p && q.busy === i)) { if (er && (this.on(i) || (t.plug && this.dark > 0))) o.errand = null; return; } this.drop(p); p.busy = i; p.work = 0; out.push({ kind: 'begun', thing: i, who: who }); }
    if (t.hold) { this.left[i] = 0.2; this.whole[i] = 1; this.habit[i] = Math.max(0.35, this.habit[i] - ((1 - this.less) / 15) * dt); return; }
    p.work += dt; if (p.work >= this.work(i)) { this.use(i); out.push({ kind: 'on', thing: i, who: who }); p.busy = -1; p.work = 0; p.done = true; o.errand = null; }
  }
  private drop(p: Person): void { if (p.busy >= 0) { if (THINGS[p.busy].hold) this.left[p.busy] = 0; p.busy = -1; p.work = 0; } }

  /** Moves on by a moment and tells what happened. */
  step(dt: number): Happening[] {
    const out: Happening[] = []; if (this.over) return out; this.t += dt;
    this.people.forEach((p, i) => this.live(p, i, dt, out));
    for (const i of this.list) { if (this.wait[i] > 0) { this.wait[i] -= dt; if (this.wait[i] <= 0) { this.wait[i] = 0; this.left[i] = this.whole[i]; } } else if (this.left[i] > 0 && !THINGS[i].hold) { this.left[i] -= dt; if (this.left[i] <= 0) { this.left[i] = 0; this.habit[i] = Math.max(0.35, this.habit[i] * this.less); out.push({ kind: 'over', thing: i }); } } else if (!this.left[i]) this.habit[i] = Math.min(1, this.habit[i] + (0.25 / 60) * dt); }
    for (const q of this.plan) { const a = q.at; if (q.kind === 'thunder' && this.t >= a - FLASH && this.t - dt < a - FLASH) out.push({ kind: 'flash' }); if (this.t >= a && this.t - dt < a) { this[q.kind] = SKY[q.kind]; out.push({ kind: q.kind }); if (q.kind === 'dark') for (const i of this.list) if (THINGS[i].plug) this.stop(i); } }
    this.flashed = this.plan.some((q) => q.kind === 'thunder' && this.t > q.at - FLASH && this.t < q.at + 0.6) ? 1 : 0;
    if (this.dark > 0) { this.dark -= dt; if (this.dark <= 0) out.push({ kind: 'light' }); } if (this.snow > 0) { this.snow -= dt; if (this.snow <= 0) out.push({ kind: 'thaw' }); } if (this.thunder > 0) this.thunder -= dt;
    let v = this.thunder > 0 ? 18 : 0; for (const i of this.list) if (this.left[i] > 0) v += this.voice(i); this.loud = v * (this.snow > 0 ? 0.75 : 1); this.sum += this.loud * dt; this.due -= dt; if (this.due <= 0) { this.due += 1; this.heard.push(this.loud); }
    if (this.loud < this.low) { this.down += dt; this.calm = 0; if (this.down >= UP) { this.down = 0; this.steps++; this.most = Math.max(this.most, this.steps); out.push({ kind: 'step' }); if (this.steps >= STEPS) { this.over = 'empty'; out.push({ kind: 'lost' }); return out; } } }
    else { this.down = Math.max(0, this.down - dt); this.calm += dt; if (this.calm >= DOWN) { this.calm = 0; if (this.steps > 0) { this.steps--; out.push({ kind: 'back' }); } } }
    if (this.grace > 0) this.grace -= dt; else if (this.loud > this.high) { this.upt += dt; if (this.upt >= LONG) { this.upt = 0; this.grace = GRACE; this.turns++; out.push({ kind: 'turn' }); if (this.turns >= TURNS) { this.over = 'furry'; out.push({ kind: 'lost' }); return out; } } } else this.upt = 0;
    if (this.t >= this.night.secs) { this.over = 'morning'; out.push({ kind: 'morning' }); }
    return out;
  }
  /** How near the next step or turn is, 0 to 1. */
  get tension(): [number, number] { return [this.down / UP, this.upt / LONG]; }
  /** The quietest twelve seconds (or fewer), as he would write them down. */
  quiet(): [number, number] { let best = 0, low = 1e9; const n = Math.min(12, this.heard.length); for (let i = 3; i + n <= this.heard.length; i++) { let s = 0; for (let j = 0; j < n; j++) s += this.heard[i + j]; if (s < low) { low = s; best = i; } } return [best, best + n]; }
}

// ───────── people of habit, to try out nights ─────────
export function dice(seed: number): () => number { let s = (Math.imul(seed, 2654435761) ^ 0x5bd1e995) >>> 0; const next = (): number => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; for (let i = 0; i < 4; i++) next(); return next; }
export interface Habit { slow: number; wrong: number; ahead: number }
export const GOOD: Habit = { slow: 0.35, wrong: 0.03, ahead: 1 }, PLAIN: Habit = { slow: 1, wrong: 0.1, ahead: 0.6 }, NEW: Habit = { slow: 2.4, wrong: 0.22, ahead: 0.3 };
/** What the house will sound like in `s` seconds if nobody does anything else. */
function later(w: Watch, s: number, plus = -1, begin = 0): number {
  let v = 0; const t = w.t + s, end = (q: { kind: Sky; at: number }): boolean => t >= q.at && t < q.at + SKY[q.kind], dark = w.plan.some((q) => q.kind === 'dark' && q.at > w.t && q.at < t), snow = w.plan.some((q) => q.kind === 'snow' && end(q));
  for (const i of w.list) { const g = THINGS[i]; let l = 0; if (w.wait[i] > 0) { const k = s - w.wait[i]; l = k >= 0 ? w.whole[i] - k : 0; } else if (w.left[i] > 0) l = g.hold ? 1 : w.left[i] - s; if (i === plus) { const k = s - begin - g.delay; l = k >= 0 ? (g.hold ? 1 : w.span(i) - k) : 0; } if (g.plug && dark) l = 0; if (l > 0) v += (g.end && l <= g.end[0] && !g.hold ? g.end[1] : g.loud) * w.habit[i]; }
  if (w.plan.some((q) => q.kind === 'thunder' && end(q))) v += 18; return v * (snow ? 0.75 : 1);
}
/** Plays one person of a night: called often, decides when free. `mean` keeps everything going, to measure what people can hold. */
export class Hand {
  private rest: number; constructor(readonly w: Watch, readonly me: number, readonly h: Habit, readonly rnd: () => number, readonly all = false) { this.rest = h.slow * (0.5 + rnd()); }
  think(dt: number): void {
    const w = this.w, p = w.people[this.me], o = p.order; this.rest -= dt; if (this.rest > 0 || p.to >= 0) return; this.rest = 0.25;
    const other = w.people.filter((q) => q !== p).map((q) => (q.order.errand && 'thing' in q.order.errand ? q.order.errand.thing : q.busy)), low = w.low * 1.06 + 2, high = w.high - 1, look = 1.5 + this.h.ahead * 2;
    // Too loud now or soon: switch off the nearest thing that brings it back between the lines.
    if (!this.all) { let hot = 0; for (let s = 0; s <= look; s += 0.5) hot = Math.max(hot, later(w, s)); if (hot > w.high) { if (p.busy >= 0 && THINGS[p.busy].hold) { o.errand = null; o.press = false; this.rest = 0.8 + this.h.slow; return; } let best = -1, val = -1e9; for (const i of w.list) if (w.on(i) && !THINGS[i].hold && !other.includes(i)) { const d = w.way(p, w.at[i][0], w.at[i][1]) / w.speed, after = hot - w.voice(i), v = -d * 3 - (after < low ? (low - after) * 0.8 : 0) - (after > high ? (after - high) * 0.8 : 0); if (v > val && d < (w.left[i] || 20)) { val = v; best = i; } } if (best >= 0) { o.errand = { thing: best, off: true }; this.rest = 0.6 + this.h.slow * 0.6; return; } } }
    if (o.errand && 'thing' in o.errand && !(THINGS[o.errand.thing].hold && p.busy >= 0)) return; if (p.busy >= 0 && !THINGS[p.busy].hold) return;
    const sat = p.busy >= 0 ? p.busy : -1; let best = -1, val = 0; const hold = sat >= 0 ? w.voice(sat) : 0;
    for (const i of w.list) { const g = THINGS[i]; if (w.on(i) && i !== sat || i === sat || other.includes(i)) continue; const go = w.way(p, w.at[i][0], w.at[i][1]) / w.speed, ready = go + w.work(i); if (g.plug && (w.dark > ready || w.plan.some((q) => q.kind === 'dark' && q.at > w.t && q.at < w.t + ready + 5))) continue;
      const start = ready + g.delay, loud = g.loud * w.habit[i]; let gain = 0; if (w.t + start > w.night.secs) continue;
      for (let s = start; s < start + (g.hold ? 12 : Math.min(26, w.span(i))); s += 2) { const v = later(w, s, -1) - hold, n = later(w, s, i, ready) - hold; if (this.all) { gain += loud; continue; } if (n > w.high) gain -= (n - w.high) * 5 + 30; else gain += Math.min(low + 6, n) - Math.min(low + 6, v); }
      if (sat >= 0 && !this.all) { const now = later(w, ready) - hold; if (now < low) gain -= (low - now) * ready * 1.5; }
      const cost = ready + (g.hold ? 8 : 1.2) + (start > 3 && later(w, 1) < low ? (start - 3) * 2.5 : 0), v = (gain / cost) * (1 + (this.rnd() - 0.5) * this.h.wrong * 4); if (v > val) { val = v; best = i; } }
    if (best >= 0 && (this.all || sat < 0 || val > 6)) { o.press = false; if (this.rnd() < this.h.wrong) best = w.list[Math.floor(this.rnd() * w.list.length)]; if (!w.on(best)) o.errand = { thing: best, off: false }; this.rest = this.h.slow * (0.4 + this.rnd()); }
  }
}
export function walkNight(n: Night, people: number, kit: Kit, h: Habit, seed: number, all = false): Watch { const w = new Watch(n, people, kit), r = dice(seed), hands = w.people.map((_, i) => new Hand(w, i, h, r, all)); while (!w.over) { for (const q of hands) q.think(0.1); w.step(0.1); if (all) { w.steps = 0; w.turns = 0; } } return w; }

// ───────── houses put together by a number, one for each week ─────────
export function weekly(week: number): Night {
  for (let k = 0; ; k++) { const r = dice(week * 131 + k * 7 + 3), house = Math.floor(r() * 3), h = HOUSES[house], pick = THINGS.map((_, i) => i).sort(() => r() - 0.5).slice(0, 8 + Math.floor(r() * 4)); if (!pick.includes(0)) pick[0] = 0; if (pick.filter((i) => THINGS[i].hold).length > 1) continue;
    const spots: [number, number][] = [], per = Math.ceil(pick.length / h.floors); for (let f = 0; f < h.floors; f++) for (let j = 0; j < per; j++) spots.push([f, 0.7 + ((h.wide - 1.4) * (j + 0.25 + r() * 0.5)) / per]); spots.sort(() => r() - 0.5);
    const at: [number, number][] = THINGS.map(() => [0, 0]); pick.forEach((i, j) => { at[i] = spots[j].map((v) => Math.round(v * 10) / 10) as [number, number]; }); const sky = (['dark', 'thunder', 'snow'] as Sky[]).filter(() => r() < 0.5), low = Math.round(44 + r() * 26), secs = 110 + Math.floor(r() * 5) * 10;
    const n: Night = { no: 30, secs: secs, low: low, high: low + 30, sky: sky, house: house, from: 24, at: at, only: pick.sort((a, b) => a - b), when: sky.map((_, i) => Math.round(secs * (0.22 + (0.55 * (i + r() * 0.6)) / Math.max(1, sky.length)))) }; let ok = 0; for (let s = 0; s < 10; s++) if (walkNight(n, 2, { socks: 2, gloves: 2, springs: 2, tricks: 2 }, PLAIN, s + 50).over === 'morning') ok++; if (ok >= 4 && ok <= 9 || (k > 12 && ok >= 4)) return n; }
}
