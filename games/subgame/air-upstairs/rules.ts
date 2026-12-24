// Air climbs, water falls. Nothing here knows about the screen.
// A ship is rows of rooms; row 0 is on top. A room holds 12 shares of air; from 3 on one can breathe. Air is never lost.

export const FULL = 12, BREATH = 3, LUNGS = 3, PAIL = 3;
/** A way between two neighbouring rooms; the smaller number first. `door` can be opened and closed, everything else is always open. */
export interface Way { a: number; b: number; door: number }
export interface Ship { rows: number; cols: number; air: number[]; start: number; thing: number; exit: number; ways: Way[]; doors: number; pail: boolean; least: number; star: number }
/** `open` has one bit for each door. */
export interface State { air: number[]; open: number; at: number; breath: number; pail: boolean; got: boolean }
export type Act = { kind: 'walk'; to: number } | { kind: 'door'; door: number } | { kind: 'scoop' } | { kind: 'pour' };

export const begin = (s: Ship): State => { const st: State = { air: s.air.slice(), open: 0, at: s.start, breath: LUNGS, pail: false, got: false }; flow(s, st.air, 0); st.got = s.start === s.thing; return st; };
export const isOpen = (w: Way, open: number): boolean => w.door < 0 || !!(open >> w.door & 1);

/** Rooms of one row that are joined, from the left. */
export function halls(s: Ship, open: number): number[][] {
  const out: number[][] = [];
  for (let r = 0; r < s.rows; r++) for (let c = 0; c < s.cols; c++) {
    const i = r * s.cols + c, joined = c > 0 && s.ways.some((w) => w.a === i - 1 && w.b === i && isOpen(w, open));
    if (joined) out[out.length - 1].push(i); else out.push([i]);
  }
  return out;
}
/** Lets the air go where it wants to go. Returns the moves from hall to hall, for showing them. */
export interface Rise { from: number; to: number; amount: number }
export function flow(s: Ship, air: number[], open: number): Rise[] {
  const all = halls(s, open), of: number[] = [], sum = all.map((h) => h.reduce((n, i) => n + air[i], 0)), moves: Rise[] = [];
  all.forEach((h, k) => h.forEach((i) => { of[i] = k; }));
  for (let changed = true; changed;) {
    changed = false;
    for (let r = s.rows - 1; r > 0; r--) all.forEach((h, k) => {
      if (Math.floor(h[0] / s.cols) !== r) return;
      for (const i of h) {
        const up = i - s.cols;
        if (!sum[k] || !s.ways.some((w) => w.a === up && w.b === i && isOpen(w, open))) continue;
        const go = Math.min(sum[k], all[of[up]].length * FULL - sum[of[up]]);
        if (go > 0) { sum[k] -= go; sum[of[up]] += go; moves.push({ from: i, to: up, amount: go }); changed = true; }
      }
    });
  }
  all.forEach((h, k) => h.forEach((i, j) => { air[i] = Math.floor(sum[k] / h.length) + (j < sum[k] % h.length ? 1 : 0); }));
  return moves;
}

/** What can be tried from here, whether there is breath for it or not. */
export function acts(s: Ship, st: State): Act[] {
  const out: Act[] = [];
  for (const w of s.ways) if (w.a === st.at || w.b === st.at) { if (isOpen(w, st.open)) out.push({ kind: 'walk', to: w.a === st.at ? w.b : w.a }); if (w.door >= 0) out.push({ kind: 'door', door: w.door }); }
  if (s.pail) { if (!st.pail && st.air[st.at] >= 2 * PAIL) out.push({ kind: 'scoop' }); if (st.pail && st.air[st.at] <= FULL - PAIL) out.push({ kind: 'pour' }); }
  return out;
}
/** Does it. The doors move first, then the air, then one breathes. Null when there is no breath for it. */
export function apply(s: Ship, st: State, act: Act): { state: State; moves: Rise[] } | null {
  const n: State = { ...st, air: st.air.slice() };
  let moves: Rise[] = [];
  if (act.kind === 'walk') { n.at = act.to; if (n.at === s.thing) n.got = true; }
  else {
    if (act.kind === 'door') n.open ^= 1 << act.door;
    if (act.kind === 'scoop') { n.air[n.at] -= PAIL; n.pail = true; }
    if (act.kind === 'pour') { n.air[n.at] += PAIL; n.pail = false; }
    moves = flow(s, n.air, n.open);
  }
  if (n.air[n.at] >= BREATH || act.kind === 'pour') n.breath = LUNGS;
  else if (st.breath >= 2) n.breath = st.breath - 1;
  else return null;
  return { state: n, moves: moves };
}
export const won = (s: Ship, st: State): boolean => st.got && st.at === s.exit;
const keyOf = (st: State): string => st.air.map((a) => a.toString(16)).join('') + '|' + st.open + '|' + st.at + '|' + st.breath + (st.pail ? 'p' : '') + (st.got ? 'g' : '');

/** The shortest way out from any state, step by step; null when there is none. */
export function solve(s: Ship, from: State, limit = 400000): { path: Act[]; seen: number } | null {
  const seen = new Map<string, { prev: string; act: Act | null }>(), first = keyOf(from);
  let edge: [string, State][] = [[first, from]];
  seen.set(first, { prev: '', act: null });
  if (won(s, from)) return { path: [], seen: 1 };
  while (edge.length && seen.size < limit) {
    const next: [string, State][] = [];
    for (const [k, st] of edge) for (const act of acts(s, st)) {
      const r = apply(s, st, act);
      if (!r) continue;
      const q = keyOf(r.state);
      if (seen.has(q)) continue;
      seen.set(q, { prev: k, act: act });
      if (won(s, r.state)) { const path: Act[] = []; for (let x = q; seen.get(x)!.act; x = seen.get(x)!.prev) path.unshift(seen.get(x)!.act!); return { path: path, seen: seen.size }; }
      next.push([q, r.state]);
    }
    edge = next;
  }
  return null;
}
