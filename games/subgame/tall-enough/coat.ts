// The rules without a picture: three children in one coat walk past everything an amusement park can put in their way. Lengths
// in metres, times in seconds. check.mjs lets stand-ins walk all fifteen places.

export type Mark = 'ruler' | 'ticket' | 'sill' | 'spin' | 'wind' | 'guard' | 'low' | 'beam';
const SIGN: Record<string, Mark> = { 量: 'ruler', 票: 'ticket', 坎: 'sill', 转: 'spin', 风: 'wind', 看: 'guard', 低: 'low', 中: 'beam' };
export interface Thing { k: Mark; x: number }
export interface Place { things: Thing[]; long: number; harsh: number }
/** The table of the plan: metres between things, and how much harsher swaying and suspicion are here. */
const TABLE: [string, number][] = [
  ['5 量 7 票 4 量 6 票 5 量 4 票 7 量 4 票 6 量 5', 2.35], ['5 转 5 坎 6 看 6 坎 5 转 4 量 4 坎 5 看 7 转 7 量 4', 1.4], ['5 低 4 票 7 量 4 票 6 低 6 票 5 量 4 票 5 量 7 低 5 票 4', 2.95],
  ['5 看 5 量 4 坎 6 看 6 看 5 坎 6 票 5 看 6 坎 6 坎 4 票 4', 1.45], ['5 看 5 坎 6 看 4 量 6 票 7 坎 4 坎 7 坎 5 量 5 看 6 票 6 坎 7', 1.7], ['5 低 6 量 6 低 7 看 7 量 5 中 4 低 5 中 5 看 6 中 7 低 7 中 6 低 6', 2.1],
  ['5 风 5 量 7 风 5 坎 7 量 6 风 4 坎 6 看 4 看 6 量 6 风 5 看 6 看 6', 1.55], ['5 中 5 看 6 低 4 中 7 低 4 看 4 看 4 中 4 看 6 看 5 低 4 看 4 中 4 看 5', 1.5], ['5 转 6 票 6 看 6 票 7 转 6 看 6 量 4 转 6 看 7 量 6 票 4 转 7 票 5 看 6', 1.7],
  ['5 中 4 看 5 中 6 票 4 坎 5 坎 6 票 6 看 4 中 7 坎 4 看 6 坎 5 中 7 看 6 中 7', 1.8], ['5 票 4 坎 4 看 7 坎 4 量 4 票 7 看 4 票 5 看 4 坎 5 量 5 票 4 坎 7 看 7 看 5 坎 6', 1.7], ['5 中 7 看 4 低 7 看 7 低 4 中 7 看 5 坎 5 风 5 坎 5 低 7 票 5 看 4 风 5 看 5 看 7', 1.7],
  ['5 看 5 转 6 票 7 转 5 票 5 量 4 看 4 看 4 票 4 转 5 票 4 看 5 看 7 转 5 量 6 票 5 看 4', 1.95], ['5 看 6 票 4 量 4 低 5 中 6 低 4 票 7 看 5 中 6 看 7 低 4 看 5 看 7 票 7 看 5 中 6 看 6 低 7', 2], ['5 量 5 坎 5 风 4 看 4 转 6 低 6 量 7 看 7 风 5 转 7 风 6 票 7 转 6 低 6 坎 7 看 6 量 5 坎 6 风 5 坎 5', 2.2],
];
export const PLACES: Place[] = TABLE.map(([row, harsh]) => { const things: Thing[] = []; let x = 0; for (const w of row.split(' ')) { if (SIGN[w]) things.push({ k: SIGN[w], x }); else x += Number(w); } return { things, long: x, harsh }; });
/** Seconds until the last ride of the evening leaves, place by place. */
export const BELL = [90, 72, 95, 62, 74, 98, 76, 80, 80, 90, 74, 92, 84, 104, 124];
export type Up = 'buttons' | 'soles' | 'hat';
export type Kit = Record<Up, number>;
export const PRICE: Record<Up, number[]> = { buttons: [40, 80, 130, 190], soles: [35, 70, 110, 160], hat: [40, 85, 140, 200] };
/** Who is the legs: Bean, Bo or Minnie. */
export type Order = 0 | 1 | 2;
const LEGS = [{ go: 1, sway: 1, eye: 1 }, { go: 1.16, sway: 1.3, eye: 1 }, { go: 0.9, sway: 0.78, eye: 1.25 }];
export const TALL = [0, 0.9, 1.18, 1.5], SPEED = [0, 4.2, 3.1, 2.2], WALK = [0, 0, 12, 30], SILL = [0, 3, 14, 30], TURN = [0, 0, 6.5, 13], UP = 1.1, DOWN = 0.4, ROUND = 4.5, WATCH = 2.5, REACH = 8, HALF = 3, CAVE = 1, WALL = 2.5, BEAM = 0.5, LIVES = 3;
export const pay = (place: number, clean: boolean, won: boolean): number => Math.round((30 + 9 * place + (won && clean ? 10 : 0)) * (won ? 1 : 0.35));
export interface Hand { go: number; /** Pressed in this step. */ up?: boolean; down?: boolean; /** The second player: against the lean or with it; undefined without one. */ lean?: number }
export type News = 'up' | 'down' | 'busy' | 'sill' | 'fall' | 'risen' | 'measured' | 'ticket' | 'reach' | 'turning' | 'look' | 'away' | 'blocked' | 'won' | 'out' | 'button';

export class Walk {
  news: News[] = []; x = 0; n = 1; /** Climbing or getting down, and how long still. */ act: '' | 'up' | 'down' = ''; left = 0; sway = 0; /** Which way it leans, -1 to 1. */ tilt = 0; phase = 0; doubt = 0; worst = 0; falls = 0; down = 0; t = 0; over: '' | 'won' | 'out' = ''; /** Why it ended badly. */ why: '' | 'late' | 'doubt' | 'falls' = ''; v = 0; hold = 0; next = 0; seen = false; private loose = false;
  readonly place: Place; readonly nr: number; readonly kit: Kit; readonly order: Order;
  constructor(nr: number, kit: Kit, order: Order = 0) { this.nr = nr; this.place = PLACES[nr]; this.kit = kit; this.order = order; }
  get rest(): number { return Math.max(0, BELL[this.nr] - this.t); }
  /** The gate that still has to be passed: a ruler or a ticket window. */
  get gate(): Thing | undefined { return this.place.things.filter((g) => g.k === 'ruler' || g.k === 'ticket')[this.next]; }
  /** All guards keep the same time: two seconds away, two and a half looking. */
  get watching(): boolean { return this.t % ROUND >= ROUND - WATCH; }
  /** Seconds until they look, or until they look away. */
  get wait(): number { const u = this.t % ROUND; return u < ROUND - WATCH ? ROUND - WATCH - u : ROUND - u; }
  near(k: Mark, half: number): Thing | undefined { return this.place.things.find((g) => g.k === k && Math.abs(g.x - this.x) < half); }
  get guard(): Thing | undefined { return this.near('guard', REACH); }
  /** One child behind the low wall of a cave cannot be seen. */
  get hidden(): boolean { return this.n === 1 && !!this.near('low', WALL); }
  get speed(): number { return SPEED[this.n] * (1 + 0.09 * this.kit.soles) * LEGS[this.order].go; }
  /** What one second of full walking adds to the swaying here. */
  get walk(): number { return (WALK[this.n] * this.place.harsh * LEGS[this.order].sway) / (1 + 0.1 * this.kit.buttons); }
  get still(): number { return (TURN[this.n] * this.place.harsh * (this.near('spin', HALF) || this.near('wind', HALF) ? 1 : 0)); }
  sill(): number { return (SILL[this.n] * this.place.harsh * LEGS[this.order].sway) / (1 + 0.1 * this.kit.buttons); }
  /** How fast suspicion would grow right now if he looked. */
  get odd(): number { if (this.act || this.hidden || this.down > 0) return 0; const m = (this.place.harsh * LEGS[this.order].eye) / (1 + 0.1 * this.kit.hat); return (this.n < 3 ? 38 : this.sway > 45 ? (this.sway - 45) * 0.9 : 0) * m; }
  private add(d: number): void { this.sway = Math.max(0, this.sway + d); }
  step(dt: number, h: Hand): void {
    this.news = []; if (this.over) return; const was = this.watching; this.t += dt; if (this.watching !== was) this.news.push(this.watching ? 'look' : 'away');
    if (this.down > 0) { this.down -= dt; this.v = 0; if (this.down <= 0) { this.down = 0; this.news.push('risen'); } this.eyes(dt); return; }
    if (this.act) { this.left -= dt; if (this.left <= 0) { this.n += this.act === 'up' ? 1 : -1; this.act = ''; this.left = 0; } }
    else if (h.up && this.n < 3) { if (this.near('low', CAVE + 0.3) || (this.n === 2 && this.near('beam', BEAM + 0.3))) this.news.push('busy'); else { this.act = 'up'; this.left = UP; this.news.push('up'); } }
    else if (h.down && this.n > 1) { this.act = 'down'; this.left = DOWN; this.news.push('down'); }
    const go = this.act ? 0 : Math.max(-1, Math.min(1, Math.abs(h.go) < 0.1 ? 0 : h.go)); let to = this.x + go * this.speed * dt; this.v = go * this.speed;
    const stop = (at: number): void => { if (go > 0 && this.x <= at && to > at) { to = at; if (this.v) this.news.push('blocked'); this.v = 0; } }, back = (at: number): void => { if (go < 0 && this.x >= at && to < at) { to = at; this.v = 0; } }; const g = this.gate; if (g) stop(g.x);
    for (const q of this.place.things) { if (q.k === 'low' && this.n > 1) { stop(q.x - CAVE - 0.25); back(q.x + CAVE + 0.25); } if (q.k === 'beam' && this.n > 2) { stop(q.x - BEAM - 0.25); back(q.x + BEAM + 0.25); } if (q.k === 'sill' && (this.x - q.x) * (to - q.x) <= 0 && to !== this.x && this.x !== q.x) { this.add(this.sill()); this.news.push('sill'); } }
    this.x = Math.max(0, to); const calm = !this.v;
    this.add((this.walk * go * go * (this.v ? 1 : 0) + this.still - 14 - (calm ? 40 : 0)) * dt); this.phase += dt * 2.3; this.tilt = Math.sin(this.phase); if (h.lean !== undefined && Math.abs(h.lean) > 0.25 && this.sway > 4) this.add((Math.sign(h.lean) === -Math.sign(this.tilt) ? -15 : 15) * dt);
    if (this.sway > 80 && !this.loose) { this.loose = true; this.news.push('button'); } if (this.sway < 60) this.loose = false;
    // Measured at the ruler, or an arm stretched out to the window.
    if (g && this.n === 3 && !this.act && this.x > g.x - 0.6) { if (g.k === 'ruler') { if (this.sway <= 18) this.hold += dt / 2; else this.hold = Math.max(0, this.hold - dt); } else { if (!this.hold) { this.add(6); this.news.push('reach'); } this.hold += dt / 1.5; } if (this.hold >= 1) { this.hold = 0; this.next++; this.news.push(g.k === 'ruler' ? 'measured' : 'ticket'); } } else if (this.hold && g) this.hold = Math.max(0, this.hold - dt * 2);
    if (this.sway >= 100) { this.sway = 0; this.falls++; this.n = 1; this.act = ''; this.hold = 0; this.news.push('fall'); if (this.watching && this.guard) this.doubt += (30 * this.place.harsh) / (1 + 0.1 * this.kit.hat); if (this.falls > LIVES) { this.why = 'falls'; this.end('out'); return; } this.down = 2.2; }
    this.eyes(dt); if (!this.over && this.x >= this.place.long) this.end('won'); if (!this.over && this.rest <= 0) { this.why = 'late'; this.end('out'); }
  }
  private eyes(dt: number): void { this.seen = this.watching && !!this.guard && this.odd > 0; if (this.watching && this.guard) this.doubt += this.odd * dt; else this.doubt = Math.max(0, this.doubt - 4 * dt); this.worst = Math.max(this.worst, this.doubt); if (this.doubt >= 100) { this.why = 'doubt'; this.end('out'); } }
  private end(o: 'won' | 'out'): void { if (this.over) return; this.over = o; this.news.push(o); }
  /** A seal: never fallen apart, and never much doubt. */
  get seal(): boolean { return this.over === 'won' && !this.falls && this.worst < 40; }
}
