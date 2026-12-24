// The rules of the shop, without any drawing. A box is written from the outside in: 'r4b2' is a red four with a blue two in it.

export interface Ask { want: string; then: string[] }
export interface Level { slots: number; shelf: string[]; asks: Ask[]; steps: number; seals: number }

export const COLORS = 'rbyg';
/** How many boxes a stack is made of. */
export const depthOf = (box: string): number => box.length / 2;
export const layers = (box: string): string[] => box.match(/../g) ?? [];
/** The whole stack `a` goes into `b` when it is smaller than the innermost box of `b`. */
export const fits = (a: string, b: string): boolean => Number(a[1]) < Number(b[b.length - 1]);

export interface Shop { shelf: (string | null)[]; at: number }
export type Move = { kind: 'pack'; from: number; to: number } | { kind: 'split'; from: number; depth: number } | { kind: 'give'; from: number };

export const begin = (l: Level): Shop => ({ shelf: Array.from({ length: l.slots }, (_v, i) => l.shelf[i] ?? null), at: 0 });
export const done = (l: Level, s: Shop): boolean => s.at >= l.asks.length;
export const free = (s: Shop): number => s.shelf.filter((x) => !x).length;

/** What is in the way of a move, or null when it can be done. */
export function wrong(l: Level, s: Shop, m: Move): 'bad' | 'full' | 'big' | 'other' | 'supply' | null {
  const a = s.shelf[m.from];
  if (!a || done(l, s)) return 'bad';
  if (m.kind === 'pack') { const b = s.shelf[m.to]; return m.from === m.to || !b ? 'bad' : fits(a, b) ? null : 'big'; }
  if (m.kind === 'split') return m.depth < 1 || m.depth >= depthOf(a) ? 'bad' : free(s) ? null : 'full';
  if (a !== l.asks[s.at].want) return 'other';
  return free(s) + 1 < l.asks[s.at].then.length ? 'supply' : null;
}
export function play(l: Level, s: Shop, m: Move): Shop {
  const shelf = s.shelf.slice(), a = shelf[m.from] as string;
  if (m.kind === 'pack') { shelf[m.to] = (shelf[m.to] as string) + a; shelf[m.from] = null; return { shelf: shelf, at: s.at }; }
  if (m.kind === 'split') { shelf[m.from] = a.slice(0, m.depth * 2); shelf[shelf.indexOf(null)] = a.slice(m.depth * 2); return { shelf: shelf, at: s.at }; }
  shelf[m.from] = null;
  for (const b of l.asks[s.at].then) shelf[shelf.indexOf(null)] = b;
  return { shelf: shelf, at: s.at + 1 };
}
export function moves(l: Level, s: Shop): Move[] {
  const all: Move[] = [];
  s.shelf.forEach((a, i) => {
    if (!a) return;
    all.push({ kind: 'give', from: i });
    s.shelf.forEach((_b, j) => all.push({ kind: 'pack', from: i, to: j }));
    for (let d = 1; d < depthOf(a); d++) all.push({ kind: 'split', from: i, depth: d });
  });
  return all.filter((m) => !wrong(l, s, m));
}

const name = (s: Shop): string => s.at + ':' + s.shelf.filter((x) => x).sort().join(',');
export interface Answer { steps: number; seals: number; first: Move | null }
/** The way to the end that tears the fewest seals and among those takes the fewest steps (`seal` 0: only the fewest steps); null when there is none. */
export function solve(l: Level, from: Shop, seal = 1000, limit = 40000): Answer | null {
  // Costs are small whole numbers: one list of shops for each.
  const best = new Map<string, number>([[name(from), 0]]);
  const queue = new Map<number, { s: Shop; first: Move | null }[]>([[0, [{ s: from, first: null }]]]);
  let seen = 0;
  while (queue.size) {
    let cost = Infinity;
    for (const k of queue.keys()) if (k < cost) cost = k;
    const now = queue.get(cost) ?? [];
    queue.delete(cost);
    for (const { s, first } of now) {
      if ((best.get(name(s)) ?? 0) < cost) continue;
      if (done(l, s)) return { steps: seal ? cost % seal : cost, seals: seal ? Math.floor(cost / seal) : 0, first: first };
      if (++seen > limit) return null;
      for (const m of moves(l, s)) {
        const next = play(l, s, m), c = cost + 1 + (m.kind === 'split' ? seal : 0), id = name(next);
        if ((best.get(id) ?? Infinity) <= c) continue;
        best.set(id, c);
        const row = queue.get(c), it = { s: next, first: first ?? m };
        if (row) row.push(it); else queue.set(c, [it]);
      }
    }
  }
  return null;
}

// ───────── A shop for every day ─────────

/** A shop out of a number: always solvable, 14 to 20 steps, on every second day with a seal that must be torn, the same for everybody on that day. */
export function daily(seed: number): Level {
  let n = seed * 7919 + 17;
  const next = (k: number): number => { n = Math.imul(n ^ (n >>> 15), 2246822519) + 374761393 | 0; return ((n ^ (n >>> 13)) >>> 0) % k; };
  for (let go = 0; ; go++) {
    const slots = go % 2 ? 4 : 5, colors = 2 + next(3), sizes = 4 + next(2), one = (max = sizes): string => COLORS[next(colors)] + (1 + next(max));
    // The wishes first, then their parts come in a little before they are needed.
    const wants: string[] = [];
    for (let i = 0; i < 5; i++) { let w = COLORS[next(colors)] + (sizes - next(2)); while (Number(w[w.length - 1]) > 1 && layers(w).length < (slots === 5 ? 4 : 3) && next(10) < 8) w += one(Number(w[w.length - 1]) - 1); wants.push(w); }
    const parts = wants.flatMap((w, i) => layers(w).map((p) => ({ p: p, at: i }))), shelf: string[] = [], then: string[][] = wants.map(() => []);
    let ok = true;
    for (let i = 0; i < parts.length; i++) if (next(4) === 0 && i + 2 < parts.length) { const t = parts[i]; parts[i] = parts[i + 2]; parts[i + 2] = t; }
    parts.forEach((x, i) => { if (i < slots) shelf.push(x.p); else { const at = Math.min(3, Math.floor((i - slots) / ((parts.length - slots) / 4))); then[at].push(x.p); } });
    if (then.some((t) => t.length > slots - 1)) ok = false;
    if (!ok || shelf.length < slots) continue;
    const l: Level = { slots: slots, shelf: shelf, asks: wants.map((w, i) => ({ want: w, then: then[i] })), steps: 0, seals: 0 }, a = solve(l, begin(l), 1000, 1500);
    if (!a || a.steps < 14 || a.steps > 20 || (seed % 2 === 0 && !a.seals && go < 900)) continue;
    l.steps = a.steps; l.seals = a.seals;
    return l;
  }
}

// ───────── A shop as a line of letters, for friends ─────────

const LETTERS = 'abcdefghijkmnopqrstuvwxyz23456789';
export function encode(l: Level): string {
  const box = (b: string): string => layers(b).map((p) => LETTERS[COLORS.indexOf(p[0]) * 5 + Number(p[1]) - 1]).join('');
  const body = l.slots + l.shelf.map(box).join('-') + '.' + l.asks.map((a) => box(a.want) + (a.then.length ? '-' + a.then.map(box).join('-') : '')).join('.');
  return body + LETTERS[check(body)];
}
const check = (t: string): number => { let v = 7; for (const c of t) v = (v * 31 + c.charCodeAt(0)) % 33; return v; };
/** Reads a line of letters; null when something in it is wrong or nobody could finish the shop. */
export function decode(text: string): Level | null {
  const t = text.trim().toLowerCase().replace(/\s/g, ''), body = t.slice(0, -1);
  if (!/^[345][a-z.-]+[a-z2-9]$/.test(t) || LETTERS[check(body)] !== t[t.length - 1]) return null;
  let good = true;
  const box = (s: string): string => {
    const b = [...s].map((c) => { const i = LETTERS.indexOf(c); if (i < 0 || i >= 20) { good = false; return 'r1'; } return COLORS[Math.floor(i / 5)] + (i % 5 + 1); });
    if (!b.length || b.some((x, i) => i > 0 && Number(x[1]) >= Number(b[i - 1][1]))) good = false;
    return b.join('');
  };
  const [shelf, ...asks] = body.slice(1).split('.'), l: Level = { slots: Number(body[0]), shelf: shelf.split('-').map(box), asks: asks.map((a) => { const [want, ...then] = a.split('-'); return { want: box(want), then: then.map(box) }; }), steps: 0, seals: 0 };
  if (!good || l.shelf.length > l.slots || !l.asks.length || l.asks.length > 6) return null;
  const a = solve(l, begin(l));
  if (!a) return null;
  l.steps = a.steps; l.seals = a.seals;
  return l;
}
