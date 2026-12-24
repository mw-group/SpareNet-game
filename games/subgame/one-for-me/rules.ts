// The rules of the jar. Eat one sweet, what lies above it comes down; three or more of a kind that touch go into the bag together,
// what is above comes down again, and so on. Nothing is ever put in from above: one can only take away.

/** R O Y G B P are the six sweets, H is nougat (cannot be bitten, matches nothing), N is a bitter one (two bites, but three together go too). */
export type Kind = 'R' | 'O' | 'Y' | 'G' | 'B' | 'P' | 'H' | 'N';
export const KINDS: Kind[] = ['R', 'O', 'Y', 'G', 'B', 'P', 'H', 'N'];
/** Column by column, from the bottom up. */
export type Jar = Kind[][];
export interface Cell { c: number; r: number }
export interface Task { id: number; cols: number; rows: number; bites: number; need: number; gold: number; best: number; jar: Jar; walk: Cell[]; packs: number; low: number }

/** Bites, sweets for the bag, sweets for gold paper, the most ever found, the jar from the top row down, one good way, and what that way packs. */
const TABLE: [number, number, number, number, string, string, number][] = [
  [3, 13, 17, 17, 'OYOR/ORYR/YOYO/RYOR/RYRO', 'D2 A1', 17],
  [4, 12, 13, 17, 'ORYRR/GGRYO/YYORY/RGGYO/YYRGY', 'B3 C2 E2 D3', 17],
  [3, 19, 20, 21, 'OYOR/RORO/YORO/RYOY/YOYO/YORY', 'A3 C1', 21],
  [5, 17, 18, 24, 'OROYR/YYRGY/GGYOR/YRGRO/YORGY/GOGOR', 'D2 E1 E1', 24],
  [4, 23, 24, 26, 'YOYRR/OYGOO/YRRYR/OGYGR/GYGRY/GYORO', 'E2 C1', 26],
  [5, 25, 27, 30, 'YGRYO/YGOGY/OROGO/YGRYY/YOORG/ORYOY/GRYRR', 'A1 A1 C1 E2', 30],
  [5, 25, 26, 28, 'GYYORR/ORGGOO/RGROGR/RGOROG/HRGYGY/GROOYR', 'C5 D1 C1', 28],
  [6, 20, 25, 25, 'GYGORG/RGYRGO/RORORY/YGHYRG/ROGYOG/YOHROR', 'D4 A3 C2 B3', 25],
  [6, 21, 27, 28, 'GORYRY/HYGYGR/ORYGOR/HRGRGY/YGHYRG/ROYGRG/GRGOGO', 'D3 E1 B1 B1 A1', 28],
  [8, 25, 28, 30, 'RBROBG/RBRGRB/GGYOGR/OOBRRO/RGGYOR/YBYRGR/GRBORO', 'A4 B4 F1 D1', 30],
  [7, 34, 35, 36, 'OGOOBO/BRGRRY/BRGBYR/YOOBOR/BYRYRY/BYGOOR/RBYBRO', 'A1 C1 D1', 36],
  [9, 23, 31, 34, 'YHBORY/YRGRBY/OOYBRB/YRGGOG/OBYYRB/ROGGYR/YRYBYB/YRBHBR', 'C4 A3 A4 F5 D3 F2', 31],
  [6, 18, 21, 23, 'ORRGY/RYGOG/GGOGR/YOYOY/YRGNR/RGONY/YNYYG', 'E3 E1 D4 D1', 23],
  [7, 26, 29, 32, 'ROORYG/RYGYRG/GRNOGR/ROOYYR/YYGNGY/GONRGR/YNRGOO', 'F3 E1 A5 C3', 32],
  [9, 20, 23, 28, 'BYRROO/OGYORN/YGYRYO/YROGYB/BNOBRN/GOYRYB/GOGNRY', 'F6 E2 C1 B1', 27],
  [9, 26, 29, 29, 'RGRNBY/GBNBRB/YROBRB/NGYNGR/OGORYO/BROGOY/YORHBY/BGYOYO', 'E2 C2 B2 A2', 29],
  [7, 31, 36, 36, 'YRGGYO/OGRRGY/OYOYGO/RROHON/OYYNNY/YGOGOH/YGRYNR/GYYHGO', 'F1 D2 B3 A1', 36],
  [10, 22, 25, 31, 'RBOBBGB/BOGONOR/OYBOBRY/NYGBGOO/GONYBGB/OBRYNBN/OGBBYYG', 'B1 F4 C1 C1 G1 G3 G3 G1', 31],
  [10, 32, 35, 40, 'ROBGGHB/YRRHOOG/GYGOGYB/RYGYGRY/YGYRORY/ROYOGBR/BRBRGOO/RYGGBBY', 'D3 F3 G1 A2 A2 A2', 39],
  [9, 30, 39, 42, 'RROROOY/OGYRBGG/OGYOYRB/GRRYGRB/RYGOOBO/RGOBRGG/BBGBYOY/RYYOGBR', 'G1 F1 C3 B2 E1 E1', 40],
  [11, 33, 34, 39, 'BYGNOGO/GGOYBGN/YOYOGRO/YORYGRB/NYBBOYH/BROOHOR/BRBGRBG/GNYBRYG', 'C4 E1 E1 F1 A4', 39],
  [11, 29, 43, 44, 'RBGOROO/NBGRGBR/GNORBRN/GYROYYO/OROBBOY/NBBYRBO/GNRBORB/YBYYRYG/GONOGGR', 'F5 E3 A4 A4 B4 C1 C1', 44],
  [11, 28, 30, 33, 'GPPGBPB/PYRBGPB/OBBYPOO/RPOROGB/YPYGGPO/ORORYOP/GYOGYRY', 'F3 B1 B2 D1 G4', 33],
  [12, 36, 39, 41, 'RGGRYGB/GYRGOPY/PYOPBPO/PBGYGRO/OBROGBP/YYGORBR/GOYRYYG/BGYGOBG', 'D6 D3 B2', 41],
  [11, 34, 37, 46, 'OGYOYOB/GBGNGYO/HHYOGRR/RRGGOGY/NOONBOY/ORYOGRO/YYNYBYB/RORGRBH/BOBBRBH', 'F3 E1 F2 B3 A3 A1 B2', 46],
  [13, 40, 47, 51, 'BOYBRYP/PYPPRYB/RROOPBY/PYGRPYG/OGBYYBB/BOBRGGP/YGPBBPG/RGPRGPB/POYRPBG', 'E5 G3 F2 B1 A1 A2 A3 A2', 50],
  [14, 22, 29, 35, 'GBNYOBB/PRPPGRO/ROGYYNG/BONORGB/YBOGHPY/YBGHYPR/RRGRBOY/YBOGBGO/PYOPGBN', 'E1 A1 A2 B1 D5 G7 G7 F1 F4 F1 G1', 35],
  [8, 50, 54, 54, 'RGRGGRO/BOOYRGO/OBBOBRR/YGGRBOO/GYBBRGR/RBYROOG/RGGBRRG/GYRBYYO/GRYYGOB', 'D5 B4 B3', 54],
  [15, 18, 27, 31, 'NNGORPB/BPYYORB/PRBPBGY/GPOYNRO/BGBHGPR/RGPNYOO/GRPHRRP/ONHBYNG/RRBRPPB', 'G1 G1 A4 B2 D7 C4 C1', 25],
  [12, 39, 45, 55, 'YGPYBPR/RRPYBOB/PPGOGOR/RYRPGBB/BPBGPGP/BPOGORG/PGYYBOG/YOPBOYB/BBOBYGP', 'G1 E2 G1 G3 C2 A2 A2', 55],
];
/** The fewest sweets ever left in each jar (found with the search in check.mjs, not proved to be the least). */
export const LOW = [0, 4, 0, 1, 0, 0, 2, 5, 7, 3, 0, 3, 6, 3, 6, 7, 5, 9, 6, 3, 7, 8, 3, 3, 7, 0, 14, 1, 15, 0];

export const fromRows = (rows: string[]): Jar => { const w = rows[0].length, out: Jar = []; for (let c = 0; c < w; c++) { const col: Kind[] = []; for (let i = rows.length - 1; i >= 0; i--) { const k = rows[i][c]; if (k && k !== '.') col.push(k as Kind); } out.push(col); } return out; };
export const copy = (j: Jar): Jar => j.map((c) => c.slice());
export const JARS: Task[] = TABLE.map(([bites, need, gold, best, rows, walk, packs], i) => { const r = rows.split('/'); return { id: i + 1, cols: r[0].length, rows: r.length, bites: bites, need: need, gold: gold, best: best, jar: fromRows(r), walk: walk.split(' ').map((w) => ({ c: w.charCodeAt(0) - 65, r: Number(w.slice(1)) - 1 })), packs: packs, low: LOW[i] ?? 0 }; });

export const costOf = (k: Kind): number => (k === 'N' ? 2 : 1);
export const canEat = (j: Jar, at: Cell, bites: number): boolean => { const k = j[at.c]?.[at.r]; return !!k && k !== 'H' && costOf(k) <= bites; };
export const count = (j: Jar): number => j.reduce((a, c) => a + c.length, 0);

/** Every heap of three or more of a kind that touch each other, all looked for at the same moment. */
export function heaps(j: Jar): Cell[][] {
  const seen = j.map((c) => c.map(() => false)), out: Cell[][] = [];
  for (let c = 0; c < j.length; c++) for (let r = 0; r < j[c].length; r++) {
    const k = j[c][r]; if (seen[c][r] || k === 'H') continue;
    const heap: Cell[] = [{ c: c, r: r }]; seen[c][r] = true;
    for (let i = 0; i < heap.length; i++) { const h = heap[i]; for (const [x, y] of [[h.c + 1, h.r], [h.c - 1, h.r], [h.c, h.r + 1], [h.c, h.r - 1]]) if (j[x]?.[y] === k && !seen[x][y]) { seen[x][y] = true; heap.push({ c: x, r: y }); } }
    if (heap.length >= 3) out.push(heap);
  }
  return out;
}
export function take(j: Jar, cells: Cell[]): void { for (const h of [...cells].sort((a, b) => b.r - a.r)) j[h.c].splice(h.r, 1); }
export interface Bite { jar: Jar; waves: Cell[][][]; packed: number }
/** One bite and all that follows from it. The given jar stays as it is. */
export function bite(from: Jar, at: Cell): Bite {
  const j = copy(from), waves: Cell[][][] = []; let packed = 0; take(j, [at]);
  for (;;) { const w = heaps(j); if (!w.length) return { jar: j, waves: waves, packed: packed }; waves.push(w); const all = w.flat(); packed += all.length; take(j, all); }
}
/** Nothing more can come of this jar: no kind has three left, or nothing can be bitten. */
export function finished(j: Jar, bites: number): boolean {
  if (bites <= 0) return true;
  const n: Record<string, number> = {}; let eatable = false;
  for (const c of j) for (const k of c) { n[k] = (n[k] ?? 0) + 1; if (k !== 'H' && costOf(k) <= bites) eatable = true; }
  return !eatable || !KINDS.some((k) => k !== 'H' && (n[k] ?? 0) >= 3);
}

// ───────── stars, sweets and gifts ─────────
/** Stars that open the second to the tenth chapter; the last one opens the search for the bottom of the jar. */
export const GATES = [3, 5, 8, 11, 14, 18, 21, 25, 28, 32];
export const BOTTOM = GATES[9];
export type Gift = 'pencil' | 'loupe' | 'tea' | 'board' | 'empty';
export const GIFTS: { id: Gift; cost: number; who: number }[] = [{ id: 'pencil', cost: 40, who: 2 }, { id: 'loupe', cost: 80, who: 3 }, { id: 'tea', cost: 130, who: 5 }, { id: 'board', cost: 170, who: 7 }, { id: 'empty', cost: 200, who: 8 }];
export const PAPERS = 6, PAPER_COST = 30;

// ───────── a jar of one's own ─────────
export const OWN_COLS = [4, 5, 6, 7], OWN_ROWS = [5, 6, 7, 8, 9];
export function shuffled(cols: number, rows: number, kinds: number, rnd: () => number): Jar {
  for (;;) {
    const j: Jar = Array.from({ length: cols }, () => []);
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const fit = KINDS.slice(0, kinds).filter((k) => { j[c].push(k); const bad = heaps(j).length > 0; j[c].pop(); return !bad; }); if (!fit.length) { r = rows; break; } j[c].push(fit[Math.floor(rnd() * fit.length)]); }
    if (j.every((c) => c.length === rows)) return j;
  }
}
/** Plays a jar many times, each time a little differently, and tells the most that ever went into the bag. */
export function most(jar: Jar, bites: number, tries: number, rnd: () => number): { packed: number; way: Cell[] } {
  let top = { packed: 0, way: [] as Cell[] };
  for (let t = 0; t < tries; t++) {
    let j = jar, left = bites, sum = 0; const way: Cell[] = [], calm = t % 3 === 0 ? 0 : t % 3 === 1 ? 2 : 5;
    while (!finished(j, left)) {
      let best: Bite | null = null, at: Cell = { c: 0, r: 0 }, v = -1;
      for (let c = 0; c < j.length; c++) for (let r = 0; r < j[c].length; r++) if (canEat(j, { c: c, r: r }, left)) { const b = bite(j, { c: c, r: r }), w = b.packed - 2 * (costOf(j[c][r]) - 1) + rnd() * calm; if (w > v) { v = w; best = b; at = { c: c, r: r }; } }
      if (!best) break; left -= costOf(j[at.c][at.r]); sum += best.packed; way.push(at); j = best.jar;
    }
    if (sum > top.packed) top = { packed: sum, way: way };
  }
  return top;
}
/** A jar as a string that can be handed on: size, bites, then two sweets in one letter. */
const ABC = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_*';
export function pack(j: Jar, bites: number): string { const rows = Math.max(...j.map((c) => c.length)), all: number[] = []; for (const c of j) for (let r = 0; r < rows; r++) all.push(KINDS.indexOf(c[r] ?? 'H')); if (all.length % 2) all.push(0); let s = `${j.length}${rows}${ABC[bites]}`; for (let i = 0; i < all.length; i += 2) s += ABC[all[i] * 8 + all[i + 1]]; return s; }
export function unpack(s: string): { jar: Jar; bites: number } | null {
  const cols = Number(s[0]), rows = Number(s[1]), bites = ABC.indexOf(s[2]); if (!OWN_COLS.includes(cols) || !OWN_ROWS.includes(rows) || bites < 1 || bites > 15 || s.length !== 3 + Math.ceil((cols * rows) / 2)) return null;
  const all: number[] = []; for (const c of s.slice(3)) { const n = ABC.indexOf(c); if (n < 0 || n > 63) return null; all.push(n >> 3, n & 7); }
  return { jar: Array.from({ length: cols }, (_, c) => all.slice(c * rows, (c + 1) * rows).map((n) => KINDS[n])), bites: bites };
}
