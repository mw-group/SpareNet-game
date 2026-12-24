// The street without pictures: who cries on which beat, and what a cry of your own is worth.

export const BPM = 110, BEAT = 60 / BPM, DAY = 96;
export interface Seller { id: string; cycle: number; on: number[] }
/** `on` counts from 1, as one would count aloud. */
export const SELLERS: Seller[] = [
  { id: 'fish', cycle: 8, on: [1, 2, 3] }, { id: 'knife', cycle: 12, on: [1, 2, 7, 8] }, { id: 'tofu', cycle: 6, on: [1] }, { id: 'fruit', cycle: 8, on: [5, 6] }, { id: 'cloth', cycle: 16, on: [9, 10, 11, 12, 13] },
  { id: 'goose', cycle: 10, on: [1, 4] }, { id: 'pan', cycle: 12, on: [4, 5, 6] }, { id: 'sweet', cycle: 9, on: [1, 2] }, { id: 'choir', cycle: 24, on: [13, 14, 15, 16, 17, 18, 19, 20] }, { id: 'bell', cycle: 20, on: [1, 2] },
];
export const FISH = 0, KNIFE = 1, TOFU = 2, FRUIT = 3, CLOTH = 4, GOOSE = 5, PAN = 6, SWEET = 7, CHOIR = 8, BELL = 9;
export const DAYS: { who: number[]; need: number }[] = ([
  [[FISH], 115], [[FISH], 120], [[FISH, FRUIT], 130], [[FISH, FRUIT], 134], [[FISH, TOFU], 115], [[KNIFE], 160], [[KNIFE, FRUIT], 120], [[FISH, KNIFE], 105], [[KNIFE, BELL], 155], [[CLOTH, FISH], 80], [[GOOSE, FISH], 126], [[GOOSE, FRUIT], 148], [[CLOTH, TOFU], 150],
  [[GOOSE, KNIFE], 135], [[CLOTH, GOOSE], 160], [[SWEET, FISH], 145], [[SWEET, PAN], 185], [[SWEET, TOFU, PAN], 155], [[PAN, GOOSE], 200], [[SWEET, CLOTH], 180], [[CHOIR, FISH], 145], [[CHOIR, GOOSE], 190], [[FISH, PAN], 180], [[CHOIR, SWEET, TOFU], 158], [[CHOIR, SWEET, PAN], 124],
] as [number[], number][]).map(([who, need]) => ({ who, need }));

/** Beats, customers and breath by length. */
export const WORTH = [0, 2, 5, 9, 14, 20, 27], BREATH = [0, 2, 2, 3, 3, 4, 4], LEARN = [0, 0, 0, 18, 26, 30, 36];
/** Length of each of the eighteen cries; the first ten are known from the start, 16 is a present on day 15. */
export const CRIES = [1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 3, 3, 4, 4, 5, 5, 6, 6];
export const GIFT = 16, GIFTDAY = 14, BASKET = 10;
export interface Gear { box: number; tea: number; mind: number; cheek: number }
export const PRICE: Record<keyof Gear, number[]> = { box: [30, 70], tea: [45, 100], mind: [60], cheek: [25, 60] };
export const breath = (len: number, g: Gear): number => Math.max(1, BREATH[len] - (g.tea > 0 && len >= 3 ? 1 : 0) - (g.tea > 1 && len >= 2 ? 1 : 0));
export const worth = (len: number, g: Gear, tail: boolean): number => Math.round(WORTH[len] * (1 + 0.12 * g.box) * (tail ? 1.5 : 1));
/** How far from the beat a cry may be begun and still take the words out of his mouth, in beats. */
export const REACH = [0.3, 0.42, 0.55];

export class Street {
  constructor(readonly who: number[], readonly phase: number, readonly early: number[] = [0, 3, 6]) {}
  /** Which beat of his own round a seller is in, from 1. */
  count(i: number, beat: number): number { const c = SELLERS[this.who[i]].cycle; return ((((beat + this.phase + this.early[i]) % c) + c) % c) + 1; }
  cries(i: number, beat: number): boolean { return SELLERS[this.who[i]].on.includes(this.count(i, beat)); }
  /** First beat of a cry (some sellers cry twice in one round). */
  starts(i: number, beat: number): number { const s = SELLERS[this.who[i]], c = this.count(i, beat); if (!s.on.includes(c) || s.on.includes(c - 1)) return 0; let n = 1; while (s.on.includes(c + n)) n++; return n; }
  loud(beat: number): boolean { return this.who.some((_, i) => this.cries(i, beat)); }
  gap(beat: number): number { let n = 0; while (n < 40 && !this.loud(beat + n)) n++; return n; }
  /** Beats in which nobody cries, over the whole day. */
  get quiet(): number { let n = 0; for (let b = 0; b < DAY; b++) if (!this.loud(b)) n++; return n; }
  get widest(): number { let w = 0; for (let b = 0; b < 720; b++) w = Math.max(w, Math.min(12, this.gap(b))); return w; }
}
export interface Told { ok: boolean; got: number; tail: boolean; who: number; len: number; at: number; free: number }

/** The ten cries of the day: four in the hand (five with a better memory), the others come up one by one. */
export class Basket {
  hand: number[] = []; private pile: number[]; private used: number[] = [];
  constructor(list: number[], size: number, private random: () => number) { this.pile = this.mix(list); for (let i = 0; i < size; i++) this.hand.push(this.draw()); }
  private mix(l: number[]): number[] { const a = [...l]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(this.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  private draw(): number { if (!this.pile.length) { this.pile = this.mix(this.used); this.used = []; } return this.pile.pop() ?? this.hand[0]; }
  use(slot: number): number { const c = this.hand[slot]; this.used.push(c); this.hand[slot] = this.draw(); return c; }
}
/** One cry begun on `beat`. */
export function cry(street: Street, beat: number, len: number, g: Gear, near = true): Told {
  let ok = true; for (let b = beat; b < beat + len; b++) if (street.loud(b)) ok = false; const who = street.who.findIndex((_, i) => street.cries(i, beat - 1)), tail = ok && near && who >= 0; return { ok, got: ok ? worth(len, g, tail) : 0, tail, who, len, at: beat, free: beat + len + breath(len, g) };
}
/** What a day pays. */
export const pay = (got: number, need: number): number => (got >= need ? Math.min(32, 20 + Math.floor((got - need) / 8)) : 8);

/** Somebody ordinary sells for one day here: looks nine beats ahead, errs now and then. Used to say what a street is good for. */
export function ordinary(s: Street, list: number[], size: number, g: Gear, random: () => number): number {
  const b = new Basket(list, size, random); let t = 0, got = 0;
  while (t < DAY) {
    let best = 0, slot = -1, at = 0;
    for (let w = 0; w <= 9; w++) { if (s.loud(t + w)) continue; const gap = s.gap(t + w) + (random() < 0.16 ? (random() < 0.5 ? 1 : -1) : 0), tail = s.loud(t + w - 1); b.hand.forEach((c, k) => { const l = CRIES[c]; if (l > gap || t + w + l > DAY) return; const v = worth(l, g, tail) / (w + l + breath(l, g)); if (v > best) { best = v; slot = k; at = t + w; } }); }
    if (slot < 0) { t++; continue; } const r = cry(s, at + (random() < 0.06 ? 1 : 0), CRIES[b.hand[slot]], g, random() > 0.1); got += r.got; b.use(slot); t = r.free;
  }
  return got;
}
export function middle(s: Street, list: number[], size: number, g: Gear, random: () => number): number { const l = Array.from({ length: 21 }, () => ordinary(s, list, size, g, random)).sort((a, b) => a - b); return l[10]; }
/** The ten that suit a street best, out of what is known. */
export function choose(s: Street, known: number[], g: Gear): number[] {
  const wide = s.widest, seen = new Map<number, number>(); for (let b = 0; b < 720; b++) if (s.loud(b - 1) && !s.loud(b)) { const n = Math.min(8, s.gap(b)); seen.set(n, (seen.get(n) ?? 0) + n); }
  const val = (c: number): number => { const l = CRIES[c]; let v = l > wide ? -99 : 0; for (const [n, m] of seen) if (l <= n) v += (m * worth(l, g, false)) / (l + breath(l, g) + 1) * (1 - (n - l) * 0.04); return v; };
  return [...known].sort((a, b) => val(b) - val(a) || a - b).slice(0, BASKET);
}
