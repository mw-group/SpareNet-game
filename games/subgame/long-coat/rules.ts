// The rules without any picture: one garment, eight owners, at most three pieces of work for each. Cloth never grows back.

/** Length 3 (waist) to 9 (ankle), sleeve 1 (shoulder) to 6 (wrist), tone 0 (raw) to 4 (nearly black), warmth 1 to 5, pieces of cloth in the box. */
export type State = [number, number, number, number, number];
export const LEN = 0, SLEEVE = 1, TONE = 2, WARM = 3, CLOTH = 4;
export const START: State = [9, 6, 0, 3, 0];
export const LOW = [3, 1, 0, 1, 0], HIGH = [9, 6, 4, 5, 99];

export const CUT = 0, CUT2 = 1, TRIM = 2, CUFF = 3, HEM = 4, DYE = 5, LINE = 6, UNLINE = 7;
/** What a craft changes: which measure, by how much, and what it does to the box of cloth. */
export const CRAFTS: [number, number, number][] = [[LEN, -1, 1], [LEN, -2, 2], [SLEEVE, -1, 1], [SLEEVE, 1, -2], [LEN, 1, -3], [TONE, 1, 0], [WARM, 1, -2], [WARM, -1, 1]];
export const HANDS = 3;

export function work(s: State, c: number): State | null {
  const [m, by, cloth] = CRAFTS[c], v = s[m] + by; if (v < LOW[m] || v > HIGH[m] || s[CLOTH] + cloth < 0) return null;
  const t = s.slice() as State; t[m] = v; t[CLOTH] += cloth; return t;
}
/** Why a craft cannot be done: 0 it can, 1 already at the end of the measure, 2 not enough cloth. */
export const refusal = (s: State, c: number): number => (s[CRAFTS[c][0]] + CRAFTS[c][1] < LOW[CRAFTS[c][0]] || s[CRAFTS[c][0]] + CRAFTS[c][1] > HIGH[CRAFTS[c][0]] ? 1 : s[CLOTH] + CRAFTS[c][2] < 0 ? 2 : 0);

/** What somebody wishes: from-to for each measure, null where nothing is said; for cloth only the least. */
export type Wish = ([number, number] | null)[];
/** "l7-8 w4-5 c2": l length, s sleeve, t tone, w warmth, c cloth left over. */
export const wish = (text: string): Wish => { const w: Wish = [null, null, null, null, null]; for (const q of text.split(' ')) { const k = 'lstwc'.indexOf(q[0]), [a, b] = q.slice(1).split('-').map(Number); w[k] = [a, k === CLOTH ? 99 : b ?? a]; } return w; };
export const misses = (s: State, w: Wish): number[] => w.map((r, k) => (r && (s[k] < r[0] || s[k] > r[1]) ? k : -1)).filter((k) => k >= 0);
/** Spools of thread: four when all fits, two when one thing is off, else one. */
export const spools = (off: number): number => (off === 0 ? 4 : off === 1 ? 2 : 1);

export interface Owner { year: number; wish: Wish }
const line = (text: string): Owner[] => text.split(' / ').map((q) => ({ year: Number(q.slice(0, 4)), wish: wish(q.slice(5)) }));
/** Six garments with eight owners each: coat, apron dress, rain cape, shawl, gown, work clothes. */
export const GARMENTS: Owner[][] = [
  line('1931 w1-2 c1 / 1942 t2-3 c2 / 1953 t4 c2 / 1960 l7-8 w4-5 / 1969 w1-2 l4-5 / 1981 w3-4 s3-4 c1 / 1996 s2 w2-3 c1 / 2011 l4-5 w1-2 s3-4 c1'),
  line('1926 t1-2 / 1937 t3-4 c2 / 1948 t4 w4-5 / 1959 w2-3 l4-5 c1 / 1968 w4-5 t3-4 c2 / 1979 s5-6 w2-3 / 1991 l5-6 s2-3 w2-3 / 2006 l4-5 s1 t4'),
  line('1934 w1-2 c1 / 1945 l7-8 w3-4 / 1955 w1-2 l8-9 / 1964 t2-3 l5-6 c1 / 1975 t1-2 w1-2 l3-4 / 1986 s2-3 t2-3 w3-4 / 1998 w1-2 l3-4 t1-2 c1 / 2014 s3-4 t4 l3-4 c1'),
  line('1929 t0-1 w1-2 / 1940 w3-4 t0-1 c2 / 1950 w1-2 l4-5 c1 / 1962 l6-7 t0-1 w1-2 / 1973 w3-4 l4-5 t0-1 c1 / 1985 w2-3 l4-5 t2-3 c1 / 1997 w2-3 t4 l4-5 / 2009 w4-5 t3-4 l5-6'),
  line('1928 l8-9 t0-1 c1 / 1939 w2-3 l4-5 c2 / 1949 w2-3 t0-1 l6-7 / 1961 l4-5 w4-5 s2-3 / 1972 l5-6 w2-3 t1-2 / 1984 s3-4 t3-4 l4-5 / 1999 t3-4 s1 w1-2 c2 / 2012 l3-4 s2-3 t4 w3-4 c2'),
  line('1930 l7-8 w3-4 / 1941 t0-1 l5-6 s4-5 / 1952 t1-2 l3-4 w2-3 / 1963 w3-4 l5-6 t1-2 / 1974 t1-2 w1-2 l5-6 c1 / 1987 t3-4 w1-2 s2-3 / 1999 l4-5 t2-3 w5 s1-2 / 2015 s1-2 t3-4 w2-3 l5-6 c1'),
];
/** Crafts that come one after another while the very first garment is made for the first time. */
export const LEARN: number[][] = [[CUT, UNLINE], [CUT, TRIM, UNLINE, DYE], [CUT, CUT2, TRIM, UNLINE, DYE], [CUT, CUT2, TRIM, UNLINE, DYE, HEM, LINE], [CUT, CUT2, TRIM, UNLINE, DYE, HEM, LINE], [0, 1, 2, 3, 4, 5, 6, 7], [0, 1, 2, 3, 4, 5, 6, 7], [0, 1, 2, 3, 4, 5, 6, 7]];

const key = (s: State): number => (((s[0] * 7 + s[1]) * 5 + s[2]) * 6 + s[3]) * 40 + Math.min(39, s[4]);
/** All results of nought to three pieces of work, each with its shortest way. */
export function reach(s: State, crafts: number[] = [0, 1, 2, 3, 4, 5, 6, 7]): { s: State; way: number[] }[] {
  const seen = new Set([key(s)]), all = [{ s: s, way: [] as number[] }]; let last = all;
  for (let i = 0; i < HANDS; i++) { const next: { s: State; way: number[] }[] = []; for (const q of last) for (const c of crafts) { const t = work(q.s, c); if (!t || seen.has(key(t))) continue; seen.add(key(t)); next.push({ s: t, way: [...q.way, c] }); } all.push(...next); last = next; }
  return all;
}
/** Tells whether everybody from `gen` on can still be satisfied when the garment comes to them in state s. Remembers what it found. */
export function fortune(owners: Owner[]): (s: State, gen: number) => boolean {
  const known = new Map<number, boolean>();
  const can = (s: State, gen: number): boolean => { if (gen >= owners.length) return true; const k = key(s) * 9 + gen, v = known.get(k); if (v !== undefined) return v; let ok = false; for (const q of reach(s)) if (!misses(q.s, owners[gen].wish).length && can(q.s, gen + 1)) { ok = true; break; } known.set(k, ok); return ok; };
  return can;
}
/** The states after each owner. Work that is no longer possible is left out. */
export function replay(ways: number[][]): { states: State[]; ways: number[][] } {
  const states: State[] = [], done: number[][] = []; let s = START; for (const way of ways) { const kept: number[] = []; for (const c of way) { const t = work(s, c); if (t) { s = t; kept.push(c); } } states.push(s); done.push(kept); } return { states: states, ways: done };
}
/** The first owner after whom not everybody could be satisfied any more, or -1. */
export function regret(owners: Owner[], ways: number[][]): number { const can = fortune(owners); return replay(ways).states.findIndex((s, i) => !can(s, i + 1)); }

// ───────── What one sees on the garment ─────────

/** Every unit of length and of sleeve remembers its own tone, so that pieces sewn on stay what they were; 8 is added to the number of a unit that was sewn on later. */
export interface Cloth { body: number[]; arm: number[]; warm: number; box: number[]; seams: number; patched: number }
export const fresh = (): Cloth => ({ body: Array(9).fill(0) as number[], arm: Array(6).fill(0) as number[], warm: 3, box: [], seams: 0, patched: 0 });
export function sew(q: Cloth, c: number): Cloth {
  const n: Cloth = { ...q, body: q.body.slice(), arm: q.arm.slice(), box: q.box.slice() }, take = (k: number): number => { const l = n.box.splice(-k); return l[l.length - 1] ?? 0; };
  if (c === CUT || c === CUT2) for (let i = 0; i <= c; i++) n.box.push(n.body.pop()! & 7);
  if (c === TRIM) n.box.push(n.arm.pop()! & 7); if (c === CUFF) { n.arm.push(take(2) | 8); n.seams++; } if (c === HEM) { n.body.push(take(3) | 8); n.seams++; }
  if (c === DYE) { const dip = (t: number): number => (t & 8) | Math.min(4, (t & 7) + 1); n.body = n.body.map(dip); n.arm = n.arm.map(dip); } if (c === LINE) { take(2); n.warm++; n.patched++; } if (c === UNLINE) { n.warm--; n.box.push(0); } return n;
}
export const sewn = (ways: number[][]): Cloth => ways.flat().reduce(sew, fresh());

// ───────── A family of one's own ─────────

export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/** Eight wishes made the way the others were: about a tenth of everything still possible satisfies them, and at least five ways stay open to the end. */
export function family(seed: number, years: number[]): Owner[] {
  const g = dice(seed), any = <A>(l: A[]): A => l[Math.floor(g() * l.length)]; let alive: State[] = [START]; const out: Owner[] = [];
  for (let i = 0; i < 8; i++) {
    const all = new Map<number, State>(); for (const s of alive.length > 60 ? alive.slice().sort(() => g() - 0.5).slice(0, 60) : alive) for (const q of reach(s)) if (q.way.length) all.set(key(q.s), q.s); const list = [...all.values()]; let best: { w: Wish; ok: State[] } | null = null, gap = 9;
    for (let t = 0; t < 60; t++) {
      const from = any(list), w: Wish = [null, null, null, null, null], n = i < 2 ? 1 : i < 5 ? 2 : 3, ks = [0, 1, 2, 3].sort(() => g() - 0.5).slice(0, n); for (const k of ks) { const lo = Math.max(LOW[k], Math.min(HIGH[k] - 1, from[k] - (g() < 0.5 ? 1 : 0))); w[k] = [lo, lo + 1]; } if (from[CLOTH] > 0 && g() < 0.6) w[CLOTH] = [Math.min(2, from[CLOTH]), 99];
      const ok = list.filter((s) => !misses(s, w).length), d = Math.abs(ok.length / list.length - 0.1) + (ok.length < 5 ? 2 : 0); if (ok.length && d < gap) { gap = d; best = { w: w, ok: ok }; }
    }
    out.push({ year: years[i], wish: best!.w }); alive = best!.ok;
  }
  return out;
}
