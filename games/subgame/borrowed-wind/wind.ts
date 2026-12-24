// The law of the sky, without pictures. The sky has up to five layers; the balloon goes as fast as the wind of the layer it
// is in, mixed between two layers. Lengths in metres, heights in layers, times in seconds. Every stretch of ground has winds
// of its own.
export interface Zone { len: number; wind: number[]; /** Layers a second that the air itself rises (dark soil) or sinks (ponds). */ lift: number; ground: Ground }
export type Ground = 'meadow' | 'village' | 'lake' | 'field' | 'pond' | 'soil' | 'valley' | 'pines' | 'ridge' | 'lee' | 'beach' | 'sea' | 'cape';
export interface Sky { zones: Zone[]; layers: number; /** When the bell rings (or it gets dark) and the winds change. */ bells: number[]; flip: 'low' | 'swap' | 'none'; /** Places where one may land for four more cans. */ stations: number[] }
export interface Gear { climb: number; burner: number; vent: number; basket: number }
export const PLAIN: Gear = { climb: 0, burner: 0, vent: 0, basket: 0 }, FULL: Gear = { climb: 4, burner: 2, vent: 3, basket: 2 };
export const CLIMB = 0.3, VENT = 0.4, SINK = 0.02, FUEL = 6, REST = 5, REFILL = 4, ROPE = 7.5, ROPE_TIME = 15;
export const lengthOf = (s: Sky): number => s.zones.reduce((a, z) => a + z.len, 0);
export function zoneAt(s: Sky, x: number): { i: number; from: number } { let from = 0; for (let i = 0; i < s.zones.length; i++) { if (x < from + s.zones[i].len || i === s.zones.length - 1) return { i, from }; from += s.zones[i].len; } return { i: 0, from: 0 }; }
/** The wind of a whole layer in a zone at a time of the day. */
export function windOf(s: Sky, zone: number, layer: number, t: number): number { const w = s.zones[Math.max(0, Math.min(s.zones.length - 1, zone))].wind, odd = s.bells.filter((b) => t >= b).length % 2 === 1; if (odd && s.flip === 'low' && layer < 2) return -w[layer]; if (odd && s.flip === 'swap') { if (layer === 0) return w[s.layers - 1]; if (layer === s.layers - 1) return w[0]; } return w[layer]; }
export function windAt(s: Sky, zone: number, h: number, t: number): number { const a = Math.max(0, Math.min(s.layers - 1, Math.floor(h))), b = Math.min(s.layers - 1, a + 1), k = Math.max(0, Math.min(1, h - a)); return windOf(s, zone, a, t) * (1 - k) + windOf(s, zone, b, t) * k; }
export class Flight {
  x = 0; h = 0; t = 0; fuel: number; speed = 0; burning = false; venting = false;
  /** Seconds the rope still drags, seconds of rest on the ground. */
  rope = 0; rest = 0; used: number[] = []; done = 0; wait = 0; bags = 0;
  readonly sky: Sky; readonly gear: Gear;
  constructor(sky: Sky, gear: Gear = PLAIN, fuel = FUEL + gear.burner) { this.sky = sky; this.gear = gear; this.fuel = fuel; }
  copy(): Flight { const f = new Flight(this.sky, this.gear); Object.assign(f, this, { used: [...this.used] }); return f; }
  get zone(): number { return zoneAt(this.sky, this.x).i; }
  /** `want` is the height one steers for, null lets it float. */
  step(dt: number, want: number | null): void {
    this.t += dt; this.burning = this.venting = false; if (this.done) return; if (this.wait > 0) { this.wait -= dt; this.speed = 0; return; } if (this.rest > 0) { this.rest -= dt; this.speed = 0; if (this.rest <= 0) this.fuel += REFILL; return; }
    const { sky, gear } = this, top = sky.layers - 1, { i, from } = zoneAt(sky, this.x), up = CLIMB * (1 + 0.06 * gear.climb) * (this.bags ? 0.95 : 1), down = VENT * (1 + 0.08 * gear.vent); let v = sky.zones[i].lift * (this.h > 0.02 || sky.zones[i].lift > 0 ? 1 : 0) - SINK;
    if (want !== null) { const d = want - this.h; if (d > 0.03 && this.fuel > 0) { v += up; this.burning = true; this.fuel = Math.max(0, this.fuel - up * dt); } else if (d < -0.03) { v -= down; this.venting = true; } else if (d > 0 && this.fuel > 0 && v < 0) { this.fuel = Math.max(0, this.fuel + v * dt); v = 0; } else if (v > 0) v = 0; }
    this.h = Math.max(0, Math.min(top, this.h + v * dt)); this.speed = this.rope > 0 ? ROPE : windAt(sky, i, this.h, this.t); if (this.rope > 0) this.rope -= dt; const was = this.x; this.x = Math.max(from, this.x + this.speed * dt);
    const all = lengthOf(sky); if (this.x >= all) { this.done = this.t - (this.x - all) / Math.max(1, this.speed); this.x = all; return; }
    for (const s of sky.stations) if (was < s + 15 && this.x >= s - 15 && this.h < 0.3 && !this.used.includes(s)) { this.used.push(s); this.rest = REST; this.h = 0; }
  }
  bag(): void { this.h = Math.min(this.sky.layers - 1, this.h + 0.5); }
}
/** Which layer to go for. `ahead` 0 looks at this stretch only and does not ask whether it is worth the way; 1 asks; 2 thinks of the next stretch as well. */
export function choose(f: Flight, ahead: 0 | 1 | 2, cost = 1.2): number {
  const s = f.sky, n = s.layers; if (ahead === 0) { let best = 0; for (let l = 1; l < n; l++) if (windOf(s, f.zone, l, f.t) > windOf(s, f.zone, best, f.t)) best = l; return best; }
  const all = lengthOf(s), { i, from } = zoneAt(s, f.x), end = Math.min(all - 0.01, from + s.zones[i].len + (ahead === 2 && i + 1 < s.zones.length ? s.zones[i + 1].len * 0.75 : 0)); let best = 0, low = 1e9; for (let l = 0; l < n; l++) { const g = f.copy(); g.used = [...s.stations]; let k = 0; while (g.x < end && !g.done && k++ < 160) g.step(0.5, l); const c = g.t - f.t + (end - g.x) / 4 * (k >= 160 ? 1 : 0) + (f.fuel - g.fuel) * cost * (f.fuel < 3 ? 2 : 1); if (c < low - 0.3 || (c < low && l === Math.round(f.h))) { low = c; best = l; } } return best;
}
export function fly(sky: Sky, gear: Gear, ahead: 0 | 1 | 2, slip = 0, rnd: () => number = Math.random, fuel?: number): number { const f = new Flight(sky, gear, fuel); let want = 0, next = 0; while (!f.done && f.t < 600) { if (f.t >= next) { want = rnd() < slip ? Math.floor(rnd() * sky.layers) : choose(f, ahead); next = f.t + 1.5 + rnd() * slip * 6; } f.step(0.25, want); } return (f.done || 600) - gear.basket; }
/** The best that can be found by trying nearly everything: for each second the furthest place for every height and fuel. */
export function best(sky: Sky, gear: Gear, fuel?: number): number {
  let now = new Map<number, Flight>(); const f0 = new Flight(sky, gear, fuel); now.set(0, f0); for (let s = 0; s < 500; s++) { const next = new Map<number, Flight>(); let done = 1e9; for (const f of now.values()) for (const w of [null, sky.layers - 1, 0]) { const g = f.copy(); for (let k = 0; k < 2; k++) g.step(0.5, w); if (g.done) { done = Math.min(done, g.done); continue; } const key = Math.round(g.h * 6) * 1000 + Math.round(g.fuel * 2.5) * 10 + Math.min(9, g.used.length), old = next.get(key); if (!old || g.x - g.rest * 9 > old.x - old.rest * 9) next.set(key, g); } if (done < 1e9) return done - gear.basket; now = next; } return 500;
}
export function still(sky: Sky, gear: Gear): number { let low = 600; for (let l = 0; l < sky.layers; l++) { const f = new Flight(sky, gear, 99); f.h = l; while (!f.done && f.t < 600) f.step(0.25, l); if (f.done) low = Math.min(low, f.done); } return low; }
