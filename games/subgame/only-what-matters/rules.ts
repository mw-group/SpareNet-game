// What a sign means, who has to be asked, and who stands at the door. No pictures here; check-nights.mjs plays it.
export type Kind = 'if' | 'only' | 'unless' | 'nand' | 'iff' | 'and' | 'or' | 'both' | 'chain';
export interface Sign { kind: Kind; on: string[] }
/** Whether somebody with these properties keeps to the sign. */
export function keeps(kind: Kind, [a, b, c]: boolean[]): boolean {
  switch (kind) {
    case 'if': return !a || b; case 'only': return !b || a; case 'unless': return a || b; case 'nand': return !(a && b); case 'iff': return a === b;
    case 'and': return !(a && b) || c; case 'or': case 'both': return !(a || b) || c; case 'chain': return (!a || b) && (!b || c);
  }
}
/** true and false are known, null is still covered. */
export type Seen = (boolean | null)[];
function* fill(s: Seen): Generator<boolean[]> { const open = s.map((v, i) => (v === null ? i : -1)).filter((i) => i >= 0); for (let m = 0; m < 1 << open.length; m++) { const o = s.map((v) => v === true); open.forEach((i, k) => { o[i] = !!(m & (1 << k)); }); yield o; } }
export type State = 'fine' | 'bad' | 'open';
export function state(kind: Kind, s: Seen): State { let y = 0, n = 0; for (const v of fill(s)) if (keeps(kind, v)) y++; else n++; return n === 0 ? 'fine' : y === 0 ? 'bad' : 'open'; }
/** Whether it can make a difference to look at property i. */
export function matters(kind: Kind, s: Seen, i: number): boolean { if (s[i] !== null) return false; for (const v of fill(s)) { const w = [...v]; w[i] = !w[i]; if (keeps(kind, v) !== keeps(kind, w)) return true; } return false; }
const put = (s: Seen, i: number, v: boolean | null): Seen => { const o = [...s]; o[i] = v; return o; };
/** Questions one needs on average, asking as cleverly as possible. */
export function least(kind: Kind, s: Seen): number { if (state(kind, s) !== 'open') return 0; let b = 9; s.forEach((v, i) => { if (v === null) b = Math.min(b, 1 + (least(kind, put(s, i, true)) + least(kind, put(s, i, false))) / 2); }); return b; }
/** The questions that are as good as any. */
export function best(kind: Kind, s: Seen): number[] { if (state(kind, s) !== 'open') return []; const l = least(kind, s), o: number[] = []; s.forEach((v, i) => { if (v === null && 1 + (least(kind, put(s, i, true)) + least(kind, put(s, i, false))) / 2 < l + 0.01) o.push(i); }); return o; }

export interface Night { sign: Sign; n: number; then?: { sign: Sign; n: number } }
const N = (kind: Kind, on: string, n: number): Night => ({ sign: { kind, on: on.split(' ') }, n });
export const NIGHTS: Night[] = [
  N('if', 'fur hat', 4), N('if', 'child ground', 4), N('if', 'owl shoes', 4), N('if', 'fire stone', 4), N('if', 'badge circle', 5), N('if', 'even umbrella', 5),
  N('only', 'wings attic', 5), N('only', 'paid key', 5), N('only', 'toothless porridge', 5), N('only', 'shadow left', 5), N('if', 'shell tub', 5),
  N('unless', 'feet socks', 6), N('unless', 'cook queue', 5), N('unless', 'rainborn tail', 6), N('nand', 'wet spark', 6), N('nand', 'sing next', 6), N('nand', 'sugar salt', 6),
  { ...N('nand', 'key umbrella', 4), then: { sign: { kind: 'only', on: ['greeted', 'desk'] }, n: 3 } },
  N('iff', 'single snore', 7), N('iff', 'horn bell', 7), N('iff', 'ticket stamp', 7), N('unless', 'clear listed', 7),
  N('and', 'big heavy back', 7), N('and', 'stripe hop turn', 7), N('and', 'dark alone lamp', 7), N('or', 'knife bow counter', 7), N('or', 'fur scale broom', 7), N('or', 'wood water button', 7), N('and', 'old deny ramp', 7),
  N('both', 'wet mud wipe', 7), N('both', 'climb through sign', 7), N('both', 'three hungry breakfast', 7), N('if', 'fur hat', 7), N('chain', 'spring hair towel', 7), N('chain', 'drink snack hands', 8), N('chain', 'leave givekey paw', 8),
  N('or', 'lost found counter', 8), N('both', 'stay birthday discount', 8), N('iff', 'regular slippers', 7), N('chain', 'porter reads boss', 8),
];
export const FROWNS = 2, PASS = 12, FAIL = 5, NICE = 3, ROOM = 45;
export interface Guest { who: number; has: boolean[]; seen: Seen }
export type Rnd = () => number;
const pick = <T>(l: T[], r: Rnd): T => l[Math.floor(r() * l.length)];
/** Sorts of guests at one sign: which properties are to be seen, and which way. Nobody can be judged as breaking it at first sight. */
export function sorts(kind: Kind): Seen[] { const n = kind === 'if' || kind === 'only' || kind === 'unless' || kind === 'nand' || kind === 'iff' ? 2 : 3, o: Seen[] = []; for (let m = 0; m < 3 ** n; m++) { const s: Seen = []; let q = m; for (let i = 0; i < n; i++) { s.push([null, true, false][q % 3]); q = Math.floor(q / 3); } const k = s.filter((v) => v === null).length; if (k < 1 || k > (n === 2 ? 1 : 2) || state(kind, s) === 'bad') continue; o.push(s); } return o; }
/** A row of guests: a third or more must be asked, one or more would break the rule, and not everybody who is asked does. `like` comes back with another face. */
export function row(kind: Kind, n: number, kinds: number[], r: Rnd, like: Seen | null = null): Guest[] {
  const all = sorts(kind);
  for (let go = 0; ; go++) {
    const bag: Seen[] = like ? [like] : []; let mix: Seen[] = []; while (bag.length < n) { if (!mix.length) mix = [...all].sort(() => r() - 0.5); bag.push(mix.pop()!); }
    const g = bag.map((seen) => { const full = [...fill(seen)], bad = full.filter((v) => !keeps(kind, v)), ok = full.filter((v) => keeps(kind, v)); return { who: 0, seen: [...seen], has: bad.length && r() < 0.45 ? pick(bad, r) : pick(ok, r) }; }), ask = g.filter((q) => state(kind, q.seen) === 'open'), bad = g.filter((q) => !keeps(kind, q.has)).length;
    if (go < 400 && (ask.length < n / 3 || (kind !== 'iff' && ask.length > n * 0.75) || bad < 1 || bad > Math.max(1, n / 3) || bad >= ask.length)) continue;
    let faces: number[] = []; const a = g.sort(() => r() - 0.5); for (const q of a) { if (!faces.length) faces = [...kinds].sort(() => r() - 0.5); q.who = faces.pop()!; } return a;
  }
}
/** The night as one plays it: ask, open, look. */
export class Door {
  frowns = 0; asked = 0; wasted = 0; private first: number[];
  constructor(readonly kind: Kind, readonly guests: Guest[]) { this.first = guests.map((g) => least(kind, g.seen)); void this.first; }
  /** Asks guest g for property i. 'huh' = it could not have mattered. */
  ask(g: number, i: number): { huh: boolean; bad: boolean; poor: boolean } { const q = this.guests[g], huh = !matters(this.kind, q.seen, i), poor = !huh && !best(this.kind, q.seen).includes(i); this.asked++; if (huh) this.frowns++; if (poor) this.wasted++; q.seen = put(q.seen, i, q.has[i]); return { huh, poor, bad: state(this.kind, q.seen) === 'bad' }; }
  out(g: number): boolean { return state(this.kind, this.guests[g].seen) === 'bad'; }
  /** What happens to him when the door opens. */
  goes(g: number): 'chair' | 'in' | 'lucky' | 'oops' { const q = this.guests[g], s = state(this.kind, q.seen); return s === 'bad' ? 'chair' : s === 'fine' ? 'in' : keeps(this.kind, q.has) ? 'lucky' : 'oops'; }
}
/** Whether a sign of one's own is worth hanging up. */
export const worthy = (s: Sign): boolean => new Set(s.on).size === s.on.length;
export const seeded = (seed: number): Rnd => { let s = (seed * 2654435761) >>> 0 || 7; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
