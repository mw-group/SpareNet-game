// The show without any drawing: troubles that come one after another, flats in the hand and on the rack, claps, calm.
// A show can be told with small data: the play, the order of the rack, and which flat was pushed or changed when.

export type Trouble = 'pit' | 'wall' | 'rain' | 'chase' | 'dark' | 'blank';
export type Scenery = 'hill' | 'water' | 'town' | 'sky';
export type Weight = 0 | 1 | 2;
export const TROUBLES: Trouble[] = ['pit', 'wall', 'rain', 'chase', 'dark', 'blank'];
export const SCENERIES: Scenery[] = ['hill', 'water', 'town', 'sky'];
export interface Flat { id: string; against: Trouble[]; scenery: Scenery; weight: Weight; claps: number; price: number; /** How he gets past it. */ way: 'over' | 'climb' | 'through' }
const f = (id: string, a: string, scenery: Scenery, weight: Weight, claps: number, price: number, way: Flat['way']): Flat => ({ id, against: a.split(' ') as Trouble[], scenery, weight, claps, price, way });
/** The first six are there from the start, two of each. */
export const FLATS: Flat[] = [
  f('bridge', 'pit', 'water', 0, 6, 0, 'over'), f('ladder', 'wall', 'town', 0, 6, 0, 'climb'), f('umbrella', 'rain', 'sky', 0, 6, 0, 'through'), f('bushes', 'chase', 'hill', 0, 6, 0, 'through'), f('moon', 'dark', 'sky', 0, 6, 0, 'over'), f('birds', 'blank', 'sky', 0, 6, 0, 'over'),
  f('log', 'pit wall', 'hill', 0, 7, 30, 'climb'), f('lotus', 'rain pit', 'water', 0, 7, 30, 'over'), f('eaves', 'rain dark', 'town', 1, 10, 40, 'through'), f('campfire', 'dark rain', 'hill', 1, 10, 40, 'over'), f('ferry', 'pit rain', 'water', 1, 11, 45, 'over'), f('slope', 'wall pit', 'hill', 1, 11, 45, 'climb'),
  f('mist', 'chase blank', 'sky', 1, 11, 45, 'through'), f('alley', 'chase wall', 'town', 1, 11, 45, 'through'), f('lamps', 'dark pit', 'water', 1, 11, 45, 'over'), f('balloon', 'wall blank', 'sky', 1, 12, 55, 'climb'), f('drums', 'blank chase', 'town', 1, 12, 55, 'through'), f('meteor', 'blank dark', 'sky', 1, 12, 55, 'over'),
  f('arch', 'pit chase', 'town', 2, 14, 60, 'over'), f('cave', 'rain chase', 'hill', 2, 14, 60, 'through'), f('gate', 'wall chase', 'town', 2, 15, 70, 'through'), f('falls', 'chase rain', 'water', 2, 15, 70, 'through'), f('tower', 'dark wall', 'town', 2, 15, 70, 'climb'), f('whale', 'blank pit', 'water', 2, 16, 80, 'over'),
];
export const flat = (id: string): Flat => FLATS.find((q) => q.id === id)!;
export const BASIC = FLATS.slice(0, 6).map((q) => q.id);

export interface Play { sec: number; troubles: Trouble[]; wants: Scenery[]; claps: number }
const LETTER: Record<string, Trouble> = { g: 'pit', w: 'wall', r: 'rain', c: 'chase', d: 'dark', b: 'blank' }, SC: Record<string, Scenery> = { h: 'hill', a: 'water', t: 'town', s: 'sky' };
const p = (sec: number, t: string, w: string, claps: number): Play => ({ sec, troubles: [...t].map((c) => LETTER[c]), wants: [...w].map((c) => SC[c]), claps });
/** `claps` is the measure; the first night asks for nine tenths of it, the second for a little more. */
export const PLAYS: Play[] = [
  p(7.0, 'gwgwgwgwgw', 'ata', 79), p(6.8, 'wgwgwgwgwgw', 'tat', 130), p(6.6, 'rgrgrgrwrwrw', 'sas', 124), p(6.4, 'crcrcgcgcrcg', 'htt', 141),
  p(6.2, 'dcdcdwdwdwdcd', 'tst', 176), p(6.1, 'brbrbrbcbcbcb', 'shs', 170), p(5.9, 'gdrgdgdgrgrgdg', 'aas', 195), p(5.8, 'cwdwcdwcwcwdcd', 'tth', 240),
  p(5.6, 'wdgbdwdbgwdbdgd', 'hsh', 200), p(5.5, 'dcdrdbdcrdbcdrb', 'sts', 227), p(5.4, 'rwgrcrwrgcwrcrgr', 'aha', 243), p(5.3, 'gcgbgdgbgbcgdgdc', 'ata', 280),
  p(5.2, 'drbrcwcwbwcbcdrwd', 'tht', 290), p(5.1, 'bgwbdwbgbdbgbwbdb', 'tsh', 252), p(5.0, 'cbdcwdcrgbrwbdwgrg', 'has', 285), p(4.9, 'wdrgwdgbwgrbdbcwrgcg', 'ahts', 322),
];
export const need = (i: number, second: boolean): number => Math.round(PLAYS[i].claps * (second ? 1.05 : 0.9));
export const FULL = 1.35;
export const TOWNS = 8;
/** What is played tonight. The second night runs backwards; from the third on every town has two troubles of its own in the middle. */
export function tonight(i: number, night: number): { troubles: Trouble[]; wants: Scenery[]; extra: number } {
  const q = PLAYS[i], t = [...q.troubles]; if (night === 1) t.reverse(); let extra = -1;
  if (night > 1) { const town = (night - 2) % TOWNS, kinds = [...new Set(q.troubles)]; extra = 3 + ((town * 3 + i) % (t.length - 5)); t.splice(extra, 0, kinds[(town + i) % kinds.length], kinds[(town * 2 + i + 1) % kinds.length]); }
  return { troubles: t, wants: q.wants, extra };
}
export const deckSize = (i: number): number => (i === 0 ? 6 : i === 1 ? 8 : 12);

export type Gear = 'pulley' | 'tea' | 'wing';
export const GEARS: { id: Gear; after: number; price: number }[] = [{ id: 'pulley', after: 4, price: 160 }, { id: 'tea', after: 7, price: 220 }, { id: 'wing', after: 10, price: 320 }];
export const PAINT = 60, PAINTS = 2, PAINTFROM = 7;
export const pay = (claps: number, won: boolean, full: boolean): number => Math.round(claps * (won ? 0.25 : 0.2)) + (won ? 15 : 0) + (full ? 40 : 0);

/** Seconds a flat needs until it stands. */
export const pushTime = (q: Flat, pulley: boolean): number => [1.0, 1.7, 2.4][q.weight] - (pulley ? 0.25 : 0);
/** The actions of the number keys, one for each card. */
export const PUSHES = ['p1', 'p2', 'p3', 'p4', 'p5', 'p6'];
export const SWAP = 0.9, BACK = 2;

export function dice(seed: number): () => number {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

export interface Setup { troubles: Trouble[]; wants: Scenery[]; sec: number; deck: string[]; gears: Gear[]; paint: Record<string, number>; /** A show without end: how the next trouble is made. */ endless?: () => number }
export type News = { what: 'solved' | 'stacked' | 'pass' | 'hard' | 'act' | 'end' | 'shut' | 'swapped' | 'next'; id?: string; n?: number; match?: boolean; chain?: number; slot?: number; /** Which trouble. */ at?: number };
export class Show {
  troubles: Trouble[]; readonly wants: Scenery[]; sec: number; readonly gears: Gear[]; readonly paint: Record<string, number>; private endless: (() => number) | null;
  i = 0; left: number; time = 0; hand: (string | null)[]; rack: string[]; away: { id: string; at: number }[] = [];
  calm: number; most: number; chain = 0; last: Scenery | null = null; claps = 0; best = 0; passed = 0; matched = 0;
  /** What stands at the trouble that comes next: the flat that solves it, and one stacked on it. */
  up: string | null = null; over: string | null = null;
  push: { slot: number; id: string; done: number; need: number } | null = null; pushing = false; swaps: { slot: number; left: number }[] = [];
  over_ = false; won = false; news: News[] = []; acts: number[];
  constructor(o: Setup) {
    this.troubles = [...o.troubles]; this.wants = o.wants; this.sec = o.sec; this.gears = o.gears; this.paint = o.paint; this.endless = o.endless ? o.endless : null;
    if (this.endless) { this.wants = []; for (let k = 0; k < 12; k++) this.grow(); }
    const n = this.endless ? 10 * this.wants.length : this.troubles.length, a = this.wants.length; this.acts = this.wants.map((_, k) => (this.endless ? k * 10 : Math.floor((n * k) / a)));
    const size = o.gears.includes('wing') ? 6 : 5, deck = arrange(o.deck, this.troubles); this.hand = Array.from({ length: size }, (_, k) => deck[k] ?? null); this.rack = deck.slice(size);
    this.calm = this.most = o.gears.includes('tea') ? 4 : 3; this.left = this.sec + 1.6;
  }
  /** Adds one trouble to an endless show, and a picture for every ten. */
  private grow(): void { const r = this.endless!, n = this.troubles.length, l = TROUBLES.filter((q) => q !== this.troubles[n - 1]); this.troubles.push(l[Math.floor(r() * l.length)]); if (this.troubles.length > this.wants.length * 10 - 8) { const w = SCENERIES.filter((q) => q !== this.wants[this.wants.length - 1]); this.wants.push(w[Math.floor(r() * w.length)]); this.acts?.push((this.wants.length - 1) * 10); } }
  get act(): number { let a = 0; while (a + 1 < this.acts.length && this.acts[a + 1] <= this.i) a++; return a; }
  actOf(i: number): number { let a = 0; while (a + 1 < this.acts.length && this.acts[a + 1] <= i) a++; return a; }
  /** Seconds the step to trouble i takes: the last three come a little quicker. */
  secOf(i: number): number { return this.endless ? Math.max(3.2, 5.6 - 0.16 * Math.floor(i / 10)) : i >= this.troubles.length - 3 ? this.sec - 0.25 : this.sec; }
  /** What a flat could do now: solve the trouble, be stacked, or nothing. */
  use(id: string): 'solve' | 'stack' | null { const q = flat(id); if (!this.up) return q.against.includes(this.troubles[this.i]) ? 'solve' : null; return !this.over && q.scenery === flat(this.up).scenery ? 'stack' : null; }
  needs(id: string): number { return pushTime(flat(id), this.gears.includes('pulley')); }
  inTime(id: string): boolean { return this.needs(id) - (this.push?.id === id ? this.push.done : 0) <= this.left; }
  /** A light flat goes by itself once pushed; heavier ones only while held. */
  start(slot: number): boolean {
    const id = this.hand[slot]; if (this.over_ || !id || this.swaps.some((s) => s.slot === slot) || !this.use(id)) return false;
    if (this.push && this.push.slot !== slot) { if (flat(this.push.id).weight === 0) return false; this.push = null; }
    if (!this.push) this.push = { slot, id, done: 0, need: this.needs(id) }; this.pushing = true; return true;
  }
  release(): void { if (this.push && flat(this.push.id).weight > 0) this.pushing = false; }
  swap(slot: number): boolean {
    const id = this.hand[slot]; if (this.over_ || !id || !this.rack.length || this.swaps.length > 0) return false; if (this.push?.slot === slot) { if (flat(id).weight === 0) return false; this.push = null; this.pushing = false; }
    this.hand[slot] = null; this.rack.push(id); this.swaps.push({ slot, left: SWAP }); return true;
  }
  value(id: string, as: 'solve' | 'stack' = 'solve', chain = this.chain, last = this.last): number {
    const q = flat(id), same = q.scenery === last, c = as === 'stack' ? this.chain : same ? Math.min(4, chain + 1) : 0;
    return ((q.claps + 3 * (this.paint[id] ?? 0)) * (1 + 0.25 * c) + (as === 'solve' && q.scenery === this.wants[this.act] ? 5 : 0)) * (as === 'stack' ? 0.6 : 1);
  }
  private stands(): void {
    const { slot, id } = this.push!, as = this.use(id); this.push = null; this.pushing = false; if (!as) return; const n = Math.round(this.value(id, as)), q = flat(id);
    if (as === 'solve') { this.up = id; this.chain = q.scenery === this.last ? Math.min(4, this.chain + 1) : 0; this.last = q.scenery; this.best = Math.max(this.best, this.chain); } else this.over = id;
    this.claps += n; const match = as === 'solve' && q.scenery === this.wants[this.act]; if (match) this.matched++; this.news.push({ what: as === 'solve' ? 'solved' : 'stacked', id, n, match, chain: this.chain, slot, at: this.i });
    this.hand[slot] = this.rack.shift() ?? null; this.away.push({ id, at: this.i + BACK });
  }
  step(dt: number): void {
    if (this.over_) return; this.time += dt; this.left -= dt;
    for (const s of [...this.swaps]) { s.left -= dt; if (s.left <= 0) { this.swaps.splice(this.swaps.indexOf(s), 1); this.hand[s.slot] = this.rack.shift() ?? null; this.news.push({ what: 'swapped', slot: s.slot }); } }
    if (this.push && this.pushing) { this.push.done += dt; if (this.push.done >= this.push.need) this.stands(); }
    if (this.left <= 0) this.arrive();
  }
  private arrive(): void {
    const act = this.act; if (this.up) { this.passed++; this.news.push({ what: 'pass', id: this.up, at: this.i }); } else { this.calm--; this.chain = 0; this.last = null; this.news.push({ what: 'hard', n: this.calm, at: this.i }); }
    if (this.push && !this.up) { this.push = null; this.pushing = false; } this.up = this.over = null; this.i++;
    for (const a of [...this.away]) if (a.at <= this.i) { this.away.splice(this.away.indexOf(a), 1); const hole = this.hand.findIndex((h, k) => !h && !this.swaps.some((s) => s.slot === k)); if (hole >= 0) this.hand[hole] = a.id; else this.rack.push(a.id); }
    if (this.calm <= 0) { this.over_ = true; this.news.push({ what: 'shut' }); return; }
    if (this.endless) while (this.troubles.length < this.i + 12) this.grow();
    if (this.i >= this.troubles.length) { this.over_ = true; this.won = true; this.news.push({ what: 'end' }); return; }
    if (this.push) { this.push.done = 0; if (!this.use(this.push.id)) { this.push = null; this.pushing = false; } }
    this.left += this.secOf(this.i); if (this.act !== act) { if (!this.endless) this.calm = Math.min(this.most, this.calm + 1); this.left += 1.2; this.news.push({ what: 'act', n: this.act }); }
    this.news.push({ what: 'next', n: this.i });
  }
}
/** The rack keeps the order it was given, only so far changed that the first hand can meet the first two troubles. */
export function arrange(deck: string[], t: Trouble[]): string[] {
  const d = [...deck], used = new Set<number>(); for (let k = 0; k < 2; k++) { const have = d.findIndex((id, j) => j < 5 && !used.has(j) && flat(id).against.includes(t[k])); if (have >= 0) { used.add(have); continue; } const far = d.findIndex((id, j) => j >= 5 && flat(id).against.includes(t[k])); if (far < 0) continue; const put = [4, 3, 2, 1, 0].find((j) => !used.has(j))!; [d[far], d[put]] = [d[put], d[far]]; used.add(put); } return d;
}
/** A sensible dozen for a play: enough against every trouble, then what the acts want to see. */
export function suggest(own: Record<string, number>, q: { troubles: Trouble[]; wants: Scenery[] }, size: number, paint: Record<string, number> = {}, taste = 1): string[] {
  const many = (t: Trouble): number => q.troubles.filter((x) => x === t).length, all = FLATS.flatMap((x) => Array.from({ length: own[x.id] ?? 0 }, () => x)), deck: Flat[] = [], cover: Record<string, number> = {};
  const load = (): number => deck.reduce((a, x) => a + x.weight, 0);
  while (deck.length < size && all.length) {
    let best = 0, top = -1e9; all.forEach((x, k) => { let v = (x.claps + 3 * (paint[x.id] ?? 0)) * 0.5 * taste - x.weight * 1.3 - load() * x.weight * 0.12 + q.wants.filter((w) => w === x.scenery).length * 2.4 * taste; for (const t of x.against) { const want = (many(t) / q.troubles.length) * size * 1.15; if (want > 0) v += Math.max(0, want - (cover[t] ?? 0)) * 6; } if (!x.against.some((t) => many(t))) v -= 20; if (v > top) { top = v; best = k; } });
    const x = all.splice(best, 1)[0]; deck.push(x); for (const t of x.against) cover[t] = (cover[t] ?? 0) + (x.against.filter((y) => many(y)).length > 1 ? 0.6 : 1);
  }
  // Put them so that each comes to hand when its act wants it.
  const order: string[] = [], rest = deck.map((x) => x.id); for (let k = 0; rest.length; k++) { const t = q.troubles[k % q.troubles.length], w = q.wants[Math.min(q.wants.length - 1, Math.floor((k / size) * q.wants.length))]; let j = rest.findIndex((id) => flat(id).against.includes(t) && flat(id).scenery === w); if (j < 0) j = rest.findIndex((id) => flat(id).against.includes(t)); order.push(rest.splice(Math.max(0, j), 1)[0]); }
  return order;
}

// ───────── Somebody at the ropes, for the checking script and the front page ─────────
export interface Hand { think: number; head: number }
export class Bot {
  wait = 0; private at = -1; private stacked = false;
  readonly h: Hand; readonly roll: () => number;
  constructor(h: Hand, roll: () => number) { this.h = h; this.roll = roll; }
  step(s: Show, dt: number): void {
    if (s.over_) return; if (s.i !== this.at) { this.at = s.i; this.wait = this.h.think * (0.75 + 0.5 * this.roll()); this.stacked = false; } this.wait -= dt; if (this.wait > 0 || s.push || s.swaps.length) return;
    const can = s.hand.map((id, slot) => ({ id, slot })).filter((c): c is { id: string; slot: number } => !!c.id && !!s.use(c.id) && s.needs(c.id) + 0.1 <= s.left);
    if (s.up) { if (this.stacked) return; this.stacked = true; if (can.length && this.roll() < this.h.head) { const next = s.troubles.slice(s.i + 1, s.i + 3), c = can.filter((x) => !this.only(s, x.id, next)).sort((a, b) => s.value(b.id, 'stack') - s.value(a.id, 'stack'))[0]; if (c) s.start(c.slot); } return; }
    if (!can.length) { const need = s.troubles.slice(s.i, s.i + 3), slot = s.hand.map((id, k) => ({ k, v: id ? flat(id).against.filter((t) => need.includes(t)).length * 3 - flat(id).weight : 99 })).sort((a, b) => a.v - b.v)[0].k; if (s.left > 1.9) { s.swap(slot); this.wait = 0.95 + this.h.think * 0.25; } else this.wait = 9; return; }
    let pick = can[Math.floor(this.roll() * can.length)];
    if (this.roll() < this.h.head) { const next = s.troubles.slice(s.i + 1, s.i + 3); let top = -1e9; for (const c of can) { const q = flat(c.id); let v = s.value(c.id) - (this.only(s, c.id, next) ? 14 : 0); const more = s.hand.filter((id, k) => k !== c.slot && id && flat(id).scenery === q.scenery && flat(id).against.includes(next[0])).length; v += more ? 3 : 0; if (v > top) { top = v; pick = c; } } }
    s.start(pick.slot);
  }
  private only(s: Show, id: string, next: Trouble[]): boolean { return next.some((t) => flat(id).against.includes(t) && s.hand.filter((q) => q && flat(q).against.includes(t)).length + (s.rack[0] && flat(s.rack[0]).against.includes(t) ? 1 : 0) <= 1); }
}
