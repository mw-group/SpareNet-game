// The law of the pop-up book. A page is 12 deep and has three columns. A piece stands `d` from the spine and is `h` high.
// The book is open by an angle: 0 shut, 90 open. Then the top of a piece is d + h cos forward and h sin above the page, and
// one looks at it from the front and above: two steps forward are one step down.
export const DEEP = 12;
export interface Piece { id: string; from: number; to: number; d: number; h: number; /** Colours of one's own pages. */ tint?: number; shape?: number[] }
export type Rule = { k: 'show'; i: number; n: number } | { k: 'front'; i: number; j: number } | { k: 'higher'; i: number; j: number; n: number } | { k: 'hide'; i: number; lo: number; hi: number };
export interface Page { pieces: [id: string, from: number, to: number][]; rules: Rule[]; best: [number, number][]; start: [number, number][] }
const rad = Math.PI / 180;
export const topOf = (p: Piece, a: number): number => p.h * Math.sin(a * rad) - 0.5 * (p.d + p.h * Math.cos(a * rad));
export const footOf = (p: Piece): number => -0.5 * p.d;
/** How many steps of piece i can be seen in its worst column. */
export function seen(all: Piece[], i: number, a = 90): number { const p = all[i], top = topOf(p, a); let least = 1e9; for (let c = p.from; c <= p.to; c++) { let low = footOf(p); for (const q of all) if (q !== p && q.d > p.d && q.from <= c && q.to >= c) low = Math.max(low, topOf(q, a)); least = Math.min(least, top - low); } return Math.max(0, least); }
/** The last angle at which something of it can be seen; 90 when it stays in sight. */
export function gone(all: Piece[], i: number): number { let last = 0; for (let a = 15; a <= 90; a += 5) if (seen(all, i, a) > 0.15) last = a; return last; }
export const clash = (all: Piece[], i: number): boolean => all.some((q, j) => j !== i && q.d === all[i].d && q.from <= all[i].to && q.to >= all[i].from);
/** By how much a piece sticks out of the shut book. */
export const out = (p: Piece): number => Math.max(0, p.d + p.h - DEEP);
export const paper = (all: Piece[]): number => all.reduce((s, p) => s + p.d + p.h, 0);
export function holds(all: Piece[], r: Rule): boolean { if (r.k === 'show') return seen(all, r.i) >= r.n - 1e-9; if (r.k === 'front') return all[r.i].d > all[r.j].d; if (r.k === 'higher') return topOf(all[r.i], 90) - topOf(all[r.j], 90) >= r.n - 1e-9; const g = gone(all, r.i); return all[r.i].h >= 3 && g >= r.lo && g <= r.hi && g < 90; }
export const shuts = (all: Piece[]): boolean => all.every((p, i) => !out(p) && !clash(all, i));
export const ready = (all: Piece[], rules: Rule[]): boolean => shuts(all) && rules.every((r) => holds(all, r));
