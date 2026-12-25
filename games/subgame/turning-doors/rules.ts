// The rules of the house: rooms in rows, corner posts with two door leaves at a right angle, one who runs and one who runs after.
// Nothing is hidden and nothing is thrown. A step is a small piece of data (Move). Also here: how somebody thinks, and the solver.

/** A leaf points up 0, right 1, down 2 or left 3 from its post; a door is named by its first leaf, the other one is a quarter turn further. */
export type Side = 0 | 1 | 2 | 3;
export interface Door { x: number; y: number; d: Side; stuck?: boolean }
/** Two rooms, by number. */
export type Pair = [a: number, b: number];
export interface House { w: number; h: number; doors: Door[]; walls: Pair[]; stairs: Pair | null; cat: number; run: number }
/** who: 0 runs after, 1 runs. turn 0 is the one who runs after; a round is over when both have moved. */
export interface State { doors: Side[]; at: [cat: number, run: number]; turn: 0 | 1 }
export type Move = { to: number; by: 'stay' } | { to: number; by: 'walk'; via: number | null } | { to: number; by: 'push'; turns: [door: number, d: Side][] };
export const ROUNDS = 12;

const room = (h: { w: number }, name: string): number => name.charCodeAt(0) - 65 + (Number(name[1]) - 1) * h.w;
const SIDES: Record<string, Side> = { 上右: 0, 右下: 1, 下左: 2, 左上: 3 };
/** Written like the plan: "A1左上 B1下左", a stuck one with "!", walls "B3|C3", stairs "D3-C1". */
export function plan(size: string, doors: string, walls: string, stairs: string, cat: string, run: string): House {
  const [w, h] = size.split('x').map(Number), o = { w: w }, pair = (t: string, by: string): Pair => t.split(by).map((n) => room(o, n)) as Pair;
  return { w: w, h: h, doors: doors.split(' ').map((t) => { const n = room(o, t); return { x: n % w, y: Math.floor(n / w), d: SIDES[t.slice(2, 4)], ...(t.endsWith('!') ? { stuck: true } : {}) }; }), walls: walls ? walls.split(' ').map((t) => pair(t, '|')) : [], stairs: stairs ? pair(stairs, '-') : null, cat: room(o, cat), run: room(o, run) };
}
export const HOUSES: House[] = [
  plan('3x3', 'A1左上 B1下左', 'B3|C3', '', 'A2', 'C3'), plan('3x3', 'B2下左 A2左上 B1左上', '', '', 'A1', 'C3'), plan('3x3', 'B1右下 A1上右 A2右下 B2下左', 'A1|A2 C1|C2', '', 'C3', 'A3'), plan('4x3', 'B2下左 A1上右 C2左上', 'B1|C1', '', 'D2', 'A2'), plan('4x3', 'B1左上 B2左上 A2右下 A1右下', 'C2|D2 D2|D3', '', 'A2', 'D1'),
  plan('4x3', 'A1上右! B1上右 C1左上 A2下左 B2下左', 'D2|D3', '', 'A3', 'D3'), plan('4x3', 'A2右下 B2右下 B1右下 A1下左 C1右下', 'D2|D3', '', 'C3', 'D1'), plan('4x3', 'C2左上 B1右下 A1左上 B2上右', '', 'D3-C1', 'B1', 'C3'), plan('4x4', 'A1左上 B1下左 C1右下 A2左上', 'D1|D2 C3|C4 A4|B4', '', 'A2', 'B1'), plan('4x4', 'B3上右 B1上右 C3左上 A1左上 C2下左', 'A1|B1 D3|D4', '', 'C1', 'B3'),
  plan('5x3', 'D1左上 D2左上 A1下左 C2下左 C1左上', 'A1|A2', '', 'E3', 'A2'), plan('5x4', 'A1下左! B1右下 C3左上 A2右下 B3右下', 'B2|B3', '', 'E4', 'B4'), plan('4x4', 'C1下左 B1下左 B2上右 C3下左 B3上右', 'B2|B3 C2|C3 D2|D3', 'C4-D2', 'D2', 'D3'), plan('5x4', 'D1下左 C2上右 C1左上 D2右下 A3右下', 'B2|C2 C2|C3', 'C2-C1', 'C1', 'A4'),
];
/** What the butler needs, house by house: worked out beforehand, checked by check.mjs. */
export const BEST = [4, 8, 4, 4, 4, 4, 4, 4, 5, 7, 6, 5, 4, 8];
/** Somebody from the hotel: how many moves they think ahead, how often in a hundred they just walk, and then how. */
export type Habit = 'stand' | 'push' | 'back' | 'any' | 'straight' | 'stairs';
export const FOLK: { think: number; slip: number; habit: Habit }[] = [{ think: 1, slip: 50, habit: 'stand' }, { think: 1, slip: 40, habit: 'push' }, { think: 1, slip: 30, habit: 'back' }, { think: 1, slip: 20, habit: 'any' }, { think: 1, slip: 10, habit: 'straight' }, { think: 2, slip: 30, habit: 'straight' }, { think: 2, slip: 25, habit: 'stand' }, { think: 2, slip: 20, habit: 'stairs' }, { think: 2, slip: 15, habit: 'any' }, { think: 2, slip: 10, habit: 'any' }, { think: 3, slip: 10, habit: 'any' }, { think: 3, slip: 10, habit: 'any' }, { think: 3, slip: 5, habit: 'any' }, { think: 4, slip: 8, habit: 'any' }];
export type Slip = 'plain' | 'rabbit' | 'clog' | 'odd' | 'duck' | 'felt' | 'boss';
export const SLIPPERS: { id: Slip; after: number; cost: number }[] = [{ id: 'rabbit', after: 1, cost: 2 }, { id: 'clog', after: 3, cost: 2 }, { id: 'odd', after: 5, cost: 3 }, { id: 'duck', after: 7, cost: 2 }, { id: 'felt', after: 9, cost: 3 }, { id: 'boss', after: 14, cost: 3 }];
export const COOKIES = 2;
export const start = (h: House): State => ({ doors: h.doors.map((d) => d.d), at: [h.cat, h.run], turn: 0 });

// ───────── the house, made quick to ask ─────────

/** For every room, its ways out: the next room, which leaves can stand in it (door, side) and how a push turns them. dir 4: the stairs. */
export interface Way { to: number; dir: Side | 4; leaves: [door: number, side: Side, turn: 1 | 3][] }
export interface Net { h: House; ways: Way[][] }
export function net(h: House): Net {
  const ways: Way[][] = Array.from({ length: h.w * h.h }, () => []), walled = (a: number, b: number): boolean => h.walls.some(([p, q]) => p === a && q === b || p === b && q === a), on = (x: number, y: number): number => h.doors.findIndex((d) => d.x === x && d.y === y);
  const add = (a: number, b: number, dir: Side, posts: [number, Side, 1 | 3][]): void => { if (walled(a, b)) return; const leaves = posts.filter(([d]) => d >= 0); if (leaves.some(([d, s]) => h.doors[d].stuck && stands(h.doors[d].d, s))) return; ways[a].push({ to: b, dir: dir, leaves: leaves.filter(([d]) => !h.doors[d].stuck) }); };
  for (let y = 0; y < h.h; y++) for (let x = 0; x < h.w; x++) {
    const n = y * h.w + x; // the post (x, y) stands at the lower right corner of the room (x, y)
    if (x < h.w - 1) { const low = on(x, y), high = on(x, y - 1); add(n, n + 1, 1, [[low, 0, 1], [high, 2, 3]]); add(n + 1, n, 3, [[low, 0, 3], [high, 2, 1]]); }
    if (y < h.h - 1) { const right = on(x, y), left = on(x - 1, y); add(n, n + h.w, 2, [[right, 3, 3], [left, 1, 1]]); add(n + h.w, n, 0, [[right, 3, 1], [left, 1, 3]]); }
  }
  if (h.stairs) { const [a, b] = h.stairs; ways[a].push({ to: b, dir: 4, leaves: [] }); ways[b].push({ to: a, dir: 4, leaves: [] }); } return { h: h, ways: ways };
}
function stands(d: Side, s: Side): boolean { return d === s || (d + 1) % 4 === s; }
export const shut = (w: Way, doors: Side[]): boolean => w.leaves.some(([d, s]) => stands(doors[d], s));
/** What the one whose turn it is may do. The one who runs never goes into or through the room of the other. */
export function moves(n: Net, s: State): Move[] {
  const from = s.at[s.turn], other = s.at[1 - s.turn], out: Move[] = [{ to: from, by: 'stay' }], seen = new Set([from]);
  const free = (at: number): number[] => n.ways[at].filter((w) => !shut(w, s.doors)).map((w) => w.to), first = free(from).filter((r) => !(s.turn === 1 && r === other));
  for (const r of first) if (!seen.has(r)) { seen.add(r); out.push({ to: r, by: 'walk', via: null }); }
  for (const r of first) { if (r === other) continue; for (const q of free(r)) if (!seen.has(q) && !(s.turn === 1 && q === other)) { seen.add(q); out.push({ to: q, by: 'walk', via: r }); } }
  for (const w of n.ways[from]) if (shut(w, s.doors) && !seen.has(w.to) && !(s.turn === 1 && w.to === other)) { seen.add(w.to); out.push({ to: w.to, by: 'push', turns: w.leaves.filter(([d, q]) => stands(s.doors[d], q)).map(([d, , t]) => [d, (s.doors[d] + t) % 4 as Side]) }); }
  return out;
}
export function play(s: State, m: Move): State { const doors = s.doors.slice(); if (m.by === 'push') for (const [d, v] of m.turns) doors[d] = v; const at: [number, number] = [s.at[0], s.at[1]]; at[s.turn] = m.to; return { doors: doors, at: at, turn: s.turn ? 0 : 1 }; }
export const caught = (s: State): boolean => s.at[0] === s.at[1];
/** How far apart: an open way counts one, one that must be pushed two. */
export function apart(n: Net, s: State): number { const far = new Array<number>(n.ways.length).fill(99); far[s.at[0]] = 0; let ring = [s.at[0]]; while (ring.length) { const next: number[] = []; for (const r of ring) for (const w of n.ways[r]) { const v = far[r] + (shut(w, s.doors) ? 2 : 1); if (v < far[w.to]) { far[w.to] = v; next.push(w.to); } } ring = next; } return far[s.at[1]]; }

// ───────── thinking ─────────

/** What the position is worth for the one who runs, `deep` moves on. */
function look(n: Net, s: State, deep: number, low: number, high: number): number { if (caught(s)) return -100 - deep * 3; if (!deep) return apart(n, s); let best = s.turn ? -999 : 999; for (const m of moves(n, s)) { const v = look(n, play(s, m), deep - 1, low, high); if (s.turn) { if (v > best) best = v; if (v > low) low = v; } else { if (v < best) best = v; if (v < high) high = v; } if (low > high) break; } return best; }
export function think(n: Net, s: State, deep: number, roll: () => number): Move { let best = s.turn ? -999 : 999, pick: Move[] = []; for (const m of moves(n, s)) { const v = look(n, play(s, m), deep - 1, s.turn ? best : -999, s.turn ? 999 : best); if (v === best) pick.push(m); else if (s.turn ? v > best : v < best) { best = v; pick = [m]; } } return pick[Math.floor(roll() * pick.length)]; }
const pickOf = (a: Move[], roll: () => number): Move | null => a.length ? a[Math.floor(roll() * a.length)] : null;
/** The way somebody walks who is not thinking just now. was: the room before this one. */
export function stray(n: Net, s: State, habit: Habit, was: number | null, roll: () => number): Move {
  const all = moves(n, s), from = s.at[s.turn], going = all.filter((m) => m.by !== 'stay'), any = pickOf(going, roll) ?? all[0]; if (habit === 'stand') return all[0]; if (habit === 'push') return pickOf(all.filter((m) => m.by === 'push'), roll) ?? any; if (habit === 'back') return all.find((m) => m.by !== 'stay' && m.to === was) ?? any;
  if (habit === 'straight') { if (was === null || was === from) return any; const step = Math.abs(from - was) >= n.h.w ? Math.sign(from - was) * n.h.w : Math.sign(from - was); return all.find((m) => m.by !== 'stay' && m.to === from + step && n.ways[from].some((w) => w.to === m.to)) ?? any; }
  if (habit === 'stairs' && n.h.stairs) { const [a, b] = n.h.stairs; if (from === a || from === b) { const to = from === a ? b : a; return all.find((m) => m.to === to) ?? any; } let best = 99, m: Move | null = null; for (const v of going) for (const q of [a, b]) { const t = apart(n, { doors: s.doors, at: [v.to, q], turn: 0 }); if (t < best) { best = t; m = v; } } return m ?? any; }
  return any;
}
export function folk(n: Net, s: State, who: number, was: number | null, roll: () => number): Move { const f = FOLK[who]; return roll() * 100 < f.slip ? stray(n, s, f.habit, was, roll) : think(n, s, f.think, roll); }

// ───────── the butler: every position, worked out to the end ─────────

/** soon[state] = in how many rounds the one who runs is caught if nobody errs (0: not within twelve). Worked out piece by piece.
 *  First every room is asked once for every way the doors can stand (out: to, via + 1, doors after), then only numbers are moved. */
export class Butler {
  readonly soon: Uint8Array; done = false; private n: Net; private rooms: number; private live: number[]; private ways: number; private out: Int32Array[] = []; private lost: Uint8Array; private open: Int32Array; private left: number; private i = 0; private wrote = 0; private round = 1; private half = 0;
  constructor(n: Net) { this.n = n; this.rooms = n.ways.length; this.live = n.h.doors.map((d, i) => d.stuck ? -1 : i).filter((i) => i >= 0); this.ways = 4 ** this.live.length; const all = this.rooms * this.rooms * this.ways; this.soon = new Uint8Array(all); this.lost = new Uint8Array(all); this.open = Int32Array.from({ length: all }, (_, k) => k); this.left = all; }
  private pack(doors: Side[]): number { let v = 0; for (let k = this.live.length - 1; k >= 0; k--) v = v * 4 + doors[this.live[k]]; return v; }
  code(s: State): number { return (this.pack(s.doors) * this.rooms + s.at[0]) * this.rooms + s.at[1]; }
  /** All steps out of a room, however the other stands: three numbers each. */
  private steps(set: number, at: number): Int32Array {
    const doors = this.n.h.doors.map((d) => d.d); let v = set; for (const d of this.live) { doors[d] = v % 4 as Side; v = Math.floor(v / 4); } const o: number[] = [at, 0, set], near: number[] = [];
    for (const w of this.n.ways[at]) if (!shut(w, doors)) { near.push(w.to); o.push(w.to, 0, set); } for (const r of near) for (const w of this.n.ways[r]) if (w.to !== at && !near.includes(w.to) && !shut(w, doors)) o.push(w.to, r + 1, set);
    for (const w of this.n.ways[at]) if (shut(w, doors) && !near.includes(w.to)) { const d = doors.slice(); for (const [k, q, t] of w.leaves) if (stands(d[k], q)) d[k] = (doors[k] + t) % 4 as Side; o.push(w.to, 0, this.pack(d)); } return Int32Array.from(o);
  }
  /** Works for about `ms`; true when everything is known. */
  work(ms: number): boolean {
    const end = Date.now() + ms, R = this.rooms, late = (): boolean => (this.i & 1023) === 0 && Date.now() > end; if (this.done) return true;
    while (this.out.length < this.ways * R) { const c = this.out.length; this.out.push(this.steps(Math.floor(c / R), c % R)); if ((c & 63) === 0 && Date.now() > end) return false; }
    while (this.round <= ROUNDS) {
      if (!this.half) { // the one who runs after moves: into a room where the other is lost, or onto them
        while (this.i < this.left) { const c = this.open[this.i++], run = c % R, up = (c - run) / R, o = this.out[up], cat = up % R; let won = cat === run; if (!won) for (let k = 0; k < o.length; k += 3) if (o[k] === run || o[k + 1] === run + 1 || this.lost[(o[k + 2] * R + o[k]) * R + run]) { won = true; break; } if (won) this.soon[c] = cat === run ? 0 : this.round; else this.open[this.wrote++] = c; if (late()) return false; }
        this.left = this.wrote; this.i = 0; this.half = 1;
      }
      const all = this.soon.length; while (this.i < all) { const c = this.i++, run = c % R, up = (c - run) / R, cat = up % R, set = (up - cat) / R; if (this.lost[c] || cat === run) continue; const o = this.out[set * R + run]; let bad = true; for (let k = 0; k < o.length; k += 3) { if (o[k] === cat || o[k + 1] === cat + 1) continue; const v = this.soon[(o[k + 2] * R + cat) * R + o[k]]; if (!v) { bad = false; break; } } if (bad) this.lost[c] = 1; if (late()) return false; }
      this.i = 0; this.wrote = 0; this.half = 0; this.round++;
    }
    return this.done = true;
  }
  value(s: State): number { return this.soon[this.code(s)] || 99; }
  /** Rounds still to go after this move, for the one who made it. */
  after(s: State, m: Move): number { const q = play(s, m); if (caught(q)) return 0; if (q.turn === 0) return this.value(q); return Math.max(...moves(this.n, q).map((v) => this.value(play(q, v)))); }
  best(s: State, roll: () => number): Move { const all = moves(this.n, s), v = all.map((m) => this.after(s, m)), top = s.turn ? Math.max(...v) : Math.min(...v); return pickOf(all.filter((_, i) => v[i] === top), roll)!; }
}
export function dice(seed: number): () => number { let a = seed | 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ───────── another house for tonight ─────────

/** Puts up posts, leaves and walls at random and keeps what is worth playing: caught in four to eight rounds, and somebody who thinks one move ahead does at least five rounds worse in the two halves together. Works in pieces. */
export class Builder {
  private roll: () => number; private n: Net | null = null; private b: Butler | null = null; found: House | null = null; best = 0;
  constructor(seed: number) { this.roll = dice(seed); }
  private draw(): House { const { roll } = this, wide = roll() < 0.5 ? 5 : 4, h: House = { w: wide, h: 3, doors: [], walls: [], stairs: null, cat: 0, run: 1 }, posts: [number, number][] = []; for (let y = 0; y < 2; y++) for (let x = 0; x < wide - 1; x++) posts.push([x, y]); for (let i = 0; i < 4 && posts.length; i++) { const [x, y] = posts.splice(Math.floor(roll() * posts.length), 1)[0]; h.doors.push({ x: x, y: y, d: Math.floor(roll() * 4) as Side }); } for (let i = 0; i < 2; i++) { const a = Math.floor(roll() * wide * 3), side = roll() < 0.5 && a % wide < wide - 1 ? 1 : a + wide < wide * 3 ? wide : 0; if (side) h.walls.push([a, a + side]); } return h; }
  work(ms: number): boolean {
    const end = Date.now() + ms;
    while (!this.found && Date.now() < end) {
      if (!this.b) { this.n = net(this.draw()); this.b = new Butler(this.n); } if (!this.b.work(Math.max(1, end - Date.now()))) return false; const n = this.n!, b = this.b, { roll } = this, rooms = n.ways.length;
      for (let k = 0; k < 14; k++) {
        const cat = Math.floor(roll() * rooms), run = Math.floor(roll() * rooms), h = { ...n.h, cat: cat, run: run }, s = start(h), v = b.value(s); if (cat === run || v < 4 || v > 8) continue;
        const lazy = (who: number): number => { let q = s; for (let r = 1; r <= ROUNDS; r++) for (const t of [0, 1]) { q = play(q, t === who ? think(n, q, 1, roll) : b.best(q, roll)); if (caught(q)) return r; } return ROUNDS + 1; }; if (lazy(0) - lazy(1) >= 5) { this.found = h; this.best = v; break; }
      }
      this.b = null;
    }
    return !!this.found;
  }
}
