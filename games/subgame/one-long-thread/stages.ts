// The twenty-four pieces of cloth as short data: size, who lives there, how long it should take, what lies on it.

/** What the creatures of torn cloth are: stitches they need, rounds they pull off the spool, speed in cells a second, size. */
export const KINDS: { need: number; hurt: number; v: number; r: number }[] = [
  { need: 2, hurt: 1, v: 2, r: 0.5 }, { need: 3, hurt: 1, v: 3.4, r: 0.5 }, { need: 4, hurt: 1, v: 1.9, r: 0.55 }, { need: 4, hurt: 1, v: 2.7, r: 0.5 },
  { need: 3, hurt: 1, v: 3.2, r: 0.4 }, { need: 4, hurt: 2, v: 0, r: 0.6 }, { need: 4, hurt: 2, v: 1.6, r: 0.5 }, { need: 3, hurt: 0, v: 3.8, r: 0.4 },
  { need: 4, hurt: 1, v: 1.7, r: 0.55 }, { need: 4, hurt: 2, v: 1.5, r: 0.65 }, { need: 6, hurt: 2, v: 2.3, r: 0.6 }, { need: 6, hurt: 1, v: 0, r: 0.5 }
];
export const RABBIT = 0, SOCK = 1, CRAB = 2, CAT = 3, MOTH = 4, POT = 5, PIN = 6, MOUSE = 7, SPRING = 8, BEAR = 9, IRON = 10, ZIP = 11;

export type Rect = [x: number, y: number, w: number, h: number];
export interface Stage {
  w: number; h: number; foes: [number, number][]; time: number; coins: number; boss?: number;
  /** Given waves instead of the usual split. */ waves?: [number, number][][];
  /** Things one walks around. */ walls?: Rect[]; /** Dust: slow. */ dust?: Rect[]; /** Pins in the ground. */ pins?: [number, number][];
  /** Places of the lamp. */ lamps?: [number, number][]; /** Big buttons that throw one six cells far. */ knobs?: [number, number][]; /** Mouse holes. */ holes?: [number, number][];
  /** The ground bounces. */ soft?: boolean; /** Seams between two pieces of cloth; crossed twice they become a road. */ seams?: Rect[];
  /** Ironed roads: heights. */ hot?: number[]; /** Higher cloth. */ high?: Rect[]; /** Camphor balls roll through. */ balls?: boolean;
  /** Length of thread, whatever one owns, and the balls of thread lying about. */ short?: number; reels?: [number, number][]; /** The border frays: a cell less each half minute. */ fray?: boolean;
}
const st = (w: number, h: number, foes: [number, number][], time: number, coins: number, more: Partial<Stage> = {}): Stage => ({ w: w, h: h, foes: foes, time: time, coins: coins, ...more });

export const STAGES: Stage[] = [
  st(24, 14, [[0, 9]], 110, 15, { waves: [[[0, 1]], [[0, 3]], [[0, 5]]], walls: [[11.2, 6.2, 1.6, 1.6]] }),
  st(24, 14, [[0, 4], [1, 5]], 114, 18, { walls: [[11.8, 0, 0.5, 6.5]], waves: [[[1, 1], [0, 2]], [[1, 2]], [[1, 2], [0, 2]]] }),
  st(24, 14, [[0, 2], [1, 4], [2, 3]], 118, 21, { waves: [[[2, 1], [0, 2]], [[2, 1], [1, 2]], [[2, 1], [1, 2]]] }),
  st(20, 10, [[1, 2], [2, 3], [3, 3]], 122, 24, { waves: [[[3, 1]], [[2, 2], [3, 1]], [[1, 2], [2, 1], [3, 1]]] }),
  st(24, 14, [[0, 3], [1, 2], [2, 3], [3, 3]], 126, 27, { dust: [[0, 0, 5, 4], [19, 0, 5, 4], [0, 10, 5, 4], [19, 10, 5, 4]] }),
  st(24, 14, [[0, 2]], 130, 30, { boss: 0 }),
  st(24, 14, [[0, 4], [2, 3], [6, 4]], 134, 33, { pins: [[6, 4], [6, 10], [12, 3], [12, 11], [18, 4], [18, 10]] }),
  st(24, 14, [[5, 3], [0, 4], [6, 4]], 138, 36, { pins: [[12, 7]] }),
  st(24, 14, [[4, 6], [0, 8], [1, 6]], 142, 39, { lamps: [[4, 11], [20, 3], [20, 11], [4, 3], [12, 7]] }),
  st(24, 14, [[11, 5], [4, 5], [1, 4]], 146, 42),
  st(24, 14, [[5, 3], [6, 3], [11, 4], [0, 4]], 150, 45, { knobs: [[4, 7], [20, 7], [12, 2.5], [12, 11.5], [12, 7]] }),
  st(24, 14, [], 154, 48, { boss: 1 }),
  st(24, 14, [[7, 6], [1, 7], [3, 8]], 158, 51, { holes: [[1.5, 1.5], [22.5, 12.5], [22.5, 1.5], [1.5, 12.5]] }),
  st(24, 14, [[8, 7], [7, 6], [0, 7]], 162, 54, { soft: true, holes: [[1.5, 7], [22.5, 7]] }),
  st(24, 14, [[9, 6], [7, 7], [0, 5]], 166, 57, { holes: [[1.5, 1.5], [22.5, 12.5]] }),
  st(24, 14, [[9, 6], [8, 3], [4, 7]], 170, 60, { seams: [[7.4, 0, 1.4, 14], [15.2, 0, 1.4, 14]] }),
  st(24, 14, [[8, 5], [5, 4], [3, 5], [7, 5]], 174, 63, { walls: [[0, 6.6, 3, 0.8], [6, 6.6, 4, 0.8], [14, 6.6, 4, 0.8], [21, 6.6, 3, 0.8]], holes: [[1.5, 1.5], [22.5, 12.5]] }),
  st(24, 14, [[0, 4]], 178, 66, { boss: 2 }),
  st(24, 14, [[10, 6], [0, 8], [2, 5]], 182, 69, { hot: [4, 10] }),
  st(24, 14, [[9, 7], [11, 7], [4, 8]], 186, 72, { high: [[0, 8, 11, 6], [15, 0, 9, 6]] }),
  st(24, 14, [[10, 5], [6, 5], [5, 5], [4, 6]], 190, 75, { balls: true, hot: [7] }),
  st(24, 14, [[9, 7], [7, 8], [11, 7], [3, 8]], 194, 78, { short: 10, reels: [[3, 3], [21, 11], [21, 3], [3, 11]], holes: [[12, 1.2], [12, 12.8]] }),
  st(24, 14, [[10, 4], [9, 5], [8, 4], [2, 4], [4, 5]], 198, 81, { fray: true, hot: [7] }),
  st(24, 14, [[0, 5]], 202, 84, { boss: 3 })
];
/** Stitches the bosses need: whale; head and tail each; each glove; the three borders are counted by their length. */
export const BOSS = [{ need: 40 }, { need: 39 }, { need: 62 }, { need: 0 }];
export const RINGS: [number, number][] = [[24, 14], [20, 12], [16, 10]];

/** The needle work one can buy with thread ends. */
export type Tool = 'long' | 'wax' | 'quick' | 'thimble' | 'pins' | 'long2' | 'knob' | 'back' | 'double' | 'gold';
export const TOOLS: { id: Tool; cost: number }[] = [{ id: 'long', cost: 45 }, { id: 'wax', cost: 65 }, { id: 'quick', cost: 90 }, { id: 'thimble', cost: 120 }, { id: 'pins', cost: 160 }, { id: 'long2', cost: 200 }, { id: 'knob', cost: 250 }, { id: 'back', cost: 310 }, { id: 'double', cost: 370 }, { id: 'gold', cost: 440 }];
export const lengthWith = (have: Tool[]): number => (have.includes('long2') ? 20 : have.includes('long') ? 17 : 14);

/** The usual split: the first wave shows the new kind, the second is many, the third mixes all. */
export function wavesOf(s: Stage): number[][] {
  const flat = (w: [number, number][]): number[] => w.flatMap(([k, n]) => Array(n).fill(k) as number[]);
  if (s.waves) return s.waves.map(flat);
  const out: number[][] = [[], [], []], last = s.foes.length - 1;
  s.foes.forEach(([k, n], i) => { const a = Math.max(i === last ? 1 : 0, Math.round(n * (i === last ? 0.3 : 0.24))), b = Math.round(n * 0.34); for (let q = 0; q < n; q++) out[q < a ? 0 : q < a + b ? 1 : 2].push(k); });
  return out.map((w) => { const by = new Map<number, number[]>(); for (const k of w) by.set(k, [...(by.get(k) ?? []), k]); const r: number[] = []; for (let more = true; more;) { more = false; for (const l of by.values()) { const k = l.pop(); if (k !== undefined) { r.push(k); more = true; } } } return r; });
}

/** One's own quilt: 6 x 4 patches, each a kind of creature (-1 empty) that brings its piece of ground along. */
export const CODE = 'ABCDEFGHJKLM';
export const needOf = (q: number[]): number => q.reduce((a, k) => a + (k < 0 ? 0 : KINDS[k].need * (k === BEAR ? 2 : 1)), 0);
export const codeOf = (q: number[]): string => q.map((k) => (k < 0 ? '-' : CODE[k])).join('');
export const readCode = (t: string): number[] | null => { const c = t.toUpperCase().replace(/[^A-HJ-M-]/g, ''); return c.length === 24 ? [...c].map((l) => (l === '-' ? -1 : CODE.indexOf(l))) : null; };
export function quiltStage(q: number[]): Stage {
  const s = st(24, 14, [], Math.round((needOf(q) / 50) * 60), 0), at = (i: number): [number, number] => [2 + (i % 6) * 4, 12.2 - Math.floor(i / 6) * 3.4], waves: number[][] = [];
  // Three or more alike in one row come together, first of all.
  for (let r = 0; r < 4; r++) { const row = q.slice(r * 6, r * 6 + 6).filter((k) => k >= 0), n = (k: number): number => row.filter((v) => v === k).length; row.sort((a, b) => (n(b) >= 3 ? 9 : 0) - (n(a) >= 3 ? 9 : 0) || a - b); if (row.length) waves.push(row); }
  s.waves = waves.map((w) => w.map((k) => [k, 1])); const put = <K extends 'pins' | 'knobs' | 'holes' | 'lamps'>(key: K, p: [number, number], most: number): void => { const l = (s[key] ??= []) as [number, number][]; if (l.length < most) l.push(p); };
  q.forEach((k, i) => { const p = at(i); if (k === PIN) put('pins', p, 6); if (k === SPRING) put('knobs', p, 4); if (k === MOUSE) put('holes', p, 4); if (k === MOTH) put('lamps', p, 5); if (k === SOCK && (s.walls ??= []).length < 2) s.walls.push([p[0] - 0.8, p[1] - 0.8, 1.6, 1.6]); if (k === CAT && (s.dust ??= []).length < 3) s.dust.push([p[0] - 2, p[1] - 1.6, 4, 3.2]); if (k === IRON && (s.hot ??= []).length < 2 && !s.hot.some((y) => Math.abs(y - p[1]) < 2.5)) s.hot.push(p[1]); });
  if ((s.holes?.length ?? 0) === 1) s.holes?.push([22.5, 1.5]); return s;
}
