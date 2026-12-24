// Who hears whom: tenants, houses, walls, grudges, rent, months, puzzles. No drawing here.

/** Morning, day, evening, night. */
export type Hour = 0 | 1 | 2 | 3;
export type Kind = 'radio' | 'piano' | 'steps' | 'knead' | 'bird' | 'laugh' | 'page' | 'snore' | 'hammer' | 'cry' | 'talk' | 'cricket' | 'none';
export interface Tenant { id: string; month: number; vol: [number, number, number, number]; kind: Kind; sleep: number[]; bear: number; likes: Kind[] }
const t = (id: string, month: number, vol: Tenant['vol'], kind: Kind, sleep: number[], bear: number, likes: Kind[]): Tenant => ({ id, month, vol, kind, sleep, bear, likes });
export const TENANTS: Tenant[] = [
  t('porter', 1, [1, 1, 1, 0], 'radio', [3], 2, ['radio', 'piano']),
  t('girl', 1, [0, 3, 4, 0], 'piano', [3], 2, ['laugh']),
  t('nurse', 1, [0, 0, 1, 1], 'steps', [0, 1], 1, ['piano']),
  t('baker', 2, [4, 1, 0, 2], 'knead', [2], 2, ['radio']),
  t('parrot', 2, [3, 3, 2, 0], 'bird', [3], 2, ['piano', 'laugh']),
  t('brush', 3, [0, 0, 0, 0], 'none', [3], 0, ['bird', 'page']),
  t('twins', 3, [4, 2, 4, 0], 'laugh', [3], 3, ['bird', 'piano']),
  t('fixer', 4, [0, 0, 2, 3], 'radio', [0], 2, ['steps']),
  t('sailor', 4, [2, 1, 2, 2], 'snore', [3], 3, ['radio', 'knead']),
  t('tapper', 5, [0, 2, 4, 0], 'steps', [3], 3, ['piano', 'radio']),
  t('couple', 6, [1, 0, 3, 1], 'laugh', [3], 1, ['piano', 'cricket']),
  t('student', 6, [0, 1, 0, 1], 'page', [0], 0, ['knead']),
  t('joiner', 7, [1, 5, 1, 0], 'hammer', [3], 3, ['radio', 'snore']),
  t('baby', 8, [3, 1, 3, 3], 'cry', [1], 2, ['radio', 'steps']),
  t('voice', 9, [0, 3, 3, 1], 'talk', [0], 1, ['page', 'bird']),
  t('cricket', 9, [0, 0, 2, 3], 'cricket', [0], 2, ['page', 'talk']),
  t('cello', 10, [0, 2, 5, 0], 'piano', [0, 3], 2, ['cricket', 'cry']),
  t('runner', 11, [3, 0, 1, 0], 'steps', [3], 1, ['bird', 'knead']),
  t('lady', 12, [2, 2, 2, 0], 'radio', [3], 4, ['laugh', 'cry', 'talk']),
  t('silent', 13, [0, 0, 0, 0], 'none', [1], 0, ['snore', 'cricket']),
];
export const ALL = TENANTS.length;
export const at = (id: string): number => TENANTS.findIndex((x) => x.id === id);
/** Three of them change while they live here. */
export const CHANGES: { month: number; id: string; to: Partial<Tenant> }[] = [
  { month: 9, id: 'girl', to: { vol: [0, 3, 5, 0] } },
  { month: 11, id: 'parrot', to: { vol: [3, 3, 3, 0], kind: 'piano' } },
  { month: 12, id: 'baby', to: { vol: [3, 1, 2, 0] } },
];
/** The tenants as they are in a month of the first house; `after` means: as they have become. */
export function peopleIn(month: number): Tenant[] { return TENANTS.map((x) => { let y = x; for (const c of CHANGES) if (c.id === x.id && month >= c.month) y = { ...y, ...c.to }; return y; }); }

// ───────── Houses ─────────

export interface House { cols: number; floors: number; /** Cells without a room. */ gone?: number[]; /** A column of open air between two wings. */ court?: number }
export const row = (h: House, r: number): number => Math.floor(r / h.cols);
export const col = (h: House, r: number): number => r % h.cols;
export const isRoom = (h: House, r: number): boolean => r >= 0 && r < h.cols * h.floors && !(h.gone ?? []).includes(r) && col(h, r) !== h.court;
export const rooms = (h: House): number[] => Array.from({ length: h.cols * h.floors }, (_, i) => i).filter((r) => isRoom(h, r));

export type Feast = 'none' | 'summer' | 'snow' | 'kites' | 'newyear';
/** Rugs lie in rooms; shelves stand on the wall to the right of a room. */
export interface Fit { rugs: number[]; shelves: number[] }
export const NOFIT: Fit = { rugs: [], shelves: [] };
/** How much of a sound is lost on its way; 99 means nothing arrives. */
export function loss(h: House, from: number, to: number, fit: Fit = NOFIT, feast: Feast = 'none'): number {
  if (from === to) return 99;
  const dr = row(h, to) - row(h, from), dc = col(h, to) - col(h, from), a = Math.abs(dc); let l = 99;
  if (h.court !== undefined && (col(h, from) - h.court) * (col(h, to) - h.court) < 0) l = a === 2 ? (dr === 0 ? 1 : Math.abs(dr) === 1 ? 2 : 99) : 99;
  else if (dc === 0) l = dr === -1 ? 1 : dr === 1 ? 2 : dr === -2 ? 3 : dr === 2 ? 4 : 99;
  else if (dr === 0) l = a === 1 ? (feast === 'summer' ? 1 : 2) : a === 2 ? 4 : 99;
  else if (Math.abs(dr) === 1 && a === 1) l = 3;
  if (l === 99) return 99;
  if (dr < 0 && fit.rugs.includes(from)) l++;
  if (dr === 0) for (let c = Math.min(from, to); c < Math.max(from, to); c++) if (fit.shelves.includes(c)) l++;
  return l + (feast === 'snow' ? 1 : 0);
}
/** What a feast does to a tenant for that month. */
export function feasted(p: Tenant, feast: Feast): Tenant {
  if (feast === 'kites') return { ...p, vol: [p.vol[0], 0, p.vol[2] ? p.vol[2] + 1 : 0, p.vol[3]], sleep: p.sleep.filter((x) => x !== 1) };
  if (feast === 'newyear') return { ...p, vol: [p.vol[0], p.vol[1], p.vol[2] ? p.vol[2] + 1 : 0, p.vol[3]], sleep: p.sleep.filter((x) => x !== 3) };
  return p;
}

// ───────── Hearing ─────────

export interface Heard { from: number; to: number; hour: Hour; loud: number; how: 'woken' | 'loud' | 'like' | 'fine'; grudge: number }
/** Who lives where: room → tenant. */
export type Plan = Record<number, number>;
export function hear(a: Tenant, b: Tenant, l: number, hour: Hour): Omit<Heard, 'from' | 'to' | 'hour'> | null {
  const loud = a.vol[hour] - l; if (loud < 1 || a.kind === 'none') return null;
  if (b.sleep.includes(hour)) return { loud, how: 'woken', grudge: loud };
  if (b.likes.includes(a.kind)) return { loud, how: 'like', grudge: 0 };
  return loud > b.bear ? { loud, how: 'loud', grudge: loud - b.bear } : { loud, how: 'fine', grudge: 0 };
}
export function listen(h: House, people: Tenant[], plan: Plan, fit: Fit = NOFIT, feast: Feast = 'none'): Heard[] {
  const out: Heard[] = [], in_ = Object.keys(plan).map(Number);
  for (const f of in_) for (const g of in_) { const l = loss(h, f, g, fit, feast); if (l > 5) continue; for (const hour of [0, 1, 2, 3] as Hour[]) { const x = hear(people[plan[f]], people[plan[g]], l, hour); if (x) out.push({ from: plan[f], to: plan[g], hour, ...x }); } }
  return out;
}
export interface Account { grudge: number; perHour: number[]; each: Record<number, { grudge: number; likes: Kind[]; rent: number }>; rent: number; heard: Heard[]; likes: number }
export function account(h: House, people: Tenant[], plan: Plan, fit: Fit = NOFIT, feast: Feast = 'none'): Account {
  const heard = listen(h, people, plan, fit, feast), each: Account['each'] = {}, perHour = [0, 0, 0, 0]; let grudge = 0, rent = 0, likes = 0;
  for (const p of Object.values(plan)) each[p] = { grudge: 0, likes: [], rent: 0 };
  for (const x of heard) { const e = each[x.to]; e.grudge += x.grudge; grudge += x.grudge; perHour[x.hour] += x.grudge; const k = people[x.from].kind; if (x.how === 'like' && !e.likes.includes(k)) e.likes.push(k); }
  for (const e of Object.values(each)) { const n = Math.min(2, e.likes.length); likes += n; e.rent = Math.max(2, 10 + 3 * n - 4 * e.grudge); rent += e.rent; }
  return { grudge, perHour, each, rent, heard, likes };
}

// ───────── Months ─────────

export interface Month { people: number[]; house: House; limit: number; build: number; feast: Feast }
const H = (floors: number, cols: number): House => ({ cols, floors });
const SIZES: [number, number, number, number][] = [[2, 2, 2, 40], [3, 2, 2, 70], [3, 3, 3, 0], [3, 3, 4, 150], [4, 3, 3, 0], [4, 3, 5, 250], [4, 4, 4, 0], [4, 4, 5, 360], [5, 4, 5, 0], [5, 4, 7, 0], [5, 4, 7, 0], [5, 4, 7, 600], [6, 4, 6, 0]];
export const MONTHS: Month[] = SIZES.map(([f, c, limit, build], i) => ({ people: TENANTS.map((_, k) => k).filter((k) => TENANTS[k].month <= i + 1), house: H(f, c), limit, build, feast: 'none' }));
/** The second house: two wings of two rooms, six and four floors high, and open air between them. */
export const COURT: House = { cols: 5, floors: 6, court: 2, gone: [23, 24, 28, 29] };
const ORDER2 = ['porter', 'sailor', 'twins', 'nurse', 'brush', 'parrot', 'baker', 'girl', 'student', 'lady', 'tapper', 'couple', 'joiner', 'cricket', 'fixer', 'voice', 'runner', 'cello', 'baby', 'silent'].map(at);
const COURT_M: [number, number, Feast][] = [[8, 0, 'none'], [10, 0, 'none'], [11, 1, 'summer'], [12, 1, 'none'], [14, 1, 'snow'], [15, 2, 'none'], [16, 4, 'kites'], [17, 4, 'none'], [18, 7, 'newyear'], [20, 9, 'none']];
export const MONTHS2: Month[] = COURT_M.map(([n, limit, feast]) => ({ people: ORDER2.slice(0, n), house: COURT, limit, build: 0, feast }));
export const PRICE = 26, MOVE = 5, START = 40;

// ───────── Finding a plan ─────────

export const dice = (seed: number): (() => number) => { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; };
/** Looks for a plan with little grudge by swapping; always the same answer for the same dice. */
export function solve(h: House, people: Tenant[], who: number[], tries: number, rnd: () => number, fit: Fit = NOFIT, feast: Feast = 'none', goal = 0): { plan: Plan; grudge: number } {
  const rs = rooms(h), n = rs.length, m = who.length, L: number[][] = rs.map((a) => rs.map((b) => loss(h, a, b, fit, feast))), near = L.map((l) => l.map((v, i) => (v < 6 ? i : -1)).filter((i) => i >= 0));
  const G = who.map((a) => who.map((b) => Array.from({ length: 6 }, (_, l) => ([0, 1, 2, 3] as Hour[]).reduce<number>((s, x) => s + (hear(people[a], people[b], l, x)?.grudge ?? 0), 0))));
  const back = near.map((_, i) => near.map((l, j) => (l.includes(i) ? j : -1)).filter((j) => j >= 0));
  const spot: number[] = Array.from({ length: n }, (_, i) => (i < m ? i : -1)); for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [spot[i], spot[j]] = [spot[j], spot[i]]; }
  const of = (i: number): number => { const a = spot[i]; if (a < 0) return 0; let s = 0; for (const j of near[i]) if (spot[j] >= 0) s += G[a][spot[j]][L[i][j]]; for (const j of back[i]) if (spot[j] >= 0) s += G[spot[j]][a][L[j][i]]; return s; };
  const both = (i: number, j: number): number => { const a = spot[i], b = spot[j]; let s = 0; if (a >= 0 && b >= 0) { if (L[i][j] < 6) s += G[a][b][L[i][j]]; if (L[j][i] < 6) s += G[b][a][L[j][i]]; } return s; };
  let now = 0; for (let i = 0; i < n; i++) if (spot[i] >= 0) for (const j of near[i]) if (spot[j] >= 0) now += G[spot[i]][spot[j]][L[i][j]];
  let best = now, keep = [...spot];
  for (let k = 0; k < tries && best > goal; k++) {
    const heat = 2.2 * (1 - k / tries) ** 1.5 + 0.12, i = Math.floor(rnd() * n), j = Math.floor(rnd() * n); if (i === j || (spot[i] < 0 && spot[j] < 0)) continue;
    const was = of(i) + of(j) - both(i, j); [spot[i], spot[j]] = [spot[j], spot[i]]; const is = of(i) + of(j) - both(i, j), d = is - was;
    if (d <= 0 || rnd() < Math.exp(-d / heat)) { now += d; if (now < best) { best = now; keep = [...spot]; } } else [spot[i], spot[j]] = [spot[j], spot[i]];
  }
  const plan: Plan = {}; keep.forEach((a, i) => { if (a >= 0) plan[rs[i]] = who[a]; }); return { plan, grudge: best };
}

// ───────── Puzzles: an empty house, no rugs, not one grudge ─────────

export interface Puzzle { id: string; house: House; who: number[] }
const z = (id: string, floors: number, cols: number, who: string): Puzzle => ({ id, house: H(floors, cols), who: who.split(' ').map(at) });
export const PUZZLES: Puzzle[] = [
  z('supper', 2, 3, 'twins girl cricket porter voice'),
  z('early', 3, 2, 'sailor porter baker parrot girl runner'),
  z('low', 2, 4, 'twins cricket sailor lady nurse parrot joiner'),
  z('strings', 3, 3, 'cello runner sailor couple parrot girl porter joiner'),
  z('tall', 4, 2, 'couple joiner parrot lady sailor porter nurse brush'),
  z('light', 5, 2, 'parrot porter sailor brush couple runner girl cello silent'),
  z('exam', 3, 4, 'porter brush sailor tapper student couple runner cello baker lady'),
  z('moon', 3, 4, 'runner fixer porter parrot cricket lady silent sailor baker couple voice'),
];
/** House number n: always the same house for everybody, and always one that can be made quiet. */
export function numbered(n: number): Puzzle {
  const sizes = [[2, 3], [3, 2], [3, 3], [2, 4], [4, 2], [4, 3], [3, 4], [5, 2], [4, 4]];
  for (let a = 0; ; a++) {
    const rnd = dice(n * 97 + a + 1), [f, c] = sizes[Math.min(sizes.length - 1, Math.floor(rnd() * Math.min(sizes.length, 3 + n / 4)))], h = H(f, c), left = TENANTS.map((_, i) => i), who: number[] = [], many = Math.max(4, Math.round(f * c * (0.72 + rnd() * 0.16)) - Math.floor(a / 6));
    while (who.length < many) who.push(left.splice(Math.floor(rnd() * left.length), 1)[0]);
    if (solve(h, TENANTS, who, 5000, rnd).grudge === 0) return { id: 'n' + n, house: h, who };
  }
}
