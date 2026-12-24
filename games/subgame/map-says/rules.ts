// How people walk by the map, and what the least ink is. Nothing here knows about the screen.
// The map has 5 x 5 cells, numbered row by row from the upper left corner. Marks: 0 nothing, 1 mountain, 2 river, 3 wood, 4 tower.
// Directions: 0 up, 1 right, 2 down, 3 left. People: 0 courier, 1 caravan, 2 herb gatherer, 3 shy painter, 4 star gazer.

export interface Walker { who: number; at: number; face: number; to: number }
export interface Level { walkers: Walker[]; marks: number[]; stains: number[]; ink: number; ways: number }

/** Quarter turns to the right for [kind of person][mark]. */
export const TURN: number[][] = [
  [0, 1, 3, 0, 0],
  [0, 3, 1, 0, 0],
  [0, 0, 3, 1, 0],
  [0, 0, 0, 2, 1],
  [0, 1, 0, 0, 3],
];
export const LONGEST = 60;

export function step(cell: number, face: number): number {
  const x = cell % 5, y = Math.floor(cell / 5);
  if (face === 0) return y ? cell - 5 : -1;
  if (face === 1) return x < 4 ? cell + 1 : -1;
  if (face === 2) return y < 4 ? cell + 5 : -1;
  return x ? cell - 1 : -1;
}

export interface Walk { cells: number[]; faces: number[]; end: 'home' | 'out' | 'lost' }
/** The whole way: `faces[i]` is where somebody looks after having read the map in `cells[i]`. */
export function walk(w: Walker, marks: number[]): Walk {
  let cell = w.at, face = w.face;
  const cells = [cell], faces: number[] = [];
  for (let n = 0; n < LONGEST; n++) {
    face = (face + TURN[w.who][marks[cell]]) % 4;
    faces.push(face);
    cell = step(cell, face);
    if (cell < 0) return { cells: cells, faces: faces, end: 'out' };
    cells.push(cell);
    if (cell === w.to) return { cells: cells, faces: faces, end: 'home' };
  }
  return { cells: cells, faces: faces, end: 'lost' };
}
/** Cells on which nobody can draw: what is stained, and where people want to go. */
export function closed(l: Level): boolean[] {
  const no = new Array<boolean>(25).fill(false);
  for (const c of l.stains) no[c] = true;
  for (const w of l.walkers) no[w.to] = true;
  return no;
}
export const spent = (l: Level, marks: number[]): number => marks.reduce((n, m, i) => n + (m === l.marks[i] ? 0 : 1), 0);

export interface Answer { ink: number; ways: number; marks: number[] }
/** Only cells somebody really walks over are decided, so that the search stays small. `kinds`: the marks that may be drawn. */
export function solve(l: Level, limit = 5, budget = 400000): Answer | null {
  const no = closed(l), kinds = kindsOf(l);
  for (let ink = 0; ink <= limit; ink++) {
    const marks = l.marks.slice(), fixed = new Array<number>(25).fill(0), found = new Set<string>();
    let first: number[] | null = null, left = budget;
    const trail: string[] = [];
    const next = (n: number, rest: number): void => {
      if (n === l.walkers.length) { if (rest === 0) { found.add(trail.join('|')); first = first ?? marks.slice(); } return; }
      const w = l.walkers[n];
      go(n, w.at, w.face, rest, 0, '' + w.at, new Set<number>());
    };
    const go = (n: number, cell: number, face: number, rest: number, steps: number, way: string, seen: Set<number>): void => {
      if (left-- < 0 || steps > LONGEST) return;
      const w = l.walkers[n];
      if (cell === w.to && steps > 0) { trail.push(way); next(n + 1, rest); trail.pop(); return; }
      const on = (m: number, r: number): void => {
        const f = (face + TURN[w.who][m]) % 4, to = step(cell, f), key = cell * 4 + f;
        if (to < 0 || seen.has(key)) return;
        seen.add(key);
        go(n, to, f, r, steps + 1, way + ',' + to, seen);
        seen.delete(key);
      };
      if (fixed[cell] || no[cell]) { on(marks[cell], rest); return; }
      const old = marks[cell];
      fixed[cell] = 1;
      on(old, rest);
      if (rest > 0) for (const m of kinds) if (m !== old) { marks[cell] = m; on(m, rest - 1); }
      marks[cell] = old;
      fixed[cell] = 0;
    };
    next(0, ink);
    if (first) return { ink: ink, ways: found.size, marks: first };
    if (left < 0) return null;
  }
  return null;
}
/** The marks on the brush: those that mean something to somebody here, and nothing at all. */
export function kindsOf(l: Level): number[] { return [0, 1, 2, 3, 4].filter((m) => m === 0 || l.walkers.some((w) => TURN[w.who][m])); }

// ───────── A map for this week, and maps as a line of letters ─────────

const dice = (seed: number): (() => number) => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
export function weekly(week: number): Level {
  const r = dice(week * 7919 + 407), pick = (n: number): number => Math.floor(r() * n);
  let spare: Level | null = null;
  for (let go = 0; go < 400; go++) {
    const people = [0, 1, 2, 3, 4].sort(() => r() - 0.5).slice(0, 3), cells: number[] = [], walkers: Walker[] = [];
    const rim = Array.from({ length: 25 }, (_v, i) => i).filter((i) => i % 5 === 0 || i % 5 === 4 || i < 5 || i > 19);
    const free = (from: number[]): number => { for (;;) { const c = from[pick(from.length)]; if (!cells.includes(c)) { cells.push(c); return c; } } };
    for (const who of people) {
      const at = free(rim), all = [0, 1, 2, 3].filter((f) => step(at, f) >= 0);
      walkers.push({ who: who, at: at, face: all[pick(all.length)], to: free(Array.from({ length: 25 }, (_v, i) => i)) });
    }
    const marks = new Array<number>(25).fill(0), stains: number[] = [];
    for (let i = 0; i < 3; i++) marks[free(Array.from({ length: 25 }, (_v, k) => k))] = 1 + pick(4);
    for (let i = 0; i < 2; i++) stains.push(free(Array.from({ length: 25 }, (_v, k) => k)));
    const l: Level = { walkers: walkers, marks: marks, stains: stains, ink: 0, ways: 0 }, a = solve(l, 4, 30000);
    if (!a || a.ink < 2) continue;
    l.ink = a.ink; l.ways = a.ways;
    if (a.ink >= 3 && a.ways <= 3) return l;
    spare = spare ?? l;
  }
  return spare as Level;
}

const LETTERS = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';
/** People, then marks, then stains, then a letter that notices mistakes. */
export function encode(l: Level): string {
  const n: number[] = [l.walkers.length];
  for (const w of l.walkers) n.push(w.who * 4 + w.face, w.at, w.to);
  const m = l.marks.map((v, i) => [i, v]).filter((x) => x[1]);
  n.push(m.length);
  for (const [i, v] of m) n.push(i, v);
  n.push(l.stains.length, ...l.stains);
  n.push(n.reduce((a, b) => (a * 7 + b + 3) % 53, 11));
  return n.map((v) => LETTERS[v]).join('');
}
export function decode(text: string): Level | null {
  const n = [...text.replace(/\s/g, '')].map((c) => LETTERS.indexOf(c));
  if (n.length < 6 || n.some((v) => v < 0)) return null;
  const check = n.pop() as number;
  if (n.reduce((a, b) => (a * 7 + b + 3) % 53, 11) !== check) return null;
  let i = 0;
  const take = (): number => (i < n.length ? n[i++] : 99), walkers: Walker[] = [], marks = new Array<number>(25).fill(0), stains: number[] = [], people = take();
  if (people < 1 || people > 4) return null;
  for (let k = 0; k < people; k++) { const a = take(), at = take(), to = take(); if (a > 19 || at > 24 || to > 24 || at === to) return null; walkers.push({ who: Math.floor(a / 4), at: at, face: a % 4, to: to }); }
  for (let k = take(); k > 0; k--) { const at = take(), v = take(); if (at > 24 || v < 1 || v > 4) return null; marks[at] = v; }
  for (let k = take(); k > 0; k--) { const at = take(); if (at > 24) return null; stains.push(at); }
  return i === n.length ? { walkers: walkers, marks: marks, stains: stains, ink: 0, ways: 0 } : null;
}
