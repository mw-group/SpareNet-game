// The rules without a picture: a job is three rooms; thieves walk from the door to the pile and back; whatever stands about can be thrown, and has its price.
// Metres and seconds. The door is at 0, the pile at 8.
export const PILE = 8, REACH = 1.5, RANGE = 4.2, WALK = 3.6;
export type Thing = 'cushion' | 'books' | 'pot' | 'board' | 'chair' | 'rug' | 'lamp' | 'tank' | 'chest' | 'vase';
export interface Kind { hit: number; uses: number; sec: number; stun: number; push: number; price: number }
/** How hard, how often, how long to grab and throw, seconds of stars, metres of push, what it costs once broken. */
export const KINDS: Record<Thing, Kind> = {
  cushion: { hit: 4, uses: 99, sec: 0.6, stun: 0.5, push: 1, price: 0 }, books: { hit: 8, uses: 3, sec: 0.6, stun: 0.6, push: 1, price: 2 }, pot: { hit: 9, uses: 6, sec: 0.7, stun: 1, push: 0.5, price: 4 }, board: { hit: 10, uses: 5, sec: 0.7, stun: 0.7, push: 0.5, price: 3 }, chair: { hit: 12, uses: 3, sec: 0.8, stun: 0.9, push: 1, price: 6 },
  rug: { hit: 13, uses: 4, sec: 1.1, stun: 1.6, push: 2, price: 8 }, lamp: { hit: 16, uses: 2, sec: 0.8, stun: 1, push: 1, price: 18 }, tank: { hit: 24, uses: 1, sec: 1.2, stun: 2.2, push: 1, price: 60 }, chest: { hit: 28, uses: 2, sec: 1.6, stun: 1.6, push: 2, price: 30 }, vase: { hit: 36, uses: 1, sec: 0.6, stun: 2.2, push: 1, price: 120 },
};
export type Rogue = 'thief' | 'quick' | 'fat' | 'potty' | 'pair' | 'boss';
export const ROGUES: Record<Rogue, { nerve: number; v: number; take: number }> = { thief: { nerve: 20, v: 1.5, take: 1 }, quick: { nerve: 14, v: 2.6, take: 1 }, fat: { nerve: 46, v: 1.0, take: 2 }, potty: { nerve: 30, v: 1.4, take: 1 }, pair: { nerve: 60, v: 1.2, take: 3 }, boss: { nerve: 130, v: 1.2, take: 4 } };
export interface House { things: Thing[]; rogues: Rogue[]; count: [number, number, number]; boss: boolean; k: number }
export const HOUSES: House[] = [
  { things: ['books', 'cushion', 'chair', 'board', 'pot'], rogues: ['thief'], count: [4, 5, 7], boss: false, k: 1.4 },
  { things: ['chair', 'rug', 'board', 'lamp'], rogues: ['thief', 'quick'], count: [4, 5, 7], boss: false, k: 1.8 },
  { things: ['pot', 'chair', 'board', 'chest'], rogues: ['thief', 'quick', 'fat'], count: [4, 5, 7], boss: false, k: 1.7 },
  { things: ['lamp', 'chest', 'books', 'vase'], rogues: ['thief', 'quick', 'fat'], count: [4, 5, 7], boss: true, k: 1.15 },
  { things: ['tank', 'chair', 'pot', 'rug'], rogues: ['thief', 'potty', 'quick'], count: [5, 6, 8], boss: false, k: 1.7 },
  { things: ['chest', 'chair', 'books', 'pot', 'lamp'], rogues: ['thief', 'fat', 'quick', 'potty'], count: [5, 6, 8], boss: false, k: 1.6 },
  { things: ['vase', 'chest', 'rug', 'lamp', 'pot'], rogues: ['quick', 'potty', 'fat'], count: [5, 6, 8], boss: false, k: 1.95 },
  { things: ['lamp', 'rug', 'chair', 'board'], rogues: ['quick', 'pair', 'thief'], count: [5, 6, 8], boss: true, k: 1.45 },
  { things: ['chest', 'rug', 'pot', 'lamp'], rogues: ['pair', 'fat', 'quick'], count: [6, 7, 9], boss: false, k: 1.0 },
  { things: ['books', 'chest', 'lamp'], rogues: ['potty', 'quick', 'pair'], count: [6, 7, 9], boss: false, k: 1.35 },
  { things: ['tank', 'vase', 'pot', 'chair', 'board'], rogues: ['potty', 'pair', 'quick', 'fat'], count: [6, 7, 9], boss: false, k: 1.05 },
  { things: ['vase', 'tank', 'chest', 'lamp', 'rug', 'pot'], rogues: ['pair', 'fat', 'potty', 'quick'], count: [6, 7, 9], boss: true, k: 1.0 },
];
export type Trick = 'wrist' | 'fast' | 'gloves' | 'rope' | 'knack' | 'kitchen' | 'pillow' | 'heavy' | 'scare' | 'farewell';
export const TRICKS: Trick[] = ['wrist', 'fast', 'gloves', 'rope', 'knack', 'kitchen', 'pillow', 'heavy', 'scare', 'farewell'];
export interface Gear { belt: number; cloth: number; shoes: number }
export const GEAR_PRICE: Record<keyof Gear, number[]> = { belt: [60, 110, 180, 260], cloth: [60, 110, 180, 260], shoes: [70, 120, 190, 280] };
export const goods = (n: number): number => 16 + 2 * n, deposit = (n: number): number => 100 + 10 * n, wage = (n: number): number => 60 + 14 * n;
/** How much a clean job may cost; the houses with a boss and the late ones allow more. */
export const star = (n: number): number => (HOUSES[n].boss ? 50 : n > 7 ? 40 : 30);
const DEAR: Thing[] = ['vase', 'tank', 'lamp', 'chest'];

export interface Item { id: number; k: Thing; x: number; left: number; at: 'floor' | 'hand' | 'air' | 'gone' }
export interface Foe { id: number; k: Rogue; x: number; nerve: number; full: number; state: 'in' | 'take' | 'out' | 'stun' | 'flee' | 'gone'; was: 'in' | 'take' | 'out'; t: number; load: number; hurt: boolean; lane: number }
export type News = { e: 'grab' | 'wind' | 'throw' | 'hit' | 'break' | 'land' | 'drop' | 'red' | 'come' | 'take' | 'flee' | 'lost' | 'out' | 'clear' | 'over'; item?: Item; foe?: Foe; n?: number };

/** One order from the front door to the bill. */
export class Job {
  readonly n: number; readonly gear: Gear; tricks: Trick[] = []; broken: { k: Thing; cost: number }[] = []; lost = 0; stolen = 0; rooms = 0;
  constructor(n: number, gear: Gear) { this.n = n; this.gear = gear; }
  has(t: Trick): boolean { return this.tricks.includes(t); }
  get house(): House { return HOUSES[this.n]; }
  get bill(): number { return this.lost + this.broken.reduce((a, b) => a + b.cost, 0); }
  get rest(): number { return deposit(this.n) - this.bill; }
  hit(k: Thing): number { let v = KINDS[k].hit * (1 + 0.08 * this.gear.belt); if (this.has('wrist')) v *= 1.18; if (this.has('knack')) v *= 1.09; if (this.has('kitchen') && (k === 'pot' || k === 'board')) v *= 1.45; if (this.has('pillow') && k === 'cushion') v *= 1.75; return v; }
  uses(k: Thing): number { return KINDS[k].uses + (this.gear.cloth > 0 && DEAR.includes(k) ? 1 : 0); }
  sec(k: Thing): number { return (KINDS[k].sec / (1 + 0.06 * this.gear.shoes + (this.has('fast') ? 0.13 : 0) + (this.has('rope') ? 0.06 : 0))) * (this.has('heavy') && (k === 'chest' || k === 'rug') ? 0.45 : 1); }
  cost(k: Thing): number { const less = Math.min(0.8, 0.08 * this.gear.cloth + (this.has('gloves') ? 0.2 : 0) + (this.has('rope') ? 0.1 : 0) + (this.has('knack') ? 0.1 : 0)); return Math.round(KINDS[k].price * (1 - less)); }
  /** Three cards that make sense in this house. */
  cards(r: () => number): Trick[] { const h = this.house.things, pot = TRICKS.filter((t) => !this.has(t) && (t !== 'kitchen' || h.includes('pot') || h.includes('board')) && (t !== 'heavy' || h.includes('chest') || h.includes('rug'))); return [0, 1, 2].map(() => pot.splice(Math.floor(r() * pot.length), 1)[0]); }
  /** What the order brings: the wage and two fifths of the deposit that is left, or a little for the trouble. `again`: half the wage. */
  pay(won: boolean, again: boolean): number { return won ? Math.round(wage(this.n) * (again ? 0.5 : 1) + this.rest * 0.4) : this.rooms * (12 + 3 * this.n) + 8; }
}
/** One room, from the first thief to the last. */
export class Room {
  readonly job: Job; readonly no: number; items: Item[] = []; foes: Foe[] = []; x = 4; dir: 1 | -1 = -1; hold: Item | null = null; t = 0; queue: Rogue[] = []; private due = 1.2; private ids = 0; done = false; cycle = 0;
  act: { what: 'grab' | 'wind' | 'after'; t: number; T: number; item: Item; foe: Foe | null } | null = null; air: { item: Item; foe: Foe; t: number; from: number }[] = []; private say: (n: News) => void;
  constructor(job: Job, no: number, r: () => number, say: (n: News) => void = () => undefined) {
    this.job = job; this.no = no; this.say = say; const h = job.house, many = job.n < 6 ? 7 : 8, list: Thing[] = ['cushion', 'books']; while (list.length < many + 2) { const k = h.things[Math.floor(r() * h.things.length)]; if ((k === 'vase' || k === 'tank') && list.includes(k)) continue; list.push(k); }
    for (let i = list.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [list[i], list[j]] = [list[j], list[i]]; } const w = 6.7 / list.length; list.forEach((k, i) => this.items.push({ id: this.ids++, k, x: 0.95 + w * (i + 0.5) + (r() - 0.5) * w * 0.12, left: job.uses(k), at: 'floor' })); if (job.n === 0 && no === 0) { const c = this.items.find((q) => q.k === 'cushion')!, b = this.items.find((q) => q.k === 'books')!, near = [...this.items].sort((p, q) => Math.abs(p.x - 4) - Math.abs(q.x - 4)); [c.x, near[0].x] = [near[0].x, c.x]; const second = [...this.items].sort((p, q) => Math.abs(p.x - 4) - Math.abs(q.x - 4))[1]; [b.x, second.x] = [second.x, b.x]; }
    for (let i = 0; i < h.count[no]; i++) this.queue.push(r() < 0.4 ? h.rogues[0] : h.rogues[Math.floor(r() * h.rogues.length)]); if (h.boss && no === 2) this.queue.push('boss');
  }
  get speed(): number { return WALK * (1 + 0.06 * this.job.gear.shoes) * (this.hold && KINDS[this.hold.k].sec > 1 ? 0.75 : 1); }
  /** Things within reach: cheap ones first, among them the nearest; `cycle` steps through them. */
  near(): Item[] { return this.items.filter((i) => i.at === 'floor' && Math.abs(i.x - this.x) <= REACH).sort((a, b) => Number(KINDS[a.k].price >= 60) - Number(KINDS[b.k].price >= 60) || Math.abs(a.x - this.x) - Math.abs(b.x - this.x)); }
  aim(): Item | null { const l = this.near(); return l.length ? l[this.cycle % l.length] : null; }
  /** Seconds until this one has got something out of the door. */
  urgency(f: Foe): number { const v = ROGUES[f.k].v, d = f.state === 'stun' ? f.t : 0, s = f.state === 'stun' ? f.was : f.state; return d + (s === 'out' ? f.x / v : s === 'take' ? PILE / v : (PILE - f.x + PILE) / v); }
  /** The most pressing thief within throwing range, those in front first. */
  target(): Foe | null { const l = this.foes.filter((f) => f.state !== 'flee' && f.state !== 'gone' && Math.abs(f.x - this.x) <= RANGE); if (!l.length) return null; const front = l.filter((f) => (f.x - this.x) * this.dir >= -0.25); return (front.length ? front : l).reduce((a, b) => (this.urgency(b) < this.urgency(a) ? b : a)); }
  press(): void { if (this.act || this.done) return; if (this.hold) { const f = this.target(), T = this.job.sec(this.hold.k) * 0.45; if (f && Math.abs(f.x - this.x) > 0.2) this.dir = f.x > this.x ? 1 : -1; this.act = { what: 'wind', t: 0, T, item: this.hold, foe: f }; this.say({ e: 'wind', item: this.hold }); return; } const i = this.aim(); if (i) { if (Math.abs(i.x - this.x) > 0.1) this.dir = i.x > this.x ? 1 : -1; i.at = 'hand'; this.act = { what: 'grab', t: 0, T: this.job.sec(i.k) * 0.35, item: i, foe: null }; this.cycle = 0; } }
  next(): void { if (!this.hold && !this.act && this.near().length > 1) this.cycle++; }
  /** The nearest place on the floor where nothing else lies, so that every price can be read. */
  private free(item: Item, x: number): number { const lie = this.items.filter((i) => i !== item && i.at === 'floor').map((i) => i.x); let best = x, room = -1; for (let q = 0; q < 26; q++) for (const w of [-1, 1]) { const at = Math.min(7.6, Math.max(0.7, x + w * q * 0.1)), gap = Math.min(9, ...lie.map((i) => Math.abs(i - at))); if (gap >= 0.66) return at; if (gap > room + 0.05) { room = gap; best = at; } } return best; }
  put(): void { if (!this.hold || this.act) return; this.hold.at = 'floor'; this.hold.x = this.free(this.hold, this.x + this.dir * 0.5); this.say({ e: 'drop', item: this.hold }); this.hold = null; }
  private strike(item: Item, f: Foe): void {
    const { job } = this, K = KINDS[item.k]; if (f.state !== 'flee' && f.state !== 'gone') { let d = job.hit(item.k); if (f.k === 'potty' && K.hit < 12) d /= 2; const firm = item.k === 'cushion' && (f.k === 'fat' || f.k === 'pair' || f.k === 'boss'); f.nerve -= d; const was = f.state === 'stun' ? f.was : f.state;
      if (f.nerve <= 0) { this.say({ e: 'flee', foe: f, item, n: Math.round(d) }); f.state = 'flee'; f.load = 0; } else { if (!firm) { const p = K.push * (job.has('farewell') ? 2.2 : 1); f.x = was === 'out' ? Math.min(PILE, f.x + p) : Math.max(0, f.x - p); f.t = Math.max(f.state === 'stun' ? f.t : 0, K.stun + (job.has('scare') && !f.hurt ? 1.8 : 0)); f.was = was; f.state = 'stun'; } this.say({ e: 'hit', foe: f, item, n: Math.round(d) }); } f.hurt = true; }
    if (item.k !== 'cushion') item.left--; item.x = this.free(item, f.x + (this.x < f.x ? -0.35 : 0.35)); if (item.left <= 0) { item.at = 'gone'; const cost = job.cost(item.k); job.broken.push({ k: item.k, cost }); this.say({ e: 'break', item, foe: f, n: cost }); if (job.rest < 0) this.over(); } else { item.at = 'floor'; this.say({ e: item.left === 1 ? 'red' : 'land', item, foe: f }); }
  }
  private over(): void { if (this.done) return; this.done = true; this.say({ e: 'over' }); }
  tick(dt: number, move: number): void {
    if (this.done) return; this.t += dt; const { job } = this; if (this.queue.length && (this.due -= dt) <= 0) { const k = this.queue.shift()!, full = ROGUES[k].nerve * job.house.k; const f: Foe = { id: this.ids++, k, x: 0, nerve: full, full, state: 'in', was: 'in', t: 0, load: 0, hurt: false, lane: this.ids % 3 }; this.foes.push(f); this.due = 3.4 - 0.06 * job.n; this.say({ e: 'come', foe: f }); }
    const a = this.act; if (a) { a.t += dt; if (a.t >= a.T) { if (a.what === 'grab') { this.hold = a.item; this.act = null; this.say({ e: 'grab', item: a.item }); } else if (a.what === 'wind') { const f = a.foe && a.foe.state !== 'flee' && a.foe.state !== 'gone' && Math.abs(a.foe.x - this.x) < RANGE + 1 ? a.foe : this.target(); if (!f) { this.act = null; } else { this.hold = null; a.item.at = 'air'; this.air.push({ item: a.item, foe: f, t: 0, from: this.x }); this.act = { what: 'after', t: 0, T: job.sec(a.item.k) * 0.2, item: a.item, foe: null }; this.say({ e: 'throw', item: a.item, foe: f }); } } else this.act = null; } }
    if (Math.abs(move) > 0.15 && !(a && a.what !== 'after')) { this.dir = move > 0 ? 1 : -1; this.x = Math.min(7.8, Math.max(0.3, this.x + Math.max(-1, Math.min(1, move)) * this.speed * dt)); if (!this.near().length) this.cycle = 0; }
    for (const q of this.air) { q.t += dt; if (q.t >= 0.24) { this.strike(q.item, q.foe); if (this.done) return; } } this.air = this.air.filter((q) => q.t < 0.24);
    for (const f of this.foes) { const v = ROGUES[f.k].v; if (f.state === 'stun') { if ((f.t -= dt) <= 0) f.state = f.was; } else if (f.state === 'in') { f.x += v * dt; if (f.x >= PILE) { f.x = PILE; f.state = 'take'; f.t = 0.5; } } else if (f.state === 'take') { if ((f.t -= dt) <= 0) { f.state = 'out'; f.load = ROGUES[f.k].take; this.say({ e: 'take', foe: f }); } } else if (f.state === 'out') { f.x -= v * dt; if (f.x <= 0) { f.state = 'gone'; const c = f.load * goods(job.n); job.lost += c; job.stolen += f.load; this.say({ e: 'lost', foe: f, n: c }); if (job.rest < 0) { this.over(); return; } } } else if (f.state === 'flee') { f.x -= 4.2 * dt; if (f.x < -1) { f.state = 'gone'; this.say({ e: 'out', foe: f }); } } }
    if (!this.queue.length && this.foes.every((f) => f.state === 'gone' || f.state === 'flee')) { this.done = true; job.rooms++; this.say({ e: 'clear' }); }
  }
}
