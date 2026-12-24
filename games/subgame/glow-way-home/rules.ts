// The caves and the run in and out, without any drawing. A cave is a row of places, one unit apart; lanes are 0, 1, 2.
// Going in, `pos` rises from 0 to the bottom; coming back it falls to 0 again. Left stays left all the time.

export const IN_TIME = 2.0, BACK_TIME = 1.8, TURN = 1.5, SIT = 0.8;
export type Trap = '' | 'bridge' | 'wind' | 'loose';
export interface Place {
  /** Lanes that let you through on the way in and on the way back. */
  into: boolean[]; back: boolean[]; trap: Trap;
  /** The lane the letter or number names. */
  lane: number;
  /** Lane of the short crack, for loose rock. */
  short: number; single: boolean;
}
export interface Lump { at: number; lane: number; worth: number }
export interface Cave { n: number; places: Place[]; powder: number; need: number; total: number; lumps: Lump[]; big: number; eyes: number }

export function hash(x: number, y = 0): number { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }

const TRAPS: Record<number, Trap[]> = { 5: ['bridge'], 6: ['bridge'], 7: ['bridge'], 8: ['wind'], 9: ['wind'], 10: ['bridge', 'wind'], 11: ['loose'], 12: ['loose', 'bridge'], 13: ['bridge', 'wind', 'loose'], 14: ['wind', 'loose', 'bridge'], 15: ['loose', 'bridge', 'wind'] };
export function readPlaces(row: string, traps: Trap[]): Place[] {
  let t = 0;
  return [...row].map((c, i) => {
    const low = 'lmr'.indexOf(c), up = 'LMR'.indexOf(c), num = '123'.indexOf(c);
    if (low >= 0) { const o = [0, 1, 2].map((k) => k !== low); return { into: o, back: o, trap: '', lane: low, short: -1, single: false }; }
    if (up >= 0) { const o = [0, 1, 2].map((k) => k === up); return { into: o, back: o, trap: '', lane: up, short: -1, single: true }; }
    const trap = traps[t++ % traps.length], only = (q: number): boolean[] => [0, 1, 2].map((k) => k === q);
    if (trap === 'bridge') return { into: only(num), back: only((num + 1) % 3), trap, lane: num, short: -1, single: true };
    if (trap === 'wind') return { into: only(num), back: only(num), trap, lane: num, short: -1, single: true };
    const short = (num + (i % 2 ? 1 : 2)) % 3;
    return { into: [true, true, true], back: only(short), trap, lane: num, short, single: true };
  });
}
/** Lumps of lamp stone lie between the places; about every second one asks for a way round. */
function strew(places: Place[], total: number, seed: number): { lumps: Lump[]; big: number } {
  const n = places.length, spots: Lump[] = [];
  for (let i = 1; i < n; i++) {
    if (hash(i, seed + 7) < 0.3) continue;
    const a = places[i - 1].into, b = places[i].into, both = [0, 1, 2].filter((k) => a[k] && b[k]), side = [0, 1, 2].filter((k) => !both.includes(k));
    const list = hash(i, seed) < 0.5 && both.length ? both : side.length ? side : both;
    spots.push({ at: i + 0.5, lane: list[Math.floor(hash(i, seed + 3) * list.length)], worth: 1 });
  }
  const small = Math.round(total * 0.56); let rest = small - spots.length;
  for (let i = 0; rest > 0; i++, rest--) spots[Math.floor(hash(i, seed + 11) * spots.length)].worth++;
  return { lumps: spots, big: total - small };
}
const C = (n: number, powder: number, total: number, need: number, row: string): Cave => { const places = readPlaces(row, TRAPS[n] ?? []); return { n, places, powder, total, need, eyes: n >= 10 ? Math.floor(places.length / 2) : -1, ...strew(places, total, n) }; };
export const CAVES: Cave[] = [
  C(1, 8, 20, 8, 'rmLrlMmr'), C(2, 8, 26, 12, 'lrMrmMmrLl'), C(3, 9, 32, 16, 'mlLlmMlmLlmL'), C(4, 9, 38, 20, 'lrRLrmMrMrLml'), C(5, 10, 44, 24, 'mr3MmlRMlMlMrm'),
  C(6, 10, 50, 27, 'rmRlmR2rLmLrlMR'), C(7, 10, 56, 32, 'lrRrMlLr2LMrlLMl'), C(8, 11, 62, 36, 'rlMrlR2M2MRrlMlmL'), C(9, 11, 68, 40, 'mLMlLrl1RMlmMmM3lM'), C(10, 12, 76, 46, 'mrRLrmMRrL2MRr1lMlL'),
  C(11, 12, 84, 52, 'm3Ml3RrMlRMlm1MmRMmL'), C(12, 13, 92, 58, 'rM3R1mRrMRmrMlMmR1RLl'), C(13, 13, 100, 64, 'mrRlRrML3Ml1L1LrmMLrRL'), C(14, 14, 110, 68, 'lML2lLMmRlRm1RM1lrRMrLR3'), C(15, 15, 122, 74, 'mLMlLrRrmL2Mml3RL2RLrR3lRL'),
];
/** A floor of the well: the same for everybody on the same day. */
export function wellFloor(day: number, floor: number): Cave {
  const n = 8 + floor * 2, seed = day * 31 + floor * 977, one = Math.min(0.62, 0.36 + floor * 0.03), trick = Math.min(0.26, 0.06 + floor * 0.025); let row = '', last = '';
  for (let i = 0; i < n; i++) { const a = hash(i, seed); let c = a < trick && !'123'.includes(last || 'x') ? '123'[Math.floor(hash(i, seed + 1) * 3)] : a < trick + one ? 'LMR'[Math.floor(hash(i, seed + 2) * 3)] : 'lmr'[Math.floor(hash(i, seed + 4) * 3)]; if (c === last) c = { L: 'M', M: 'R', R: 'L', l: 'm', m: 'r', r: 'l', 1: '2', 2: '3', 3: '1' }[c]!; row += c; last = c; }
  const traps: Trap[] = floor < 2 ? ['bridge'] : floor < 3 ? ['bridge', 'wind'] : ['bridge', 'wind', 'loose'], places = readPlaces(row, traps);
  return { n: 100 + floor, places, powder: 0, total: n * 4, need: 0, eyes: -1, ...strew(places, n * 4, seed) };
}

export interface Gear { powder: number; spill: number; hits: number; whistles: number; refill: number }
export interface Ware { id: string; price: number }
export const WARES: Ware[] = [{ id: 'bag', price: 45 }, { id: 'lid', price: 70 }, { id: 'hat', price: 110 }, { id: 'whistle', price: 150 }, { id: 'bag2', price: 210 }, { id: 'tin', price: 270 }, { id: 'whistle2', price: 340 }, { id: 'bag3', price: 420 }];
export function gearOf(own: string[]): Gear {
  const h = (i: string): boolean => own.includes(i);
  return { powder: (h('bag') ? 2 : 0) + (h('bag2') ? 2 : 0) + (h('bag3') ? 3 : 0), spill: h('tin') ? 0.09 : h('lid') ? 0.14 : 0.2, hits: h('hat') ? 5 : 4, whistles: h('whistle2') ? 2 : h('whistle') ? 1 : 0, refill: h('bag3') ? 9 : 7 };
}

export type Phase = 'in' | 'turn' | 'back' | 'home' | 'carried';
export interface News { kind: 'pour' | 'empty' | 'pick' | 'hit' | 'dark' | 'turned' | 'safe' | 'blind' | 'home' | 'carried' | 'fork' | 'whistle'; at?: number; worth?: number }
export class Run {
  phase: Phase = 'in'; t = 0; pos = 0; lane = 1; x = 1; ore = 0; powder: number; hits = 0; sit = 0; turn = 0; whistles: number;
  hold = false; private held = 0; readonly lit: boolean[]; readonly hurt: number[] = []; bumps = 0; readonly picked = new Set<Lump>();
  /** Where she ran on the way in: x at every sixteenth of a place. */
  readonly trail: number[] = []; readonly pouredFrom: number[] = []; echo = -1; echoT = 0;
  /** The places in the order they come on the way back; -1 is the short cut behind the right eye. */
  order: number[]; next = 0; short = false; forked = false; spilt = 0;
  readonly news: News[] = [];
  readonly cave: Cave; readonly gear: Gear;
  constructor(cave: Cave, gear: Gear, powder?: number, hits = 0) { this.cave = cave; this.gear = gear; this.powder = powder ?? cave.powder + gear.powder; this.whistles = gear.whistles; this.hits = hits; this.lit = cave.places.map(() => false); this.order = cave.places.map((_, i) => cave.places.length - 1 - i); }
  get deep(): number { return this.cave.places.length + 1; }
  steer(by: number): boolean { if (this.phase !== 'in' && this.phase !== 'back' || this.sit > 0) return false; const l = Math.max(0, Math.min(2, this.lane + by)); if (l === this.lane) return false; this.lane = l; return true; }
  /** What a place looks like for whoever comes back: the short cut has one opening. */
  backAt(i: number): boolean[] { return i < 0 ? [0, 1, 2].map((k) => k === Math.floor(hash(this.cave.n, 77) * 3)) : this.cave.places[i].back; }
  whistle(): number { if (this.phase !== 'back' || this.whistles < 1 || this.next >= this.order.length || this.echoT > 0) return -2; this.whistles--; this.echo = this.order[this.next]; this.echoT = 1.6; this.news.push({ kind: 'whistle' }); return this.echo; }
  /** Position of the place that comes as number k on the way back. */
  backPos(k: number): number { return this.order.length - k; }
  private bump(i: number, share: number): void {
    const lost = this.ore ? Math.max(1, Math.round(this.ore * share)) : 0; this.ore -= lost; this.spilt += lost; this.bumps++; this.hurt.push(i); this.sit = SIT;
    this.news.push({ kind: 'hit', at: i, worth: lost });
  }
  step(dt: number): void {
    this.news.length = 0; this.t += dt;
    if (this.echoT > 0) this.echoT -= dt;
    const d = this.lane - this.x; this.x += Math.sign(d) * Math.min(Math.abs(d), dt / 0.15);
    if (this.phase === 'turn') { this.turn += dt; if (this.turn >= TURN) { this.phase = 'back'; this.news.push({ kind: 'turned' }); } return; }
    if (this.phase === 'home' || this.phase === 'carried') return;
    if (this.sit > 0) { this.sit -= dt; return; }
    this.held = this.hold ? this.held + dt : 0;
    const n = this.cave.places.length, was = this.pos;
    if (this.phase === 'in') {
      this.pos = Math.min(this.deep, this.pos + dt / IN_TIME);
      for (let q = Math.floor(was * 16) + 1; q <= Math.floor(this.pos * 16); q++) this.trail[q] = this.x;
      for (const l of this.cave.lumps) if (l.at > was && l.at <= this.pos + 0.02 && !this.picked.has(l) && Math.abs(this.x - l.lane) < 0.5) { this.picked.add(l); this.ore += l.worth; this.news.push({ kind: 'pick', worth: l.worth }); }
      for (let i = 0; i < n; i++) {
        const p = i + 1;
        if (was < p - 0.13 && this.pos >= p - 0.13 && !this.cave.places[i].into[Math.round(this.x)]) {
          this.bump(i, 0.1); if (this.powder > 0) this.powder--;
          this.lane = this.cave.places[i].into.reduce((b, ok, k) => (ok && (b < 0 || Math.abs(k - this.x) < Math.abs(b - this.x)) ? k : b), -1);
        }
        if (was < p && this.pos >= p && this.held > 0.12) { if (this.powder > 0) { this.powder--; this.lit[i] = true; this.news.push({ kind: 'pour', at: i }); if (!this.powder) this.news.push({ kind: 'empty' }); } }
      }
      if (this.pos >= this.deep) { this.ore += this.cave.big; this.phase = 'turn'; this.lane = 1; this.news.push({ kind: 'dark', worth: this.cave.big }); }
      return;
    }
    this.pos = Math.max(0, this.pos - dt / BACK_TIME);
    if (this.next < this.order.length) {
      const i = this.order[this.next], p = this.backPos(this.next);
      if (this.cave.eyes >= 0 && !this.forked && i === this.cave.eyes && this.pos <= p + 0.5) {
        this.forked = true;
        if (Math.round(this.x) === 2) { this.short = true; this.order.splice(this.next, 3, -1); this.pos -= 2; this.news.push({ kind: 'fork' }); }
        return;
      }
      if (this.pos <= p + 0.13) {
        const ok = this.backAt(i);
        if (!ok[Math.round(this.x)]) { this.hits++; this.bump(i, this.gear.spill); this.lane = ok.reduce((b, o, k) => (o && (b < 0 || Math.abs(k - this.x) < Math.abs(b - this.x)) ? k : b), -1); if (this.hits >= this.gear.hits) { this.ore = Math.floor(this.ore / 2); this.phase = 'carried'; this.news.push({ kind: 'carried' }); } }
        else { this.news.push({ kind: i >= 0 && this.lit[i] ? 'safe' : 'blind', at: i }); if (i < 0) { this.ore += 6; this.news.push({ kind: 'pick', worth: 6 }); } }
        this.next++;
      }
    }
    if (this.pos <= 0 && this.phase === 'back') { this.phase = 'home'; this.news.push({ kind: 'home' }); }
  }
}
