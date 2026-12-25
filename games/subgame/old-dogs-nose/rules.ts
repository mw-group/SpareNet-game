// The rules of What the Old Dog Knows: who was where at which hour, what the rain left of it, and what a nose can conclude. No drawing here.
export type Who = 'bean' | 'mai' | 'qi' | 'fang' | 'su' | 'shui' | 'bai' | 'head' | 'gran';
export type Place = 'bakery' | 'workshop' | 'pharmacy' | 'school' | 'barn' | 'post' | 'tailor' | 'home' | 'square' | 'lane' | 'bridge' | 'pond' | 'quay' | 'orchard' | 'hill';
export type Thing = 'basket' | 'ruler' | 'key' | 'chest' | 'whistle' | 'letter' | 'horse' | 'radio' | 'ticket' | 'frame' | 'sweater' | 'scarf';
export type Knack = 'slow' | 'deep' | 'wind' | 'sleep' | 'both' | 'wait';
export const FOLK: Who[] = ['bean', 'mai', 'qi', 'fang', 'su', 'shui', 'bai', 'head', 'gran'];
export const ROOFED: Place[] = ['bakery', 'workshop', 'pharmacy', 'school', 'barn', 'post', 'tailor', 'home'], OPEN: Place[] = ['square', 'lane', 'bridge', 'pond', 'quay', 'orchard', 'hill'];
export const roofed = (p: Place): boolean => ROOFED.includes(p);
/** One morning. Paths: six places from six to eleven o'clock, as numbers of `places`. */
export interface Case { thing: Thing; places: Place[]; roads: [number, number][]; rain: number[]; folk: { who: Who; path: number[] }[]; path: number[]; /** Who carried it, one after the other. */ took: Who[]; bones: number; /** Naps that are allowed for the paw print. */ rest: number }
const LETTER = 'ABCDEFGHIJ', num = (s: string): number[] => [...s].map((c) => LETTER.indexOf(c));
const NAME: Record<string, Who> = { b: 'bean', m: 'mai', q: 'qi', f: 'fang', s: 'su', w: 'shui', t: 'bai', h: 'head', g: 'gran' };
const morning = (thing: Thing, places: string, roads: string, rain: number[], folk: string, path: string, took: string, bones = 3): Case => ({ thing: thing, places: places.split(' ') as Place[], roads: roads.split(' ').map((r) => num(r) as [number, number]), rain: rain, folk: folk.split(' ').map((s) => ({ who: NAME[s[0]], path: num(s.slice(1)) })), path: num(path), took: [...took].map((c) => NAME[c]), bones: bones, rest: thing === 'sweater' ? 1 : 0 });
export const CASES: Case[] = [
  morning('basket', 'bakery lane barn post bridge', 'AE AB BE BD CD CE', [], 'bAECEBA qDDDBBD', 'AECCCC', 'b', 2),
  morning('ruler', 'square lane tailor school workshop', 'AC AE BD BE BC DE', [], 'fCBEAEB tBCCCAC bACACAA', 'CBEEEE', 'f', 2),
  morning('key', 'lane school square bridge pond bakery', 'AB AC BC BD CD CE CF DF DE', [], 'wBDEEDB hCFFFFF mBCABAC', 'BDEEDD', 'w', 2),
  morning('chest', 'quay square post bakery pharmacy tailor', 'AD AC BE BF CF CD EF', [7], 'qCDADCF sEEFBBE fBFFFFE tFBEBBB', 'CDADCC', 'q'),
  morning('whistle', 'school square pond bridge bakery post barn', 'AB AD BF BD BE CG CD DG EF', [8], 'bCGDADC wDABBDB hFFEFEB mFBBDGC', 'GGDADC', 'b'),
  morning('letter', 'square bridge lane quay tailor post pharmacy', 'AC AE BF BD CE CD CG DF EG', [], 'tEACAEA qFBFDBF fCEGCDF sBDCGCG', 'EACGCG', 'ts'),
  morning('horse', 'square bakery workshop post pond school orchard barn', 'AB AE AC BE CG DH DF EG FH FG', [7], 'hFHHFGC fCAEBEG bCCGCGC wABEBEE mEBACAB', 'HHHFGG', 'h'),
  morning('radio', 'square bridge pharmacy post lane hill quay school', 'AH AC BD BG BF CE DF EG FH', [8], 'sECACEG fEGBBBG qGEGEEG tGBFFBG bHHAHFD', 'CCAHFF', 'sb'),
  morning('ticket', 'square bakery pond lane bridge quay pharmacy orchard school', 'AH AI BD BG CI CG DE DG DF EF GI HI', [7], 'mBDEDBB wIIAHIA hIAAIII sGICGBG qFEFDDF', 'BDEDDF', 'mq'),
  morning('frame', 'square school pond bridge barn pharmacy workshop post lane', 'AI AE BC BI CI DF DE DH EG FH GH', [7], 'fGHGEAE wGEDEDE tIAICIB hAEAICI bDDHFHF sFDEGEA', 'GHGEDE', 'fw'),
  morning('sweater', 'square lane tailor bridge post workshop pond orchard hill quay', 'AJ AG AB BF BI CH CE DF DH EG EJ GJ IJ', [8, 9], 'tHCEGAB mFBAGGJ qIJEEEG wGAJJIB fDFBFFB sECHDHC', 'HCEGGJ', 'tm'),
  morning('scarf', 'square post school home pond bridge hill lane quay orchard', 'AJ AG AD BI BJ CH CI DJ EH EG FH FG', [7, 9], 'gDJDJBB hGEHCHF wGFGEGE fFHCHFH qICIICI bCIBJAG mEHHHCI', 'DJDJAG', 'gb'),
];
export const PRICE: Record<Knack, number> = { slow: 3, deep: 3, wind: 4, sleep: 5, both: 3, wait: 4 };
export const KNACKS: Knack[] = ['slow', 'deep', 'both', 'wind', 'wait', 'sleep'];
export const USES: Partial<Record<Knack, number>> = { slow: 2, deep: 1, both: 1, wait: 1 };
export const BREATH = 12, LONG_BREATH = 18, WALK = 4;

// ───────── what is in the air at noon ─────────

/** How fresh the smell of a path still is at a place, 0 to 7. */
export function fresh(c: Case, path: number[], at: number): number { const i = path.lastIndexOf(at); if (i < 0) return 0; let v = i + 2; if (!roofed(c.places[at])) for (const r of c.rain) if (i + 6 <= r) v -= 3; return Math.max(0, v); }
/** Row 0 is the thing, the others the people in their order. */
export const air = (c: Case): number[][] => [c.places.map((_, p) => p === c.path[5] ? 8 : fresh(c, c.path, p)), ...c.folk.map((f) => c.places.map((_, p) => fresh(c, f.path, p)))];

// ───────── what the dog knows ─────────

/** Not known; there, but not how fresh. */
export const NONE = -1, SOME = 9;
export interface Nose { know: number[][]; been: boolean[]; at: number; sniffs: number; left: number; naps: number; knacks: Knack[]; uses: Partial<Record<Knack, number>>; asked: number[]; brought: number[] }
export const breath = (k: Knack[]): number => k.includes('sleep') ? LONG_BREATH : BREATH;
export function begin(c: Case, knacks: Knack[] = []): Nose { const n: Nose = { know: air(c).map((r) => r.map(() => NONE)), been: c.places.map(() => false), at: c.path[0], sniffs: 0, left: breath(knacks), naps: 0, knacks: [...knacks], uses: Object.fromEntries(knacks.filter((k) => USES[k]).map((k) => [k, USES[k]])), asked: [], brought: [] }; arrive(c, n, n.at); return n; }
export const near = (c: Case, p: number): number[] => c.roads.flatMap(([a, b]) => a === p ? [b] : b === p ? [a] : []).sort((a, b) => a - b);
/** Where one may walk: beside a place one has been to. */
export const open = (c: Case, n: Nose, p: number): boolean => n.been[p] || near(c, p).some((q) => n.been[q]);
/** How many wisps hang over a place: that can be seen without a sniff. */
export const wisps = (c: Case, p: number): number => air(c).filter((r) => r[p] > 0).length;
/** What follows by counting the wisps. */
function settle(c: Case, n: Nose, p: number): void { if (!n.been[p]) return; const k = n.know.map((r) => r[p]), all = wisps(c, p), here = k.filter((v) => v > 0).length, dark = k.filter((v) => v === NONE).length; if (!dark) return; if (here === all) n.know.forEach((r) => { if (r[p] === NONE) r[p] = 0; }); else if (here + dark === all) n.know.forEach((r) => { if (r[p] === NONE) r[p] = SOME; }); }
export function arrive(c: Case, n: Nose, p: number): void { n.at = p; n.been[p] = true; settle(c, n, p); if (n.knacks.includes('wind')) { const a = air(c); for (const q of near(c, p)) if (n.know[0][q] === NONE) n.know[0][q] = a[0][q] ? SOME : 0; } }
/** The sniffs run out: a nap, then a full breath again. Returns whether there was one. */
function tire(n: Nose, by: number): boolean { n.left -= by; if (n.left > 0) return false; n.naps++; n.left = breath(n.knacks); return true; }
export const closed = (v: number): boolean => v !== NONE && v !== SOME;
export function sniff(c: Case, n: Nose, row: number): boolean { n.know[row][n.at] = air(c)[row][n.at]; n.sniffs++; settle(c, n, n.at); return tire(n, 1); }
export function deep(c: Case, n: Nose): boolean { const a = air(c); n.know.forEach((r, i) => { r[n.at] = a[i][n.at]; }); n.uses.deep!--; n.sniffs++; return tire(n, 1); }
/** Going round slowly where the thing was: who has been here and who has not. */
export function slow(c: Case, n: Nose): void { const a = air(c); n.know.forEach((r, i) => { if (r[n.at] === NONE) r[n.at] = a[i][n.at] ? SOME : 0; }); n.uses.slow!--; }
/** One person comes over: under the shoes is every place that still smells of them. */
export function wait(c: Case, n: Nose, row: number): void { const a = air(c); n.know[row] = n.know[row].map((v, p) => v === NONE ? a[row][p] ? SOME : 0 : v); n.uses.wait!--; c.places.forEach((_, p) => settle(c, n, p)); }
/** A person beside the thing, here: older or not. */
export function both(c: Case, n: Nose, row: number): boolean { const a = air(c), older = a[row][n.at] < a[0][n.at] && !(a[0][n.at] === 8 && a[row][n.at] > 0); n.uses.both!--; n.know[row][n.at] = a[row][n.at]; n.know[0][n.at] = a[0][n.at]; settle(c, n, n.at); return older; }

/** Whether a person can have carried the thing past this place, as far as is known. */
export function fits(n: Nose, row: number, p: number): boolean { const t = n.know[0][p], v = n.know[row][p]; if (t === NONE || t === 0) return true; if (v === NONE || v === SOME) return true; if (t === 8 || t === SOME) return v > 0; return v >= t; }
/** Everybody (or every two) that could still have done it. */
export function left(c: Case, n: Nose): number[][] {
  const rows = c.folk.map((_, i) => i + 1), ps = c.places.map((_, p) => p), wrong = (r: number): boolean => n.asked.includes(r);
  if (c.took.length === 1) return rows.filter((r) => !wrong(r) && ps.every((p) => fits(n, r, p))).map((r) => [r]);
  const out: number[][] = []; for (const a of rows) for (const b of rows) if (b > a && !wrong(a) && !wrong(b) && n.brought.every((r) => r === a || r === b) && ps.every((p) => fits(n, a, p) || fits(n, b, p))) out.push([a, b]); return out;
}
export const found = (_c: Case, n: Nose): number => n.know[0].indexOf(8);
export const guilty = (c: Case): number[] => c.took.map((w) => c.folk.findIndex((f) => f.who === w) + 1);
/** Somebody is led to the thing. 'yes' the right one, 'more' right but there was a second, 'no' a scratch behind the ear. */
export function bring(c: Case, n: Nose, row: number): 'yes' | 'more' | 'no' { arrive(c, n, c.path[5]); if (!guilty(c).includes(row)) { if (!n.asked.includes(row)) n.asked.push(row); tire(n, WALK); return 'no'; } n.brought.push(row); return n.brought.length === c.took.length ? 'yes' : 'more'; }
/** Whether what is known rules somebody out altogether; if so, the place that says it best. */
export function ruled(c: Case, n: Nose, row: number): number { if (left(c, n).some((h) => h.includes(row))) return -1; const bad = c.places.map((_, p) => p).filter((p) => !fits(n, row, p)); return bad.sort((a, b) => n.know[0][b] % 9 - n.know[0][a] % 9)[0] ?? 99; }

// ───────── an ordinary morning, made up on the spot ─────────

export function invent(r: () => number): Case {
  const pick = <T>(l: T[], k: number): T[] => { const a = [...l], o: T[] = []; while (o.length < k) o.push(a.splice(Math.floor(r() * a.length), 1)[0]); return o; }, things: Thing[] = ['basket', 'ruler', 'key', 'chest', 'whistle', 'letter', 'horse', 'radio', 'ticket', 'frame', 'sweater', 'scarf'];
  const two = r() < 0.4;
  for (let t = 0; t < 4000; t++) {
    const n = 6 + Math.floor(r() * 4), k = 4 + Math.floor(r() * 3), dry = 2 + Math.floor(r() * 3), places = pick([...pick(ROOFED, dry), ...pick(OPEN, Math.min(7, n - dry))], n), roads: [number, number][] = []; for (let i = 1; i < n; i++) roads.push([Math.floor(r() * i), i]); while (roads.length < n + 2) { const a = Math.floor(r() * n), b = Math.floor(r() * n); if (a < b && !roads.some(([x, y]) => x === a && y === b)) roads.push([a, b]); }
    const c: Case = { thing: pick(things, 1)[0], places: places, roads: roads, rain: r() < 0.6 ? [7 + Math.floor(r() * 2)] : [], folk: [], path: [], took: [], bones: 1, rest: 0 }, go = (from: number): number[] => { const p = [from]; while (p.length < 6) { const at = p[p.length - 1], w = near(c, at); p.push(r() < 0.18 ? at : w[Math.floor(r() * w.length)]); } return p; };
    c.folk = pick(FOLK, k).map((w) => ({ who: w, path: go(Math.floor(r() * n)) })); const [a, b] = c.folk, drop = 3 + Math.floor(r() * 3);
    if (two) { const m = 1 + Math.floor(r() * 3), back = go(a.path[m]).slice(1, m + 1).reverse(), on = go(a.path[m]); b.path = [...back, ...on].slice(0, 6); const end = Math.max(m + 1, drop); c.path = a.path.map((v, h) => h <= m ? v : b.path[Math.min(h, end)]); c.took = [a.who, b.who]; } else { c.path = a.path.map((_, h) => a.path[Math.min(h, drop)]); c.took = [a.who]; }
    c.folk.sort((x, y) => FOLK.indexOf(x.who) - FOLK.indexOf(y.who)); if (new Set(c.path).size < 3 || !sound(c)) continue; return c;
  }
  return CASES[4];
}
/** Exactly one answer when everything is known, and it is the true one. */
export function sound(c: Case): boolean { const n = begin(c); n.know = air(c); n.been.fill(true); const h = left(c, n), g = guilty(c); return h.length === 1 && h[0].length === g.length && h[0].every((r) => g.includes(r)); }
