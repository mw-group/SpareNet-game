// Just Warm Enough, the rules alone. Water is kept in whole numbers, 1024 to a degree, so that halves never drift.

export const ONE = 1024;
export type Tile = 0 | 1 | -1;
/** Where the water of a cup came from: a cup of the start, or two waters poured together (b went into a), with the tile it happened on. */
export type Brew = { t: number; from: number } | { t: number; a: Brew; b: Brew; tile: Tile };
export interface Cup { thick: boolean; brew: Brew }
export interface Table { cols: number; rows: number; cups: (Cup | null)[]; tiles: Tile[]; wants: number[]; spare: boolean }

const cell = (word: string): { cup: Cup | null; tile: Tile } => {
  const n = parseInt(word), tile: Tile = word.includes('s') ? 1 : word.includes('i') ? -1 : 0;
  return { cup: Number.isNaN(n) ? null : { thick: word.includes('t'), brew: { t: n * ONE, from: n } }, tile: tile };
};
/** Reads a table: rows by '/', an empty place '-', t thick, s on the stove, i on the ice. */
export function setTable(text: string, wants: number[], spare: boolean): Table {
  const rows = text.split('/').map((r) => r.trim().split(/\s+/).map(cell)), all = rows.flat();
  return { cols: rows[0].length, rows: rows.length, cups: all.map((c) => c.cup), tiles: all.map((c) => c.tile), wants: wants, spare: spare };
}
export const beside = (t: Table, a: number, b: number): boolean => Math.abs(a % t.cols - b % t.cols) + Math.abs((a / t.cols | 0) - (b / t.cols | 0)) === 1;
export const canPour = (t: Table, a: number, b: number): boolean => { const x = t.cups[a], y = t.cups[b]; return !!x && !!y && !x.thick && beside(t, a, b); };
/** What the water in b would be after a was poured in. */
export const after = (t: Table, a: number, b: number): number => Math.max(0, Math.min(100 * ONE, (t.cups[a]!.brew.t + t.cups[b]!.brew.t) / 2 + t.tiles[b] * 8 * ONE));
export function pour(t: Table, a: number, b: number): Table {
  const cups = t.cups.slice();
  cups[b] = { thick: t.cups[b]!.thick, brew: { t: after(t, a, b), a: t.cups[b]!.brew, b: t.cups[a]!.brew, tile: t.tiles[b] } };
  cups[a] = null;
  return { ...t, cups: cups };
}
export const left = (t: Table): number => t.cups.filter((c) => c).length;
export const ready = (t: Table): boolean => t.spare ? left(t) >= t.wants.length : left(t) === t.wants.length;
/** Which cup goes to which guest so that they are least disappointed: places on the table in the order of the guests. */
export function serve(t: Table): { places: number[]; off: number[] } {
  const have = t.cups.map((c, i) => c ? i : -1).filter((i) => i >= 0);
  let best: number[] = [], least = Infinity;
  const go = (g: number, taken: number[], sum: number): void => {
    if (sum >= least) return;
    if (g === t.wants.length) { least = sum; best = taken; return; }
    for (const i of have) if (!taken.includes(i)) { const d = Math.abs(t.cups[i]!.brew.t - t.wants[g] * ONE); go(g + 1, [...taken, i], sum + (d ? d + ONE * 50 : 0)); }
  };
  go(0, [], 0);
  return { places: best, off: best.map((i, g) => t.cups[i]!.brew.t - t.wants[g] * ONE) };
}
/** The shares of a cup: which water of the start makes up how much of it. */
export function shares(b: Brew, part = 1, out: Map<number, number> = new Map()): Map<number, number> {
  if ('from' in b) out.set(b.from, (out.get(b.from) ?? 0) + part); else { shares(b.a, part / 2, out); shares(b.b, part / 2, out); }
  return out;
}
/** Degrees as they are written: whole, or with one place. */
export const say = (t: number): string => { const v = Math.round(t / ONE * 10) / 10; return Number.isInteger(v) ? String(v) : v.toFixed(1); };

// A table of one's own: 3 by 2 places, one or two guests. Twelve signs hold the cups, the tiles and what the guests want, never the way.
const LETTERS = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';
export function toCode(t: Table): string {
  let v = BigInt(0);
  const put = (n: number, of: number): void => { v = v * BigInt(of) + BigInt(n); };
  t.cups.forEach((c, i) => { put(c && 'from' in c.brew ? 1 + c.brew.from / 8 + (c.thick ? 13 : 0) : 0, 27); put(t.tiles[i] + 1, 3); });
  put(t.wants.length - 1, 2); put(t.spare ? 1 : 0, 2); put(t.wants[0], 101); put(t.wants[1] ?? 0, 101);
  let s = '', sum = 11;
  for (let i = 0; i < 11; i++) { const d = Number(v % BigInt(32)); s += LETTERS[d]; sum = (sum * 3 + d) % 32; v /= BigInt(32); }
  return s + LETTERS[sum];
}
export function fromCode(code: string): Table | null {
  const c = [...code.toUpperCase().replace(/[^0-9A-Z]/g, '')].map((k) => LETTERS.indexOf(k));
  if (c.length !== 12 || c.includes(-1)) return null;
  let v = BigInt(0), sum = 11;
  for (let i = 0; i < 11; i++) sum = (sum * 3 + c[i]) % 32;
  if (sum !== c[11]) return null;
  for (let i = 10; i >= 0; i--) v = v * BigInt(32) + BigInt(c[i]);
  const get = (of: number): number => { const n = Number(v % BigInt(of)); v /= BigInt(of); return n; };
  const w1 = get(101), w0 = get(101), spare = get(2) === 1, guests = get(2) + 1, cups: (Cup | null)[] = [], tiles: Tile[] = [];
  for (let i = 5; i >= 0; i--) { tiles[i] = get(3) - 1 as Tile; const n = get(27); cups[i] = n ? { thick: n > 13, brew: { t: (n - 1) % 13 * 8 * ONE, from: (n - 1) % 13 * 8 } } : null; }
  const t: Table = { cols: 3, rows: 2, cups: cups, tiles: tiles, wants: guests === 2 ? [w0, w1] : [w0], spare: spare };
  return v === BigInt(0) && left(t) >= guests ? t : null;
}
