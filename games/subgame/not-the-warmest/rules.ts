// The whole night in numbers, without a picture. One action of the player is one step for everybody.
export interface Plan { id: string; floors: string[]; steps: number; candles: number; wood: number; pace: number; two: boolean; kettle: boolean }
/** Rooms, highest floor first. S stairs, F stove, T something to take, B broken window, . empty. */
const plan = (id: string, floors: string[], steps: number, candles: number, wood: number, pace: number, two = false, kettle = true): Plan => ({ id, floors, steps, candles, wood, pace, two, kettle });
export const NIGHTS: Plan[] = [
  plan('door', ['S T F', 'SF . T'], 22, 2, 2, 0.5, false, false),
  plan('kettle', ['ST . FT . S', 'SF . T . S'], 33, 2, 3, 0.5),
  plan('wash', ['S T T F', 'S F . T'], 33, 2, 2, 0.5),
  plan('window', ['ST . . STB', 'S . F STB', 'S F T S'], 46, 3, 3, 2 / 3),
  plan('third', ['ST . F T', 'S . T .', 'S F . T'], 60, 4, 4, 0.6),
  plan('broken', ['B . . . ST', 'T . T F S', 'F . T . S'], 50, 3, 4, 2 / 3),
  plan('quick', ['SB . F T S', 'ST . . . STB', 'S F . T S'], 56, 4, 5, 0.75),
  plan('bath', ['SF T . . STB', 'S T . T S', 'S . F . ST'], 66, 4, 6, 0.75),
  plan('pair', ['STB . . F ST', 'ST . F . ST', 'S F . T S'], 70, 5, 6, 0.6, true),
  plan('boiler', ['SB . F . T SB', 'S . T F T S', 'S F . T . S'], 62, 5, 7, 0.6, true),
];
export const FULL = 100, CANDLE = 11, LOG = 9, BOILED = 95, SEARCH = 3;
/** What is owned: coats 0-3, candles 0-3, sleeve 0-1, wood 0-2. Spares are for one night only. */
export interface Kit { coat: number; candle: number; sleeve: number; wood: number; spareCandle: number; spareWood: number }
export const EMPTY: Kit = { coat: 0, candle: 0, sleeve: 0, wood: 0, spareCandle: 0, spareWood: 0 };
export const PRICES: Record<'coat' | 'candle' | 'sleeve' | 'wood', number[]> = { coat: [30, 60, 90], candle: [25, 45, 70], sleeve: [40], wood: [20, 35] };
export const SPARE = 40;
export const complete = (k: Kit): boolean => k.coat === 3 && k.candle === 3 && k.sleeve === 1 && k.wood === 2;
export const pay = (night: number, candles: number, wood: number): number => 14 + 2 * night + 3 * candles + 2 * wood;
export const LOST = 6;

export type Act = { do: 'go'; to: number } | { do: 'search' | 'feed' | 'candle' | 'kettle' | 'wait' };
/** Something warm. kind: stove, candle, kettle, you. */
export interface Warm { kind: 'stove' | 'candle' | 'kettle' | 'you'; room: number; heat: number; id: number }
export interface Ghost { room: number; goal: number; warm: Warm | null; sits: boolean; from: number }
export type Note = { kind: 'took' | 'out' | 'candleOut' | 'boiled' | 'touch' | 'brush' | 'dawn' | 'home' | 'turn' | 'sit'; room: number };

export class Night {
  readonly w: number; readonly h: number; readonly rooms: number; readonly stairs: boolean[]; readonly broken: boolean[]; readonly stove: number[]; readonly take: number[]; readonly dist: Uint8Array;
  you: number; body = FULL; step = 0; candles: number; wood: number; lit: { room: number; left: number; id: number }[] = []; kettle: { room: number; heat: number; held: boolean } | null; ghosts: Ghost[] = []; over: 0 | 1 | -1 = 0; why: '' | 'cold' | 'dawn' = ''; got = 0; notes: Note[] = []; touched = 0; readonly total: number; private no = 1;
  /** `take[r]` = steps of searching still needed; `stove[r]` = steps of fire, -1 where there is none. */
  constructor(readonly plan: Plan, readonly kit: Kit, dark = false) {
    const cells = plan.floors.map((f) => f.split(' ')); this.h = cells.length; this.w = cells[0].length; const all = cells.flat(); this.rooms = all.length; this.stairs = all.map((c) => c.includes('S')); this.broken = all.map((c) => c.includes('B')); this.stove = all.map((c) => (c.includes('F') ? 0 : -1)); this.take = all.map((c) => (c.includes('T') ? SEARCH : 0)); this.total = this.take.filter(Boolean).length;
    this.dist = new Uint8Array(this.rooms * this.rooms).fill(99); for (let s = 0; s < this.rooms; s++) { const q = [s]; this.dist[s * this.rooms + s] = 0; for (const a of q) for (const b of this.next(a)) if (this.dist[s * this.rooms + b] === 99) { this.dist[s * this.rooms + b] = this.dist[s * this.rooms + a] + 1; q.push(b); } }
    this.you = this.hall; this.candles = plan.candles + kit.candle + kit.spareCandle; this.wood = dark ? 0 : plan.wood + kit.wood + kit.spareWood; this.kettle = plan.kettle ? { room: this.hall, heat: 8, held: false } : null;
    const near = this.stove.map((v, i) => (v < 0 ? 99 : this.far(this.hall, i))), n = near.indexOf(Math.min(...near)); if (!dark) this.stove[n] = 5; this.ghosts.push({ room: this.w - 1, goal: -1, warm: null, sits: false, from: this.w - 1 }); if (plan.two) this.ghosts.push({ room: 0, goal: -1, warm: null, sits: false, from: 0 }); this.look();
  }
  get hall(): number { return this.rooms - this.w; }
  far(a: number, b: number): number { return this.dist[a * this.rooms + b]; }
  next(r: number): number[] { const o: number[] = [], x = r % this.w; if (x > 0) o.push(r - 1); if (x < this.w - 1) o.push(r + 1); if (this.stairs[r]) { if (r >= this.w && this.stairs[r - this.w]) o.push(r - this.w); if (r + this.w < this.rooms && this.stairs[r + this.w]) o.push(r + this.w); } return o; }
  /** The next room on the shortest way; stairs are chosen by the same rule for everybody. */
  toward(a: number, b: number): number { if (a === b) return a; let best = a, d = 99; for (const n of this.next(a)) if (this.far(n, b) < d) { d = this.far(n, b); best = n; } return best; }
  get skin(): number { return 36 - 3 * this.kit.coat - (this.body < 50 ? (50 - this.body) * 0.24 : 0); }
  warm(): Warm[] { const o: Warm[] = [{ kind: 'you', room: this.you, heat: this.skin, id: 0 }]; for (let i = 0; i < this.rooms; i++) if (this.stove[i] > 0) o.push({ kind: 'stove', room: i, heat: 180 + (i % this.w) * 2, id: 100 + i }); for (const c of this.lit) o.push({ kind: 'candle', room: c.room, heat: 60, id: c.id }); if (this.kettle && this.kettle.heat > 12) o.push({ kind: 'kettle', room: this.kettle.held ? this.you : this.kettle.room, heat: this.kettle.heat, id: 99 }); return o; }
  /** Everyone decides where to go: the first to the warmest, the second to the second warmest. */
  look(): void {
    const all = this.warm(); this.ghosts.forEach((g, i) => { const by = all.slice().sort((a, b) => (Math.abs(a.heat - b.heat) < 1 ? this.far(g.room, a.room) - this.far(g.room, b.room) : b.heat - a.heat)); let t = by[Math.min(i, by.length - 1)]; const old = by.find((q) => q.id === g.warm?.id); if (!i && old && t.heat - old.heat < 1) t = old; if (g.warm && g.warm.id !== t.id) this.notes.push({ kind: 'turn', room: g.room }); g.warm = t; g.goal = t.room; });
  }
  can(a: Act): boolean { switch (a.do) { case 'go': return this.next(this.you).includes(a.to); case 'search': return this.take[this.you] > 0; case 'feed': return this.wood > 0 && this.stove[this.you] >= 0 && this.stove[this.you] < 10; case 'candle': return this.candles > 0; case 'kettle': return !!this.kettle && (this.kettle.held || this.kettle.room === this.you); default: return true; } }
  act(a: Act): boolean {
    if (this.over || !this.can(a)) return false; const was = this.you, { kettle: k } = this; this.step++;
    if (a.do === 'go') this.you = a.to; else if (a.do === 'search') { if (!--this.take[this.you]) { this.got++; this.notes.push({ kind: 'took', room: this.you }); } } else if (a.do === 'feed') { this.wood--; this.stove[this.you] += LOG; } else if (a.do === 'candle') { this.candles--; this.lit.push({ room: this.you, left: CANDLE, id: 200 + this.no++ }); } else if (a.do === 'kettle' && k) { k.held = !k.held; k.room = this.you; } if (k?.held) k.room = this.you;
    this.look(); const moves = Math.floor(this.step * this.plan.pace + 1e-6) > Math.floor((this.step - 1) * this.plan.pace + 1e-6);
    for (const g of this.ghosts) { g.from = g.room; if (moves && g.room !== g.goal) { g.room = this.toward(g.room, g.goal); if (g.room === was && g.from === this.you && was !== this.you) this.notes.push({ kind: 'brush', room: this.you }); } const s = g.room === g.goal && g.warm?.kind !== 'you'; if (s && !g.sits) this.notes.push({ kind: 'sit', room: g.room }); g.sits = s; }
    const eats = (id: number): number => this.ghosts.filter((g) => g.sits && g.warm!.id === id).length;
    for (let i = 0; i < this.rooms; i++) if (this.stove[i] > 0) { this.stove[i] = Math.max(0, this.stove[i] - 1 - 2 * eats(100 + i)); if (!this.stove[i]) this.notes.push({ kind: 'out', room: i }); }
    for (const c of this.lit) c.left -= 1 + 2 * eats(c.id); for (const c of this.lit) if (c.left <= 0) this.notes.push({ kind: 'candleOut', room: c.room }); this.lit = this.lit.filter((c) => c.left > 0);
    if (k) { if (this.stove[k.room] > 0) { if (k.heat < BOILED) this.notes.push({ kind: 'boiled', room: k.room }); k.heat = BOILED; } else k.heat *= (this.kit.sleeve ? 0.965 : 0.94) * (this.broken[k.room] ? 0.9 : 1) * 0.85 ** eats(99); }
    const near = this.ghosts.filter((g) => g.room === this.you).length; if (this.stove[this.you] > 0) this.body += 9; else this.body -= (this.broken[this.you] ? 3.2 : 1.3) * 0.88 ** this.kit.coat; if (near) { this.body -= 22 * near; this.touched += near; this.notes.push({ kind: 'touch', room: this.you }); } this.body = Math.min(FULL, this.body); this.look();
    if (this.body <= 0) { this.body = 0; this.over = -1; this.why = 'cold'; } else if (this.got === this.total && this.you === this.hall) { this.over = 1; this.notes.push({ kind: 'home', room: this.you }); } else if (this.step >= this.plan.steps) { this.over = -1; this.why = 'dawn'; this.notes.push({ kind: 'dawn', room: this.you }); } return true;
  }
  copy(): Night { const n = Object.create(Night.prototype) as Night; Object.assign(n, this); const m = n as unknown as { stove: number[]; take: number[] }; m.stove = this.stove.slice(); m.take = this.take.slice(); n.lit = this.lit.map((c) => ({ ...c })); n.kettle = this.kettle && { ...this.kettle }; n.ghosts = this.ghosts.map((g) => ({ ...g })); n.notes = []; return n; }
}

/** The plan of a week: rooms put together by number; only numbers that the test players could finish are used (weeks.ts). */
export function weekly(seed: number): Plan {
  let s = (seed * 2654435761) >>> 0; const r = (n: number): number => { s = (Math.imul(s ^ (s >>> 15), 2246822519) + 1013904223) >>> 0; return s % n; }, h = 2 + r(2), w = h === 2 ? 5 : 4 + r(2), a = Array.from({ length: h }, () => Array(w).fill('') as string[]); for (let f = 0; f < h; f++) { a[f][0] += 'S'; if (h === 2 || r(3)) a[f][w - 1] += 'S'; } const pick = (c: string, n: number, ok: (f: number, x: number) => boolean): void => { for (let i = 0, t = 0; i < n && t < 90; t++) { const f = r(h), x = r(w); if (!a[f][x].includes(c) && ok(f, x)) { a[f][x] += c; i++; } } };
  a[h - 1][1 + r(w - 2)] += 'F'; pick('F', 1, (f) => f < h - 1); const takes = 3 + r(h); pick('T', takes, (f, x) => !(f === h - 1 && x === 0)); pick('B', r(3), (f, x) => !a[f][x].includes('F') && !(f === h - 1 && x === 0)); const pace = [0.5, 2 / 3, 2 / 3, 1][r(4)]; return { id: 'week', floors: a.map((q) => q.map((c) => c || '.').join(' ')), steps: 24 + takes * 6 + h * 3, candles: 3, wood: 4, pace, two: false, kettle: true };
}
/** Everyone plays the week with the same things. */
export const WEEKKIT: Kit = { coat: 1, candle: 1, sleeve: 1, wood: 1, spareCandle: 0, spareWood: 0 };

/** A test player: thinks of `many` ways with `deep` intentions and takes the best one's first step. `blind` = how wrongly it judges. */
export function think(n: Night, many: number, deep: number, blind: number, rnd: () => number): Act {
  let best: Act = { do: 'wait' }, top = -1e9; const things = (m: Night): number[] => m.take.map((v, i) => (v ? i : -1)).filter((i) => i >= 0);
  for (let k = 0; k < many; k++) {
    const m = n.copy(); let first: Act | null = null; const run = (a: Act): boolean => { if (!m.act(a)) return false; first ??= a; return !m.over; }, go = (to: number): boolean => { while (m.you !== to) if (!run({ do: 'go', to: m.toward(m.you, to) })) return false; return true; };
    for (let d = 0; d < deep && !m.over; d++) { const q = rnd(), t = things(m); if (q < 0.5) { if (!t.length) { go(m.hall); continue; } const by = t.sort((a, b) => m.far(m.you, a) - m.far(m.you, b)), to = by[Math.min(by.length - 1, Math.floor(rnd() * rnd() * 3))]; if (go(to)) while (m.take[to] && run({ do: 'search' })) void 0; } else if (q < 0.65) { const st = m.stove.map((v, i) => (v >= 0 ? i : -1)).filter((i) => i >= 0), to = st[Math.floor(rnd() * st.length)]; if (go(to)) run({ do: 'feed' }); } else if (q < 0.78) run({ do: 'candle' }); else if (q < 0.88) { if (m.kettle) { if (!m.kettle.held && !go(m.kettle.room)) continue; run({ do: 'kettle' }); } } else if (q < 0.95) go(m.next(m.you)[Math.floor(rnd() * m.next(m.you).length)]); else run({ do: 'wait' }); }
    if (!first) continue; const t = things(m), left = t.reduce((s, i) => s + m.take[i], 0), way = t.length ? Math.max(...t.map((i) => m.far(m.you, i) + m.far(i, m.hall))) : m.far(m.you, m.hall), slack = m.plan.steps - m.step - left - way, near = Math.min(...m.ghosts.map((g) => m.far(g.room, m.you)));
    const v = (m.over > 0 ? 400 + m.body : m.over < 0 ? -500 : 0) - left * 14 - way * 3 + m.body * 1.1 + Math.min(6, slack) * 6 + (m.over ? 0 : Math.min(3, near) * 5 + m.candles * 5 + m.wood * 4) + (rnd() - 0.5) * blind; if (v > top) { top = v; best = first; }
  }
  return best;
}
