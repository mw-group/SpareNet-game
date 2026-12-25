// Twelve shells, thirty things, two tides and a bed. No pictures and no words here; check-homes.mjs runs the same file.

/** brave, neat, friendly, dreamy */
export type Kind = 0 | 1 | 2 | 3;
export type Cell = [x: number, y: number];
export interface Thing { id: string; cells: Cell[]; pts: [number, number, number, number]; size: 1 | 2 | 3 }

const S: Record<string, Cell[]> = {
  one: [[0, 0]], bar2: [[0, 0], [1, 0]], bar3: [[0, 0], [1, 0], [2, 0]], bar4: [[0, 0], [1, 0], [2, 0], [3, 0]],
  bend: [[0, 0], [1, 0], [0, 1]], square: [[0, 0], [1, 0], [0, 1], [1, 1]], tee: [[0, 0], [1, 0], [2, 0], [1, 1]], zig: [[0, 0], [1, 0], [1, 1], [2, 1]], knife: [[0, 0], [1, 0], [0, 1], [1, 1], [0, 2]], hook: [[0, 0], [0, 1], [0, 2], [1, 2]],
};
const t = (id: string, shape: string, size: 1 | 2 | 3, ...pts: [number, number, number, number]): Thing => ({ id, cells: S[shape], pts, size });
export const THINGS: Thing[] = [
  t('lamp', 'one', 1, 1, 1, 0, 0), t('bead', 'one', 1, 0, 0, 0, 2), t('nail', 'one', 1, 2, 0, 0, 0), t('cork', 'one', 1, 0, 0, 1, 1), t('thimble', 'one', 1, 0, 2, 0, 0),
  t('comb', 'bar2', 1, 0, 2, 0, 0), t('cap', 'bar2', 1, 3, 0, 0, 0), t('yarn', 'bar2', 1, 0, 1, 1, 1), t('stamp', 'bar2', 1, 0, 0, 1, 2), t('abacus', 'bar2', 1, 0, 3, 0, 0),
  t('conch', 'bend', 2, 3, 0, 1, 0), t('crayon', 'bar3', 2, 0, 0, 1, 3), t('peg', 'bar3', 2, 2, 2, 0, 0), t('sandglass', 'bend', 2, 0, 4, 0, 0), t('soldier', 'bar3', 2, 5, 0, 0, 0),
  t('bowl', 'bend', 2, 0, 0, 4, 0), t('button', 'square', 2, 0, 1, 4, 0), t('spoon', 'bar4', 2, 0, 1, 4, 0), t('quill', 'bar4', 2, 0, 2, 0, 4), t('scope', 'hook', 2, 0, 0, 0, 6),
  t('bell', 'square', 3, 1, 0, 5, 0), t('compass', 'square', 3, 3, 3, 0, 0), t('starfish', 'tee', 3, 2, 0, 3, 0), t('coral', 'tee', 3, 1, 1, 1, 2), t('bridge', 'zig', 3, 0, 1, 1, 5),
  t('kite', 'zig', 3, 1, 0, 1, 5), t('lens', 'knife', 3, 0, 6, 0, 1), t('tower', 'knife', 3, 4, 0, 0, 4), t('frame', 'knife', 3, 0, 1, 6, 1), t('anchor', 'hook', 3, 6, 0, 0, 0),
];
export const BED: Thing = { id: 'bed', cells: S.bar2, pts: [0, 0, 0, 0], size: 1 };
export const thing = (id: string): Thing => THINGS.find((q) => q.id === id) ?? BED;

export interface Shell { id: string; grid: string[]; need: [Kind, number]; empty: number }
const h = (id: string, kind: Kind, n: number, grid: string, empty = 0): Shell => ({ id, grid: grid.split('/'), need: [kind, n], empty });
export const SHELLS: Shell[] = [
  h('winkle', 0, 5, '.##/###/.#.'), h('whelk', 1, 8, '###./####/.##.'), h('moon', 2, 9, '.###/####/.###'), h('turret', 3, 10, '..##/.###/####/###.'),
  h('coconut', 0, 12, '#####/#####/.###.'), h('turban', 2, 15, '.###./#####/#####/.###.'), h('teacup', 1, 17, '####/####/####/####/.##.'), h('conch', 3, 19, '..###/.####/#####/#####/.###.'),
  h('trumpet', 2, 23, '######/#####./####../###.../##....'), h('triton', 0, 24, '.####./######/######/.#####/..###.'), h('lampshade', 3, 28, '.####./######/######/######/.####.'), h('great', 2, 33, '..####./.######/#######/#######/.#####.', 2),
];
export const isCell = (s: Shell, x: number, y: number): boolean => s.grid[y]?.[x] === '#';
export const cellsOf = (s: Shell): Cell[] => s.grid.flatMap((r, y) => [...r].flatMap((c, x) => (c === '#' ? [[x, y] as Cell] : [])));

// ───────── Lying in the shell ─────────

export interface Put { id: string; x: number; y: number; turn: number }
export function turned(cells: Cell[], turn: number): Cell[] {
  let c = cells; for (let i = 0; i < ((turn % 4) + 4) % 4; i++) c = c.map(([x, y]) => [-y, x]);
  const mx = Math.min(...c.map((q) => q[0])), my = Math.min(...c.map((q) => q[1])); return c.map(([x, y]) => [x - mx, y - my]);
}
export const over = (p: Put): Cell[] => turned(thing(p.id).cells, p.turn).map(([x, y]) => [x + p.x, y + p.y]);
/** How many different ways a thing can lie. */
export const turns = (id: string): number => { const seen = new Set<string>(); for (let i = 0; i < 4; i++) seen.add(JSON.stringify([...turned(thing(id).cells, i)].sort((a, b) => a[1] - b[1] || a[0] - b[0]))); return seen.size; };
export function fits(s: Shell, all: Put[], p: Put): boolean {
  const full = new Set(all.filter((q) => q.id !== p.id).flatMap(over).map((c) => c[0] + ',' + c[1]));
  return over(p).every(([x, y]) => isCell(s, x, y) && !full.has(x + ',' + y));
}
/** The nearest place around a wished one where a thing can lie, within `far` cells. */
export function near(s: Shell, all: Put[], p: Put, far = 1.5): Put | null {
  let best: Put | null = null, d = far + 0.01;
  for (let y = 0; y < s.grid.length; y++) for (let x = 0; x < s.grid[0].length; x++) { const e = Math.hypot(x - p.x, y - p.y); if (e < d) { const q = { ...p, x, y }; if (fits(s, all, q)) { best = q; d = e; } } }
  return best;
}
export const touch = (a: Put, b: Put): boolean => { const o = over(b); return over(a).some(([x, y]) => o.some(([u, v]) => Math.abs(x - u) + Math.abs(y - v) === 1)); };

export interface Worth { id: string; pts: number; twice: boolean; muted: boolean }
/** What everything is worth for one kind, where it lies now. */
export function worth(s: Shell, all: Put[], kind: Kind): Worth[] {
  const bed = all.find((p) => p.id === 'bed'), yarn = all.find((p) => p.id === 'yarn'), lamp = all.find((p) => p.id === 'lamp'), soft = !!(bed && yarn && touch(yarn, bed));
  const full = new Set(all.flatMap(over).map((c) => c[0] + ',' + c[1]));
  return all.filter((p) => p.id !== 'bed').map((p) => {
    const twice = !!(bed && touch(p, bed)) || (soft && p.id !== 'yarn' && touch(p, yarn!)) || (p.id === 'bead' && !!lamp && touch(p, lamp));
    const muted = p.id === 'bell' && !over(p).some(([x, y]) => [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => isCell(s, x + a, y + b) && !full.has(x + a + ',' + (y + b))));
    let pts = thing(p.id).pts[kind]; if (muted) pts = Math.floor(pts / 5); return { id: p.id, pts: pts * (twice ? 2 : 1), twice, muted };
  });
}
export const total = (s: Shell, all: Put[], kind: Kind): number => worth(s, all, kind).reduce((a, w) => a + w.pts, 0);
export const free = (s: Shell, all: Put[]): number => cellsOf(s).length - all.flatMap(over).length;
export const enough = (s: Shell, all: Put[]): boolean => total(s, all, s.need[0]) >= s.need[1] && free(s, all) >= s.empty;

/** Which thing the next extra tide takes: the one worth least among those not beside the bed. Nothing when all lie safe. */
export function taken(s: Shell, all: Put[], kind: Kind): string | null {
  const bed = all.find((p) => p.id === 'bed')!, yarn = all.find((p) => p.id === 'yarn'), soft = !!(yarn && touch(yarn, bed));
  const loose = all.filter((p) => p.id !== 'bed' && p.id !== 'cork' && !touch(p, bed) && !(soft && p.id !== 'yarn' && touch(p, yarn!)));
  if (!loose.length) return null; const w = new Map(worth(s, all, kind).map((q) => [q.id, q.pts])), sum = (id: string): number => thing(id).pts.reduce((a, b) => a + b, 0);
  return loose.sort((a, b) => w.get(a.id)! - w.get(b.id)! || sum(a.id) - sum(b.id))[0].id;
}
export const freeWait = (all: Put[], waited: number): boolean => waited === 0 && all.some((p) => p.id === 'sandglass');

// ───────── The tide ─────────

/** Three things of which one may stay. `from` is the kind of a tenant who sends one of them. */
export function wash(home: number, round: number, have: string[], rnd: () => number, from: Kind | null = null): string[] {
  if (home === 0 && round === 0) return ['lamp']; if (home === 0 && round === 1) return ['nail', 'cork', 'thimble'];
  const kind = SHELLS[home].need[0], left = THINGS.filter((q) => !have.includes(q.id));
  const weight = (q: Thing): number => { const want = home < 2 ? [6, 1.5, 0] : home < 5 ? [3, 4, 1.2] : home < 8 ? [1.5, 4, 3] : [1, 3, 4.5]; return want[q.size - 1] || 0.02; };
  const draw = (list: Thing[]): Thing | null => { let r = rnd() * list.reduce((a, q) => a + weight(q), 0); for (const q of list) { r -= weight(q); if (r <= 0) return q; } return list[list.length - 1] ?? null; };
  const out: string[] = [], add = (list: Thing[]): void => { const q = draw(list.filter((e) => !out.includes(e.id))); if (q) out.push(q.id); };
  add(left.filter((q) => q.pts[kind] >= (home < 2 ? 1 : home < 6 ? 2 : 3))); if (from !== null) add(left.filter((q) => q.pts[from] >= 3)); while (out.length < 3 && out.length < left.length) add(left);
  for (let i = out.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [out[i], out[j]] = [out[j], out[i]]; } return out;
}
/** What the crab who moves into an old shell is like: the strongest kind among the things left there, or 4: nothing. */
export function heir(left: string[]): number { const s = [0, 1, 2, 3].map((k) => left.reduce((a, id) => a + thing(id).pts[k], 0)), m = Math.max(...s); return m > 0 ? s.indexOf(m) : 4; }
export const PAINT = [6, 6, 6, 7, 7, 8, 8, 8, 9, 9, 10, 10];
/** Where a bed can stand in a new home. */
export function bedPlace(s: Shell): Put {
  const list: Put[] = [], mx = (s.grid[0].length - 2) / 2, my = (s.grid.length - 1) / 2; for (const [x, y] of cellsOf(s)) { const p = { id: 'bed', x, y, turn: 0 }; if (fits(s, [], p)) list.push(p); }
  return list.sort((a, b) => Math.hypot(a.x - mx, a.y - my) - Math.hypot(b.x - mx, b.y - my))[0];
}

/** A player for the check: tries `tries` random layouts and keeps the best. Leaves out what does not fit. */
export function arrange(s: Shell, ids: string[], kind: Kind, tries: number, rnd: () => number): Put[] {
  let best: Put[] = [], top = -1; const beds: Put[] = []; for (let k = 0; k < 2; k++) for (const [x, y] of cellsOf(s)) { const p = { id: 'bed', x, y, turn: k }; if (fits(s, [], p)) beds.push(p); }
  for (let n = 0; n < tries; n++) {
    const all: Put[] = [beds[Math.floor(rnd() * beds.length)]], order = ids.map((id) => [id, thing(id).pts[kind] + rnd() * 2.5] as const).sort((a, b) => b[1] - a[1]).map((q) => q[0]);
    for (const id of order) {
      let put: Put | null = null, v = -1; const nt = turns(id);
      for (let k = 0; k < nt; k++) for (const [x, y] of cellsOf(s)) { const p = { id, x, y, turn: k }; if (!fits(s, all, p)) continue; const e = total(s, [...all, p], kind) + rnd() * 0.5; if (e > v) { v = e; put = p; } }
      if (put && free(s, [...all, put]) >= s.empty) all.push(put);
    }
    const v = total(s, all, kind) * 10 + all.length; if (v > top) { top = v; best = all; }
  }
  return best;
}
