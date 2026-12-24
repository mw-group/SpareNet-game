// The rules without a picture: a spark sits on things that burn away under it, glows while it waits, leaps, and loses heat to the rain.
// Metres and seconds. A place runs from x = 0 to its lamp; nothing lies further than 2.6 m from the middle line.
export type Fuel = 'paper' | 'match' | 'hay' | 'chips' | 'cloth' | 'cone' | 'damp' | 'resin' | 'candle' | 'coal';
/** Seconds it burns and how bright: brightness is warmth and reach. */
export const FUELS: Record<Fuel, { burn: number; light: number }> = {
  paper: { burn: 2, light: 1.4 }, match: { burn: 2.5, light: 1.1 }, hay: { burn: 3.5, light: 1.2 }, chips: { burn: 4.5, light: 1.1 }, cloth: { burn: 5, light: 0.95 },
  cone: { burn: 6, light: 1 }, damp: { burn: 7, light: 0.55 }, resin: { burn: 8, light: 1.45 }, candle: { burn: 12, light: 0.75 }, coal: { burn: 16, light: 0.6 },
};
export const SPEED = 6, WARM = 1.5, SNAP = 0.5, GLOW = 1.2, GRACE = 0.12, RIPPLE = 0.6, HIT = 3.5, HIT_LANDING = 2.5, NEAR_MISS = 2, ROLL = 4.5, HEAT = 10, KEEP = 4;
export interface Place { long: number; fuels: Fuel[]; dry: number; drip: number; rain: number }
export const PLACES: Place[] = [
  { long: 32, fuels: ['cone', 'chips'], dry: 0.6, drip: 0, rain: 1.1 }, { long: 34, fuels: ['hay', 'cone', 'chips'], dry: 0.5, drip: 0, rain: 1.5 }, { long: 36, fuels: ['hay', 'cloth', 'cone'], dry: 0.4, drip: 0, rain: 2 },
  { long: 39, fuels: ['cone', 'chips', 'cloth'], dry: 0.6, drip: 0.15, rain: 3.0 }, { long: 41, fuels: ['chips', 'hay', 'paper'], dry: 0.8, drip: 0.16, rain: 4.6 }, { long: 43, fuels: ['paper', 'cone', 'candle'], dry: 0.4, drip: 0.18, rain: 2.5 },
  { long: 45, fuels: ['candle', 'paper', 'damp'], dry: 0.3, drip: 0.2, rain: 2.6 }, { long: 47, fuels: ['cone', 'resin', 'hay'], dry: 0.3, drip: 0.21, rain: 3.1 }, { long: 50, fuels: ['cone', 'damp', 'resin'], dry: 0.3, drip: 0.23, rain: 3.3 },
  { long: 52, fuels: ['damp', 'cloth', 'resin'], dry: 0.1, drip: 0.24, rain: 3.3 }, { long: 54, fuels: ['cloth', 'damp', 'hay', 'candle'], dry: 0.1, drip: 0.26, rain: 2.7 }, { long: 56, fuels: ['coal', 'chips', 'cloth'], dry: 0.5, drip: 0.28, rain: 3.4 },
  { long: 58, fuels: ['coal', 'damp', 'resin'], dry: 0.4, drip: 0.29, rain: 3.9 }, { long: 61, fuels: ['hay', 'paper', 'chips'], dry: 0.8, drip: 0.31, rain: 5.2 }, { long: 63, fuels: ['cone', 'damp', 'cloth', 'hay'], dry: 0.1, drip: 0.32, rain: 3.4 },
  { long: 65, fuels: ['cloth', 'paper', 'candle'], dry: 0.6, drip: 0.34, rain: 3.1 }, { long: 67, fuels: ['coal', 'cone', 'hay'], dry: 0.1, drip: 0.36, rain: 3.3 }, { long: 69, fuels: ['candle', 'match', 'cone'], dry: 0.3, drip: 0.37, rain: 3.3 },
  { long: 72, fuels: ['match', 'paper', 'resin', 'damp'], dry: 0.2, drip: 0.39, rain: 3.0 }, { long: 74, fuels: ['match', 'cloth', 'damp', 'resin', 'candle'], dry: 0.2, drip: 0.4, rain: 3.4 },
];
export interface Gear { wick: number; warm: number; oil: number }
export const GEAR_PRICE: Record<keyof Gear, number[]> = { wick: [40, 70, 110, 160], warm: [60, 110, 170], oil: [45, 80, 120, 170] };
export const heatOf = (g: Gear): number => HEAT + 1.5 * g.wick, warmOf = (g: Gear): number => WARM * (1 + 0.16 * g.warm), rainOf = (n: number, g: Gear): number => PLACES[n].rain * (1 - 0.06 * g.oil);
export const pay = (n: number, again: boolean): number => Math.round((24 + 4 * n) * (again ? 0.35 : 1)), smoke = (n: number, hops: number): number => Math.round((5 + n) * (1 + Math.min(1.2, hops / 20)));

export interface Spot { x: number; y: number; k: Fuel; dry: boolean; /** Seconds between two drops, 0 without; the first at `due`. */ every: number; due: number; /** The oven at the start does not burn away, the lamp at the end is the goal. */ role: '' | 'oven' | 'lamp'; out: boolean }
export const reach = (k: Fuel, t: number): number => 1.6 + 2.6 * Math.min(1, t / GLOW) * FUELS[k].light;
/** Seconds of waiting until a leap of d metres is possible; 99 when never. */
export const need = (k: Fuel, d: number): number => { const q = (d - 1.6) / 2.6 / FUELS[k].light; return q <= 0 ? 0 : q > 1 ? 99 : q * GLOW; };
const burnOf = (s: Spot): number => (s.role === 'oven' ? 1e6 : FUELS[s.k].burn);
/** Drops that fall on s between a and b. */
export function drops(s: Spot, a: number, b: number): number { if (!s.every) return 0; const f = (t: number): number => Math.max(0, Math.floor((t - s.due) / s.every) + 1); return f(b) - f(a); }

/** Lays the things out by chance; whether there is a way through is for `route` to say. */
export function lay(n: number, r: () => number): Spot[] {
  const P = PLACES[n], q = n / 19, lo = 1.9 + 0.4 * q, hi = 2.9 + 0.7 * q, list: Spot[] = [], any = (): Fuel => P.fuels[Math.floor(r() * P.fuels.length)];
  const mk = (x: number, y: number, k: Fuel): Spot => { const drip = r() < P.drip, every = drip ? 2.4 + r() * 1.8 : 0; return { x, y, k, dry: drip || r() < P.dry, every, due: r() * every, role: '', out: false }; };
  let x = 0, y = 0; list.push({ ...mk(0, 0, 'cone'), dry: true, every: 0, role: 'oven' }); const main: Spot[] = [];
  while (x < P.long - hi - 1.2) { const d = lo + r() * (hi - lo); let a = (r() - 0.5) * 1.5; if (Math.abs(y + Math.sin(a) * d) > 2.5) a = -a; x += Math.cos(a) * d; y = Math.max(-2.5, Math.min(2.5, y + Math.sin(a) * d)); const s = mk(x, y, any()); main.push(s); list.push(s); }
  main[main.length - 1].k = 'resin'; const side = Math.round(main.length * (0.8 - 0.38 * q));
  for (let i = 0, t = 0; i < side && t < 400; t++) { const m = main[Math.floor(r() * (main.length - 1))], a = r() * 6.283, d = 1.3 + r() * 1.4, u = m.x + Math.cos(a) * d, v = m.y + Math.sin(a) * d; if (Math.abs(v) > 2.6 || u < 1.4 || u > x - 1 || list.some((s) => Math.hypot(s.x - u, s.y - v) < 1.25)) continue; list.push(mk(u, v, any())); i++; }
  list.push({ x: x + 2.4 + r() * 0.4, y: y * 0.5, k: 'candle', dry: true, every: 0, due: 0, role: 'lamp', out: false }); return list.sort((a, b) => a.x - b.x);
}
/** What one knows when choosing: heat limit, warmth, rain, how many seconds of spare time one wants before a thing is gone, and how far one looks. */
export interface Eye { max: number; warm: number; rain: number; spare: number; far: number }
export interface Step { to: number; wait: number }
/** The best way on from thing `at`, reached at time `t0` with this heat and `sat` seconds there already: the first step of it, or null. With far = 1e9 it looks to the lamp. */
export function route(L: Spot[], at: number, t0: number, heat: number, sat: number, E: Eye): { step: Step; heat: number } | null {
  type S = { h: number; t: number; sat: number; first: Step | null }; const best: S[][] = L.map(() => []), goal = L.length - 1, edge = L[at].x + E.far; best[at].push({ h: heat, t: t0, sat, first: null }); const start = L[at].x; let end: { h: number; first: Step } | null = null, deep = -1e9;
  for (let q = 0; q < 2; q++) for (let i = 0; i < L.length; i++) { const s = L[i], F = FUELS[s.k], T = burnOf(s); if (!best[i].length || i === goal) continue; if (q && i !== at) continue; if (q) break;
    for (const S0 of best[i]) { const S = S0, left = T - S.sat - E.spare; if (S.first && s.x >= edge) { const v = S.h + (s.x - edge) * 0.3; if (v > deep) { deep = v; end = { h: v, first: S.first }; } continue; }
      for (let j = 0; j < L.length; j++) { const o = L[j]; if (o.out || j === i || o.x < s.x + 0.25) continue; const d = Math.hypot(o.x - s.x, o.y - s.y); if (d > 5.4) continue; const w0 = Math.max(0.12, need(s.k, d + 0.06) - S.sat + E.spare * 0.5); if (w0 > 50) continue; const cost = d * E.rain * (s.dry && o.dry ? 0.3 : 1), fly = d / SPEED;
        for (const more of [0, 0.5, 1.1, 2, 3.4, 5.5, 9]) { const w = w0 + more; if (w > left && !(more === 0 && w <= T - S.sat)) break; if (w > left) break; let h = S.h; h = Math.min(E.max, h + E.warm * F.light * w) - HIT * drops(s, S.t - 0.001, S.t + w + E.spare * 0.5); if (h <= 0.05) continue; h -= cost; const t = S.t + w + fly; if (h <= 0.15) continue; if (drops(o, t - 0.15 - E.spare * 0.4, t + 0.15 + E.spare * 0.4)) h -= HIT_LANDING; if (h <= 0.15) continue;
          const first = S.first ?? { to: j, wait: w }; if (j === goal) { const v = h + 50; if (!end || v > deep) { deep = v; end = { h, first }; } continue; } const l = best[j]; if (l.length < 4) l.push({ h, t, sat: 0, first }); else { let lo = 0; for (let k = 1; k < 4; k++) if (l[k].h < l[lo].h) lo = k; if (h > l[lo].h) l[lo] = { h, t, sat: 0, first }; } } } } }
  void start; return end ? { step: end.first, heat: end.h } : null;
}
/** A layout that can be walked with what one has now and an eighth of a second to spare at every step. When chance is stubborn, more and more of it lies under a roof. */
export function build(n: number, r: () => number, gear: Gear = { wick: 0, warm: 0, oil: 0 }): { spots: Spot[]; tries: number } {
  const E: Eye = { max: heatOf(gear), warm: warmOf(gear), rain: rainOf(n, gear), spare: 0.12, far: 1e9 }; for (let tries = 1; ; tries++) { const L = lay(n, r), more = Math.floor(tries / 30) * 0.15; if (more) for (const s of L) if (r() < more) s.dry = true; if (tries > 400 || route(L, 0, 0, E.max, 0, E)) return { spots: L, tries }; }
}

export type News = 'leap' | 'land' | 'miss' | 'roll' | 'ripple' | 'drop' | 'hit' | 'ash' | 'lit' | 'out';
/** One walk from the oven to the lamp. */
export class Walk {
  readonly n: number; readonly gear: Gear; readonly spots: Spot[]; at = 0; sat = 0; t = 0; heat: number; low: number; hops = 0; state: 'sit' | 'fly' | 'roll' | 'lit' | 'out' = 'sit'; x = 0; y = 0; why: 'burnt' | 'rain' | 'far' | '' = ''; private say: (e: News, s?: Spot) => void;
  private from = [0, 0]; private to = [0, 0]; private flown = 0; private long = 0; private cost = 0; private aim = -1; private penalty = 0;
  constructor(n: number, gear: Gear, spots: Spot[], say: (e: News, s?: Spot) => void = () => undefined) { this.n = n; this.gear = gear; this.spots = spots; this.say = say; this.heat = this.low = heatOf(gear); }
  get max(): number { return heatOf(this.gear); }
  get here(): Spot { return this.spots[this.at]; }
  get range(): number { return reach(this.here.k, this.sat); }
  /** 0 to 1: how much of the thing is left. */
  get left(): number { return this.here.role === 'oven' ? 1 : Math.max(0, 1 - this.sat / FUELS[this.here.k].burn); }
  /** 0 to 1: how brightly it glows. */
  get glow(): number { return this.state === 'sit' ? Math.min(1, this.sat / GLOW) * FUELS[this.here.k].light : 0.35; }
  private lose(v: number): void { this.heat -= v; this.low = Math.min(this.low, this.heat); }
  /** The thing a leap to this point would end on. */
  near(x: number, y: number, r = SNAP): number { let b = -1, q = r; this.spots.forEach((s, i) => { if (s.out || i === this.at) return; const d = Math.hypot(s.x - x, s.y - y); if (d <= q) { q = d; b = i; } }); return b; }
  /** Leaps towards a point; the reach cuts it short. */
  leap(x: number, y: number): boolean {
    if (this.state !== 'sit') return false; let d = Math.hypot(x - this.x, y - this.y); if (d < 0.3) return false; const R = this.range, k = Math.min(1, R / d); x = this.x + (x - this.x) * k; y = this.y + (y - this.y) * k; d *= k; let i = this.near(x, y); if (i >= 0 && Math.hypot(this.spots[i].x - this.x, this.spots[i].y - this.y) > R + 0.02) { const far = i; i = -1; this.aim = far; this.penalty = NEAR_MISS; } else { this.aim = i; this.penalty = 0; }
    if (i < 0 && this.aim < 0) { this.aim = this.near(x, y, 2.6); this.penalty = ROLL; } const g = this.aim >= 0 ? this.spots[this.aim] : null, s = this.here; if (i >= 0) { x = g!.x; y = g!.y; d = Math.hypot(x - this.x, y - this.y); } this.cost = rainOf(this.n, this.gear) * (s.dry && g?.dry ? 0.3 : 1); if (s.role !== 'oven') { s.out = true; this.say('ash', s); } else s.out = true; this.from = [this.x, this.y]; this.to = [x, y]; this.long = d; this.flown = 0; this.state = 'fly'; this.hops++; this.say('leap', s); return true;
  }
  private end(lit: boolean, why: 'burnt' | 'rain' | 'far' | '' = ''): void { this.state = lit ? 'lit' : 'out'; this.why = why; this.say(lit ? 'lit' : 'out'); }
  private land(): void { const g = this.spots[this.aim]; this.at = this.aim; this.x = g.x; this.y = g.y; this.sat = 0; this.state = 'sit'; if (g.role === 'lamp') { this.end(true); return; } this.say('land', g); if (g.every && drops(g, this.t - 0.15, this.t + 0.15)) { this.lose(HIT_LANDING); this.say('hit', g); this.wet = this.t; } if (this.heat <= 0) this.end(false, 'rain'); }
  private wet = -9;
  tick(dt: number): void {
    if (this.state === 'lit' || this.state === 'out') return; const t0 = this.t; this.t += dt; for (const s of this.spots) if (s.every && !s.out) { if (drops(s, t0 + RIPPLE, this.t + RIPPLE)) this.say('ripple', s); if (drops(s, t0, this.t)) this.say('drop', s); }
    if (this.state === 'sit') { const s = this.here; this.sat += dt; this.heat = Math.min(this.max, this.heat + warmOf(this.gear) * FUELS[s.k].light * dt); if (s.every && this.t - this.wet > 0.4 && drops(s, t0, this.t)) { this.lose(HIT); this.say('hit', s); if (this.heat <= 0) { this.end(false, 'rain'); return; } } if (this.sat > burnOf(s) + GRACE) { s.out = true; this.say('ash', s); this.end(false, 'burnt'); } return; }
    const v = this.state === 'fly' ? SPEED : 3.4, m = Math.min(this.long - this.flown, v * dt); this.flown += m; if (this.state === 'fly') this.lose(m * this.cost); const k = this.long ? this.flown / this.long : 1; this.x = this.from[0] + (this.to[0] - this.from[0]) * k; this.y = this.from[1] + (this.to[1] - this.from[1]) * k; if (this.heat <= 0) { this.end(false, 'rain'); return; }
    if (this.flown >= this.long - 1e-6) { if (this.state === 'fly' && this.aim < 0) { this.end(false, 'far'); return; } if (this.state === 'fly' && this.penalty) { this.lose(this.penalty); this.say(this.penalty === ROLL ? 'roll' : 'miss'); this.penalty = 0; if (this.heat <= 0) { this.end(false, 'rain'); return; } const g = this.spots[this.aim]; this.from = [this.x, this.y]; this.to = [g.x, g.y]; this.long = Math.hypot(g.x - this.x, g.y - this.y); this.flown = 0; this.state = 'roll'; return; } this.land(); }
  }
}
