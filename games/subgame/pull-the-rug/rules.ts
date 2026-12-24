// The evening: a butler, rugs, guests who will not go home. Metres and seconds, 0, 0 is the upper left corner of the
// room, y runs down. Nothing here draws. view.ts shows it, check.mjs plays it.

export type RugId = 'mat' | 'runner' | 'square' | 'long' | 'big';
export interface RugKind { id: RugId; long: number; wide: number; lay: number }
export const RUGS: Record<RugId, RugKind> = {
  mat: { id: 'mat', long: 2, wide: 1.5, lay: 0.6 },
  runner: { id: 'runner', long: 6, wide: 1.2, lay: 0.9 },
  square: { id: 'square', long: 3, wide: 3, lay: 1 },
  long: { id: 'long', long: 4.5, wide: 2, lay: 1 },
  big: { id: 'big', long: 5, wide: 3.5, lay: 1.5 },
};
export const RUG_IDS: RugId[] = ['runner', 'square', 'mat', 'long', 'big'];
/** The room (from 0) in which each rug comes down from the attic. */
export const RUG_FROM: Record<RugId, number> = { runner: 0, square: 0, mat: 0, long: 2, big: 3 };

export type GuestId = 'plain' | 'large' | 'hasty' | 'pillow' | 'host' | 'chair';
export interface GuestKind { need: number; speed: number; r: number }
export const GUESTS: Record<GuestId, GuestKind> = {
  plain: { need: 2, speed: 1.5, r: 0.36 },
  large: { need: 5, speed: 1.1, r: 0.52 },
  hasty: { need: 1, speed: 2.3, r: 0.32 },
  pillow: { need: 4, speed: 1.2, r: 0.42 },
  host: { need: 18, speed: 0.9, r: 0.5 },
  chair: { need: 18, speed: 1.3, r: 0.6 },
};

export type Door = 'L' | 'R' | 'T' | 'B';
export const W = 12, H = 9;
export const DOORS: Record<Door, [number, number]> = { L: [0.4, 4.5], R: [11.6, 4.5], T: [6, 0.4], B: [6, 8.6] };
export type Wave = [GuestId, number][];
export interface Room { clock: number; doors: Door[]; posts: [number, number][]; waves: Wave[]; /** No last wave; every empty room winds the clock up a little. */ endless?: boolean }
const p = (n: number): [GuestId, number] => ['plain', n], l = (n: number): [GuestId, number] => ['large', n], h = (n: number): [GuestId, number] => ['hasty', n], c = (n: number): [GuestId, number] => ['pillow', n];
export const ROOMS: Room[] = [
  { clock: 50, doors: ['L'], posts: [[9, 3], [9, 6]], waves: [[p(2)], [p(3)], [p(4)], [p(4)]] },
  { clock: 70, doors: ['L'], posts: [[4, 2], [4, 7], [8, 2], [8, 7]], waves: [[p(4)], [p(5)], [p(4)], [p(5), h(2)], [p(6)]] },
  { clock: 105, doors: ['L', 'R'], posts: [[6, 2], [6, 7]], waves: [[p(4)], [p(4), h(1)], [p(6)], [p(4), h(2)]] },
  { clock: 95, doors: ['T'], posts: [[3, 5], [9, 5]], waves: [[l(1), p(2)], [l(2), p(3)], [l(1), p(5)], [l(3), p(2)], [l(2), p(4)]] },
  { clock: 115, doors: ['L', 'T'], posts: [[8, 6]], waves: [[h(4)], [p(3), h(3)], [h(4), p(2)], [l(1), h(4)], [p(4), h(3)]] },
  { clock: 85, doors: ['R'], posts: [[3, 3], [3, 6], [6, 4.5]], waves: [[c(2), p(1)], [c(2), p(3)], [l(1), c(3), p(2)], [c(4), p(3)], [l(2), c(4)]] },
  { clock: 115, doors: ['L', 'R', 'T'], posts: [], waves: [[p(5)], [p(7)], [p(5), h(2)], [l(1), p(5)], [p(8)]] },
  { clock: 120, doors: ['L', 'R', 'T', 'B'], posts: [[4, 4.5], [8, 4.5]], waves: [[p(5)], [h(4), p(3)], [l(2), p(4)], [p(6), h(2)], [l(2), h(4), p(2)]] },
  { clock: 125, doors: ['R', 'B'], posts: [[3, 2], [6, 6]], waves: [[l(2), p(2)], [c(3), l(1), p(2)], [l(2), h(5)], [l(3), p(3)], [l(2), c(3), p(3)]] },
  { clock: 140, doors: ['L', 'T'], posts: [[4, 6], [9, 3], [9, 7]], waves: [[p(5), h(3)], [c(3), l(1), p(3)], [['host', 1], p(3)], [l(2), p(4), h(2)], [['chair', 1], p(4), h(2)]] },
];
/** The night that does not stop: open once the house is quiet. Each wave brings a little more. */
export const LONG_NIGHT: Room = { clock: 50, doors: ['L', 'R', 'T'], posts: [[4, 6.5], [8, 6.5]], waves: [], endless: true };
export const WIND = 14;
const longWave = (i: number): Wave => { const n = 4 + i * 0.75, w: Wave = []; const l1 = i >= 3 ? Math.floor((i - 1) / 2.5) : 0, c1 = i >= 5 && i % 2 ? Math.floor(i / 3) : 0, h1 = i % 3 === 1 ? 2 + Math.floor(i / 3) : 0; w.push(p(Math.max(2, Math.round(n - l1 * 1.6 - c1 * 1.3 - h1 * 0.7)))); if (l1) w.push(l(l1)); if (c1) w.push(c(c1)); if (h1) w.push(h(h1)); return w; };

/** Tips of a room, and what is on top when it was empty before three quarters of the clock. */
export const TIP = (i: number): number => 8 + i, FAST = 5, QUICK = 0.75;
/** After a lost evening the clock gives this much more and the tray one glass, twice at most. */
export const LATER = 15, LATEST = 30;

export type GearId = 'glass' | 'wax' | 'cord' | 'fringe' | 'soles';
export const GEAR: Record<GearId, number[]> = { glass: [14, 26, 40], wax: [20, 28, 40], cord: [15, 28, 40], fringe: [16, 28, 40], soles: [16, 28, 40] };
export const GEAR_IDS: GearId[] = ['glass', 'wax', 'cord', 'fringe', 'soles'];
export type Gear = Record<GearId, number>;
export const BARE: Gear = { glass: 0, wax: 0, cord: 0, fringe: 0, soles: 0 };

const SLIP = 0.34, WALL = 1.5, POST = 2, BUMP = 0.8, DANCE = 2, GRAB = 0.65, REACH = 0.82, DIZZY = 1.7;
export const POST_R = 0.25;

/** A rug on the floor: its middle, the way it was rolled out, how much of it lies already. */
export interface Rug { slot: number; kind: RugKind; x: number; y: number; a: number; long: number; k: number }
export type Mood = 'walk' | 'reach' | 'slide' | 'down' | 'home' | 'wait';
export interface Guest {
  n: number; kind: GuestId; look: number; x: number; y: number; mood: Mood; t: number; need: number; full: number;
  /** Way of the slide, how far still, what it has earned. */
  dx: number; dy: number; left: number; score: number;
  door: Door; wob: number; face: number; held: number; pace: number;
}
export type News =
  | { kind: 'lay' | 'laid' | 'nope' | 'dance' | 'wave' | 'midnight' | 'dropped' | 'clear' | 'host' | 'wind'; n?: number }
  | { kind: 'pull'; n: number; rug: Rug; way: 1 | -1 }
  | { kind: 'wall' | 'post' | 'bump' | 'sit' | 'reach' | 'soft'; g: Guest };

export class Night {
  t = 0; left: number; x = 6; y = 4.5; face = 0; walking = false;
  /** Busy with a rug, pulling, or danced with, for so many seconds more. */
  busy = 0; doing: 'free' | 'lay' | 'pull' | 'dance' = 'free'; partner: Guest | null = null; safe = 0;
  glasses: number; rugs: (Rug | null)[]; slot = 0; guests: Guest[] = []; wave = -1; pause = 1.6; waveT = 0; end: 'clear' | 'midnight' | 'dropped' | null = null;
  news: News[] = []; most = 0; sent = 0; dances = 0;
  readonly clock: number; readonly room: Room; readonly kit: RugId[]; readonly gear: Gear;
  private seed: number; private born = 0; private queue: { kind: GuestId; door: Door; at: number }[] = [];
  constructor(room: Room, kit: RugId[], gear: Gear, extra = 0, seed = 1) {
    this.room = room; this.kit = kit; this.gear = gear;
    this.seed = (seed * 7919 + 13) % 2147483646 + 1; this.clock = this.left = room.clock + extra; this.glasses = 4 + gear.glass + Math.round(extra / LATER); this.rugs = kit.map(() => null);
    const d = room.doors[0]; this.x = d === 'L' ? 7.2 : d === 'R' ? 4.8 : 6; this.y = d === 'T' ? 6 : 4.5; this.face = d === 'L' ? Math.PI : d === 'R' ? 0 : -Math.PI / 2;
  }
  private rnd(): number { this.seed = (this.seed * 16807) % 2147483647; return this.seed / 2147483647; }
  chance(): number { return this.rnd(); }
  get speed(): number { return 3.1 * (1 + 0.04 * this.gear.soles); }
  layTime(k: RugKind): number { return k.lay * (1 - 0.22 * this.gear.cord); }
  slideOf(long: number): number { return long * 0.8 * (1 + 0.2 * this.gear.wax); }
  get here(): Guest[] { return this.guests.filter((g) => g.mood !== 'home'); }
  get standing(): Guest[] { return this.guests.filter((g) => g.mood === 'walk' || g.mood === 'reach' || g.mood === 'wait'); }
  get coming(): number { return this.queue.length; }

  /** The nearest one who can still be a nuisance; those on the floor count as farther away. */
  nearest(): Guest | null { let b: Guest | null = null, m = 1e9; for (const g of this.guests) { if (g.mood === 'home') continue; const d = Math.hypot(g.x - this.x, g.y - this.y) + (g.mood === 'walk' || g.mood === 'reach' ? 0 : 3); if (d < m) { m = d; b = g; } } return b; }
  /** Where a rug rolled out now would lie: from the butler's feet toward the guests, no farther than the wall. */
  plan(slot = this.slot): Rug | null {
    const kind = RUGS[this.kit[slot]]; if (!kind) return null;
    const g = this.nearest(), to = g ? [g.x, g.y] : DOORS[this.room.doors[(this.wave + 1) % this.room.doors.length]];
    const a = Math.atan2(to[1] - this.y, to[0] - this.x), ux = Math.cos(a), uy = Math.sin(a);
    const x0 = this.x + ux * 0.32, y0 = this.y + uy * 0.32; let long = kind.long;
    if (ux > 0.01) long = Math.min(long, (W - 0.15 - x0) / ux); if (ux < -0.01) long = Math.min(long, (0.15 - x0) / ux);
    if (uy > 0.01) long = Math.min(long, (H - 0.15 - y0) / uy); if (uy < -0.01) long = Math.min(long, (0.15 - y0) / uy);
    if (long < 1.2) return null;
    return { slot, kind, x: x0 + (ux * long) / 2, y: y0 + (uy * long) / 2, a, long, k: 0 };
  }
  /** Along the rug and across it, from its middle. */
  local(r: Rug, x: number, y: number): [number, number] { const c = Math.cos(r.a), s = Math.sin(r.a), dx = x - r.x, dy = y - r.y; return [dx * c + dy * s, dy * c - dx * s]; }
  on(r: Rug, x: number, y: number, more = 0.12): boolean { const [u, v] = this.local(r, x, y); return u >= -r.long / 2 - more && u <= -r.long / 2 + r.long * r.k + more && Math.abs(v) <= r.kind.wide / 2 + more; }
  /** The end of a rug at the butler's hand, and 1 or -1 for the way people will slide along it: away from him. */
  edge(): { rug: Rug; way: 1 | -1 } | null {
    let best: { rug: Rug; way: 1 | -1 } | null = null, m = 1e9;
    for (const r of this.rugs) {
      if (!r || r.k < 1) continue;
      const [u, v] = this.local(r, this.x, this.y); if (Math.abs(v) > r.kind.wide / 2 + 0.4) continue;
      for (const way of [1, -1] as const) { const o = -u * way - r.long / 2; if (o < -0.25 || o > 0.85) continue; const d = Math.abs(o - 0.3); if (d < m) { m = d; best = { rug: r, way }; } }
    }
    return best;
  }
  /** The guests a pull would take. */
  riders(r: Rug): Guest[] { return this.standing.filter((g) => this.on(r, g.x, g.y)); }
  pick(slot: number): boolean { if (slot < 0 || slot >= this.kit.length || this.rugs[slot]) return false; this.slot = slot; return true; }
  turn(): boolean { for (let i = 1; i < this.kit.length; i++) { const s = (this.slot + i) % this.kit.length; if (!this.rugs[s]) { this.slot = s; return true; } } return false; }

  /** The one button: pull when an end of a rug is at hand, else roll out the next one. */
  act(): void {
    if (this.end || this.doing !== 'free') return;
    const e = this.edge();
    if (e) { this.pull(e.rug, e.way); return; }
    if (this.rugs[this.slot]) this.turn();
    const r = this.rugs[this.slot] ? null : this.plan();
    if (!r) { this.news.push({ kind: 'nope' }); return; }
    this.rugs[this.slot] = r; this.doing = 'lay'; this.busy = 0.28; this.face = r.a; this.news.push({ kind: 'lay' });
  }
  private pull(r: Rug, way: 1 | -1): void {
    const on = this.riders(r), dx = Math.cos(r.a) * way, dy = Math.sin(r.a) * way, far = this.slideOf(r.long);
    for (const g of on) {
      g.mood = 'slide'; g.t = 0; g.dx = dx; g.dy = dy; g.left = far * (g.kind === 'chair' ? 1.6 : 1);
      g.score = SLIP + BUMP * (1 + 0.45 * this.gear.fringe) * Math.min(3, on.length - 1);
    }
    this.rugs[r.slot] = null; this.slot = r.slot; this.doing = 'pull'; this.busy = 0.22; this.face = Math.atan2(dy, dx); this.most = Math.max(this.most, on.length);
    this.news.push({ kind: 'pull', n: on.length, rug: r, way });
  }

  private enter(): void {
    this.wave++; this.waveT = 0; const list: GuestId[] = [], w = this.room.endless ? longWave(this.wave) : this.room.waves[this.wave];
    for (const [k, n] of w) for (let i = 0; i < n; i++) list.push(k);
    // The quick ones come in first, the slow ones last.
    const rank = (k: GuestId): number => (k === 'hasty' ? 0 : k === 'plain' ? 1 : 2);
    list.sort((a, b) => rank(a) - rank(b));
    const seen: Record<string, number> = {};
    this.queue = list.map((kind, i) => { const door = this.room.doors[(i + this.wave) % this.room.doors.length]; seen[door] = (seen[door] ?? 0) + 1; return { kind, door, at: (seen[door] - 1) * 0.35 }; });
    this.news.push({ kind: 'wave', n: this.wave }); const host = w.find(([k]) => k === 'host' || k === 'chair'); if (host) this.news.push({ kind: 'host', n: host[0] === 'chair' ? 1 : 0 });
  }

  step(dt: number, ix = 0, iy = 0): void {
    if (this.end) { this.after(dt); return; }
    this.t += dt; this.left -= dt; this.safe = Math.max(0, this.safe - dt);
    // The butler
    if (this.busy > 0 && (this.busy -= dt) <= 0) { if (this.doing === 'lay') this.turn(); this.busy = 0; this.doing = 'free'; this.partner = null; }
    for (const r of this.rugs) if (r && r.k < 1) { r.k = Math.min(1, r.k + (dt / this.layTime(r.kind)) * (r.kind.long / r.long)); if (r.k >= 1) this.news.push({ kind: 'laid' }); }
    const m = Math.hypot(ix, iy); this.walking = m > 0.15 && this.doing === 'free';
    if (this.walking) { const v = this.speed * Math.min(1, m) * dt; this.x += (ix / m) * v; this.y += (iy / m) * v; this.face = Math.atan2(iy, ix); }
    [this.x, this.y] = this.keep(this.x, this.y, 0.35);
    // The doors
    const last = !this.room.endless && this.wave + 1 >= this.room.waves.length;
    if (!this.queue.length && !this.here.length) {
      if (last) { this.end = 'clear'; this.news.push({ kind: 'clear' }); return; }
      if (this.room.endless && this.wave >= 0 && this.pause === 2.2) { this.left = Math.min(this.left + WIND, 99); this.news.push({ kind: 'wind' }); }
      this.pause -= dt; if (this.pause <= 0) { this.enter(); this.pause = 2.2; }
    } else { this.waveT += dt; if (this.waveT > 18 && !last && !this.queue.length) this.enter(); }
    for (const q of this.queue) q.at -= dt;
    for (const q of this.queue.filter((a) => a.at <= 0)) {
      const [x, y] = DOORS[q.door], k = GUESTS[q.kind], n = this.born++, gentle = this.room === ROOMS[0] && this.wave === 0;
      this.guests.push({ n, kind: q.kind, look: n % 4, x, y, mood: 'walk', t: 0, need: gentle ? 1 : k.need, full: k.need, dx: 0, dy: 0, left: 0, score: 0, door: q.door, wob: this.rnd() * 6.28, face: Math.atan2(this.y - y, this.x - x), held: 0, pace: 0.88 + this.rnd() * 0.24 });
    }
    this.queue = this.queue.filter((q) => q.at > 0);
    for (const g of [...this.guests]) this.move(g, dt);
    if (this.left <= 0 && !this.end) { this.left = 0; this.end = 'midnight'; this.news.push({ kind: 'midnight' }); }
  }
  /** After the end people still finish what they are doing. */
  private after(dt: number): void { if (this.busy > 0) this.busy -= dt; for (const g of [...this.guests]) if (g.mood === 'home' || g.mood === 'slide') this.move(g, dt); }

  private keep(x: number, y: number, r: number): [number, number] {
    x = Math.max(r, Math.min(W - r, x)); y = Math.max(r, Math.min(H - r, y));
    for (const [a, b] of this.room.posts) { const d = Math.hypot(x - a, y - b), q = POST_R + r; if (d < q) { const n = d || 1; x = a + ((x - a) / n) * q; y = b + ((y - b) / n) * q; } }
    return [x, y];
  }
  private home(g: Guest): void { g.need = 0; g.t = 0; g.mood = 'home'; g.door = [...this.room.doors].sort((a, b) => Math.hypot(DOORS[a][0] - g.x, DOORS[a][1] - g.y) - Math.hypot(DOORS[b][0] - g.x, DOORS[b][1] - g.y))[0]; this.sent++; this.news.push({ kind: 'sit', g }); }
  private move(g: Guest, dt: number): void {
    const k = GUESTS[g.kind]; g.t += dt;
    if (g.mood === 'slide') { this.slide(g, k, dt); return; }
    if (g.mood === 'down') { if (g.t >= DIZZY) { g.mood = 'walk'; g.t = 0; } return; }
    if (g.mood === 'home') {
      if (g.t < 1.5) return;
      const [a, b] = DOORS[g.door], d = Math.hypot(a - g.x, b - g.y); if (d < 0.25 || g.t > 9) { this.guests.splice(this.guests.indexOf(g), 1); return; }
      const v = Math.min(3, 1.6 + g.t * 0.3) * dt; g.x += ((a - g.x) / d) * v; g.y += ((b - g.y) / d) * v; [g.x, g.y] = this.keep(g.x, g.y, 0.2); g.face = Math.atan2(b - g.y, a - g.x); return;
    }
    const dx = this.x - g.x, dy = this.y - g.y, d = Math.hypot(dx, dy) || 1;
    g.face = Math.atan2(dy, dx);
    if (this.doing === 'dance' || this.safe > 0) {
      g.held = 0; if (g === this.partner) return;
      // Whoever has had his dance is a good deal happier.
      if (g.mood === 'reach' && g.score === DANCE) { g.score = 0; g.need -= DANCE; if (g.need <= 0.005) { this.home(g); return; } }
      g.mood = 'wait'; if (d < 2.6) { g.x -= (dx / d) * 3.4 * dt; g.y -= (dy / d) * 3.4 * dt; }
    } else {
      if (g.mood === 'wait') g.mood = 'walk';
      if (d < REACH + k.r * 0.4) {
        if (g.mood !== 'reach') { g.mood = 'reach'; g.t = 0; this.news.push({ kind: 'reach', g }); }
        g.held += dt;
        if (g.held >= GRAB && this.doing !== 'pull') {
          g.held = 0; this.partner = g; g.score = DANCE; this.doing = 'dance'; this.busy = 0.95; this.safe = 2.6; this.glasses--; this.dances++; this.news.push({ kind: 'dance' });
          if (this.glasses <= 0) { this.end = 'dropped'; this.news.push({ kind: 'dropped' }); }
          return;
        }
      } else { g.held = Math.max(0, g.held - dt * 2); if (g.mood === 'reach') g.mood = 'walk'; }
      if (d > REACH * 0.8) {
        g.wob += dt * 2.6; let a = Math.atan2(dy, dx) + Math.sin(g.wob) * 0.22 * (g.kind === 'hasty' ? 0.5 : 1);
        // Round a pillar, not through it.
        for (const [q, w] of this.room.posts) { const px = q - g.x, py = w - g.y, e = Math.hypot(px, py); if (e < 1.1 && e < d) { let s = Math.atan2(py, px) - a; s = Math.atan2(Math.sin(s), Math.cos(s)); if (Math.abs(s) < 0.9) a -= Math.sign(s || 1) * (0.9 - Math.abs(s)); } }
        const v = k.speed * g.pace * (g.held > 0 ? 0.55 : 1) * dt; g.x += Math.cos(a) * v; g.y += Math.sin(a) * v;
      }
    }
    for (const o of this.guests) { if (o === g || o.mood === 'home' || o.mood === 'slide') continue; const ex = g.x - o.x, ey = g.y - o.y, e = Math.hypot(ex, ey) || 0.01, q = k.r + GUESTS[o.kind].r; if (e < q) { const s = Math.min(q - e, 2.4 * dt); g.x += (ex / e) * s; g.y += (ey / e) * s; } }
    [g.x, g.y] = this.keep(g.x, g.y, 0.3);
  }
  private slide(g: Guest, k: GuestKind, dt: number): void {
    const go = Math.min(Math.max(1.6, Math.min(11, g.left * 5.5)) * dt, g.left), twice = g.kind === 'chair' ? 2 : 1; g.x += g.dx * go; g.y += g.dy * go; g.left -= go;
    if (g.x < k.r || g.x > W - k.r || g.y < k.r || g.y > H - k.r) { g.x = Math.max(k.r, Math.min(W - k.r, g.x)); g.y = Math.max(k.r, Math.min(H - k.r, g.y)); g.left = 0; g.score += WALL * twice; this.news.push({ kind: 'wall', g }); }
    else for (const [a, b] of this.room.posts) if (Math.hypot(g.x - a, g.y - b) < POST_R + k.r * 0.9) { g.left = 0; g.score += POST * twice; this.news.push({ kind: 'post', g }); break; }
    // Whoever stands in the way goes over as well.
    for (const o of this.guests) if ((o.mood === 'walk' || o.mood === 'reach' || o.mood === 'wait') && Math.hypot(o.x - g.x, o.y - g.y) < k.r + GUESTS[o.kind].r) {
      const b = BUMP * (1 + 0.45 * this.gear.fringe) * twice; o.mood = 'slide'; o.t = 0; o.dx = g.dx; o.dy = g.dy; o.left = 0.9; o.score = SLIP + b; g.score += b * 0.5; this.news.push({ kind: 'bump', g: o });
    }
    if (g.left > 0.02) return;
    // A cushion takes the sting out of everything but a real knock.
    let s = g.score; if (g.kind === 'pillow' && s < 1.5) { s *= 0.3; this.news.push({ kind: 'soft', g }); }
    g.need -= s; g.t = 0; g.held = 0; g.score = 0; if (g.need <= 0.005) this.home(g); else g.mood = 'down';
  }
}
