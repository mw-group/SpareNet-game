// The rules of the house: three families, two of a kind sit still, three that touch begin to talk and have to go.

export type Family = 'R' | 'B' | 'Y';
/** '' an ordinary guest, '2' a pair that wants two seats side by side, 'h' a tall hat (nobody can sit behind it), 'k' a child (first two rows only). */
export type Manner = '' | '2' | 'h' | 'k';
export interface Guest { f: Family; m: Manner; n: number }
export interface Seat { r: number; c: number }
export interface Sitter { f: Family; m: Manner; n: number; mate?: number }
/** Row by row from the stage, seat by seat from the left. */
export type Hall = (Sitter | null)[][];
export interface Show { id: number; rows: number; cols: number; aisle: number; bench: number; need: number; full: number; best: number; guests: Guest[]; way: string; most: number }
export const FAMILIES: Family[] = ['R', 'B', 'Y'];

/** Rows, seats, the aisle comes after this seat (0: none), waiting places, enough, a full house, the most ever found, who comes, one way, what it seats. */
const TABLE: [number, number, number, number, number, number, number, string, string, number][] = [
  [3, 4, 0, 1, 11, 12, 12, 'R R B R B B R B B R R R B B', '1=3-4 2=1-1 3=2-2 4=1-3 5=1-4 6=1-2 7=2-3 8=3-3 9=2-4 10=3-2 11=2-1 12=b 13=3-1', 12],
  [3, 5, 0, 1, 13, 14, 15, 'R R B B R B B R B R B B R R B R R', '1=2-5 2=3-3 3=2-1 4=3-5 5=1-3 6=2-3 7=1-5 8=1-1 9=1-2 10=2-2 11=3-2 12=1-4 13=2-4 14=3-1 15=3-4 16=b', 15],
  [4, 5, 0, 1, 19, 20, 20, 'B R R B Y Y B B Y Y R R B Y B Y Y R R B B R', '1=3-3 2=1-5 3=1-2 4=4-5 5=4-4 6=1-1 7=4-1 8=1-4 9=1-3 10=4-2 11=3-2 12=3-4 13=4-3 14=2-2 15=3-5 16=3-1 17=2-5 18=2-3 19=2-1 20=2-4 21=b', 20],
  [4, 5, 0, 1, 17, 19, 20, 'B B R B B2 R R R R B B B R R B R R R B B R B', '1=4-3 2=2-1 3=2-5 4=1-4 5=3-4 6=4-5 7=3-3 8=1-1 9=4-4 10=1-5 11=2-3 12=1-2 13=2-4 14=2-2 15=3-2 16=3-1 17=1-3 18=4-2 19=4-1 20=b', 20],
  [4, 6, 3, 1, 22, 24, 24, 'Y R B Y R R B R B2 Y B Y R Y2 Y B Y B R Y B R R2', '1=3-1 2=4-2 3=2-1 4=1-5 5=3-4 6=1-3 7=2-6 8=4-6 9=4-4 10=2-3 11=3-3 12=3-5 13=2-5 14=1-1 15=2-4 16=1-4 17=4-1 18=2-2 19=3-2 20=4-3 21=3-6 22=1-6 23=b', 24],
  [4, 6, 3, 2, 22, 23, 24, 'R R B R R B B B B R B R R B R R B R R R R B B R B B R R', '1=4-2 2=4-4 3=4-6 4=2-1 5=1-6 6=3-4 7=4-1 8=1-2 9=4-3 10=2-4 11=1-4 12=4-5 13=2-3 14=1-5 15=1-3 16=2-5 17=3-5 18=3-6 19=3-2 20=1-1 21=b 22=2-6 23=3-3 24=b 25=2-2 26=3-1', 24],
  [5, 6, 0, 2, 28, 29, 30, 'R2 R R Y B Y Y2 R B2 B Y R B2 R R R B R R R B Y Y2 R R Y B Rh', '1=1-5 2=2-1 3=5-3 4=2-6 5=4-1 6=1-4 7=5-1 8=4-6 9=2-4 10=1-1 11=3-2 12=3-4 13=5-5 14=1-3 15=3-1 16=2-3 17=3-3 18=5-4 19=4-2 20=4-5 21=2-2 22=1-2 23=4-3 24=b 25=b 26=3-5 27=3-6', 30],
  [5, 6, 3, 2, 26, 28, 30, 'B B R R R2 R B B2 R R2 B R R B B B B2 B2 B R B R R R B2 B R B', '1=3-1 2=5-4 3=4-1 4=2-5 5=5-5 6=1-2 7=1-5 8=4-5 9=4-4 10=5-2 11=4-2 12=3-3 13=1-4 14=5-1 15=4-3 16=2-4 17=2-2 18=b 19=1-1 20=1-3 21=3-4 22=3-2 23=2-1 24=1-6 25=b 26=2-6 27=3-6', 29],
  [5, 6, 0, 2, 29, 30, 30, 'Y R Bh R B R Y Y2 Y B2 R B Y R R Y R B R Y Y B B B B Yh R2 R Bh R B Yh', '1=3-1 2=3-2 3=5-2 4=4-4 5=1-3 6=1-4 7=2-3 8=5-3 9=5-6 10=1-5 11=2-6 12=4-6 13=3-5 14=1-1 15=3-6 16=2-5 17=2-4 18=3-4 19=5-5 20=3-3 21=1-2 22=4-5 23=2-2 24=4-3 25=2-1 26=5-1 27=b 28=4-2 29=b 31=4-1', 30],
  [5, 7, 0, 2, 31, 33, 34, 'Y B Bh R R R Y B Rh R R B R Y B Rh B R B R B R R Yh R B B R Rh R Yh B Y R R Rh B Bh R R R', '1=5-7 2=1-6 3=5-2 4=1-7 5=4-2 6=1-1 7=1-4 8=2-4 9=5-4 10=2-5 11=2-3 12=2-2 13=4-7 14=4-3 15=3-7 16=5-1 17=4-1 18=2-7 19=5-3 20=1-5 21=4-4 22=3-4 23=1-3 24=5-6 25=2-1 26=3-1 27=3-3 28=3-2 29=5-5 30=3-6 31=3-5 32=4-6 33=1-2 34=b 35=b 37=2-6', 34],
  [5, 7, 4, 2, 31, 33, 35, 'R R2 Y B Y2 R B2 B Y2 Y R B Y2 R Y R B B2 R2 B Y R B Y Y R2 R2 R Y2', '1=5-5 2=5-1 3=4-2 4=4-6 5=5-3 6=4-4 7=1-1 8=4-3 9=2-1 10=3-4 11=2-7 12=3-1 13=1-3 14=2-3 15=4-1 16=1-5 17=2-4 18=1-6 19=3-5 20=2-5 21=2-6 22=3-2 23=3-7 24=4-5 25=3-3 26=b 27=b 28=4-7 29=5-6', 35],
  [6, 6, 0, 2, 31, 33, 34, 'R B R R B R B R R B R R B Rh R R B B B R B B B B B R R R R B R R Rh R R B R B R R R R R', '1=6-3 2=6-4 3=5-6 4=3-5 5=4-5 6=1-6 7=1-3 8=2-3 9=3-1 10=5-2 11=6-1 12=4-4 13=3-4 14=6-5 15=4-6 16=5-1 17=4-1 18=3-6 19=6-2 20=1-1 21=2-1 22=6-6 23=5-5 24=2-6 25=2-4 26=2-5 27=1-4 28=4-2 29=3-3 30=1-5 31=1-2 32=5-3 33=b 34=b 36=4-3 38=3-2', 34],
  [5, 7, 0, 2, 34, 35, 35, 'B R B Bk Y B R Y Y R R Yk Y R R R B Rk B Y Y B B Yk R Y R B Y B Y R R Y B B B R R', '1=4-6 2=3-7 3=5-2 4=1-3 5=5-1 6=2-5 7=4-1 8=5-5 9=3-4 10=2-4 11=4-5 12=2-6 13=4-7 14=5-6 15=1-1 16=5-7 17=3-1 18=1-5 19=1-6 20=2-2 21=4-2 22=4-4 23=3-5 24=1-4 25=3-2 26=3-6 27=1-7 28=2-7 29=5-4 30=2-1 31=2-3 32=1-2 33=3-3 34=4-3 35=5-3 36=b 37=b', 35],
  [6, 7, 4, 2, 39, 41, 42, 'Y2 B2 Bk Yk R Rk R Y R R R2 Y2 Bk B R R2 B B2 R R2 Rk R B R R2 Rk B Y Y Y Y2 R Y B Bk Y R Yk', '1=6-5 2=5-6 3=2-6 4=2-4 5=4-7 6=1-3 7=5-5 8=3-1 9=6-7 10=5-4 11=1-6 12=4-5 13=1-2 14=3-3 15=3-5 16=6-2 17=1-5 18=5-2 19=5-1 20=4-2 21=1-1 22=3-7 23=3-6 24=3-4 25=b 26=2-5 27=6-1 28=2-7 29=6-4 30=4-4 31=b 32=1-4 33=2-3 34=4-1 35=2-1 36=3-2 37=2-2', 42],
  [6, 7, 0, 2, 39, 41, 42, 'Y Rh R2 Y2 Yh B2 B2 B2 B R2 R2 Y Bh R Y Y2 Bh B R Y B Y R2 Rh Y R Y B B Rh Y2 R Y R B B2 Y B Y', '1=3-4 2=6-5 3=1-1 4=1-3 5=6-7 6=2-3 7=1-5 8=3-1 9=3-7 10=2-6 11=4-1 12=1-7 13=6-6 14=3-3 15=2-1 16=5-1 17=6-1 18=4-3 19=5-3 20=2-5 21=5-4 22=4-6 23=4-4 24=6-2 25=2-2 26=5-7 27=6-4 28=6-3 29=3-5 30=b 31=b 32=4-7 33=3-6 35=5-6 37=5-5', 42],
  [5, 8, 0, 2, 34, 37, 40, 'Rk B2 B2 R B R R B Bk R R B R B R B Bk B R2 B R B R R Rk R2 R R B B2 B B Bk B2 B R Bk Rk R R B', '1=2-7 2=5-7 3=3-7 4=4-7 5=4-3 6=5-2 7=5-5 8=3-1 9=1-7 10=1-2 11=4-8 12=4-6 13=2-4 14=1-4 15=5-6 16=5-4 17=1-1 18=4-5 19=3-5 20=1-8 21=2-8 22=3-4 23=4-4 24=1-6 25=2-1 26=3-2 27=5-3 28=1-3 29=2-2 30=2-5 31=2-3 32=4-2 33=b 34=b 35=5-1 36=1-5 39=4-1', 40],
  [6, 7, 0, 2, 37, 39, 41, 'R R Rk R B Bk Yk R Y2 R2 R Bk R R2 Yk Y2 R B R Rk B R2 B2 Y Y2 B2 R R2 R Yk R R R R2 R R Bk Y R R', '1=3-3 2=6-6 3=1-1 4=6-2 5=5-4 6=2-4 7=2-3 8=4-5 9=4-3 10=1-3 11=4-1 12=1-2 13=1-6 14=3-6 15=2-7 16=4-6 17=1-7 18=2-6 19=2-5 20=2-2 21=3-2 22=b 23=5-6 24=3-5 25=6-3 26=5-1 27=5-3 28=b 29=5-5 30=1-5 31=6-1 32=3-4 33=6-7 35=4-2 37=2-1 38=3-1', 41],
  [6, 8, 4, 2, 44, 47, 48, 'Bk Y Y2 R2 B2 B Rk Rk Y2 R B Y Bh Yh Rh Bk Y R2 Bh R R2 B Y Yk Y2 Y R2 Bk Bk Rk Bk R2 B2 R Y2 Y R R2 Y Y Bk B Y2 B', '1=1-6 2=4-2 3=6-3 4=5-3 5=6-1 6=4-4 7=2-4 8=2-7 9=1-7 10=1-2 11=2-8 12=3-4 13=6-6 14=6-5 15=6-8 16=1-3 17=4-6 18=5-5 19=6-7 20=5-1 21=4-7 22=4-3 23=5-2 24=1-4 25=5-7 26=3-8 27=3-5 28=1-1 29=2-3 30=1-5 31=2-1 32=3-2 33=b 34=4-1 35=2-5 36=3-1 37=b 39=3-7 40=2-2 42=4-5', 48],
  [7, 7, 0, 3, 44, 46, 48, 'Yk R Rk Rk Yh Y R Yk Rk Bh B R Rk B R B2 R B Y B2 Y2 Y R R B2 B Rh Rk R Rh Y Rk R Y R2 Y R2 Bk R2 Y Bk R R Rk Bk Rk Y B R R2', '1=2-5 2=4-5 3=1-3 4=1-6 5=7-1 6=4-7 7=6-1 8=1-1 9=2-1 10=7-4 11=3-6 12=3-7 13=2-4 14=1-4 15=7-5 16=2-2 17=1-2 18=6-7 19=3-2 20=4-2 21=5-1 22=6-4 23=5-3 24=3-3 25=6-2 26=3-1 27=7-2 28=2-7 29=7-3 30=7-7 31=1-7 32=1-5 33=4-1 34=7-6 35=5-6 36=4-6 37=b 38=2-6 39=b 40=3-4 41=b 42=3-5 43=5-4 47=4-4 48=5-5 49=6-5', 48],
  [6, 8, 0, 3, 40, 43, 45, 'R2 B R2 R Yk R B R2 R Y R B R B2 R R B Bh R Yk B R2 Y Bk R R Rk R R2 Rh R R Rh R R R B R R B B2 B R B Bk Y R2 R R R', '1=6-1 2=5-1 3=6-7 4=3-5 5=2-4 6=6-5 7=4-3 8=4-1 9=1-1 10=6-3 11=5-3 12=5-2 13=4-8 14=5-7 15=1-4 16=1-8 17=3-1 18=6-6 19=2-3 20=1-3 21=1-2 22=2-6 23=3-2 24=1-6 25=5-6 26=1-5 27=2-1 28=4-6 29=b 30=6-4 31=3-8 32=4-4 33=b 34=3-3 35=b 37=2-5 40=3-7 41=5-4 42=2-8 44=3-6 45=1-7 46=4-5', 45],
  [7, 8, 4, 3, 47, 50, 52, 'R B R R Rh B Bh B B Rh Bk B R R R B B R2 R2 R B B R B2 B R B R R R B2 B B R B B Rh R B R2 R Bk R R2 B Bh R Bk Rk R2 B R2 B B2 R B2', '1=7-4 2=4-8 3=3-1 4=6-2 5=7-5 6=1-5 7=7-2 8=4-2 9=6-4 10=7-8 11=1-4 12=6-6 13=4-4 14=4-7 15=1-2 16=1-1 17=1-8 18=1-6 19=3-5 20=2-8 21=4-5 22=3-7 23=3-8 24=3-3 25=1-3 26=2-4 27=2-2 28=2-3 29=4-3 30=7-1 31=b 32=7-3 33=6-1 34=6-3 35=4-6 36=6-8 37=7-6 38=6-7 39=5-7 40=5-5 41=5-8 42=2-5 43=5-1 44=b 45=6-5 46=7-7 47=2-1 48=2-7 49=b 51=5-4 53=4-1', 52],
  [7, 8, 0, 3, 52, 54, 55, 'R2 Y2 B2 B2 Yk R2 Bh B B2 Yk Y2 Bk B R R R2 Y R R Y Y R2 R R R2 Y2 Bk R Yh Rh B Yk B2 R Y R Yk R2 R2 R Y Y Bh R B Rh R2 B2 Y R', '1=7-1 2=6-1 3=5-1 4=7-3 5=1-5 6=4-1 7=7-6 8=4-3 9=3-1 10=2-1 11=5-3 12=1-6 13=4-4 14=3-4 15=6-8 16=6-3 17=4-7 18=5-5 19=7-5 20=6-5 21=3-3 22=2-2 23=3-8 24=2-6 25=1-7 26=2-7 27=1-3 28=1-1 29=7-8 30=7-7 31=6-7 32=1-2 33=3-6 34=1-4 35=3-5 36=2-5 37=2-4 38=b 39=b 40=4-8 41=5-8 42=6-6 43=b 44=4-5 45=5-6 49=4-6 50=5-7', 56],
  [7, 8, 0, 3, 49, 52, 55, 'B2 Rh Y Bh B Rh R B Y R R R2 R R Bh B2 Yh R R Y R B B R B R Bk Rh R R Rh B R Y Y B R Bk Y R B Y R2 Bh B Rk Rh Rk R B2 R R R Y2 R2 B Rk R2 Rh Y Rh', '1=1-7 2=7-3 3=2-8 4=7-8 5=6-2 6=7-6 7=6-8 8=3-1 9=6-6 10=4-1 11=4-6 12=1-5 13=5-4 14=2-2 15=7-5 16=2-5 17=7-2 18=2-7 19=7-1 20=1-4 21=3-4 22=4-4 23=4-7 24=7-7 25=6-7 26=4-8 27=2-1 28=7-4 29=6-5 30=1-1 31=5-3 32=1-2 33=5-7 34=6-4 35=3-2 36=5-6 37=4-2 38=2-3 39=5-8 40=1-3 41=5-2 42=6-1 43=b 44=3-3 45=5-5 46=2-4 47=b 48=b 49=4-5 51=3-8 54=3-5 56=3-7 60=5-1', 54],
  [8, 8, 4, 3, 54, 57, 61, 'Y B2 R B R R R R2 Yk Rk B2 B Y R Y2 Bk Bh Bk Bk Rk Yh B B Y2 Y2 R2 R R2 B2 B R2 R Y2 Rk R B2 Bh B B2 Rk Y Y2 B2 B2 Y B2 B2 R2 R2 Y2 R R2 Bh B2', '1=5-5 2=8-3 3=7-4 4=7-1 5=8-6 6=2-5 7=8-2 8=6-1 9=2-8 10=1-7 11=6-3 12=5-2 13=7-3 14=5-4 15=1-5 16=2-6 17=8-5 18=2-3 19=1-1 20=1-2 21=8-8 22=5-6 23=7-7 24=2-1 25=4-3 26=3-3 27=5-3 28=4-1 29=3-1 30=5-1 31=5-7 32=4-6 33=6-7 34=1-3 35=7-8 36=4-7 37=8-1 38=1-8 39=b 40=2-7 41=2-4 42=3-6 43=b 44=b 45=7-2 48=6-5 50=7-5 51=3-8 53=8-7', 61],
];
export const read = (s: string): Guest[] => s.split(' ').map((w, i) => ({ f: w[0] as Family, m: (w[1] ?? '') as Manner, n: i + 1 }));
export const SHOWS: Show[] = TABLE.map(([rows, cols, aisle, bench, need, full, best, who, way, most], i) => ({ id: i + 1, rows: rows, cols: cols, aisle: aisle, bench: bench, need: need, full: full, best: best, guests: read(who), way: way, most: most }));
export type House = Pick<Show, 'rows' | 'cols' | 'aisle'>;

export const hall = (h: House): Hall => Array.from({ length: h.rows }, () => Array.from({ length: h.cols }, () => null));
export const copy = (a: Hall): Hall => a.map((r) => r.slice());
export const seated = (a: Hall): number => a.reduce((n, r) => n + r.filter((s) => s).length, 0);
/** Seats that count as next to this one: not across the aisle, not slanting. */
export function beside(h: House, s: Seat): Seat[] { const o: Seat[] = []; if (s.r > 0) o.push({ r: s.r - 1, c: s.c }); if (s.r < h.rows - 1) o.push({ r: s.r + 1, c: s.c }); if (s.c > 0 && s.c !== h.aisle) o.push({ r: s.r, c: s.c - 1 }); if (s.c < h.cols - 1 && s.c + 1 !== h.aisle) o.push({ r: s.r, c: s.c + 1 }); return o; }
/** Free, and nobody with a tall hat in front. */
export const free = (a: Hall, s: Seat): boolean => !!a[s.r] && a[s.r][s.c] === null && a[s.r - 1]?.[s.c]?.m !== 'h';
/** Can this guest take this seat at all? For a pair it is the left one of the two. */
export function fits(h: House, a: Hall, g: Guest, s: Seat): boolean {
  if (!free(a, s)) return false;
  if (g.m === 'k') return s.r < 2;
  if (g.m === 'h') return s.r === h.rows - 1 || a[s.r + 1][s.c] === null;
  if (g.m === '2') return s.c + 1 < h.cols && s.c + 1 !== h.aisle && free(a, { r: s.r, c: s.c + 1 });
  return true;
}
/** All relatives that hang together with this seat. */
export function kin(h: House, a: Hall, s: Seat): Seat[] { const f = a[s.r][s.c]!.f, seen = new Set([s.r * 99 + s.c]), out = [s]; for (let i = 0; i < out.length; i++) for (const q of beside(h, out[i])) if (a[q.r][q.c]?.f === f && !seen.has(q.r * 99 + q.c)) { seen.add(q.r * 99 + q.c); out.push(q); } return out; }
export function place(a: Hall, g: Guest, s: Seat): void { a[s.r][s.c] = { f: g.f, m: g.m, n: g.n, ...(g.m === '2' ? { mate: 1 } : {}) }; if (g.m === '2') a[s.r][s.c + 1] = { f: g.f, m: '2', n: g.n, mate: -1 }; }
/** Who would begin to talk if this guest sat here: nobody, or the whole chain. */
export function talk(h: House, a: Hall, g: Guest, s: Seat): Seat[] { const b = copy(a); place(b, g, s); const k = kin(h, b, s); return k.length >= 3 ? k : []; }
export const seatsFor = (h: House, a: Hall, g: Guest): Seat[] => { const o: Seat[] = []; for (let r = 0; r < h.rows; r++) for (let c = 0; c < h.cols; c++) if (fits(h, a, g, { r: r, c: c })) o.push({ r: r, c: c }); return o; };
/** The families that could still take a free seat without a word being said. */
export function welcome(h: House, a: Hall, s: Seat, who: Family[] = FAMILIES): Family[] { return free(a, s) ? who.filter((f) => !talk(h, a, { f: f, m: '', n: 0 }, s).length) : []; }

// ───────── stars, tickets, repairs ─────────
/** Stars that open the second to the twelfth pair of shows; the last one opens the extra evenings. */
export const GATES = [2, 4, 7, 9, 10, 14, 16, 18, 19, 23, 24, 28];
export const EXTRA = GATES[11], BONUS = 5;
export type Repair = 'lamp' | 'chalk' | 'chairs' | 'sheet' | 'book';
export const REPAIRS: { id: Repair; cost: number }[] = [{ id: 'lamp', cost: 50 }, { id: 'chalk', cost: 90 }, { id: 'chairs', cost: 140 }, { id: 'sheet', cost: 190 }, { id: 'book', cost: 240 }];
export const CURTAINS = 7, CURTAIN_COST = 30;

// ───────── an usher who counts: finds out whether an evening can be done at all ─────────
export const dice = (seed: number): (() => number) => { let s = seed * 7919 + 13; return () => { s = (Math.imul(s, 1103515245) + 12345) & 0x7fffffff; return s / 0x7fffffff; }; };
export function mixed(g: Guest[], seed: number): Guest[] { const r = dice(seed), o = g.slice(); for (let i = 0; i < 9; i++) r(); for (let i = o.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } return o.map((q, i) => ({ ...q, n: i + 1 })); }
/** One evening with an usher who looks after every seat how many families could still take it. Tells how many sit in the end. */
export function evening(h: House & { bench: number }, guests: Guest[], rnd: () => number, noise = 0.6): number {
  const a = hall(h), who = [...new Set(guests.map((g) => g.f))], bench: Guest[] = [], left: Record<string, number> = {}; for (const g of guests) left[g.f] = (left[g.f] ?? 0) + (g.m === '2' ? 2 : 1);
  const all: Seat[] = []; for (let r = 0; r < h.rows; r++) for (let c = 0; c < h.cols; c++) all.push({ r: r, c: c });
  const worth = (b: Hall, near: Seat[]): number => { let v = 0; for (const s of near) { if (b[s.r]?.[s.c] !== null) continue; if (!free(b, s)) { v -= 2.2; continue; } const w = welcome(h, b, s, who); let k = 0; for (const f of w) k += Math.min(1, (left[f] ?? 0) / 4) + 0.001; v += w.length ? Math.min(1.6, k) * 0.9 : -2.4; if (w.length === 1) v -= 0.7; } return v; };
  const best = (g: Guest): { s: Seat; v: number } | null => {
    let top: { s: Seat; v: number } | null = null;
    for (const s of all) { if (!fits(h, a, g, s) || talk(h, a, g, s).length) continue; const near = [s, ...beside(h, s)], two = g.m === '2' ? [{ r: s.r, c: s.c + 1 }, ...beside(h, { r: s.r, c: s.c + 1 })] : [], zone = [...near, ...two, { r: s.r + 1, c: s.c }]; for (const q of [...near]) for (const p of beside(h, q)) zone.push(p); const seen = new Set<number>(), uniq = zone.filter((q) => { const k = q.r * 99 + q.c; if (seen.has(k) || !a[q.r]) return false; seen.add(k); return true; }), was = worth(a, uniq), b = copy(a); place(b, g, s); let v = worth(b, uniq) - was + rnd() * noise; if (g.m === 'h' && s.r === h.rows - 1) v += 1.2; if (g.m !== 'k' && s.r < 2 && guests.some((q) => q.m === 'k')) v -= 0.4; if (!top || v > top.v) top = { s: s, v: v }; }
    return top;
  };
  const sit = (g: Guest, s: Seat): void => { place(a, g, s); left[g.f] -= g.m === '2' ? 2 : 1; };
  for (const g of guests) {
    const b = best(g); if (b && (b.v > -3.4 || bench.length >= h.bench)) sit(g, b.s); else if (bench.length < h.bench) bench.push(g); else left[g.f] -= g.m === '2' ? 2 : 1;
    for (let i = bench.length - 1; i >= 0; i--) { const q = best(bench[i]); if (q && q.v > -1.6) { sit(bench[i], q.s); bench.splice(i, 1); } }
  }
  for (const g of bench) { const b = best(g); if (b) sit(g, b.s); }
  return seated(a);
}
/** For each show the ways of mixing its guests that leave a fair chance (check.mjs tried them; see there). */
export const MIXES: number[][] = [[32,63,94,125,156],[33,64,95,126,157],[34,65,96,127,158],[35,66,97,128,159],[36,67,98,129,160],[37,68,99,130,161],[38,69,100,162,193],[70,101,163,225,256],[40,71,102,133,164],[41,72,103,134,165],[42,73,104,166,197],[43,74,105,136,167],[44,75,106,137,168],[45,76,107,138,169],[46,77,108,139,170],[47,78,109,140,171],[48,79,141,172,203],[49,80,111,142,173],[50,81,112,143,174],[51,82,113,144,175],[52,83,114,145,176],[53,115,177,239,270],[54,85,116,147,178],[55,86,117,148,179]];
/** An evening of one's own: sizes and guests from a few wishes. */
export interface Wish { rows: number; cols: number; aisle: boolean; two: boolean; pairs: number; hats: number; kids: number; seed: number }
export function wished(w: Wish): Show {
  const r = dice(w.seed), size = w.rows * w.cols, who: Family[] = w.two ? ['R', 'B'] : FAMILIES, g: Guest[] = [], fam = (): Family => who[Math.floor(r() * who.length)]; let n = 0; const add = (m: Manner, k: number): void => { for (let i = 0; i < k; i++) { g.push({ f: fam(), m: m, n: 0 }); n += m === '2' ? 2 : 1; } };
  for (let i = 0; i < 9; i++) r(); add('2', w.pairs); add('h', w.hats); add('k', w.kids); while (n < size * 1.16 + 2) add('', 1); const guests = mixed(g, w.seed + 5);
  return { id: 0, rows: w.rows, cols: w.cols, aisle: w.aisle ? Math.ceil(w.cols / 2) : 0, bench: size < 22 ? 1 : size < 44 ? 2 : 3, need: size, full: size, best: 0, guests: guests, way: '', most: 0 };
}
