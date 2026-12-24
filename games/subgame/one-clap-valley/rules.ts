// How sound walks through the valley. No pictures here: check.mjs plays all requests with this file alone.
// One beat is an eighth of a second. A valley is 9 columns by 12 rows; cells count from the upper left.

export const COLS = 9, ROWS = 12, CELLS = COLS * ROWS, CENTRE = 6 * COLS + 4, BEAT = 0.125, LOUD = 9, LONGEST = 64;
/** D jar, B bamboo, L bell; R back stone, / and \ slant stones, S fork stone, w puddle, F frog, M moss. */
export type Piece = 'D' | 'B' | 'L' | 'R' | '/' | '\\' | 'S' | 'w' | 'F' | 'M';
export type Voice = 'D' | 'B' | 'L';
export type Cells = (Piece | '')[];
export const TRAY: Piece[] = ['D', 'B', 'L', 'R', '/', 'S', 'w', 'F', 'M'];
export const PRICE: Record<string, number> = { D: 8, B: 8, L: 10, R: 6, '/': 5, S: 15, w: 12, F: 30, M: 4 };
/** Both slants are the same thing in the bag. */
export const kindOf = (p: Piece): Piece => (p === '\\' ? '/' : p);

export type Land = 'plain' | 'brook' | 'rocks' | 'bamboo' | 'moon' | 'shore';
export interface Ground { fixed: Cells; claps: { cell: number; late: number }[]; walls: boolean }
const at = (c: number, r: number): number => (r - 1) * COLS + c - 1;
/** Reads "4-7D 5-12R": column, row, piece. */
export function lay(text: string): Cells {
  const g: Cells = new Array<Piece | ''>(CELLS).fill('');
  for (const w of text.split(' ').filter(Boolean)) { const m = /^(\d+)-(\d+)(.)$/.exec(w)!; g[at(+m[1], +m[2])] = m[3] as Piece; }
  return g;
}
export function ground(land: Land): Ground {
  const none = lay(''), one = [{ cell: CENTRE, late: 0 }];
  if (land === 'brook') { for (let c = 1; c <= COLS; c++) none[at(c, 4)] = 'w'; return { fixed: none, claps: one, walls: false }; }
  if (land === 'rocks') return { fixed: lay('2-3/ 7-2\\ 8-7/ 5-3\\ 3-10\\ 5-10/ 1-7\\'), claps: one, walls: false };
  if (land === 'bamboo') return { fixed: lay('2-4B 4-4B 5-4B 6-4B 8-4B 2-10B 4-10B 5-10B 6-10B 8-10B'), claps: one, walls: false };
  if (land === 'moon') return { fixed: none, claps: [{ cell: at(3, 4), late: 0 }, { cell: at(7, 9), late: 8 }], walls: false };
  return { fixed: none, claps: one, walls: land === 'shore' };
}

/** One stretch of a walking sound, from cell to cell, for the picture. */
export interface Walk { from: number; to: number; t0: number; t1: number; loud: number; d: number; way: Way; stop?: boolean }
/** The cells a sound has passed, newest first. */
export interface Way { cell: number; before: Way | null; start: number }
export interface Ring { t: number; voice: Voice; cell: number; way: Way }
export interface Heard { rings: Ring[]; walks: Walk[]; end: number }
const DX = [0, 1, 0, -1], DY = [-1, 0, 1, 0];

/** Claps once and follows every sound to its end. Directions: 0 up, 1 right, 2 down, 3 left. */
export function clap(cells: Cells, land: Ground): Heard {
  const rings: Ring[] = [], walks: Walk[] = [], live: { cell: number; d: number; loud: number; t: number; steps: number; way: Way }[] = [];
  for (const c of land.claps) for (let d = 0; d < 4; d++) live.push({ cell: c.cell, d, loud: LOUD, t: c.late, steps: 0, way: { cell: c.cell, before: null, start: d } });
  const stones = new Set(land.claps.map((c) => c.cell));
  let end = 0;
  for (let n = 0; live.length && n < 1600; n++) {
    let { cell, d, loud, t, steps, way } = live.pop()!;
    let x = (cell % COLS) + DX[d], y = ((cell / COLS) | 0) + DY[d];
    if (x < 0 || y < 0 || x >= COLS || y >= ROWS) {
      if (!land.walls) continue;
      // The shore throws the sound back from its edge: it takes one beat and one part of its strength.
      loud--; t++;
      if (loud > 0 && t <= LONGEST) live.push({ cell, d: (d + 2) % 4, loud, t, steps, way });
      continue;
    }
    if (++steps % 4 === 0) loud--;
    if (loud <= 0) continue;
    const to = y * COLS + x, p = stones.has(to) ? '' : cells[to] || land.fixed[to], t0 = t;
    // A thing standing in water is still in water.
    t += p === 'w' || land.fixed[to] === 'w' ? 3 : 1;
    if (t > LONGEST) continue;
    way = { cell: to, before: way, start: way.start };
    const walk: Walk = { from: cell, to, t0, t1: t, loud, d, way };
    walks.push(walk); end = Math.max(end, t);
    switch (p) {
      case '/': d = [1, 0, 3, 2][d]; loud--; break;
      case '\\': d = [3, 2, 1, 0][d]; loud--; break;
      case 'R': d = (d + 2) % 4; loud--; break;
      case 'S': loud -= 2; if (loud > 0) live.push({ cell: to, d: (d + 1) % 4, loud, t, steps, way }); break;
      case 'M': loud = 0; break;
      case 'D': case 'B': case 'L': rings.push({ t, voice: p, cell: to, way }); loud--; break;
      case 'F': loud = LOUD; t += 4; steps = 0; end = Math.max(end, t); break;
    }
    if (loud > 0) live.push({ cell: to, d, loud, t, steps, way }); else walk.stop = true;
  }
  rings.sort((a, b) => a.t - b.t || (a.voice < b.voice ? -1 : a.voice > b.voice ? 1 : 0));
  return { rings, walks, end };
}
export function passes(way: Way | null, cell: number): boolean { for (; way; way = way.before) if (way.cell === cell) return true; return false; }

export interface Note { t: number; v: Voice }
/** What the ear gets: times from the first ring on; the same voice twice in one moment is one. */
export function heard(rings: { t: number; voice: Voice }[]): Note[] {
  const out: Note[] = [], t0 = rings.length ? Math.min(...rings.map((r) => r.t)) : 0;
  for (const r of rings) if (!out.some((n) => n.t === r.t - t0 && n.v === r.voice)) out.push({ t: r.t - t0, v: r.voice });
  return out.sort((a, b) => a.t - b.t || (a.v < b.v ? -1 : 1));
}
export const phrase = (s: string): Note[] => s.split(' ').map((w) => ({ v: w[0] as Voice, t: +w.slice(1) })).sort((a, b) => a.t - b.t || (a.v < b.v ? -1 : 1));
export const same = (a: Note[], b: Note[]): boolean => a.length === b.length && a.every((n, i) => n.t === b[i].t && n.v === b[i].v);

/** The first thing that differs from what was asked for, seen from the player's own valley. */
export type Fault = { kind: 'silent' } | { kind: 'missing'; n: number; v: Voice; t: number } | { kind: 'early' | 'late'; n: number; v: Voice; by: number } | { kind: 'extra'; n: number; v: Voice } | { kind: 'voice'; n: number; v: Voice };
export function fault(have: Note[], want: Note[]): Fault | null {
  if (!have.length) return { kind: 'silent' };
  const free = have.filter((h) => !want.some((w) => w.t === h.t && w.v === h.v));
  for (let i = 0; i < want.length; i++) {
    const w = want[i];
    if (have.some((h) => h.t === w.t && h.v === w.v)) continue;
    if (free.some((h) => h.t === w.t)) return { kind: 'voice', n: i + 1, v: w.v };
    const near = free.filter((h) => h.v === w.v).sort((a, b) => Math.abs(a.t - w.t) - Math.abs(b.t - w.t))[0];
    if (near && Math.abs(near.t - w.t) <= 5) return { kind: near.t < w.t ? 'early' : 'late', n: i + 1, v: w.v, by: Math.abs(near.t - w.t) };
    return { kind: 'missing', n: i + 1, v: w.v, t: w.t };
  }
  return free.length ? { kind: 'extra', n: have.indexOf(free[0]) + 1, v: free[0].v } : null;
}

export interface Request { id: string; want: Note[]; least: number; kit: Piece[]; key: string }
const R = (id: string, want: string, least: number, key: string): Request => ({ id, want: phrase(want), least, key, kit: lay(key).filter(Boolean).map((p) => kindOf(p as Piece)) });
/** The twenty requests; `key` is one way to do it, for the check and for lending what is needed. */
export const REQUESTS: Request[] = [
  R('hob', 'D0 D4', 2, '4-7D 5-12D'),
  R('steps', 'D0 D2 D5', 3, '4-7D 5-4D 5-1D'),
  R('grinder', 'D0 D4 D8', 3, '5-1D 7-7D 5-9R'),
  R('ferry', 'D0 D2 D8 D10', 3, '5-4D 5-6D 5-11R'),
  R('tofu', 'D0 B4 D8', 3, '4-7D 9-7R 5-12B'),
  R('pupil', 'D0 B2 B4 D8', 3, '5-3R 5-4B 5-8D'),
  R('bride', 'D0 B4 D8 B12', 3, '5-3R 5-8D 5-12B'),
  R('limp', 'D0 D6 D8 D14', 3, '5-3R 5-12R 5-9D'),
  R('twins', 'D0 B0 D6 B6', 4, '5-3R 1-7R 5-6B 4-7D'),
  R('rain', 'D0 D3 D6 D9 D12', 5, '5-2D 9-3D 5-5D 5-3S 5-10R'),
  R('watch', 'L0 D4 D6 L16', 5, '1-2R 5-8R 5-2D 1-7\\ 4-7L'),
  R('doctor', 'D0 D8 D16 D24', 5, '5-1R 5-12R 5-6w 5-8D 1-10D'),
  R('pond', 'D0 D4 D8 D12 D16 D20', 6, '5-1/ 8-1D 5-2D 5-6D 5-8w 5-11R'),
  R('boat', 'D0 D4 B6 D8 D12 B14 D16', 6, '5-3R 1-7R 5-11R 9-3B 9-7/ 5-9D'),
  R('smith', 'D0 B3 D6 B9 D12 B15', 7, '5-1R 1-3D 5-9D 8-7S 2-9B 5-12B 8-9/'),
  R('frogs', 'D0 D8', 3, '5-6D 5-5F 5-2D'),
  R('night', 'L0 D8 L16 D24', 8, '5-2/ 9-2D 6-10D 5-6L 9-10L 7-6S 5-10F 5-11R'),
  R('sheep', 'D0 D2 D6 D12 D20', 9, '5-2/ 8-2\\ 4-3D 8-3D 4-5D 8-5S 4-7S 5-9w 5-12R'),
  R('dancer', 'D0 B4 B8 D12 B16 B20', 9, '5-1S 7-5S 6-1B 8-1R 2-10R 5-4D 5-5F 5-12F 5-10/'),
  R('teller', 'D0 B2 B4 L8 D12 L16', 9, '5-2L 5-5F 6-5D 4-7D 7-7w 9-7R 5-11R 5-10B 9-11B'),
];
export const reward = (n: number): number => 10 + n;
/** Which empty valley opens after how many requests. */
export const LANDS: { land: Land; after: number }[] = [{ land: 'plain', after: 1 }, { land: 'brook', after: 5 }, { land: 'rocks', after: 8 }, { land: 'bamboo', after: 11 }, { land: 'moon', after: 14 }, { land: 'shore', after: 20 }];
/** What the traveller sells from which request on. */
export const FROM: Record<string, number> = { D: 1, R: 3, B: 5, '/': 6, S: 10, L: 11, w: 12, F: 16, M: 6 };

export const count = (cells: Cells): number => cells.filter(Boolean).length;
export const print = (cells: Cells): string => cells.map((c) => c || '.').join('');
export const unprint = (s: string): Cells => { const g = lay(''); for (let i = 0; i < CELLS && i < s.length; i++) if ('DBLR/\\SwFM'.includes(s[i])) g[i] = s[i] as Piece; g[CENTRE] = ''; return g; };

/** A rhythm somebody hums in passing: made by setting out things at random, so it can always be done. */
export function humming(owned: Record<string, number>, rnd: () => number): { want: Note[]; key: Cells } {
  const land = ground('plain'), bag = TRAY.filter((p) => p !== 'M').flatMap((p) => new Array<Piece>(Math.min(4, owned[p] ?? 0)).fill(p));
  let best: { want: Note[]; key: Cells } | null = null;
  for (let k = 0; k < 400; k++) {
    const g = lay(''), rest = bag.slice(), n = Math.min(rest.length, 3 + Math.floor(rnd() * 3));
    for (let i = 0; i < n; i++) { let p = rest.splice(Math.floor(rnd() * rest.length), 1)[0]; if (p === '/' && rnd() < 0.5) p = '\\'; const c = rnd() < 0.7 ? (rnd() < 0.5 ? Math.floor(rnd() * ROWS) * COLS + 4 : 6 * COLS + Math.floor(rnd() * COLS)) : Math.floor(rnd() * CELLS); if (c !== CENTRE) g[c] = p; }
    const want = heard(clap(g, land).rings), long = want.length ? want[want.length - 1].t : 0;
    if (want.length >= 3 && want.length <= 6 && long >= 5 && long <= 24) return { want, key: g };
    if (want.length >= 2 && !best) best = { want, key: g };
  }
  return best ?? { want: REQUESTS[0].want, key: lay(REQUESTS[0].key) };
}

// A rhythm as a name of twenty letters, to be read out to a friend. Letters that look alike are left out.
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
export const NOTES = 11;
/** 'ABCDE-FGHJK-…' or null when it has too many sounds. Eight bits a sound (beats since the last, voice), ten bits to catch slips. */
export function nameOf(want: Note[]): string | null {
  if (!want.length || want.length > NOTES) return null;
  const bits: number[] = [], put = (v: number, n: number): void => { for (let i = n - 1; i >= 0; i--) bits.push((v >> i) & 1); };
  let last = 0, sum = 7;
  for (let i = 0; i < NOTES; i++) {
    const w = want[i], v = w ? (w.t - last) * 4 + 'DBL'.indexOf(w.v) : 3;
    if (v > 255) return null;
    if (w) last = w.t;
    put(v ^ (i * 37 + 90) & 255, 8); sum = (sum * 31 + v) % 1021;
  }
  put(sum, 10); put(0, 2);
  let s = '';
  for (let i = 0; i < 100; i += 5) s += ABC[parseInt(bits.slice(i, i + 5).join(''), 2)];
  return s.replace(/(.{5})(?=.)/g, '$1-');
}
export function fromName(name: string): Note[] | null {
  const s = name.toUpperCase().replace(/[^A-Z0-9]/g, '').replace(/O/g, 'Q').replace(/[I1]/g, 'J').replace(/0/g, 'Q');
  if (s.length !== 20) return null;
  const bits = [...s].flatMap((c) => { const v = ABC.indexOf(c); return [16, 8, 4, 2, 1].map((b) => (v & b ? 1 : 0)); }), take = (from: number, n: number): number => parseInt(bits.slice(from, from + n).join(''), 2);
  const out: Note[] = [];
  let sum = 7, t = 0;
  for (let i = 0; i < NOTES; i++) { const v = take(i * 8, 8) ^ (i * 37 + 90) & 255; sum = (sum * 31 + v) % 1021; if (v === 3) continue; if ((v & 3) === 3) return null; t += v >> 2; out.push({ t, v: 'DBL'[v & 3] as Voice }); }
  return sum === take(88, 10) && out.length && out[0].t === 0 && t <= LONGEST ? out : null;
}
