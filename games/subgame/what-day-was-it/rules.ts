// The sums behind the game: weekdays, the twelve days worth knowing, how a mind walks from one date to another, and what each lesson asks.
// Weekdays count from 0 = Monday to 6 = Sunday.

export interface Day { y: number; m: number; d: number }
export const leap = (y: number): boolean => (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
export const daysIn = (y: number, m: number): number => (m === 2 ? (leap(y) ? 29 : 28) : m === 4 || m === 6 || m === 9 || m === 11 ? 30 : 31);
export const mod7 = (n: number): number => ((n % 7) + 7) % 7;
/** The day of each month that falls on the weekday of the year. */
export const PINS = [3, 7, 7, 4, 9, 6, 11, 8, 5, 10, 7, 12];
export const pinOf = (y: number, m: number): number => (leap(y) ? (m === 1 ? 4 : m === 2 ? 1 : PINS[m - 1]) : PINS[m - 1]);
/** The weekday shared by those twelve days, the way lessons 10 and 11 teach it. */
export const yearDay = (y: number): number => { const yy = y % 100; return mod7((y >= 2000 ? 1 : 2) + yy + Math.floor(yy / 4)); };
export const weekday = (q: Day): number => mod7(yearDay(q.y) + q.d - pinOf(q.y, q.m));
export const today = (): Day => { const n = new Date(), y = Math.max(2000, Math.min(2098, n.getFullYear())); return { y, m: n.getMonth() + 1, d: n.getDate() }; };
export const dayNo = (): number => { const n = new Date(); return Math.floor((n.getTime() - n.getTimezoneOffset() * 60000) / 86400000); };

/** From the known day to the asked one: whole weeks first, then at most three single days, forward or back. */
export function road(q: Day): { from: number; weeks: number; days: number } { const from = pinOf(q.y, q.m), n = q.d - from, weeks = Math.round(n / 7); return { from, weeks, days: n - weeks * 7 }; }
/** What going from one year to the next (or back) adds: one, and one more if a 29th of February lies between. */
export function years(a: number, b: number): { to: number; add: number }[] { const out: { to: number; add: number }[] = []; for (let y = a; y < b; y++) out.push({ to: y + 1, add: leap(y + 1) ? 2 : 1 }); for (let y = a; y > b; y--) out.push({ to: y - 1, add: leap(y) ? -2 : -1 }); return out; }

/** How the weekday of a year is found: given on the page, known (this year), by walking years, or by the sum of the century. */
export type Way = 'now' | 'given' | 'walk' | 'sum';
export interface Ask extends Day { way: Way }

/** Steps in the head: think of the pin, take the difference, drop the sevens, count to the weekday, and what the year costs. */
export function steps(q: Ask, now: number): number {
  const r = road(q); let n = 1; if (q.d !== r.from) n++; if (r.weeks) n++; if (r.days) n++;
  if (q.way === 'walk') { const k = Math.abs(q.y - now); n += k === 1 ? 1 : 2; if (k >= 7) n++; } if (q.way === 'sum') n += 4; return n;
}

export interface Lesson { walk: number; /** Seconds for the blue ring. */ ring: number; /** Papers earned. */ pay: number; months: number[]; }
const ALL = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], EVEN = [4, 6, 8, 10, 12];
export const LESSONS: Lesson[] = [
  { walk: 6, ring: 10, pay: 20, months: EVEN }, { walk: 6, ring: 10, pay: 20, months: EVEN }, { walk: 9, ring: 13, pay: 22, months: EVEN }, { walk: 6, ring: 13, pay: 22, months: [5, 7, 9, 11] },
  { walk: 6, ring: 12, pay: 22, months: [3, 3, 3, 5, 7, 9, 11, 4] }, { walk: 9, ring: 12, pay: 24, months: [1, 2] }, { walk: 6, ring: 11, pay: 37, months: ALL }, { walk: 6, ring: 13, pay: 27, months: ALL },
  { walk: 6, ring: 17, pay: 23, months: ALL }, { walk: 6, ring: 20, pay: 34, months: ALL }, { walk: 6, ring: 18, pay: 16, months: ALL }, { walk: 0, ring: 15, pay: 60, months: ALL },
];
export const THINK = 6, NEED = 5, GUEST_PAY = 3, EXAM = 20, EXAM_NEED = 18;
export const COVER = 20, MONTH_PRICE = [15, 15, 15, 20, 20, 20, 20, 20, 20, 25, 25, 25], OWN = 10, OWN_MOST = 10;

export type Rnd = () => number;
const pick = <A>(l: A[], r: Rnd): A => l[Math.min(l.length - 1, Math.floor(r() * l.length))];
const wayTo = (y: number, now: number): Way => (y === now ? 'now' : Math.abs(y - now) <= 12 ? 'walk' : 'sum');
export const nextLeap = (y: number): number => { let k = y; while (!leap(k)) k++; return k; };
/** One question of a lesson (0 to 11). `last` holds what was asked before, newest at the end. */
export function ask(l: number, i: number, now: number, last: Ask[], r: Rnd): Ask {
  const L = LESSONS[l], six = last.slice(-(i % 6 || 0)), used = (m: number): boolean => six.some((q) => q.m === m), kinds = new Set(L.months).size;
  for (let t = 0; ; t++) {
    let m = pick(L.months, r), y = now, way: Way = 'now'; if (kinds >= 6 ? used(m) && t < 60 : last.length > 0 && last[last.length - 1].m === m && t < 12) continue;
    if (l === 5) { if (i % 3 === 2) { y = nextLeap(now); way = y === now ? 'now' : 'given'; } } if (l === 7) { y = now + (i % 2 ? -1 : 1); way = 'walk'; } if (l === 8) { const n = 2 + Math.floor(r() * 11); y = now + (r() < 0.6 ? -n : n); way = 'walk'; }
    if (l === 9) { y = 2000 + Math.floor(r() * 100); way = 'sum'; } if (l === 10) { y = 1900 + Math.floor(r() * 100); way = 'sum'; } if (l === 11) { y = 1930 + Math.floor(r() * 110); way = y === now ? 'now' : 'sum'; }
    if (l === 3 && i < 4) m = [5, 9, 7, 11][i]; const pin = pinOf(y, m), n = daysIn(y, m); let d = 1 + Math.floor(r() * n);
    if (l === 0) { const k = i < 3 ? 0 : pick([-2, -1, 1, 2, 3], r); d = pin + k * 7; } if (l === 1) d = pin + pick([-3, -2, -1, 1, 2, 3], r);
    if (d < 1 || d > n || (t < 200 && last.slice(-10).some((q) => q.m === m && q.d === d && q.y === y))) continue; if ((l === 2 || l === 6) && Math.abs(d - pin) < (l === 2 ? 4 : 1) && t < 100) continue;
    return { y, m, d, way };
  }
}
/** Three old questions for a new day: two from the slowest months, one from anywhere learnt. */
export function daily(done: number, slow: number[], now: number, r: Rnd): Ask[] {
  const known = [...new Set(LESSONS.slice(0, Math.max(1, Math.min(done, 7))).flatMap((l) => l.months))], order = known.sort((a, b) => slow[b - 1] - slow[a - 1]).slice(0, 3), out: Ask[] = [];
  for (let i = 0; i < 3; i++) { const l = done > 6 ? Math.min(10, Math.floor(6 + r() * (done - 6))) : Math.max(0, done - 1); let q = ask(l, i, now, out, r); for (let t = 0; t < 80 && i < 2 && (!order.includes(q.m) || out.some((o) => o.m === q.m)); t++) q = ask(l, i, now, out, r); out.push(q); }
  return out;
}
export const wayOf = (q: Day, now: number): Ask => ({ ...q, way: wayTo(q.y, now) });
export const sumOf = (y: number): { base: number; yy: number; four: number; left: number } => { const yy = y % 100, four = Math.floor(yy / 4); return { base: y >= 2000 ? 1 : 2, yy, four, left: (yy + four) % 7 }; };

/** Who comes by, after which lesson, and which day they ask about. y = 0: this year, 1: next year. */
export const GUESTS: { after: number; y: number; m: number; d: number }[] = [
  { after: 1, y: 0, m: 8, d: 8 }, { after: 3, y: 0, m: 12, d: 31 }, { after: 4, y: 0, m: 9, d: 18 }, { after: 5, y: 0, m: 3, d: 3 }, { after: 6, y: 0, m: 2, d: 14 }, { after: 7, y: 0, m: 5, d: 20 }, { after: 8, y: 1, m: 1, d: 1 },
  { after: 9, y: 2025, m: 7, d: 30 }, { after: 9, y: 2019, m: 6, d: 21 }, { after: 9, y: 2024, m: 11, d: 2 }, { after: 9, y: 2028, m: 2, d: 29 }, { after: 10, y: 2031, m: 4, d: 16 }, { after: 10, y: 2003, m: 10, d: 25 }, { after: 10, y: 2008, m: 8, d: 8 },
  { after: 11, y: 1999, m: 12, d: 31 }, { after: 11, y: 1974, m: 9, d: 1 }, { after: 11, y: 1964, m: 2, d: 29 }, { after: 11, y: 1958, m: 7, d: 6 }, { after: 11, y: 1987, m: 3, d: 14 }, { after: 11, y: 1949, m: 5, d: 12 }, { after: 11, y: 1936, m: 11, d: 23 }, { after: 11, y: 1931, m: 1, d: 17 },
];
export const guestAsk = (i: number, now: number): Ask => { const g = GUESTS[i]; return wayOf({ y: g.y < 2 ? now + g.y : g.y, m: g.m, d: g.d }, now); };
