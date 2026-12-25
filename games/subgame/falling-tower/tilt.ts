// The rules without a picture. A tower leans from 0 to 90 degrees in four minutes; every floor has two or three ways up, each open
// only while the lean lies between two angles. Lengths in metres, times in seconds, angles in degrees. check.mjs lets stand-ins
// climb all eighteen trips.
//
// The ground of a room is one line: the floor from 0 to W, then the right wall from W to W + H, which is the floor of later.

/** Stairs, pole, lamp, chute, back of the cabinet, ledges, wall. */
export type Way = 'S' | 'P' | 'L' | 'C' | 'B' | 'E' | 'W';
export const W = 9, H = 5, LAST = 240, GRIP = 24, RUN = 5, BEAT = 1.1, FAST = 8;
/** Open from, open to, seconds on the way itself, where it begins, where one comes out on the floor above. */
export const WAY: Record<Way, { lo: number; hi: number; time: number; foot: number; out: number }> = { S: { lo: 0, hi: 24, time: 6, foot: 5.2, out: 1.3 }, P: { lo: 0, hi: 58, time: 10.5, foot: 2.6, out: 2.6 }, L: { lo: 14, hi: 44, time: 4, foot: 5.6, out: 6.6 }, C: { lo: 26, hi: 56, time: 4, foot: 6.9, out: 7.9 }, B: { lo: 34, hi: 66, time: 4.8, foot: 7.4, out: 8.4 }, E: { lo: 46, hi: 78, time: 3.4, foot: W + 0.2, out: W + 0.3 }, W: { lo: 62, hi: 90, time: 2, foot: W + H, out: W + 0.05 } };
export interface Person { lo: number; hi: number; time: number; /** Where on the ground. */ q: number }
export interface Floor { ways: Way[]; who: Person | null; /** A hole in the boards. */ gap: number | null; /** A window in the wall. */ window: boolean; /** At what lean a chair comes sliding, 0 for none. */ chair: number }
export interface Tower { floors: Floor[]; /** Time, lean. */ fall: [number, number][]; need: [number, number, number] }
/** Ways; and, where somebody waits: from, to, seconds. */
export const TABLE: { fall: [number, number][]; need: [number, number, number]; rows: string }[] = [
  { fall: [[0, 0], [240, 90]], need: [3, 4, 5], rows: 'SL 0 32 11|PSW|LBW 9 36 12|PC|LB 6 32 12|PL 25 56 8|LB|CEW 45 61 12|CW 40 57 11|PE 53 82 15|BEW|PEW 63 90 17' },
  { fall: [[0, 0], [90, 20], [180, 60], [240, 90]], need: [3, 4, 5], rows: 'SP|LCW 0 24 8|PLW|SL 0 32 15|LE|LCW 0 30 15|PSW 6 35 9|LB|BEW 25 43 8|LC|PL 52 72 9|PW|BW 49 67 14|EW 69 90 14' },
  { fall: [[0, 0], [60, 30], [150, 45], [240, 90]], need: [4, 5, 6], rows: 'LEW|SW|PL 12 38 9|CBW 10 29 11|CB 14 30 12|CBW|PW|CW 17 40 15|PC 25 55 11|BW 24 55 14|PW|PL 43 75 14|PEW|EW 60 78 14' },
  { fall: [[0, 0], [80, 12], [120, 40], [200, 55], [240, 90]], need: [5, 6, 7], rows: 'PSW|PL 0 33 8|LW|SLW 0 28 14|PSW|SP 4 32 17|LB|BE 15 44 12|LCW|LB 34 59 15|PEW 38 61 14|PB|CEW 39 56 8|CW|BW|EW 53 81 9' },
  { fall: [[0, 0], [50, 22], [110, 30], [170, 66], [240, 90]], need: [5, 6, 7], rows: 'SW|PLW|PL 0 16 12|PL|PB 7 34 8|LCW 0 18 12|LBW|CBW|LC 23 44 15|PBW|BE 22 38 12|LB|PW 46 76 17|BE|BEW 64 90 11|CE|EW 68 85 11|LW' },
  { fall: [[0, 0], [70, 30], [100, 32], [160, 60], [200, 64], [240, 90]], need: [6, 7, 8], rows: 'SL|SB|SL 0 23 11|PC|PBW|PCW 22 40 15|LC|LW 10 36 11|CB|PCW 22 52 12|CBW|PC|LCW 42 61 14|PW|PW 41 73 14|PC|BW 43 62 14|CW|EW|CW 74 90 14' },
];
/** The same towers leaning the other way, with the eight in other places: found by check.mjs turn. */
export const TURNED: string[] = [
  'SL 0 21 12|PSW 0 27 12|LBW 0 21 17|PC|LB 13 40 12|PL|LB|CEW 31 54 11|CW|PE 56 76 11|BEW 52 81 8|PEW 61 80 15',
  'SP 0 23 15|LCW|PLW|SL|LE 13 44 8|LCW|PSW 34 55 14|LB|BEW 31 61 15|LC 45 73 9|PL 52 79 8|PW 53 75 9|BW 58 85 14|EW',
  'LEW 0 21 12|SW 2 25 14|PL 3 33 9|CBW|CB|CBW 18 41 15|PW|CW 23 48 14|PC 46 69 11|BW 43 62 11|PW|PL 62 86 14|PEW|EW',
  'PSW 0 15 14|PL|LW 4 32 15|SLW|PSW|SP 21 45 9|LB|BE 26 44 17|LCW|LB|PEW 50 79 14|PB 47 78 8|CEW|CW 63 90 12|BW 64 90 8|EW',
  'SW 0 20 8|PLW|PL 0 20 12|PL|PB 0 23 11|LCW|LBW|CBW|LC 18 41 12|PBW|BE|LB|PW 52 73 17|BE|BEW 51 78 12|CE 59 79 15|EW|LW 70 90 11',
  'SL 0 21 15|SB|SL|PC|PBW 14 44 14|PCW|LC|LW 15 47 14|CB 30 54 11|PCW|CBW 23 55 14|PC|LCW|PW|PW 44 76 11|PC|BW|CW|EW 63 90 12|CW 67 90 14',
];
const clear = (q: number, taken: number[], room: number): boolean => taken.every((t) => Math.abs(t - q) >= room);
export function build(rows: string): Floor[] {
  const list = rows.split('|').map((r) => { const [w, ...n] = r.split(' '); return { ways: [...w] as Way[], n: n.map(Number) }; });
  return list.map(({ ways, n }, i) => {
    const feet = ways.filter((w) => w !== 'W').map((w) => WAY[w].foot), arrive = i ? list[i - 1].ways.map((w) => WAY[w].out) : [2], onWall = n.length > 0 && (n[0] + n[1]) / 2 >= 48; let q = 0; if (n.length) { const c = onWall ? [W + 1.3] : [1.1, 3.9, 8.1, 6.1, 2, 4.6]; q = c.find((x, k) => k >= i % 2 && clear(x, feet, 0.75)) ?? c[0]; }
    const gap = i >= 2 && i % 2 === 0 ? [4.3, 3.4, 6, 2, 5.2, 1.6].find((x) => clear(x, [...feet, ...(ways.includes('L') ? [4.7, 6.5] : []), ...arrive, ...(n.length ? [q] : [])], 1.05)) ?? null : null;
    return { ways, who: n.length ? { lo: n[0], hi: n[1], time: n[2], q } : null, gap, window: i % 3 === 1 && !onWall, chair: i % 3 === 0 && i > 0 ? 17 + ((i * 7) % 9) : 0 };
  });
}
export const TOWERS: Tower[] = TABLE.map((t) => ({ floors: build(t.rows), fall: t.fall, need: t.need }));
export const OTHER: Tower[] = TABLE.map((t, i) => ({ floors: build(TURNED[i] ?? t.rows), fall: t.fall, need: [8, 8, 8] }));
export const tower = (n: number, turned = false): Tower => (turned ? OTHER : TOWERS)[n];
export const lean = (f: [number, number][], t: number): number => { for (let i = 1; i < f.length; i++) if (t <= f[i][0]) return f[i - 1][1] + ((f[i][1] - f[i - 1][1]) * (t - f[i - 1][0])) / (f[i][0] - f[i - 1][0]); return 90; };
/** When the tower reaches a lean. */
export const when = (f: [number, number][], a: number): number => { if (a <= 0) return 0; for (let i = 1; i < f.length; i++) if (a <= f[i][1]) return f[i - 1][0] + ((f[i][0] - f[i - 1][0]) * (a - f[i - 1][1])) / Math.max(0.001, f[i][1] - f[i - 1][1]); return LAST; };

export type Tool = 'hook' | 'spikes' | 'horn' | 'belt';
export type Bag = Record<Tool, number>;
export const PRICE: Record<Tool, number[]> = { hook: [60, 120, 200], spikes: [90, 170, 280], horn: [60, 130, 210], belt: [40, 70, 110, 160] };
export const hands = (b: Bag): number => 4 + b.belt;
export const pay = (trip: number, people: number, passed: boolean): number => 9 * people + (passed ? 20 + 4 * trip : 0);
export interface Hand { /** Along the ground, -1 to 1. */ go: number; /** Up the way, -1 to 1. */ up: number; jump?: boolean; /** Held, and pressed in this step. */ grab?: boolean; tug?: boolean; call?: boolean; /** Held: sits down after a while. */ callHeld?: boolean }
export type Mode = 'run' | 'way' | 'hang' | 'down' | 'top';
export interface News { k: 'jump' | 'land' | 'way' | 'floor' | 'top' | 'gap' | 'back' | 'hit' | 'slide' | 'warn' | 'tug' | 'pull' | 'got' | 'full' | 'early' | 'gone' | 'shut' | 'call' | 'sit' | 'rise' | 'open' | 'over'; who?: number; way?: Way }
export interface Start { tower: number; trip: number; bag: Bag; turned?: boolean; t?: number; f?: number; got?: number[] }

export class Climb {
  news: News[] = []; t = 0; /** The floor, from 0. */ f = 0; q = 2; hop = 0; vy = 0; mode: Mode = 'run'; way: Way = 'S'; /** How far along the way, 0 to 1. */ s = 0; wait = 0; face = 1; v = 0; sitting = false; private held = 0; private cool = 0;
  /** Who holds hands, in the order they came: numbers 0 to 7 within the tower. */ got: number[] = []; pull: number[]; at: number[]; pulling = -1; over: '' | 'won' | 'few' | 'half' = ''; hits = 0; gaps = 0; idle = 0; /** Where the chair and the cabinet stand, -1 for none. */ chair = -1; box = -1; private safe = 2;
  readonly tower: Tower; readonly bag: Bag; readonly set: Start; /** Which of the eight waits on a floor, or -1. */ readonly who: number[];
  constructor(set: Start) { this.set = set; this.bag = set.bag; this.tower = tower(set.tower, set.turned); let n = 0; this.who = this.tower.floors.map((f) => (f.who ? n++ : -1)); this.pull = Array(8).fill(0); this.at = this.tower.floors.filter((f) => f.who).map((f) => f.who!.q); this.t = set.t ?? 0; this.f = set.f ?? 0; this.got = [...(set.got ?? [])]; if (this.f) this.arrive(this.lean > 45 ? W + 0.3 : 2, true); }
  get lean(): number { return lean(this.tower.fall, this.t); }
  get need(): number { return this.tower.need[this.set.trip % 3]; }
  get here(): Floor { return this.tower.floors[Math.min(this.f, this.tower.floors.length - 1)]; }
  get wide(): number { return this.bag.spikes * 2; }
  get grip(): number { return GRIP + this.wide; }
  open(w: Way, a = this.lean): boolean { return a >= WAY[w].lo - this.wide && a <= WAY[w].hi + this.wide; }
  /** Where a way begins now: the lamp hangs straight down and so wanders towards the low side. */
  foot(w: Way): number { return w === 'L' ? 4.6 + 2.6 * Math.sin((this.lean * Math.PI) / 180) : WAY[w].foot; }
  time(w: Way): number { return WAY[w].time * (w === 'P' || w === 'E' ? 1 - 0.1 * this.bag.hook : 1); }
  /** Whether nobody can get up from here any more. */
  get stuck(): boolean { const a = this.lean; return this.mode === 'run' && !this.here.ways.some((w) => a <= WAY[w].hi + this.wide); }
  get person(): number { return this.mode === 'top' ? -1 : this.who[this.f]; }
  /** -1 too early, 0 now, 1 too late. */
  ready(p: number): -1 | 0 | 1 { const w = this.tower.floors[this.who.indexOf(p)].who!, a = this.lean; if (this.pull[p] > 0) return 0; return a < w.lo - this.wide ? -1 : a > w.hi + this.wide ? 1 : 0; }
  /** Seconds of pulling this one takes. */
  heavy(p: number): number { return (this.tower.floors[this.who.indexOf(p)].who!.time - 2.5) * (1 - 0.1 * this.bag.horn); }
  /** How steep the ground is under a place. */
  slope(q = this.q): number { return q < W ? this.lean : 90 - this.lean; }
  private say(k: News['k'], o: Omit<News, 'k'> = {}): void { this.news.push({ k, ...o }); }
  private arrive(q: number, quiet = false): void { this.mode = 'run'; this.q = this.safe = q; this.hop = 0.4; this.vy = 0; this.s = 0; const h = this.here, a = this.lean; this.chair = h.chair && a < h.chair ? 1.4 : -1; this.box = h.ways.includes('B') ? (a < 34 ? 1.2 : 8) : -1; if (!quiet) this.say('floor'); }
  private leave(q: number): void { this.f++; if (this.f >= this.tower.floors.length) { this.f = this.tower.floors.length; this.mode = 'top'; this.q = W / 2; this.say('top'); } else this.arrive(q); }

  step(dt: number, h: Hand): void {
    this.news = []; if (this.over) return; this.cool = Math.max(0, this.cool - dt); const free = this.mode === 'run' || this.mode === 'top';
    this.held = h.callHeld && free ? this.held + dt : 0; const sit = this.held > 0.8 && this.hop <= 0; if (sit !== this.sitting) { this.sitting = sit; this.say(sit ? 'sit' : 'rise'); } const was = this.lean; this.t = Math.min(LAST, this.t + dt * (sit ? FAST : 1)); if (sit) this.idle += dt * FAST; const a = this.lean;
    if (this.mode !== 'top') for (const w of this.here.ways) if (!this.open(w, was) && this.open(w, a)) this.say('open', { way: w }); this.loose(dt * (sit ? FAST : 1), was, a);
    if (h.call && !sit && this.cool <= 0) { this.cool = 1.2; this.say('call'); } this.pulling = -1;
    if (this.mode === 'hang' || this.mode === 'down') { this.wait -= dt; this.v = 0; if (this.wait <= 0) { if (this.mode === 'hang') { this.q = this.safe; this.say('back'); } this.mode = 'run'; } }
    else if (this.mode === 'way') { const u = Math.max(-1, Math.min(1, h.up)); this.s += (u * dt) / this.time(this.way); this.v = u; if (this.s <= 0) { this.mode = 'run'; this.s = 0; this.q = Math.min(W + H - 0.4, this.foot(this.way)); } else if (this.s >= 1) this.leave(WAY[this.way].out); } else if (this.mode === 'run' && !sit) this.run(dt, h, a); else this.v = 0;
    if (this.t >= LAST) { this.over = this.mode !== 'top' ? 'half' : this.got.length >= this.need ? 'won' : 'few'; this.say('over'); }
  }
  /** Chairs first, the cabinet last: whatever stands loose goes to the low side. */
  private loose(dt: number, was: number, a: number): void {
    const f = this.here; if (this.mode === 'top') return; if (this.chair >= 0 && this.chair < W - 0.4 && a >= f.chair) { if (was < f.chair) this.say('slide'); this.chair = Math.min(W - 0.4, this.chair + dt * 3.6); this.knock(this.chair, 0.5); } if (this.box >= 0 && this.box < 8 && a >= 31) { if (was < 31) this.say('warn'); if (a >= 32) { this.box = Math.min(8, this.box + dt * 3); this.knock(this.box, 0.75); } }
  }
  private knock(x: number, r: number): void { if (this.mode === 'run' && this.q < W && this.hop < 0.55 && Math.abs(this.q - x) < r && this.wait <= 0) { this.mode = 'down'; this.wait = 1.3; this.hits++; this.say('hit'); this.q = Math.min(W - 0.2, this.q + 0.6); } }
  private run(dt: number, h: Hand, a: number): void {
    // The one who waits comes nearer when called.
    const p = this.person, waits = p >= 0 && !this.got.includes(p); if (waits && this.cool > 0.2 && this.ready(p) === 0 && Math.abs(this.at[p] - this.q) > 0.9 && this.slope(this.at[p]) < 58) { const x = this.at[p] + Math.sign(this.q - this.at[p]) * dt * (1.6 + 0.5 * this.bag.horn); if (!this.hole(x, 0.35)) this.at[p] = x; }
    if (waits && (h.grab || h.tug) && this.hop <= 0 && Math.abs(this.at[p] - this.q) < 1.3) {
      const r = this.ready(p); if (r !== 0) { if (h.tug) this.say(r < 0 ? 'early' : 'gone', { who: p }); } else if (this.got.length >= hands(this.bag)) { if (h.tug) this.say('full'); } else { const u = this.t % BEAT, on = Math.min(u, BEAT - u) < 0.17; if (h.tug && !this.pull[p]) this.say('pull', { who: p }); this.pull[p] += dt; if (h.tug && on && this.pull[p] > 0.4) { this.pull[p] += 0.55; this.say('tug', { who: p }); } this.pulling = p; this.v = 0; if (this.pull[p] >= this.heavy(p)) { this.got.push(p); this.say('got', { who: p }); } return; }
    }
    // Along the line of the ground.
    const go = Math.abs(h.go) < 0.12 ? 0 : Math.max(-1, Math.min(1, h.go)), floor = this.q < W, steep = this.slope(), down = floor ? 1 : -1, corner = Math.abs(this.q - W) < 0.25 && steep > this.grip; let v = 0; if (go) v = go * RUN * (Math.sign(go) === down ? 1 : Math.max(0, 1 - steep / 95)); else if (steep > this.grip && !corner && this.hop <= 0) v = down * Math.min(4, 0.5 + (steep - this.grip) * 0.12); if (go) this.face = Math.sign(go); this.v = go ? v : 0;
    let q = this.q + v * dt; if (!go && floor && q > W) q = W; if (!go && !floor && q < W) q = W; if (q < 0.3) q = 0.3; if (!go && this.hop <= 0 && this.hole(q, 0.08)) q = this.q;
    const top = W + H; if (q >= top - 0.3) { if (this.here.ways.includes('W') && this.open('W', a)) { if (q >= top) { this.leave(W + 0.05 + (q - top)); return; } } else { if (go > 0 && this.here.ways.includes('W') && this.q < top - 0.3) this.say('shut', { way: 'W' }); q = top - 0.3; } } this.q = q;
    if (h.jump || h.up > 0.6) for (const w of this.here.ways) if (w !== 'W' && Math.abs(this.foot(w) - q) < 0.85 && (h.jump || !go || h.up > Math.abs(go))) { if (this.open(w, a)) { this.mode = 'way'; this.way = w; this.s = 0.001; this.hop = 0; this.say('way', { way: w }); return; } if (h.jump) this.say('shut', { way: w }); }
    if (h.jump && this.hop <= 0) { this.vy = 5.6; this.hop = 0.01; this.say('jump'); } if (this.hop > 0) { this.vy -= 14 * dt; this.hop += this.vy * dt; if (this.hop <= 0) { this.hop = 0; this.say('land'); } }
    if (this.hop <= 0) { if (this.hole(q)) { this.mode = 'hang'; this.wait = Math.max(1.8, 3.4 - 0.2 * this.got.length); this.gaps++; this.say('gap'); } else if (!this.hole(q, 0.5)) this.safe = q; }
  }
  /** Holes in the boards, and windows once the wall is the floor. */
  hole(q: number, more = 0): boolean { const f = this.here; return (f.gap !== null && Math.abs(q - f.gap) < 0.42 + more) || (f.window && this.lean > 58 && Math.abs(q - (W + 2.6)) < 0.45 + more); }
}
