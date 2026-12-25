// Nine Trays High, the rules of a ride: the road, the stack that leans, the others on the road. No pictures.
// Metres and seconds; the lean is one angle in degrees, right is positive.

export interface Piece { len: number; curve: number; slope: number; half: number }
export type Mark = { kind: 'kerb' | 'plank' | 'guest' | 'bar' | 'crowd' | 'tub' | 'cat' | 'cart' | 'puddle'; s: number; x: number; end?: number };
export type Sky = 'day' | 'dusk' | 'night' | 'rain' | 'hill' | 'snow';
export type Load = 'trays' | 'soup' | 'pole';
export interface Route { id: string; len: number; need: number; pay: number; sky: Sky; side: string; load: Load; pieces: Piece[]; marks: Mark[]; rivals: number[]; fixed?: number; wet?: boolean; hard?: boolean }
export const HALF = 3, GO = 10, HEAVY = 0.03;
export function dice(seed: number): () => number { let s = (seed * 2654435761) >>> 0 || 7; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

/** 'S60 R40/22 L50/30^5=15': straight, right, left; after / the bend in 1/1000, after ^ the slope in percent, after = half the width in 1/10 m. */
function road(text: string): Piece[] { return text.split(' ').map((w) => { const m = /^([SRL])(\d+)(?:\/(\d+))?(?:\^(-?\d+))?(?:=(\d+))?$/.exec(w); if (!m) throw new Error('road ' + w); return { len: +m[2], curve: (m[1] === 'R' ? 1 : m[1] === 'L' ? -1 : 0) * +(m[3] ?? 0) / 1000, slope: +(m[4] ?? 0) / 100, half: m[5] ? +m[5] / 10 : HALF }; }); }
const mark = (kind: Mark['kind'], s: number, x = 0, end?: number): Mark => ({ kind: kind, s: s, x: x, end: end });
function route(id: string, need: number, pay: number, sky: Sky, side: string, text: string, marks: Mark[], rivals: number[], more: Partial<Route> = {}): Route { const pieces = road(text); return { id: id, len: pieces.reduce((n, p) => n + p.len, 0), need: need, pay: pay, sky: sky, side: side, load: 'trays', pieces: pieces, marks: marks, rivals: rivals, ...more }; }
const G = 'guest', K = 'kerb';
export const ROUTES: Route[] = [
  route('cobbler', 28, 9, 'day', 'town', 'S90 R70/14 S80 L80/17 S90 R60/20 S70 L60/16 S100', [mark('tub', 330, 1.4), mark('tub', 520, -1.2)], [], { fixed: 4 }),
  route('bath', 32, 10, 'day', 'town', 'S70 L60/20 S70 R70/20 S50 L50/26 S80 R60/18 S70 L50/22 S130', [mark(K, 200), mark(K, 470), mark('cat', 290, 0.6), mark('tub', 600, -1.3)], [0]),
  route('sketcher', 38, 11, 'day', 'river', 'S80 R70/18 S60 L70/22 S60 S70=16 R60/24 S60 L60/26=16 S70 R60/20 S100', [mark(G, 210, 3.6), mark(K, 250), mark(G, 480, -3.6), mark('tub', 610, 1.2), mark('cat', 690, -1)], [2, 0]),
  route('school', 34, 12, 'dusk', 'town', 'S70 L60/22 S50^4 R70/20^6 S60^6 L60/24^4 S60 R50/28 S80 L60/22 S70^5 R60/20 S130', [mark(G, 260, 3.6), mark(K, 450), mark('cart', 560, -1.4), mark(G, 700, -3.6), mark('tub', 760, 1.2)], [0, 2]),
  route('inn', 38, 13, 'dusk', 'pine', 'S70 R60/22 S50^5 L60/24 S80^-5 R70/26^-6 S50^-5 L70/28^-6 S60^-4 R50/30 S80 L60/24 S160', [mark(G, 150, -3.6), mark(K, 330), mark(K, 500), mark('cat', 420, 0.4), mark('cart', 690, 1.4), mark(G, 720, 3.6)], [1, 0, 2]),
  route('press', 38, 14, 'night', 'town', 'S60 L60/26 S60 R50/32 S60 L60/28 S50 R60/30 S70 L50/34 S70 R60/26 S60 L50/28 S120', [mark(K, 160), mark('cat', 260, -0.8), mark('tub', 390, 1.3), mark(G, 440, 3.6), mark(K, 560), mark('cart', 640, -1.3)], [0, 1, 2]),
  route('tofu', 42, 15, 'day', 'town', 'S60 R60/28 S50 L50/32 S70 R70/26 S50=16 L50/30=16 S60 R60/32 S70 L60/28 S60 R50/30 S130', [mark(G, 180, -3.6), mark('cart', 250, 1.3), mark(K, 330), mark('tub', 500, -1.2), mark(G, 610, 3.6), mark(K, 690)], [0, 3, 4]),
  route('drums', 38, 16, 'night', 'fest', 'S70 L60/26 S80 R60/28 S70 L60/30 S70=16 R60/28 S60 L60/26 S70 R50/30 S130', [mark('crowd', 170), mark(G, 320, 3.6), mark('crowd', 400), mark(K, 520), mark('crowd', 640), mark(G, 700, -3.6)], [3, 0, 4, 1]),
  route('soup', 44, 16, 'day', 'river', 'S70 R60/24 S60 L60/28 S60 R60/30 S70 L60/26 S60 R60/28 S70 L60/30 S130', [mark(K, 200), mark('tub', 340, 1.2), mark('puddle', 460, -1), mark(K, 580), mark('cat', 660, 0.8)], [1, 0], { load: 'soup' }),
  route('bridge', 46, 17, 'dusk', 'river', 'S70 L60/28 S50 S130=22 R60/30 S60 L60/32 S60 S110=22 R60/30 S60 L50/28 S120', [mark('plank', 180, 0, 310), mark(G, 400, 3.6), mark(K, 470), mark('plank', 550, 0, 660), mark('cart', 720, -1.3)], [2, 3, 4]),
  route('rails', 46, 18, 'night', 'rail', 'S70 R60/28 S70 L60/32 S60 R60/30 S80 L60/34 S60 R60/30 S70 L60/32 S60 R50/30 S100', [mark('bar', 190), mark(G, 330, -3.6), mark('tub', 420, 1.2), mark('bar', 560), mark(K, 660), mark('cat', 740, -0.7)], [0, 4, 1, 3]),
  route('tea', 46, 18.5, 'rain', 'town', 'S70 L60/28 S60 R60/32 S60 L60/30 S60 R70/28 S60 L60/34 S60 R60/30 S60 L50/28 S90', [mark('puddle', 160, 0.8), mark(K, 280), mark(G, 340, 3.6), mark('puddle', 430, -1), mark('puddle', 610, 0.6), mark(K, 680), mark('cart', 740, 1.3)], [2, 4, 0], { wet: true }),
  route('both', 50, 19, 'day', 'town', 'S70 R60/28 S60 L60/30 S60 R60/32 S70 L70/28 S60 R60/32 S60 L60/30 S60 R60/28 S110', [mark(G, 200, 3.6), mark(K, 300), mark('tub', 440, -1.2), mark(G, 520, -3.6), mark(K, 640), mark('cart', 760, 1.3)], [3, 1, 4], { load: 'pole' }),
  route('stage', 46, 20, 'night', 'fest', 'S60 L60/30 S60=16 R50/34=16 S60 L60/32 S60=16 R60/30 S60 L60/34=16 S60 R60/32 S70 L60/30 S50 R50/30 S130', [mark('crowd', 300), mark(G, 380, 3.6), mark(K, 470), mark('crowd', 600), mark('tub', 700, 1.1), mark(K, 780)], [0, 3, 1, 4]),
  route('temple', 36, 21, 'hill', 'pine', 'S60 R60/30^4 L60/34^4 S40 R60/36 S50^-4 L60/34^-5 R60/32^-4 S50 L60/36 S40 R60/34 L60/36 S50 R60/32 L60/34 S50 R60/30 S120', [mark(K, 200), mark('cat', 300, 0.5), mark(K, 440), mark('cart', 560, -1.2), mark(G, 640, 3.6), mark(K, 800)], [4, 2], { fixed: 9 }),
  route('eve', 52, 22.5, 'snow', 'town', 'S60 L60/30 S60 R60/32 S60 L60/34 S70=16 R60/32 S60 L60/32 S60 R60/34 S60 L60/30 S110', [mark(K, 170), mark('crowd', 250), mark('tub', 360, 1.1), mark('plank', 420, 0, 490), mark('puddle', 600, -0.8), mark(K, 700)], [4, 3, 0]),
];
export const PRICES = [220, 300, 380, 460, 560, 680, 800, 940, 1080, 1240, 1400, 1560, 1760, 2000, 2360, 2800];
/** What is ridden: frame, shoulder pad, thin trays, tyres, four steps each. */
export type Kit = [number, number, number, number];
export type Tray = 0 | 1 | 2;
export interface Rival { who: number; s: number; x: number; v: number; aim: number; yield: number; pace: number; given: boolean; brake: number }
/** How the others ride: pace in m/s, trays on the shoulder. */
export const OTHERS = [{ pace: 8.9, trays: 3 }, { pace: 8.2, trays: 0 }, { pace: 7.7, trays: 2 }, { pace: 8.3, trays: 2 }, { pace: 8.55, trays: 9 }];
export interface Input { steer: number; brake: boolean; lean: number; hand: boolean }
export type News = { kind: 'drop' | 'kerb' | 'plank' | 'bump' | 'guest' | 'given' | 'soft' | 'block' | 'spill' | 'arrive' | 'over'; x?: number; n?: number; who?: number };
/** A tray that falls has to be paid for: so much of a tray of noodles. */
export const FINE = 0.4;
/** Found by check.mjs: with the first bicycle seven trays pay best, with everything bought nine. */
export const T = { bend: 10, wind: 8, push: 50, fall: 1.7, base: -0.1, per: 0.22 };

export class Ride {
  readonly r: Route; readonly kit: Kit; readonly tray: Tray; readonly duo: boolean; readonly start: number;
  n: number; sides: [number, number]; soup = 1; s = 0; x = 0; v = 0; th = 0; om = 0; t = 0; slow = 0; done = false; sold = 0; news: News[] = []; lost: { s: number; why: string }[] = []; rivals: Rival[]; seen: boolean[];
  private ends: number[] = []; private was = 0; private r01: () => number; private wind = 0; private aimWind = 0; private why = ''; private whyT = 0; private planks = 0; private softSaid = false; private open: number; private blocked = 0;
  constructor(r: Route, n: number, kit: Kit = [0, 0, 0, 0], tray: Tray = 0, duo = false, seed = 1) {
    this.r = r; this.n = this.start = n; this.kit = kit; this.tray = tray; this.duo = duo; this.sides = [Math.ceil(n / 2), Math.floor(n / 2)]; this.r01 = dice(seed); this.seen = r.marks.map(() => false); let s = 0; for (const p of r.pieces) this.ends.push(s += p.len); this.open = this.r01() * 12;
    this.rivals = r.rivals.map((who, i) => ({ who: who, s: 5 + i * 4.5, x: (i % 2 ? 1 : -1) * 1.5, v: 0, aim: 0, yield: 0, pace: OTHERS[who].pace, given: false, brake: 4 + this.r01() * 6 }));
  }
  get free(): boolean { return this.n < 1; }
  piece(s: number): Piece { const i = this.ends.findIndex((e) => s < e); return this.r.pieces[i < 0 ? this.r.pieces.length - 1 : i]; }
  /** The bend a little smoothed, so that nothing snaps. */
  curve(s: number): number { return (this.piece(s - 6).curve + this.piece(s).curve + this.piece(s + 6).curve) / 3; }
  half(s: number): number { return Math.min(this.piece(s).half + 0.0, (this.piece(s - 5).half + this.piece(s + 5).half) / 2); }
  /** What a tray weighs, compared to a plain one. */
  get weight(): number { return (1 - 0.075 * this.kit[2]) * (this.tray === 1 ? 1.1 : 1); }
  /** How long the lever is: a tall stack leans faster and is pushed harder. */
  get lever(): number { return T.base + T.per * this.weight * Math.min(15, this.r.load === 'soup' ? 6 : this.n); }
  get limit(): number { return 30 - 1.9 * this.weight * Math.min(13, this.r.load === 'soup' ? 3 : this.n) + 1.75 * this.kit[1] + (this.duo ? 3 : 0) + (this.tray === 2 ? 3 : 0); }
  top(s = this.s): number { const sl = this.piece(s).slope, k = GO * (1 + 0.02 * this.kit[0]) * (1 - HEAVY * this.weight * this.n); return k * (sl > 0 ? 1 - sl * (2 + 0.6 * this.n) : 1 - sl * 4); }
  /** How long the noodles stay good; the monks know that nine trays take their time. */
  get good(): number { return this.r.len / (this.r.id === 'temple' ? 8 : 9); }
  heat(t = this.t): number { return clamp(1 - 0.03 * Math.max(0, t - this.good), 0.1, 1); }
  /** What is carried and sold so far, a whole hot tray counts ten. */
  get worth(): number { return 10 * Math.max(0, this.sold - FINE * (this.r.load === 'soup' ? 0 : this.lost.length) + this.n * (this.r.load === 'soup' ? this.soup : 1) * this.heat()); }
  /** Festival people: eight seconds a round, three of them there is a gap. */
  gap(i: number): boolean { return (this.t + i * 2.7) % 8 < 3; }
  gapAt(i: number): number { return i % 2 ? 1.1 : -1.1; }
  /** The gate at the rails: down for twelve seconds out of thirty; beside it runs a footpath that costs time. */
  shut(i: number): boolean { return (this.t + this.open + i * 11) % 30 < 12; }
  private kick(om: number, why: string): void { this.om += om * this.lever * (1 - 0.06 * this.kit[3]) * (this.r01() < 0.5 ? -1 : 1); this.why = why; this.whyT = 2; }
  private drop(why: string): void {
    const k = Math.min(this.n, this.tray === 2 ? 2 : 1); if (this.r.load === 'soup') { this.soup = Math.max(0.1, this.soup - 0.1); this.th *= 0.55; this.om *= 0.3; this.news.push({ kind: 'spill' }); this.lost.push({ s: this.s, why: why }); return; }
    for (let i = 0; i < k; i++) { this.n--; if (this.r.load === 'pole') { const side = this.th < 0 ? 0 : 1; this.sides[this.sides[side] ? side : 1 - side]--; } this.lost.push({ s: this.s, why: why }); } this.news.push({ kind: 'drop', x: Math.sign(this.th), n: k }); this.th *= 0.5; this.om = 0; this.slow = 0.35;
  }
  step(dt: number, q: Input): void {
    if (this.done) return; this.t += dt; const { r } = this, c = this.curve(this.s), h = this.half(this.s), near = r.len - this.s < 0; void near;
    // Riding
    const out = Math.abs(this.x) > h, top = this.top() * (out ? 0.55 : 1) * (this.slow > 0 ? 0.7 : 1); this.slow -= dt; if (q.brake) this.v = Math.max(0, this.v - 6.5 * dt); else if (this.v < top) this.v = Math.min(top, this.v + 3 * dt); else this.v = Math.max(top, this.v - 4 * dt);
    const steer = clamp(q.steer, -1, 1); this.x += (steer * 3.4 * Math.min(1, this.v / 5) - c * this.v * this.v * 0.36) * dt; this.x = clamp(this.x, -h - 1.3, h + 1.3); const from = this.s; this.s += this.v * dt;
    // The stack: it falls the faster the more it leans; bends, steering, wind and bumps push it, the shoulder pushes back.
    this.aimWind = this.r01() < dt * 1.6 ? (this.r01() * 2 - 1) : this.aimWind; this.wind += (this.aimWind - this.wind) * dt * 3; const wet = r.wet && this.tray !== 1 ? 1.3 : 1, f = this.v / 9;
    if (this.n > 0 && this.v > 0.3) {
      const g = this.lever, a = T.fall * g * (q.brake ? (this.piece(this.s).slope < 0 ? 2.6 : 1.9) : 1) * this.th - 0.9 * this.om - T.bend * g * c * this.v * this.v * wet - (steer - this.was) / dt * 1.6 * g * f + this.wind * T.wind * g * f * wet + T.push * (1 + 0.04 * this.kit[1]) * clamp(q.lean, -1, 1) + (out ? (this.r01() - 0.5) * 60 : 0) + (r.load === 'pole' ? (Math.abs(this.sides[0] - this.sides[1]) > 1 ? (this.sides[1] - this.sides[0]) * 3 : 0) : 0);
      this.om += a * dt; this.th += this.om * dt; this.whyT -= dt; if (Math.abs(c) > 0.012 && this.whyT < 0) this.why = 'bend'; else if (this.whyT < 0) this.why = q.brake ? 'brake' : 'wind'; if (q.brake && this.whyT < 1) this.why = 'brake';
      if (Math.abs(this.th) > this.limit) this.drop(this.why);
    } else { this.th *= 1 - Math.min(1, dt * 4); this.om = 0; }
    this.was = steer; if (this.t > this.good && !this.softSaid && this.n) { this.softSaid = true; this.news.push({ kind: 'soft' }); }
    // What lies on the road
    r.marks.forEach((m, i) => {
      if (m.kind === 'plank') { if (this.s > m.s && this.s < (m.end ?? 0)) { const k = Math.floor((this.s - m.s) / 3.2); if (k !== this.planks) { this.planks = k; this.om += (k % 2 ? 5.5 : -5.5) * this.lever * Math.max(0.2, f) * (1 - 0.06 * this.kit[3]) * wet; this.why = 'plank'; this.whyT = 1.5; this.news.push({ kind: 'plank' }); } } return; }
      if (m.kind === 'bar') { if (this.s >= m.s && from < m.s && this.shut(i) && Math.abs(this.x) < this.half(m.s) + 0.4) { this.s = from; this.v = 0; this.news.push({ kind: 'block' }); } return; }
      if (this.seen[i] || from > m.s || this.s < m.s) return; this.seen[i] = true;
      if (m.kind === 'kerb') { this.kick(13 * f, 'kerb'); this.news.push({ kind: 'kerb' }); }
      else if (m.kind === 'crowd') { if (!(this.gap(i) && Math.abs(this.x - this.gapAt(i)) < 1.25)) { this.v *= 0.25; this.slow = 1.1; this.kick(11, 'crowd'); this.news.push({ kind: 'bump', who: 9 }); } }
      else if (m.kind === 'puddle') { if (Math.abs(this.x - m.x) < 1) { this.kick(12 * f, 'puddle'); this.news.push({ kind: 'bump', who: 2 }); } }
      else if (m.kind !== 'guest' && Math.abs(this.x - m.x) < (m.kind === 'cart' ? 1.05 : 0.72)) { this.v *= 0.45; this.slow = 0.5; this.kick(13, m.kind); this.news.push({ kind: 'bump', who: m.kind === 'cat' ? 1 : 0 }); }
    });
    if (q.hand) this.give(); this.others(dt);
    if (this.s >= r.len) { this.done = true; if (this.v > 6.2 && this.n) { this.lost.push({ s: this.s, why: 'over' }); this.n--; this.news.push({ kind: 'over' }); } this.news.push({ kind: 'arrive' }); }
  }
  /** The child at the roadside who may be served now, or the rival who may be handed a tray. */
  taker(): { guest: number } | { rival: Rival } | null {
    if (this.n < 1 || this.r.load === 'soup') return null; const i = this.r.marks.findIndex((m, j) => m.kind === 'guest' && !this.seen[j] && m.s - this.s < 13 && m.s - this.s > -0.5 && Math.sign(m.x) * this.x > -1.4 && this.n > 2); if (i >= 0) return { guest: i };
    const o = this.rivals.find((q) => !q.given && q.yield <= 0 && q.s - this.s > -0.8 && q.s - this.s < 4.2 && Math.abs(q.x - this.x) < 2.2 && this.t > 5); return o ? { rival: o } : null;
  }
  private take(k: number): void { this.n -= k; if (this.r.load === 'pole') for (let i = 0; i < k; i++) this.sides[this.sides[0] >= this.sides[1] ? 0 : 1]--; }
  give(): boolean { const w = this.taker(); if (!w) return false; if ('guest' in w) { this.seen[w.guest] = true; this.sold += 2 * 0.7 * this.heat(); this.take(2); this.news.push({ kind: 'guest', x: Math.sign(this.r.marks[w.guest].x) }); } else { w.rival.given = true; w.rival.yield = 2.6; this.take(1); this.news.push({ kind: 'given', who: w.rival.who }); } return true; }
  private others(dt: number): void {
    for (const o of this.rivals) {
      const h = this.half(o.s), ahead = this.r.marks.find((m) => m.kind !== 'guest' && m.kind !== 'kerb' && m.kind !== 'plank' && m.s > o.s && m.s - o.s < 14); o.brake -= dt; const sharp = o.who === 0 && o.brake < 0; if (o.brake < -0.8) o.brake = 5 + this.r01() * 6; let want = o.pace * (1 - Math.abs(this.curve(o.s)) * 4) * (sharp ? 0.45 : 1); if (o.yield > 0) { o.yield -= dt; want = Math.min(want, this.v * 0.55 + 1); }
      if (ahead?.kind === 'crowd') want = Math.min(want, 5); o.v += clamp(want - o.v, -6 * dt, 3 * dt); if (this.r01() < dt * 0.35) o.aim = (this.r01() * 2 - 1) * (h - 0.9); const bend = this.curve(o.s + 10); if (o.who !== 1 && Math.abs(bend) > 0.018) o.aim = Math.sign(bend) * (h - 0.9); if (ahead && ahead.kind !== 'crowd' && ahead.kind !== 'bar' && Math.abs(o.aim - ahead.x) < 1.3) o.aim = ahead.x > 0 ? -1.2 : 1.2; if (o.yield > 0) o.aim = o.x > 0 ? h + 0.7 : -h - 0.7; if (o.who === 1 && o.yield <= 0) o.aim = 0.3; o.x += clamp(clamp(o.aim, -h - 0.7, h + 0.7) - o.x, -1.7 * dt, 1.7 * dt); o.s += o.v * dt;
      // Nobody rides through anybody: whoever is behind waits. The stack is never pushed.
      const d = o.s - this.s; if (d > 0 && d < 1.7 && Math.abs(o.x - this.x) < 0.75) { this.v = Math.min(this.v, Math.max(1.5, o.v * 0.92)); this.blocked += dt; } else if (d <= 0 && d > -1.7 && Math.abs(o.x - this.x) < 0.75) o.v = Math.min(o.v, this.v * 0.9);
    }
    for (let i = 0; i < this.rivals.length; i++) for (let j = 0; j < this.rivals.length; j++) { const a = this.rivals[i], b = this.rivals[j]; if (i !== j && b.s - a.s > 0 && b.s - a.s < 1.8 && Math.abs(a.x - b.x) < 0.8) a.v = Math.min(a.v, b.v * 0.95); }
  }
  /** Place among all who are on the way. */
  place(): number { return 1 + this.rivals.filter((o) => o.s > this.s).length; }
}
/** The rider of check.mjs: sees late, brakes by `care`, spreads trays among the children if `share`. */
export function robot(ride: Ride, skill: { late: number; miss: number }, care: number, share: boolean, seed: number): number {
  const r = dice(seed), dt = 1 / 30, past: [number, number][] = [], late = Math.round(skill.late / dt); let lean = 0, hold = 0;
  while (!ride.done && ride.t < 400) {
    past.push([ride.th, ride.om]); const [th, om] = past[Math.max(0, past.length - 1 - late)], e = th + om * 0.32; hold -= dt; if (hold <= 0) { lean = Math.abs(e) > 2.6 ? -Math.sign(e) : 0; if (r() < skill.miss) lean = 0; hold = 0.07 + r() * 0.07; }
    let bend = 0; for (const d of [4, 10, 16]) bend = Math.max(bend, Math.abs(ride.curve(ride.s + d))); const want = ride.top() * (1 - care * Math.min(1, bend / 0.036) * 0.55); let aim = 0; const m = ride.r.marks.find((q, i) => q.s > ride.s && q.s - ride.s < 16 && !ride.seen[i] && q.kind !== 'kerb' && q.kind !== 'plank'), i = m ? ride.r.marks.indexOf(m) : -1; let brake = ride.v > want + 0.4;
    if (m) { if (m.kind === 'crowd') { aim = ride.gapAt(i); const eta = (m.s - ride.s) / Math.max(1, ride.v), ph = (ride.t + eta + i * 2.7) % 8; if (ph > 2.7 && m.s - ride.s < 13 && ride.v > 2) brake = true; } else if (m.kind === 'bar') { if (ride.shut(i) && m.s - ride.s < 9) { aim = ride.half(m.s) + 1; } } else if (m.kind === 'guest') aim = share ? Math.sign(m.x) * 1.2 : ride.x; else aim = m.x > 0 ? m.x - 2 : m.x + 2; }
    const o = ride.rivals.find((q) => q.s > ride.s && q.s - ride.s < 7 && Math.abs(q.x - ride.x) < 1.2); if (o && !m) aim = o.x > 0 ? o.x - 1.7 : o.x + 1.7; const w = ride.taker(), hand = !!w && ('guest' in w ? share : false); if (ride.r.len - ride.s < 9 && ride.v > 5) brake = true;
    const steer = clamp((aim - ride.x) * 0.9 + ride.curve(ride.s) * ride.v * ride.v * 0.36 / 3.4, -1, 1); ride.step(dt, { steer: Math.round(steer * 4) / 4, brake: brake, lean: lean, hand: hand }); ride.news = [];
  }
  return ride.worth;
}
