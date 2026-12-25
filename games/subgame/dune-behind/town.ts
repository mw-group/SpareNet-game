// The town and the dune without any picture. Everything is plain data: a town can be written down on any evening, every step
// of a day is one small record, and the same seed brings the same flags.
export type Kind = 'tent' | 'well' | 'palm' | 'kiln' | 'market' | 'tower';
export const KINDS: Kind[] = ['tent', 'well', 'palm', 'kiln', 'market', 'tower'];
export interface House { cost: number; pay: number; hands: number; wait: number; bricks?: number }
export const HOUSE: Record<Kind, House> = { tent: { cost: 8, pay: 2, hands: 1, wait: 0 }, well: { cost: 14, pay: 4, hands: 1, wait: 1 }, palm: { cost: 10, pay: 7, hands: 1, wait: 4 }, kiln: { cost: 16, pay: 1, hands: 2, wait: 2, bricks: 3 }, market: { cost: 26, pay: 11, hands: 2, wait: 1 }, tower: { cost: 38, pay: 17, hands: 3, wait: 1 } };
export const COLS = 4, ROWS = 4;
/** What a place is like: `soil` tells what is special about a piece of ground. */
export interface Place { days: number; every: number; hands: number; bricks: number; kinds: number; flag: number; goal: number; soil: 'canal' | 'fat' | 'pit' | 'roofs' | null; caravan?: number[]; sea?: number; start?: Kind[] }
export interface Gear { bricks: number; fame: number; rope: number }
export const BARE: Gear = { bricks: 0, fame: 0, rope: 0 };
/** The rules of the road back. */
export type Rule = 'edge' | 'crew' | 'mixed' | 'early' | 'loaded' | 'banner';
export const RULES: Rule[] = ['edge', 'crew', 'mixed', 'early', 'loaded', 'banner'];
export interface Built { id: number; k: Kind; c: number; r: number; age: number; made: number }
export interface Past { k: Kind; c: number; r: number; days: number; made: number; end: 'down' | 'sand' | 'last'; missed: number; bricks: number }
export interface State { day: number; money: number; bricks: number; hands: number; front: number; left: number; flag: boolean; houses: Built[]; seed: number; id: number; flags: number; hits: number; log: Past[]; sea: number; kinds: Kind[]; over: boolean }
export interface Night { pay: { id: number; k: Kind; c: number; r: number; money: number; bricks: number }[]; steps: number; gone: Built[]; bonus: boolean }
export type Why = 'far' | 'full' | 'sea' | 'roof' | 'pit' | 'bricks' | 'hands' | 'twin';

export class Town {
  readonly p: Place; readonly gear: Gear; readonly rules: Rule[]; s: State; private back: string[] = [];
  constructor(p: Place, gear: Gear, seed: number, rules: Rule[] = [], old: State | null = null) {
    this.p = p; this.gear = gear; this.rules = rules; this.s = old ?? { day: 1, money: 0, bricks: p.bricks + gear.bricks * 6 + (rules.includes('loaded') ? 24 : 0), hands: 0, front: 0, left: p.every, flag: false, houses: [], seed, id: 1, flags: 0, hits: 0, log: [], sea: 1e6, kinds: [], over: false };
    if (!old) { (p.start ?? []).forEach((k, r) => this.s.houses.push({ id: this.s.id++, k, c: 0, r, age: 9, made: 0 })); this.morning(); }
  }
  private rnd(): number { this.s.seed = (this.s.seed + 0x6d2b79f5) >>> 0; const q = this.s.seed; let t = Math.imul(q ^ (q >>> 15), 1 | q); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  has(r: Rule): boolean { return this.rules.includes(r); }
  get allHands(): number { return this.p.hands + (this.has('crew') ? 1 : 0); }
  get flagChance(): number { return this.has('banner') ? 1 : this.p.flag + (this.has('crew') ? 0.1 : 0); }
  get stepChance(): number { return this.has('banner') ? 0.25 : 0.5; }
  get refund(): number { return this.has('edge') ? 0.6 : [0.8, 0.86, 0.92, 0.98][this.gear.rope] - (this.has('loaded') ? 0.12 : 0); }
  private morning(): void { const { s, p } = this; s.hands = this.allHands; s.flag = s.day > 1 && this.rnd() < this.flagChance; if (s.flag) s.flags++; if (p.sea && s.day === p.days - p.sea + 1) s.sea = s.front + COLS; this.back = []; }
  get kinds(): Kind[] { return KINDS.slice(0, this.p.kinds); }
  /** What a piece of ground is: old canals, roofs and so on repeat along the road. */
  soil(c: number, r: number): 'canal' | 'fat' | 'pit' | 'roof' | 'sea' | null { if (c >= this.s.sea) return 'sea'; switch (this.p.soil) { case 'canal': return r === 1 ? 'canal' : null; case 'fat': return c % 2 === 0 && r === ((c / 2) % 3) + (c % 4 ? 0 : 1) ? 'fat' : null; case 'pit': return c % 2 === 1 && r === (c % 4 === 1 ? 2 : 1) ? 'pit' : null; case 'roofs': return c % 3 === 2 && r === (Math.floor(c / 3) * 3 + 1) % 4 ? 'roof' : null; default: return null; } }
  at(c: number, r: number): Built | undefined { return this.s.houses.find((h) => h.c === c && h.r === r); }
  wait(k: Kind, c: number, r: number): number { const g = this.soil(c, r); return Math.max(0, (k === 'palm' && this.has('early') ? 2 : HOUSE[k].wait) - (k === 'well' && g === 'canal' ? 1 : 0) - (k === 'palm' && g === 'fat' ? 1 : 0)); }
  cost(k: Kind): number { return HOUSE[k].cost + (this.has('early') && (k === 'market' || k === 'tower') ? 6 : 0); }
  returns(k: Kind): number { return Math.round(this.cost(k) * this.refund); }
  times(c: number, front = this.s.front): number { const i = c - front; return i <= 0 ? (this.has('edge') ? 3 : 2) : i === 1 ? 1.4 : 1; }
  /** Nights a column still has, tonight included, as long as no flag brings the dune sooner. */
  nights(c: number): number { return this.s.left + (c - this.s.front) * this.p.every; }
  get last(): number { return this.p.days - this.s.day + 1; }
  /** Why something cannot be built here, or null. */
  why(k: Kind, c: number, r: number): Why | null {
    const { s } = this; if (c < s.front || c >= s.front + COLS || r < 0 || r >= ROWS) return 'far'; const g = this.soil(c, r); if (g === 'sea') return 'sea'; if (g === 'roof') return 'roof'; if (this.at(c, r)) return 'full'; if (g === 'pit' && k !== 'kiln') return 'pit'; if (this.has('mixed') && this.near(c, r).some((h) => h.k === k)) return 'twin'; if (s.bricks < this.cost(k)) return 'bricks'; return s.hands < HOUSE[k].hands ? 'hands' : null;
  }
  near(c: number, r: number): Built[] { return this.s.houses.filter((h) => Math.abs(h.c - c) + Math.abs(h.r - r) === 1); }
  private note(): void { this.back.push(JSON.stringify(this.s)); }
  get canUndo(): boolean { return this.back.length > 0; }
  undo(): boolean { const q = this.back.pop(); if (!q) return false; this.s = JSON.parse(q) as State; return true; }
  build(k: Kind, c: number, r: number): boolean { if (this.why(k, c, r)) return false; this.note(); const { s } = this; s.bricks -= this.cost(k); s.hands -= HOUSE[k].hands; s.houses.push({ id: s.id++, k, c, r, age: 0, made: 0 }); if (!s.kinds.includes(k)) s.kinds.push(k); return true; }
  take(id: number): boolean { const { s } = this, i = s.houses.findIndex((h) => h.id === id); if (i < 0 || s.hands < 1) return false; this.note(); const h = s.houses[i]; s.log.push({ k: h.k, c: h.c, r: h.r, days: h.age, made: h.made, end: 'down', missed: this.worth(h.k, h.c, h.r, h.age, Math.min(this.nights(h.c), this.last)), bricks: this.returns(h.k) }); s.houses.splice(i, 1); s.bricks += this.returns(h.k); s.hands--; return true; }
  /** Money a house brings this evening. */
  pay(k: Kind, c: number, r: number, age: number, front = this.s.front, day = this.s.day): number { if (age < this.wait(k, c, r)) return 0; const fair = this.p.caravan?.includes(day) && k === 'market' ? 1.5 : 1; return Math.round((HOUSE[k].pay + (this.has('mixed') ? this.near(c, r).filter((h) => h.k !== k).length : 0)) * this.times(c, front) * fair * (1 + this.gear.fame * 0.08)); }
  /** Money it brings in the next `n` evenings when the dune keeps its pace. */
  worth(k: Kind, c: number, r: number, age: number, n: number): number { let sum = 0, front = this.s.front, left = this.s.left; for (let i = 0; i < n && front <= c; i++) { sum += this.pay(k, c, r, age + i, front, this.s.day + i); if (--left <= 0) { left = this.p.every; front++; } } return sum; }
  /** The sun sets: money comes in, then the dune walks. */
  sunset(): Night {
    const { s, p } = this, out: Night = { pay: [], steps: 0, gone: [], bonus: false }; this.back = []; for (const h of s.houses) { const m = this.pay(h.k, h.c, h.r, h.age), b = h.age >= this.wait(h.k, h.c, h.r) ? (HOUSE[h.k].bricks ?? 0) : 0; if (m || b) out.pay.push({ id: h.id, k: h.k, c: h.c, r: h.r, money: m, bricks: b }); h.made += m; s.money += m; s.bricks += b; } for (const h of s.houses) h.age++;
    if (s.day >= p.days) { s.over = true; for (const h of s.houses) s.log.push({ k: h.k, c: h.c, r: h.r, days: h.age, made: h.made, end: 'last', missed: 0, bricks: 0 }); return out; }
    if (--s.left <= 0) { out.steps++; s.left = p.every; } if (s.flag && this.rnd() < this.stepChance) { out.steps++; out.bonus = true; s.hits++; } for (let i = 0; i < out.steps; i++) { const g = s.houses.filter((h) => h.c === s.front); out.gone.push(...g); for (const h of g) s.log.push({ k: h.k, c: h.c, r: h.r, days: h.age, made: h.made, end: 'sand', missed: 0, bricks: this.returns(h.k) }); s.houses = s.houses.filter((h) => h.c !== s.front); s.front++; } s.day++; this.morning(); return out;
  }
  get won(): boolean { return this.s.over && this.s.money >= this.p.goal; }
  get lost(): number { return this.s.log.filter((l) => l.end === 'sand').length; }
}

/** Somebody who keeps the town by simple sense: `miss` how often a house is forgotten, `err` how badly ground is judged. */
export interface Hand { miss: number; err: number; way: 'time' | 'never' | 'soon' }
export function keepDay(t: Town, h: Hand, rnd: () => number): void {
  /** What a brick will still earn: early in a place far more than its own price. */
  const brick = Math.max(0, 0.32 * (t.last - 3));
  if (h.way !== 'never' && t.last > 2) {
    const { s } = t, due = s.houses.filter((q) => { const n = t.nights(q.c); if (n >= t.last) return false; if (h.way === 'soon') return n <= t.p.every + 1; if (n === 1) return true; return s.flag && (q.c === s.front || (q.c === s.front + 1 && s.left === 1)) && t.stepChance * t.returns(q.k) * brick > t.worth(q.k, q.c, q.r, q.age, n); }).sort((a, b) => t.returns(b.k) - t.returns(a.k));
    if (h.way === 'time' && s.left === 2 && t.last > 5) { const edge = s.houses.filter((q) => q.c === s.front && !due.includes(q)).sort((a, b) => t.pay(a.k, a.c, a.r, a.age) - t.pay(b.k, b.c, b.r, b.age)); due.push(...edge.slice(0, Math.max(0, edge.length - t.allHands))); } for (const q of due) if (rnd() >= h.miss) t.take(q.id);
  }
  for (let guard = 0; guard < 12; guard++) {
    let best: [Kind, number, number] | null = null, top = 0; const { s } = t, L = t.last;
    for (const k of t.kinds) for (let c = s.front; c < s.front + COLS; c++) for (let r = 0; r < ROWS; r++) { if (t.why(k, c, r)) continue; const n = Math.min(t.nights(c), L); let v = t.worth(k, c, r, 0, n) - (L > 6 ? (t.cost(k) - t.returns(k)) * 1.2 + t.cost(k) * 0.1 : 0); if (HOUSE[k].bricks) v += Math.max(0, n - t.wait(k, c, r)) * 3 * (L > 10 ? 1.3 : L > 6 ? 0.4 : 0); v *= 1 + (rnd() - 0.5) * 2 * h.err; v /= Math.pow(t.cost(k) * Math.max(4, n), L > 6 ? 0.62 : 0.3) * Math.pow(HOUSE[k].hands, 0.3); if (v > top + 1e-6) { top = v; best = [k, c, r]; } }
    if (!best) break; t.build(...best);
  }
}
export function run(p: Place, gear: Gear, seed: number, hand: Hand, rules: Rule[] = []): Town { const t = new Town(p, gear, seed, rules); let q = (seed * 7919 + 13) >>> 0; const rnd = (): number => { q = (Math.imul(q, 1664525) + 1013904223) >>> 0; return q / 4294967296; }; while (!t.s.over) { keepDay(t, hand, rnd); t.sunset(); } return t; }
