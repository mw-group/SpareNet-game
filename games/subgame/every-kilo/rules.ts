// A summer at the hut without any drawing: what is carried up, who comes, what is there in the evening.
// A day is three small pieces of data: what goes on the frame, how many are let in, who goes without if something is short.

export type Good = 'rice' | 'gas' | 'drink' | 'water' | 'wood' | 'cell';
/** One piece as it is lifted onto the frame: its weight, how many people it is for, its price down in the valley. */
export const GOODS: Record<Good, { kg: number; heads: number; price: number }> = { rice: { kg: 2.7, heads: 3, price: 5.4 }, gas: { kg: 1.6, heads: 5, price: 2.4 }, drink: { kg: 1.5, heads: 3, price: 3.3 }, water: { kg: 3, heads: 1, price: 0 }, wood: { kg: 2, heads: 0, price: 0 }, cell: { kg: 2, heads: 0, price: 0 } };
export type Work = 'frame' | 'butt' | 'bunk6' | 'solar' | 'gaku' | 'cellar' | 'tank' | 'rope' | 'bunk8' | 'privy' | 'stove' | 'net' | 'shade' | 'cups' | 'steps' | 'lamp' | 'bridge' | 'mats' | 'swing' | 'board' | 'screen' | 'crate' | 'stage' | 'sled' | 'bench' | 'chair';
export interface Job { id: Work; money: number; kg: number }
const j = (id: Work, money: number, kg: number): Job => ({ id, money, kg });
export const JOBS: Job[] = [j('frame', 80, 8), j('butt', 130, 18), j('bunk6', 190, 46), j('solar', 260, 24), j('gaku', 340, 0), j('cellar', 420, 60), j('tank', 520, 56), j('rope', 640, 96), j('bunk8', 850, 70), j('privy', 900, 60), j('stove', 1000, 110)];

export type Sky = 'c' | 'r' | 's';
export type Sign = 'cap' | 'low' | 'halo' | 'swallow' | 'dew' | 'purple';
export type Guest = 'teacher' | 'painter' | 'father' | 'post' | 'driver' | 'clerk' | 'cello' | 'gran';
export interface Season { id: number; sky: string; wind: number[]; jobs: Job[]; /** Regular guests: day → who. */ visits: Partial<Record<number, Guest>>; /** The day's small thing: day → its number. */ little: number[] }
export const VISITS: Partial<Record<number, Guest>> = { 3: 'teacher', 6: 'father', 8: 'painter', 11: 'post', 16: 'driver', 18: 'clerk', 22: 'cello', 23: 'teacher', 24: 'gran', 26: 'painter', 27: 'father', 29: 'post', 33: 'driver', 36: 'clerk', 38: 'cello', 40: 'gran', 41: 'father', 43: 'teacher', 46: 'painter', 47: 'post', 52: 'clerk', 53: 'driver', 56: 'cello', 59: 'gran' };
export const SEASONS: Season[] = [
  { id: 0, sky: 'cccss' + 'crcrc' + 'crcrr' + 'ccccc' + 'scccc' + 'ccccr' + 'cccsc' + 'ccccc' + 'ccccc' + 'ccsrs' + 'ccccr' + 'ccscr', wind: [44, 52], jobs: JOBS, visits: VISITS, little: [2, 9, 13, 20, 25, 28, 31, 35, 39, 44, 45, 49, 52, 54, 57, 60] },
  { id: 1, sky: 'ccccrcccccccrcccrccr', wind: [9], jobs: [j('net', 510, 20), j('shade', 700, 30), j('cups', 380, 12)], visits: { 5: 'teacher', 12: 'post', 18: 'driver' }, little: [] },
  { id: 2, sky: 'ccrccccrccsccrccccsc', wind: [14], jobs: [j('steps', 580, 40), j('lamp', 450, 10), j('bridge', 830, 48)], visits: { 4: 'clerk', 11: 'father', 17: 'post' }, little: [] },
  { id: 3, sky: 'crccccrccscrcccccrcc', wind: [7], jobs: [j('mats', 580, 36), j('swing', 380, 16), j('board', 510, 14)], visits: { 3: 'painter', 10: 'gran', 19: 'teacher' }, little: [] },
  { id: 4, sky: 'ccrccccrcccscccrcccc', wind: [10], jobs: [j('screen', 640, 18), j('crate', 510, 24), j('stage', 900, 44)], visits: { 2: 'driver', 12: 'cello', 20: 'painter' }, little: [] },
  { id: 5, sky: 'cccrccsccrccccrccscc', wind: [5, 16], jobs: [j('sled', 510, 16), j('bench', 450, 26), j('chair', 770, 30)], visits: { 3: 'gran', 9: 'clerk', 15: 'father', 20: 'gran' }, little: [] },
];

export interface Night { guests: number; fed: number; warm: number; drank: number; merry: number; crowd: number; sat: number; earned: number }
export interface Hut { season: number; day: number; rep: number; money: number; /** In people: meals, warm meals, drinks; water in litres. */ rice: number; gas: number; drink: number; water: number; done: Work[]; job: Work | null; left: number; guests: number; mule: number; muleToday: boolean; last: Partial<Record<Good, number>>; nights: Night[]; cells: number; debt: number; aid: number; lost: number; slept: number }
export const fresh = (season: number, done: Work[] = []): Hut => ({ season, day: 1, rep: season ? 62 : 50, money: season ? 260 : 90, rice: 2, gas: 0, drink: 0, water: 0, done: [...done], job: null, left: 0, guests: 0, mule: 0, muleToday: false, last: {}, nights: [], cells: 0, debt: 0, aid: 0, lost: 0, slept: 0 });
export function begin(season: number, done: Work[] = []): Hut { const h = fresh(season, done); h.water = tankOf(h); return h; }

export const seasonOf = (h: Hut): Season => SEASONS[h.season];
export const DAYS = (h: Hut): number => seasonOf(h).sky.length;
export const skyOf = (h: Hut, day = h.day): Sky => (seasonOf(h).sky[day - 1] ?? 'c') as Sky;
export const windy = (h: Hut, day = h.day): boolean => seasonOf(h).wind.includes(day);
export const weekend = (day: number): boolean => day % 7 === 6 || (day % 7 === 0 && day > 0);
const has = (h: Hut, w: Work): boolean => h.done.includes(w);
export const tankOf = (h: Hut): number => 130 + (has(h, 'butt') ? 100 : 0) + (has(h, 'tank') ? 200 : 0) + (has(h, 'net') ? 60 : 0);
export const bedsOf = (h: Hut): number => 10 + (has(h, 'bunk6') ? 6 : 0) + (has(h, 'bunk8') ? 8 : 0);
export const mostGuests = (h: Hut): number => Math.floor(bedsOf(h) * (has(h, 'mats') ? 1.5 : 1.4));
/** How many meals, warm meals and drinks fit into the store; the cellar holds seventy kilos more. */
export const storeOf = (h: Hut): number => 55 + (has(h, 'cellar') ? 70 : 0);
export const stored = (h: Hut): number => h.rice * 0.9 + h.gas * 0.32 + h.drink * 0.5;
/** Who carries today, and how much. */
export interface Back { id: 'you' | 'gaku' | 'rope' | 'mule'; kg: number }
export function backs(h: Hut): Back[] {
  const s = skyOf(h); if (s === 's') return []; const rocks = h.season === 2 && h.day >= 6 && h.day <= 8 && !has(h, 'bridge') ? 0.5 : 1, f = (s === 'r' && !has(h, 'steps') ? 0.75 : 1) * rocks, l: Back[] = [{ id: 'you', kg: (18 + (has(h, 'frame') ? 7 : 0) + (has(h, 'sled') ? 6 : 0) + h.aid) * f }];
  if (has(h, 'gaku') && !(h.season === 5 && h.day >= 4 && h.day <= 15)) l.push({ id: 'gaku', kg: 16 * f }); if (has(h, 'rope') && !windy(h)) l.push({ id: 'rope', kg: 22 }); if (h.muleToday) l.push({ id: 'mule', kg: 30 }); return l.map((b) => ({ ...b, kg: Math.round(b.kg * 10) / 10 }));
}
export const canCarry = (h: Hut): number => backs(h).reduce((a, b) => a + b.kg, 0);
export type Load = Partial<Record<Good, number>>;
export const weigh = (l: Load): number => (Object.keys(l) as Good[]).reduce((a, g) => a + (l[g] ?? 0) * GOODS[g].kg, 0);
/** Puts pieces on the backs one after the other; tells how many found no place. */
export function stack(h: Hut, l: Load): { on: Good[][]; over: number } { const b = backs(h), room = b.map((q) => q.kg + 0.01), on: Good[][] = b.map(() => []); let over = 0; for (const g of ['wood', 'cell', 'rice', 'water', 'gas', 'drink'] as Good[]) for (let k = 0; k < (l[g] ?? 0); k++) { const i = room.findIndex((r) => r >= GOODS[g].kg); if (i < 0) { over++; continue; } room[i] -= GOODS[g].kg; on[i].push(g); } return { on, over }; }
export const costOf = (l: Load): number => (Object.keys(l) as Good[]).reduce((a, g) => a + (l[g] ?? 0) * GOODS[g].price, 0);
/** Pieces of the job still in the valley. */
export const woodLeft = (h: Hut): number => (h.job ? Math.ceil(h.left / GOODS.wood.kg) : 0);
/** The film people want charged cells every day of their stay. */
export const cellsAsked = (h: Hut): number => (h.season === 4 && h.day >= 5 && h.day <= 14 && skyOf(h) !== 's' ? (has(h, 'crate') ? 2 : 3) : 0);

export const jobOf = (h: Hut, id: Work): Job => seasonOf(h).jobs.find((q) => q.id === id)!;
export const open = (h: Hut): Job[] => seasonOf(h).jobs.filter((q) => !h.done.includes(q.id));
export function choose(h: Hut, id: Work): boolean { const q = jobOf(h, id); if (h.job || h.money < q.money) return false; h.money -= q.money; h.job = id; h.left = q.kg; if (!q.kg) finishJob(h); return true; }
/** The last board has arrived: it stands. */
export function finishJob(h: Hut): Work | null { if (!h.job || h.left > 0.01) return null; const w = h.job; h.done.push(w); h.job = null; h.left = 0; if (w === 'privy') h.rep += 6; if (w === 'board' || w === 'swing' || w === 'bench' || w === 'stage' || w === 'lamp') h.rep += 3; return w; }
export const muleFree = (h: Hut): boolean => !h.season && h.day >= 41 && skyOf(h) !== 's' && h.day - h.mule >= 5 && h.money >= 150 && !h.muleToday;
export function hire(h: Hut): boolean { if (!muleFree(h)) return false; h.money -= 150; h.mule = h.day; h.muleToday = true; return true; }

/** The load arrives on top. The owner of the shop below gives credit for one sack when there is no money. */
export function carry(h: Hut, l: Load): void {
  const cost = costOf(l); h.money -= cost; h.last = { ...l }; const room = storeOf(h), put = (k: 'rice' | 'gas' | 'drink', g: Good, per: number): void => { let n = (l[g] ?? 0) * GOODS[g].heads; if (k === 'gas' && has(h, 'solar')) n /= 0.6; const fit = Math.max(0, (room - stored(h)) / per); h.lost += Math.max(0, n - fit); h[k] += Math.min(n, fit); }; put('rice', 'rice', 0.9); put('gas', 'gas', 0.32); put('drink', 'drink', 0.5);
  h.water = Math.min(tankOf(h), h.water + (l.water ?? 0) * 3); h.cells += l.cell ?? 0; if (h.job) h.left = Math.max(0, h.left - (l.wood ?? 0) * GOODS.wood.kg);
}
/** How many would like to stay tonight. */
export function wants(h: Hut, day = h.day): number { const s = skyOf(h, day); if (s === 's') return day === h.day ? Math.min(mostGuests(h), Math.round(h.guests * 0.85)) : 0; const d = h.season ? 34 : day; let n = Math.min(21, 5 + (16 * d) / 45) * (0.5 + h.rep / 100) * (weekend(day) ? 1.45 : 1) * (s === 'r' ? 0.55 : 1); if (h.season === 3 && (day === 9 || day === 11)) n = 30; if (h.season === 4 && day >= 5 && day <= 14) n = 12 + n * 0.4; return Math.round(n); }
/** The children drink no beer and eat for one and a half. */
export const kids = (h: Hut): boolean => h.season === 3 && (h.day === 9 || h.day === 11);
export const waterEach = (h: Hut): number => (has(h, 'cups') ? 2.4 : 3);

/** What there is tonight, in people. */
export const supper = (h: Hut): { rice: number; gas: number; water: number; drink: number } => ({ rice: Math.floor(h.rice / (kids(h) ? 1.5 : 1) + 0.01), gas: Math.floor(h.gas + 0.01), water: Math.floor(h.water / waterEach(h) + 0.01), drink: Math.floor(h.drink + 0.01) });
/** The evening with so many guests. The numbers can be smaller than what is there: nobody has to give everything. */
export function evening(h: Hut, n: number, give: { rice?: number; water?: number; drink?: number } = {}): Night {
  const s = supper(h), fed = Math.min(n, s.rice, give.rice ?? 99), warm = Math.min(fed, s.gas), drank = Math.min(n, s.water, give.water ?? 99), merry = kids(h) ? 0 : Math.min(n, s.drink, give.drink ?? 99), crowd = n ? Math.max(0, n - bedsOf(h)) / n : 0; h.rice -= fed * (kids(h) ? 1.5 : 1); h.gas -= warm; h.water -= drank * waterEach(h); h.drink -= merry;
  const p = (v: number): number => (n ? v / n : 1), sat = Math.max(0, Math.min(100, 55 * p(warm + (fed - warm) * 0.5) + 20 * p(drank) + (kids(h) ? 10 : 10 * p(merry)) + 15 + (has(h, 'stove') ? 6 : 0) + (has(h, 'shade') || has(h, 'screen') || has(h, 'chair') ? 3 : 0) - 25 * crowd - 14)); let earned = n * 5 + warm * 3 + (fed - warm) * 1.5 + merry * 3.8; if (h.cells > 0 && cellsAsked(h)) { const c = Math.min(h.cells, cellsAsked(h)); earned += c * 22; h.cells -= c; }
  h.money += earned; h.rep += (sat - h.rep) * Math.min(0.12, (0.05 * n) / 8); h.guests = n; h.slept += n; const r = { guests: n, fed, warm, drank, merry, crowd, sat, earned }; h.nights.push(r); return r;
}
/** Night: rain from the roof, the next page of the calendar. */
export function night(h: Hut): Work | null { const w = finishJob(h), s = skyOf(h), t = tankOf(h); h.water = Math.min(t, h.water + (s === 's' ? t : s === 'r' ? t * 0.45 : 12)); h.muleToday = false; h.aid = 0; h.day++; return w; }

/** What the sky tells, always true: at most two signs. */
export function signs(h: Hut): Sign[] { const d = h.day, l: Sign[] = [], n = DAYS(h); if (d < n) { const t = skyOf(h, d + 1); if (t === 's') l.push('low'); else if (t === 'r') l.push('cap'); if (t !== 's' && d + 1 < n && skyOf(h, d + 2) === 's') l.push('halo'); if (windy(h, d + 1)) l.push('swallow'); if (d + 3 <= n && [1, 2, 3].every((k) => skyOf(h, d + k) === 'c') && !l.length && skyOf(h) !== 'c') l.push('purple'); else if (!l.length && skyOf(h) === 'c') l.push(d + 3 <= n && [1, 2, 3].every((k) => skyOf(h, d + k) === 'c') ? 'purple' : 'dew'); } return l.slice(0, 2); }

/** Small things of the first summer. Returns whether something changed that must be shown. */
export function little(h: Hut): number { if (h.season || !seasonOf(h).little.includes(h.day)) return 0; const d = h.day; if (d === 2) h.rice += 4; if (d === 9) h.water = Math.min(tankOf(h), h.water + 5); if (d === 13) h.drink += 2; if (d === 25) h.gas = Math.floor(h.gas / 2); if (d === 28) { h.water = Math.max(0, h.water - 6); h.rep += 1; } if (d === 31) h.aid = 6; if (d === 35) h.gas += 6; if (d === 39) h.rice += 3; if (d === 54) h.aid = 3; if (d === 20 || d === 57) h.rep += 1; if (d === 45) { const n = Math.min(4, Math.floor(h.drink)); h.drink -= n; h.money += n * 6; } return d; }

// ───────── Computer keepers, for the checking script ─────────
export interface Mind { /** Part of the frame kept for boards. */ wood: number; /** Looks at the sky. */ sky: boolean; /** Lets in only as many as can eat and drink. */ stop: boolean; order?: Work[]; drink?: boolean; gas?: boolean; mule?: boolean; /** Never more people than beds. */ snug?: boolean; blur: number }
export function pack(h: Hut, m: Mind): Load {
  const l: Load = {}, cap = canCarry(h); if (!cap) return l; const tomorrow = m.sky && h.day < DAYS(h) ? skyOf(h, h.day + 1) : 'c', n = Math.min(m.snug ? bedsOf(h) : mostGuests(h), Math.round(wants(h) * (1 + m.blur * (((h.day * 7) % 5) / 2 - 1)))), extra = (tomorrow === 's' ? 0.9 : tomorrow === 'r' ? 0.25 : 0) + (m.sky && h.day + 1 < DAYS(h) && skyOf(h, h.day + 2) === 's' ? 0.3 : 0), need = n * (1 + extra) * (kids(h) ? 1.5 : 1);
  const add = (g: Good, k: number): void => { for (let i = 0; i < k; i++) { const t = { ...l, [g]: (l[g] ?? 0) + 1 }; if (stack(h, t).over || h.money - costOf(t) < -8) return; l[g] = t[g]; } };
  add('cell', cellsAsked(h) - h.cells); const share = Math.floor((cap * m.wood) / 2); add('rice', Math.min(1, Math.ceil((need - h.rice) / 3))); if (h.job) add('wood', Math.min(woodLeft(h), share)); add('rice', Math.max(0, Math.ceil((need - h.rice) / 3) - (l.rice ?? 0))); if (m.gas !== false) add('gas', Math.max(0, Math.ceil((need - h.gas) * (h.done.includes('solar') ? 0.6 : 1) / 5))); if (m.drink !== false && !kids(h)) add('drink', Math.max(0, Math.ceil((n - h.drink) / 3))); if (h.job) add('wood', woodLeft(h) - (l.wood ?? 0)); return l;
}
export function day(h: Hut, m: Mind): Night {
  little(h); if (!h.job) { const l = open(h), q = m.order ? m.order.map((w) => l.find((z) => z.id === w)).find((z) => z) ?? l[0] : l[0]; if (q && h.money >= q.money + 35) choose(h, q.id); } if (m.mule !== false && muleFree(h) && h.job && h.money > 260) hire(h); const l = pack(h, m); carry(h, l); const s = supper(h); let n = Math.min(wants(h), mostGuests(h)); if (skyOf(h) !== 's' && m.stop) { const keep = m.sky && h.day < DAYS(h) && skyOf(h, h.day + 1) === 'c' && h.water < tankOf(h) * 0.5 ? 0.6 : 1; n = Math.min(n, Math.max(3, s.rice), Math.max(3, Math.floor(s.water * keep))); if (m.snug) n = Math.min(n, bedsOf(h)); } const r = evening(h, n); night(h); return r;
}
