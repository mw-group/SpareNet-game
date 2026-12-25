// The rules of a group photograph, without a screen: who stands where, who covers whom, what a photograph is worth.
// Lengths are centimetres. x runs from 0 to the width of the frame, row 0 stands in front.

export type Rng = () => number;
export function rng(seed: number): Rng { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ───────── The town ─────────

/** The neighbours, in the order in which they come into the album. */
export type Who = 'baker' | 'milk' | 'barber' | 'pupil' | 'music' | 'repair' | 'girl' | 'coach' | 'gran' | 'books' | 'keeper';
export const TOWN: Who[] = ['baker', 'milk', 'barber', 'pupil', 'music', 'repair', 'girl', 'coach', 'gran', 'books', 'keeper'];
/** Height with everything on the head: that is what covers the others. */
export const TALL: Record<Who, number> = { baker: 150, milk: 170, barber: 185, pupil: 126, music: 160, repair: 175, girl: 110, coach: 185, gran: 165, books: 155, keeper: 145 };
export const ME = 160;
export type Wish = 'next' | 'mid' | 'tall';
export const WISHES: Wish[] = ['next', 'mid', 'tall'];

/** One page of the album. */
export interface Page { people: number; width: number; rows: number; step: number; wish: Wish | null; shots: number; pass: number; gold: number }
const pg = (people: number, width: number, rows: number, step: number, wish: Wish | null, shots: number, pass: number, gold: number): Page => ({ people, width, rows, step, wish, shots, pass, gold });
export const PAGES: Page[] = [
  pg(4, 150, 1, 0, null, 2, 21, 26), pg(5, 170, 1, 0, null, 2, 23, 25), pg(6, 150, 2, 25, 'next', 2, 24, 33), pg(6, 140, 2, 25, 'mid', 2, 25, 33),
  pg(7, 170, 2, 0, 'next', 3, 38, 46), pg(7, 150, 2, 25, 'tall', 3, 39, 45), pg(8, 160, 2, 25, 'mid', 3, 40, 49), pg(8, 150, 2, 0, 'next', 3, 41, 48),
  pg(9, 170, 3, 25, 'tall', 4, 54, 62), pg(9, 150, 3, 20, 'mid', 4, 57, 65), pg(10, 160, 3, 20, 'next', 4, 58, 63), pg(11, 170, 3, 20, 'mid', 5, 70, 78),
];
/** Whom you want to be taller than on a page: the man of the garage, later the barber. */
/** What a page asks for. After two misses in a row it asks for a little less. */
export const need = (page: number, fails: number): number => PAGES[page].pass - Math.min(12, 2 * Math.max(0, fails - 1));
export const taller = (people: number): Who => (people >= 9 ? 'barber' : 'repair');

// ───────── Things ─────────

export type Tool = 'shoes' | 'stool' | 'whistle';
export const TOOLS: Tool[] = ['shoes', 'stool', 'whistle'];
export const PRICE: Record<Tool, number[]> = { shoes: [40, 110], stool: [60, 130], whistle: [80, 160] };
/** Page from which a thing is sold. */
export const FROM: Record<Tool, number> = { shoes: 1, stool: 3, whistle: 4 };
export type Kit = Record<Tool, number>;
export const bare = (): Kit => ({ shoes: 0, stool: 0, whistle: 0 });
export const pay = (score: number, page: number, first: boolean): number => Math.floor(score / 3) + (first ? 12 + 3 * page : 0);

// ───────── A photograph ─────────

export const FACE = 24, LOW = 0.62, TIME = 10, HOLD = 0.5, SEAT = 25;
const COLS = [-10, -5, 0, 5, 10], WALK = 130;
export interface Man { who: Who | number; h: number; x: number; row: number; low: boolean; front: number; goal: { x: number; row: number; low: boolean }; think: number; climb: number; moving: boolean; dir: number; still: number; up: boolean; wish: Wish | null; friend: number; enter: number }
export interface Pose { x: number; row: number; low: boolean; up: boolean }
/** What a human does in one step. walk: -1 to 1. to: a place to walk to. up, down: one step. */
export interface Do { walk: number; to: number | null; up: boolean; down: boolean; low: boolean }
export interface Skill { every: number; looks: number; slip: number }
export const NEIGHBOUR: Skill = { every: 0.9, looks: 7, slip: 0.13 };
export interface Mark { face: number; cols: number[]; wish: number; blur: boolean; total: number }
export interface Setup { width: number; rows: number; step: number; people: number; humans: number; wish: Wish | null; wishAll?: boolean; kit?: Kit; seat?: boolean; late?: boolean; hidden?: boolean; seed: number; brains?: Skill[] }

export class Shot {
  men: Man[] = []; t = 0; end: number; seat: { x: number; row: number } | null = null; whistle = 0; quiet = 0; sweet: number; r: Rng; readonly s: Setup; readonly time: number; events: string[] = [];
  constructor(s: Setup) {
    this.s = s; const r = (this.r = rng(s.seed)), W = s.width, kit = s.kit ?? bare(); this.time = s.late ? 12 : TIME; this.end = this.time + r() * 2.5; this.sweet = 20 + r() * (W - 40);
    for (let i = 0; i < s.people; i++) {
      const who = i < s.humans ? i : TOWN[i - s.humans], x = 20 + r() * (W - 40), row = Math.floor(r() * s.rows);
      this.men.push({ who, h: typeof who === 'number' ? ME + 8 * kit.stool : TALL[who], x, row, low: false, front: r(), goal: { x, row, low: false }, think: r() * 0.8, climb: 0, moving: false, dir: 1, still: 9, up: false, wish: null, friend: -1, enter: 0 });
    }
    this.men.forEach((m, i) => { if (i < s.humans) m.wish = s.wishAll ? WISHES[Math.floor(r() * 3)] : s.wish; else if (s.wishAll) m.wish = WISHES[Math.floor(r() * 3)]; m.friend = (i + 1 + Math.floor(r() * (s.people - 1))) % s.people; if (m.wish === 'next' && i < s.humans && s.people > s.humans) m.friend = s.humans + Math.floor(r() * (s.people - s.humans)); });
    if (s.seat) this.seat = { x: 25 + r() * (W - 50), row: Math.floor(r() * s.rows) };
    // Alone you always start where nobody can see you: that is the first thing to put right.
    if (s.hidden) { const m = this.men[0]; let least = 9; for (let n = 0; n < 24; n++) { const p = { x: 25 + r() * (W - 50), row: Math.floor(r() * s.rows), front: r() * 0.7 }, old = { x: m.x, row: m.row, front: m.front }; Object.assign(m, p); const v = this.seen(0); if (v < least) least = v; else Object.assign(m, old); } m.goal = { x: m.x, row: m.row, low: false }; }
    if (s.late) { const order = this.men.map((_m, i) => i).slice(s.humans).sort(() => r() - 0.5); order.forEach((i, k) => { this.men[i].enter = (k * 7) / order.length; }); this.men.forEach((m, i) => { if (i < s.humans) m.enter = 7.4; m.x = r() < 0.5 ? -60 - 14 * i : W + 60 + 14 * i; m.row = 0; m.goal = { x: m.x < 0 ? 20 : W - 20, row: 0, low: false }; }); }
  }
  /** Extra height of a place: steps, or six centimetres for a row further back on flat ground. */
  rise(row: number): number { return row * (this.s.step || 6); }
  top(m: Man, p: Pose = m): number { return m.h * (p.low ? LOW : 1) + this.rise(p.row) + (p.up ? SEAT : 0); }
  /** How much of each of the five lines of a face can be seen, 0 to 1. */
  lines(i: number, p: Pose = this.men[i]): number[] {
    const me = this.men[i], t = this.top(me, p), lo = t - FACE, same = p.row === me.row;
    return COLS.map((c) => {
      const cx = p.x + c; if (cx < 0 || cx > this.s.width) return 0; let cover = lo;
      for (let j = 0; j < this.men.length; j++) { const q = this.men[j]; if (j === i || !(q.row < p.row || (q.row === p.row && (same ? q.front > me.front : q.front > 0.5)))) continue; const tq = this.top(q), w = tq > lo && tq - FACE < t ? 12 : 21; if (Math.abs(q.x - cx) < w) cover = Math.max(cover, Math.min(t, tq)); }
      return (t - cover) / FACE;
    });
  }
  seen(i: number, p?: Pose): number { return this.lines(i, p).reduce((a, b) => a + b, 0) / 5; }
  /** 0 to 1: how well a wish is fulfilled at a place. */
  wished(i: number, p: Pose = this.men[i]): number {
    const m = this.men[i], W = this.s.width; if (!m.wish) return 0; if (m.wish === 'mid') return Math.max(0, 1 - Math.abs(p.x - W / 2) / 30);
    if (m.wish === 'next') return Math.max(0, Math.min(1, 1 - Math.max(0, Math.abs(p.x - this.men[m.friend].x) - 35) / 40)); const other = this.men[this.rival(i)]; return this.top(m, p) > this.top(other) ? 1 : 0;
  }
  /** Index of the one you want to be taller than. */
  rival(i: number): number { const want = taller(this.s.people), j = this.men.findIndex((q) => q.who === want); return j >= 0 && j !== i ? j : this.men[i].friend; }
  private likes(i: number, p: Pose): number {
    const m = this.men[i], W = this.s.width, wish = 0.5 * this.wished(i, p);
    switch (m.who) {
      case 'baker': return wish + 0.25 * Math.max(0, 1 - Math.abs(p.x - this.sweet) / 40); case 'pupil': return wish + (p.low ? -9 : 0.1);
      case 'music': return wish + ((p.x < W / 2) === (this.men.filter((q) => q.x < W / 2).length > this.men.length / 2) ? 0.2 : 0); case 'girl': return p.row ? -9 : wish; case 'coach': return wish + 0.35 * p.row; case 'keeper': return p.row === this.s.rows - 1 ? wish : -9; default: return wish;
    }
  }
  private seatAt(i: number, x: number, row: number): boolean { return !!this.seat && row === this.seat.row && Math.abs(x - this.seat.x) < 9 && !this.men.some((q, j) => j !== i && q.up); }
  /** A neighbour, or a simulated player, looks around and picks a place. */
  private look(i: number, k: Skill): void {
    const m = this.men[i], r = this.r, W = this.s.width, bell = (): number => { let v = 0; for (let n = 0; n < 6; n++) v += r(); return (v - 3) * 1.41; }, human = i < this.s.humans;
    m.think = k.every * (0.8 + r() * 0.4); let best = this.seen(i) + this.likes(i, m) + 0.12 + bell() * k.slip * 0.5, to = m.goal; const all: Pose[] = [];
    for (let n = 0; n < k.looks; n++) all.push({ x: Math.min(W - 15, Math.max(15, m.x + bell() * 70)), row: Math.min(this.s.rows - 1, Math.max(0, m.row + [-1, 0, 0, 1][Math.floor(r() * 4)])), low: r() < 1 / 3, up: false }); if (this.seat && !this.men.some((q, j) => j !== i && q.up) && Math.abs(this.seat.row - m.row) < 2) all.push({ x: this.seat.x, row: this.seat.row, low: false, up: true });
    for (const p of all) { p.up = this.seatAt(i, p.x, p.row); const way = Math.abs(p.x - m.x) / WALK + 0.6 * Math.abs(p.row - m.row); if (human ? this.t > this.time && way > 0.5 : this.t + way > this.time + 0.8) continue; const v = this.seen(i, p) + this.likes(i, p) + bell() * k.slip; if (v > best) { best = v; to = { x: p.x, row: p.row, low: p.low }; } }
    m.goal = to;
  }
  /** The finger of the photographer goes down: half a second in which nobody may move. */
  get press(): boolean { return this.t > this.end - HOLD; }
  get over(): boolean { return this.t >= this.end; }
  blow(): boolean { const n = this.s.kit?.whistle ?? 0; if (!n || this.whistle || this.t > this.end - HOLD) return false; this.whistle = 1; this.quiet = this.t + (this.t > this.time - 2 ? 9 : 0.9 * n); return true; }
  step(dt: number, does: (Do | null)[]): void {
    if (this.over) return; this.t += dt; const W = this.s.width, kit = this.s.kit ?? bare();
    this.men.forEach((m, i) => {
      const human = i < this.s.humans, brain = this.s.brains?.[i], out = m.x < 0 || m.x > W; m.still += dt; if (this.t < m.enter) return;
      if (!human || brain) {
        m.think -= dt; let stop = human ? this.press : this.t > this.time + 0.4 || this.t < this.quiet;
        if (m.who === 'milk' && this.t > m.enter + 2) stop = true; if (m.who === 'repair' && this.t < this.time - 2 && !this.s.late) stop = true; if (m.who === 'books' && !this.s.late && !this.men.some((q) => q !== m && q.row === m.row && Math.abs(q.x - m.x) < 25)) stop = true;
        if (m.think <= 0 && !stop && !out) this.look(i, brain ?? NEIGHBOUR);
      } else {
        const d = does[i] ?? { walk: 0, to: null, up: false, down: false, low: false }; if (d.to !== null) m.goal.x = d.to; else if (Math.abs(d.walk) > 0.2) m.goal.x = m.x + Math.sign(d.walk) * WALK * 0.1 * Math.min(1, Math.abs(d.walk) * 1.3); else if (!out) m.goal.x = m.x;
        m.goal.x = Math.max(-26, Math.min(W + 26, m.goal.x)); if (m.climb <= 0) { if (d.up && m.row < this.s.rows - 1) m.goal.row = m.row + 1; if (d.down && m.row > 0) m.goal.row = m.row - 1; } m.goal.low = d.low;
      }
      m.moving = false; if (m.climb > 0) { m.climb -= dt; m.moving = true; m.still = 0; return; }
      const speed = WALK * (human ? 1 + 0.3 * kit.shoes : m.who === 'gran' ? 0.5 : 1) * dt, d = m.goal.x - m.x, go = Math.max(-speed, Math.min(speed, d)); if (Math.abs(d) > 0.6) { m.x += go; m.moving = true; m.still = 0; m.dir = d > 0 ? 1 : -1; } else m.x = m.goal.x;
      if (m.goal.row !== m.row) { m.row += m.goal.row > m.row ? 1 : -1; m.climb = human ? 0.5 - 0.22 * kit.shoes : 0.5; m.front = this.r(); m.moving = true; m.still = 0; } if (m.low !== m.goal.low) { m.low = m.goal.low; m.still = Math.min(m.still, 0.3); }
      const up = m.climb <= 0 && !m.low && this.seatAt(i, m.x, m.row); if (up && !m.up) this.events.push('seat' + i); m.up = up;
    });
  }
  /** What the photograph shows. */
  marks(): { list: Mark[]; all: boolean } {
    const seen = this.men.map((_m, i) => this.lines(i)), all = seen.every((l) => l.reduce((a, b) => a + b, 0) / 5 >= 0.5);
    return { all, list: this.men.map((m, i) => { const blur = i < this.s.humans && m.moving, raw = Math.round(2 * seen[i].reduce((a, b) => a + b, 0)), face = blur ? Math.floor(raw / 2) : raw, wish = Math.round(5 * this.wished(i)); return { face, cols: seen[i], wish, blur, total: face + wish + (all ? 3 : 0) }; }) };
  }
}
/** Something to keep: a photograph in a few numbers. */
export interface Print { p: number; s: number; w: number; r: number; st: number; m: number[][]; f: number; all: boolean; pin?: boolean; bad?: boolean; n?: number }
export const printOf = (shot: Shot, place: number, score: number, all: boolean, face: number): Print => ({ p: place, s: score, w: shot.s.width, r: shot.s.rows, st: shot.s.step, f: face, all, bad: face <= 2, m: shot.men.map((m) => [typeof m.who === 'number' ? m.who : 10 + TOWN.indexOf(m.who), Math.round(m.x), m.row, (m.low ? 1 : 0) + (m.up ? 2 : 0) + (m.moving ? 4 : 0), Math.round(m.front * 99)]) });
/** Set up a shot of an album page. */
export const pageShot = (page: number, shot: number, seed: number, kit: Kit, more: Partial<Setup> = {}): Setup => { const p = PAGES[page]; return { width: p.width, rows: p.rows, step: p.step, people: p.people, humans: 1, wish: p.wish, kit, seat: page >= 2 && shot === p.shots - 1, hidden: true, seed, ...more }; };
