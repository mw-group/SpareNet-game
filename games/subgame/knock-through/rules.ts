// The inn as numbers: rooms, walls, who comes in which month, what is paid, what the ledger wants. No pictures here.

export type View = 'sea' | 'stove' | 'bath';
export const VIEWS: View[] = ['sea', 'stove', 'bath'];
/** `stair`: nothing can be knocked through between this column and the one before it (0: no stairs). */
export interface House { rows: number; cols: number; stair: number; goals: number[] }
export const HOUSES: House[] = [
  { rows: 4, cols: 6, stair: 0, goals: [480, 1200, 2520, 4100, 5600, 6950, 8450, 10000, 11050, 12400, 13900, 15000] },
  { rows: 3, cols: 8, stair: 4, goals: [490, 1250, 2600, 4200, 5600, 6900, 8500, 10150, 11200, 12500, 14150, 15150] },
];
/** What a night costs, by the rooms asked for. */
export const PAY = [0, 5, 11, 18, 26, 35, 45];
export const KNOCK = 2, WALL = 8, MOST = 6, DAYS = 20, PURSE = 30, FULL_YEAR = 17500;
/** Share of parties asking for 1 to 6 rooms, parties a day, share of those who name a view. */
export interface Month { mix: number[]; per: number; views: number }
export const MONTHS: Month[] = [
  { mix: [0.7, 0.3], per: 2, views: 0 }, { mix: [0.8, 0.2], per: 3, views: 0 }, { mix: [0.3, 0.35, 0.35], per: 3, views: 0.2 }, { mix: [0.35, 0.35, 0.3], per: 4, views: 0.2 },
  { mix: [0.2, 0.2, 0.2, 0.4], per: 3, views: 0.25 }, { mix: [0.7, 0.3], per: 3, views: 0.35 }, { mix: [0.1, 0.25, 0.3, 0.35], per: 3, views: 0.4 }, { mix: [0.1, 0.2, 0.2, 0.2, 0.3], per: 3, views: 0.35 },
  { mix: [0.75, 0.25], per: 4, views: 0.35 }, { mix: [0.25, 0.35, 0.25, 0.15], per: 4, views: 0.4 }, { mix: [0.15, 0.2, 0.15, 0.1, 0.1, 0.3], per: 3, views: 0.4 }, { mix: [0.45, 0.3, 0.15, 0.1], per: 5, views: 0.4 },
];
/** Eight who come back. They take the place of an ordinary party of their size, so a month never holds more or less than it says. */
export interface Regular { n: number; view: View | ''; no: View | ''; months: [number, number][] }
export const REGULARS: Regular[] = [
  { n: 1, view: 'stove', no: '', months: [[0, 1], [1, 1], [5, 1], [8, 1], [11, 1]] }, { n: 3, view: '', no: '', months: [[2, 2], [3, 1], [6, 1], [9, 1]] }, { n: 2, view: 'sea', no: '', months: [[3, 1], [6, 1], [9, 2], [11, 1]] }, { n: 4, view: '', no: '', months: [[4, 2], [6, 1], [7, 1], [9, 1]] },
  { n: 5, view: 'bath', no: '', months: [[7, 3], [10, 2]] }, { n: 6, view: '', no: '', months: [[10, 5]] }, { n: 1, view: '', no: 'sea', months: [[1, 1], [2, 1], [5, 1], [8, 2], [10, 1]] }, { n: 2, view: '', no: '', months: [] },
];
export const LADY = 7, LADY_DAY = 15, LADY_MONTH = 11, GIFT = 3;
export interface Guest { n: number; view: View | ''; days: number; who: number; look: number }

// ───────── chance, always the same for the same seed ─────────
export function dice(seed: number): () => number { let s = (Math.imul(seed, 2654435761) ^ 0x5bd1e995) >>> 0; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function mix<T>(a: T[], r: () => number): T[] { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
/** A month is dealt like cards: always the same sizes, views and nights, only their order changes. `real`: which month of the year it is, for those who come back. */
export function deal(m: Month, seed: number, real: number): Guest[][] {
  const r = dice(seed), T = m.per * DAYS, count = m.mix.map((x) => Math.floor(x * T + 1e-6)); let rest = T - count.reduce((a, b) => a + b, 0); for (let i = 0; rest > 0; i = (i + 1) % m.mix.length) if (m.mix[i]) { count[i]++; rest--; }
  const all: Guest[] = []; count.forEach((c, i) => { const from = Math.floor(r() * 4); for (let k = 0; k < c; k++) all.push({ n: i + 1, view: '', days: 1 + ((from + k) % 4), who: -1, look: Math.floor(r() * 100) }); });
  const named = mix(all.slice(), r).slice(0, Math.round(m.views * T)); named.forEach((g, i) => { g.view = VIEWS[i % 3]; }); mix(all, r);
  const days: Guest[][] = Array.from({ length: DAYS }, (_, d) => all.slice(d * m.per, (d + 1) * m.per));
  REGULARS.forEach((q, who) => { const times = q.months.find((x) => x[0] === real)?.[1] ?? 0; for (let k = 0; k < times; k++) { const lo = Math.floor((k * DAYS) / times), hi = Math.floor(((k + 1) * DAYS) / times), pick = mix(days.slice(lo, hi).flat().filter((g) => g.n === q.n && g.who < 0), r)[0] ?? mix(all.filter((g) => g.n === q.n && g.who < 0), r)[0]; if (pick) { pick.who = who; pick.view = q.view; } } });
  if (real === LADY_MONTH) { const day = days[LADY_DAY]; let i = day.findIndex((g) => g.n === 2 && g.who < 0); if (i < 0) { const from = days.find((x) => x.some((g) => g.n === 2 && g.who < 0))!, j = from.findIndex((g) => g.n === 2 && g.who < 0); i = day.findIndex((g) => g.who < 0); [from[j], day[i]] = [day[i], from[j]]; } day[i] = { n: 2, view: '', days: 1, who: LADY, look: 0 }; }
  return days;
}

// ───────── rooms and walls ─────────
export const has = (h: House, i: number, v: View): boolean => { const r = Math.floor(i / h.cols), c = i % h.cols; return v === 'sea' ? c >= h.cols - 2 : v === 'bath' ? r === 0 : (r + c) % 3 === 0 && c < h.cols - 2; };
/** Whether a wall (or a floor) lies between two rooms that a hammer could take. */
export function side(h: House, a: number, b: number): boolean { const lo = Math.min(a, b), hi = Math.max(a, b), c = hi % h.cols; return hi - lo === h.cols || (hi - lo === 1 && c !== 0 && (!h.stair || c !== h.stair)); }
export const near = (h: House, i: number): number[] => [i - 1, i + 1, i - h.cols, i + h.cols].filter((j) => j >= 0 && j < h.rows * h.cols && side(h, i, j));
export const wallOf = (a: number, b: number): number => Math.min(a, b) * 100 + Math.max(a, b);
/** `gaps`: walls that are down. `fresh`: those of today that nobody has slept behind yet. `busy`: nights left, 1 without a guest means being built. */
export interface Rooms { gaps: number[]; fresh: number[]; busy: number[]; guest: (Guest | null)[] }
export const empty = (h: House): Rooms => ({ gaps: [], fresh: [], busy: Array(h.rows * h.cols).fill(0) as number[], guest: Array(h.rows * h.cols).fill(null) as null[] });
export const copy = (s: Rooms): Rooms => ({ gaps: s.gaps.slice(), fresh: s.fresh.slice(), busy: s.busy.slice(), guest: s.guest.map((g) => (g ? { ...g } : null)) });
export function suite(s: Rooms, i: number): number[] { const out = [i]; for (let k = 0; k < out.length; k++) for (const g of s.gaps) { const a = Math.floor(g / 100), b = g % 100, j = a === out[k] ? b : b === out[k] ? a : -1; if (j >= 0 && !out.includes(j)) out.push(j); } return out.sort((a, b) => a - b); }
export function suites(h: House, s: Rooms): number[][] { const seen = new Set<number>(), out: number[][] = []; for (let i = 0; i < h.rows * h.cols; i++) if (!seen.has(i)) { const q = suite(s, i); q.forEach((j) => seen.add(j)); out.push(q); } return out; }
export const gapsOf = (s: Rooms, q: number[]): number[] => s.gaps.filter((g) => q.includes(Math.floor(g / 100)));

export type No = '' | 'busy' | 'small' | 'big' | 'view';
export function fits(h: House, s: Rooms, g: Guest, i: number): No { const q = suite(s, i); if (s.busy[i]) return 'busy'; if (q.length < g.n) return 'small'; if (q.length > g.n + 1) return 'big'; return g.view && !q.some((j) => has(h, j, g.view as View)) ? 'view' : ''; }
/** Moves a party in; returns what it pays, all nights at once. */
export function enter(s: Rooms, g: Guest, i: number): number { const q = suite(s, i); s.fresh = s.fresh.filter((w) => !q.includes(Math.floor(w / 100))); for (const j of q) { s.busy[j] = g.days; s.guest[j] = g; } return PAY[g.n] * g.days; }
export type Stop = '' | 'busy' | 'same' | 'most' | 'none';
export function canKnock(h: House, s: Rooms, a: number, b: number): Stop { if (!side(h, a, b)) return 'none'; if (s.busy[a] || s.busy[b]) return 'busy'; const q = suite(s, a); if (q.includes(b)) return 'same'; return q.length + suite(s, b).length > MOST ? 'most' : ''; }
export function knock(s: Rooms, a: number, b: number): void { s.gaps.push(wallOf(a, b)); s.fresh.push(wallOf(a, b)); }
/** What it costs to put walls back: one alone with the mason's help, otherwise the whole suite, which then stays shut for the night. Fresh ones are undone for what they cost. */
export function wallCost(s: Rooms, a: number, b: number, mason: boolean): number { const w = wallOf(a, b); return s.fresh.includes(w) ? -KNOCK : mason ? WALL : gapsOf(s, suite(s, a)).length * WALL; }
export function putBack(s: Rooms, a: number, b: number, mason: boolean): void { const w = wallOf(a, b), q = suite(s, a); if (s.fresh.includes(w) || mason) { s.gaps = s.gaps.filter((g) => g !== w); s.fresh = s.fresh.filter((g) => g !== w); return; } const down = gapsOf(s, q); s.gaps = s.gaps.filter((g) => !down.includes(g)); s.fresh = s.fresh.filter((g) => !down.includes(g)); for (const j of q) { s.busy[j] = 1; s.guest[j] = null; } }
export function morning(s: Rooms): void { s.fresh = []; s.busy = s.busy.map((b) => Math.max(0, b - 1)); s.guest = s.guest.map((g, i) => (s.busy[i] ? g : null)); }
/** The lady of December also takes two single rooms side by side, with the wall between them standing. */
export function twoRooms(h: House, s: Rooms, i: number): number { if (s.busy[i] || suite(s, i).length !== 1) return -1; return near(h, i).find((j) => Math.abs(i - j) === 1 && !s.busy[j] && suite(s, j).length === 1) ?? -1; }

// ───────── what can be bought ─────────
export type Thing = 'lantern' | 'calendar' | 'mason' | 'board' | 'second';
export const THINGS: { id: Thing; cost: number }[] = [{ id: 'lantern', cost: 600 }, { id: 'calendar', cost: 900 }, { id: 'mason', cost: 1400 }, { id: 'board', cost: 2000 }, { id: 'second', cost: 3600 }];

// ───────── somebody who runs the inn by simple habits: for the check, and for the goals of a year one writes oneself ─────────
export interface Habit { see: number; plan: boolean; mason: boolean; tidy: boolean; sort: boolean; most: number; second: number }
export const GOOD: Habit = { see: 1, plan: true, mason: false, tidy: true, sort: true, most: 6, second: 1 }, PLAIN: Habit = { ...GOOD, plan: false }, NEW: Habit = { ...PLAIN, see: 0.8, tidy: false };
export function grown(h: House, s: Rooms, g: Guest, tidy: boolean, r: () => number): number[] | null {
  const free = suites(h, s).filter((q) => !s.busy[q[0]] && q.length <= g.n), home = new Map<number, number[]>(); for (const q of free) for (const i of q) home.set(i, q); let best: number[] | null = null, low = 1e9; const seen = new Set<string>();
  const step = (q: number[], parts: number): void => {
    const key = q.slice().sort((a, b) => a - b).join(); if (seen.has(key)) return; seen.add(key);
    if (q.length === g.n) { if (g.view && !q.some((i) => has(h, i, g.view as View))) return; let v = parts + (g.view ? 0 : 0.3 * VIEWS.filter((k) => q.some((i) => has(h, i, k))).length); if (tidy) { for (const [i, o] of home) if (o.length === 1 && !q.includes(i) && near(h, i).every((j) => q.includes(j) || (home.get(j)?.length ?? 2) > 1)) v += 1.2; } else v += r() * 3; if (v < low) { low = v; best = q; } return; }
    const next = new Set<number[]>(); for (const i of q) for (const j of near(h, i)) { const o = home.get(j); if (o && !q.includes(j)) next.add(o); } for (const o of next) if (q.length + o.length <= g.n) step([...q, ...o], parts + 1);
  };
  for (const q of free) if (q.length < g.n) step(q, 1); return best;
}
/** Knocks until the rooms of `q` are one suite; returns how many walls fell. */
export function open(h: House, s: Rooms, q: number[]): number { let n = 0; for (let again = true; again;) { again = false; for (const a of q) for (const b of near(h, a)) if (q.includes(b) && !suite(s, a).includes(b)) { knock(s, a, b); n++; again = true; } } return n; }
export interface Report { got: number; gone: number; walls: number; built: number; empty: number; kept: number[] }
export function runMonth(h: House, s: Rooms, m: Month, days: Guest[][], p: Habit, r: () => number): Report {
  const out: Report = { got: 0, gone: 0, walls: 0, built: 0, empty: 0, kept: [] };
  if (p.plan) for (const q of suites(h, s).filter((x) => !s.busy[x[0]] && x.length > 1).sort((a, b) => b.length - a.length)) {
    const n = q.length, need = ((m.mix[n - 1] ?? 0) + (m.mix[n - 2] ?? 0) * 0.3) * m.per * 2.5; if (suites(h, s).filter((x) => x.length === n).length <= need + 0.3) continue; const cost = gapsOf(s, q).length; out.built += cost; out.got -= cost * WALL; for (const g of gapsOf(s, q)) s.gaps = s.gaps.filter((x) => x !== g); if (!p.mason) for (const j of q) s.busy[j] = 1;
  }
  for (const day of days) {
    morning(s); const come = p.sort ? day.slice().sort((a, b) => PAY[b.n] * b.days / b.n - PAY[a.n] * a.days / a.n) : day;
    for (const g of come) {
      const free = suites(h, s).filter((q) => !s.busy[q[0]]), ok = free.filter((q) => q.length === g.n && !fits(h, s, g, q[0])), rich = (q: number[]): number => VIEWS.filter((v) => q.some((i) => has(h, i, v))).length; let to: number[] | null = null;
      if (ok.length && r() < p.see) to = ok.sort((a, b) => rich(a) - rich(b))[0]; if (!to && g.n > 1 && g.n <= p.most) { to = grown(h, s, g, p.tidy, r); if (to) { const k = open(h, s, to); out.walls += k; out.got -= k * KNOCK; } }
      if (!to) to = free.filter((q) => q.length === g.n + 1 && !fits(h, s, g, q[0]))[0] ?? null; if (!to) { out.gone++; continue; } if (g.who >= 0 && !(REGULARS[g.who].no && to.some((i) => has(h, i, REGULARS[g.who].no as View)))) out.kept.push(g.who); out.got += enter(s, g, to[0]);
    }
    out.empty += s.busy.filter((b) => !b).length / DAYS;
  }
  return out;
}
/** The goals of a year somebody wrote: what a simple innkeeper reaches, with a little air. `kinds`: which month's guests come in each of the twelve. */
export function goalsFor(h: House, kinds: number[], seed: number): number[] { const sum = Array(12).fill(0) as number[]; for (let i = 0; i < 6; i++) { const s = empty(h); let got = 0; kinds.forEach((k, m) => { got += runMonth(h, s, MONTHS[k], deal(MONTHS[k], seed + i * 50 + m, -1), PLAIN, dice(seed + i * 50 + m + 7)).got; sum[m] += got / 6; }); } return sum.map((x) => Math.round((x * 0.9) / 10) * 10); }
