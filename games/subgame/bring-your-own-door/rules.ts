// The run through the house, without any picture: one door, the girl who carries it, the men behind her, water, wind and heat.

import { at, back, beside, bit, D, far, L, opens, R, RH, route, RW, TOP, turned, U, ways, type Fit, type Goal, type Kind, type Level, type Plan, type Side } from './house';

export const DT = 1 / 60, G = 26, V = 9.95, CLIMB = 1.6;
/** What a hand does in one step: a stick, and three keys at the moment they go down; `hold` push stays down, `keep` door stays down. */
export interface Keys { x: number; y: number; jump: boolean; door: boolean; push: boolean; hold: boolean; keep?: boolean }
export interface Room { id: number; p: Plan; pos: number; w: number; cool: number; thick: number[]; seen: boolean; last: number; fell: number; wob: number }
export type HeroState = 'free' | 'place' | 'pass' | 'pull' | 'stun' | 'held' | 'done';
export interface Man { id: number; k: Kind; r: Room; x: number; y: number; vx: number; vy: number; face: number; st: 'away' | 'rattle' | 'run' | 'pass' | 'slam' | 'stun' | 'stuck' | 'leave' | 'brick' | 'count' | 'edge' | 'home' | 'blow' | 'wait'; t: number; side: Side; to: Room | null; hop: number; blown: number; rung: boolean; ups: boolean }
export interface Doll { r: Room; x: number; y: number; vx: number; vy: number; face: number; t: number; go: boolean; seen: number; own: Room }
export interface Guard { r: Room; x: number; t: number; out: number; face: number }
export interface Ball { r: Room; x: number; y: number; vx: number; mine: boolean }
export interface News { k: string; x: number; y: number; n: number; s?: string }
const SPEED: Record<Kind, number> = { man: 4.6, fat: 3.8, ladder: 4.2, whistle: 4.6, small: 5.4, mason: 3.6, lord: 5 }, clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
export const horseAt = (t: number, fast: boolean): number => 1.25 - 1.0 * Math.cos((t * 6.283) / (fast ? 3 : 4.4));

export class House {
  t = 0; over = ''; hero; door: { r: Room; side: Side; x: number; age: number } | null = null; rooms: (Room | null)[]; men: Man[] = []; dolls: Doll[] = []; guards: Guard[] = []; balls: Ball[] = [];
  goal = 0; quiet = false; caught = 0; followed = 0; walls = 0; clean = 0; puts = 0; told: News[] = []; turnT = 0; turnN = 0; old: { r: Room; x: number; y: number; vx: number; vy: number; st: 'sit' | 'on' | 'walk'; t: number } | null = null;
  thief: { r: Room; x: number; y: number; i: number; t: number; st: 'run' | 'trip' | 'done' } | null = null; chair = false; home: Room; darkRow = -1; catT = 0; close = 0; private rnd: () => number; private seed: number; private lastMan = -9;
  constructor(readonly s: Level, readonly fits: Fit[] = [], seed = 1, carry: { kind: Kind; t: number }[] | null = null) {
    this.seed = seed; this.rnd = () => { this.seed = (this.seed * 16807 + 11) % 2147483647; return this.seed / 2147483647; }; this.rooms = s.rooms.map((p, i) => (p ? { id: i, p: p, pos: i, w: p.w ?? 0, cool: 0, thick: [0, 0, 0, 0], seen: false, last: -1, fell: 0, wob: 0 } : null));
    this.home = this.rooms[s.start]!; this.hero = { r: this.home, x: RW / 2, y: 0, vx: 0, vy: 0, face: 1, st: 'free' as HeroState, t: 0, to: null as Room | null, side: L as Side, up: false, shield: false, cd: 0, safe: 0, ground: true, call: 0, dbl: false, back: 0, since: 0 };
    s.men.forEach((k, i) => { const m = this.man(k, i); m.t = s.puts ? 0.5 + i : carry?.[i] ? Math.max(4, carry[i].t) : s.rush ? 9 + 20 * Math.floor(i / 2) + 1.5 * (i % 2) : 9.5 + 2.4 * i; if (k === 'lord') { m.st = 'count'; m.t = 12; } this.men.push(m); });
    for (const r of this.rooms) if (r) { if (r.p.t === 'doll') this.dolls.push({ r: r, x: RW / 2, y: 0, vx: 0, vy: 0, face: 1, t: 0, go: false, seen: 0, own: r }); if (r.p.t === 'guard') this.guards.push({ r: r, x: r.p.h < 3.5 ? 5.9 : 1.1, t: 1.5, out: 0, face: 1 }); }
    if (s.goals[0]?.[0] === 'door') this.steal();
  }
  has(f: Fit): boolean { return this.fits.includes(f); }
  private man(k: Kind, i: number): Man { return { id: i, k: k, r: this.home, x: 3, y: 0, vx: 0, vy: 0, face: 1, st: 'away', t: 9, side: L, to: null, hop: 0, blown: 0, rung: false, ups: false }; }
  wx(r: Room, x: number): number { return (r.pos % this.s.cols) * RW + x; }
  wy(r: Room, y: number): number { return Math.floor(r.pos / this.s.cols) * RH + y; }
  private say(k: string, r: Room = this.hero.r, x = this.hero.x, y = this.hero.y, n = 0, s?: string): void { this.told.push({ k: k, x: this.wx(r, x), y: this.wy(r, y), n: n, s: s }); }
  get plans(): (Plan | null)[] { return this.rooms.map((r) => (r ? r.p : null)); }
  beside(r: Room, s: Side): Room | null { const q = beside(this.s, r.pos, s); return q < 0 ? null : this.rooms[q]; }
  /** Why no door goes there: '' it does, 'out' the end of the house, 'solid', 'mirror', 'thick'. */
  why(r: Room, s: Side): string { const q = this.beside(r, s); if (!q) return 'out'; if ((r.p.m ?? 0) & bit(s) || (q.p.m ?? 0) & bit(back(s))) return 'mirror'; if (!opens(this.s, this.plans, r.pos, s)) return 'solid'; return r.thick[s] > 0 || q.thick[back(s)] > 0 ? 'thick' : ''; }
  /** Ways that stand open from this room now. */
  links(r: Room): { side: Side; x: number; to: Room; door: boolean }[] {
    const out: { side: Side; x: number; to: Room; door: boolean }[] = [], d = this.door; if (d && d.age >= 0) { const q = this.beside(d.r, d.side); if (q) { if (d.r === r) out.push({ side: d.side, x: d.x, to: q, door: true }); else if (q === r) out.push({ side: back(d.side), x: d.side < 2 ? RW - d.x : d.x, to: d.r, door: true }); } }
    for (const s of [L, R] as Side[]) if (r.fell & bit(s)) { const q = this.beside(r, s); if (q) out.push({ side: s, x: s ? RW : 0, to: q, door: false }); } return out;
  }
  water(r: Room): number { return r.w * 3.4; }
  hot(r: Room): boolean { return r.p.t === 'hot' && r.cool <= 0; }
  steamOn(r: Room): boolean { return r.p.t === 'steam' && (this.t + r.id * 1.7) % 5 < 2 && !this.links(r).length; }
  /** Things one can stand on in a room: x, half width, height. All of them are passed from below. */
  tops(r: Room): [number, number, number][] { const o: [number, number, number][] = []; if (r.p.c) o.push([r.p.c, 0.85, CLIMB]); if (r.p.t === 'horse') o.push([RW / 2, 0.95, horseAt(this.t + r.id, !!this.s.turn)]); for (const m of this.men) if (m.st === 'stuck' && (m.r === r || m.to === r)) o.push([m.r === r ? m.x : m.side ? 0.6 : RW - 0.6, 0.75, 1.35]); if (this.chair && r === this.hero.r && !r.p.c) o.push([RW / 2, 0.6, 1.5]); return o; }
  hole(r: Room): boolean { return r.p.t === 'hole' && !!this.beside(r, D); }
  private fall(e: { r: Room; x: number; y: number; vx: number; vy: number }): boolean {
    const was = e.y; e.vy -= G * DT; e.y += e.vy * DT; e.x = clamp(e.x + e.vx * DT, 0.5, RW - 0.5); if (e.y > TOP - 1.3) { e.y = TOP - 1.3; e.vy = Math.min(0, e.vy); } if (e.vy > 0) return false;
    let g = this.hole(e.r) && Math.abs(e.x - RW / 2) < 1.65 ? -99 : 0; for (const [x, w, h] of this.tops(e.r)) if (Math.abs(e.x - x) < w && was >= h - 0.16 && h > g) g = h; if (e.r.w > 0.2) g = Math.max(g, this.water(e.r) - 0.55); if (e.y <= g) { e.y = g; e.vy = 0; return true; }
    if (e.y < -0.5) { const q = this.beside(e.r, D); if (q) { e.r = q; e.y = TOP - 1.3; e.vy = -3; } } return false;
  }
  /** Where a door would go now: the stick chooses floor or ceiling, else the wall in front. */
  aim(k: { x: number; y: number }): { side: Side; x: number; why: string } | null {
    const h = this.hero; let side: Side = h.face > 0 ? R : L, x = h.face > 0 ? RW : 0; if (k.y < -0.55 && Math.abs(k.y) > Math.abs(k.x)) { side = D; x = clamp(h.x, 1, RW - 1); } else if (k.y > 0.55 && k.y > Math.abs(k.x)) { side = U; x = clamp(h.x, 1, RW - 1); } else if (Math.abs(k.x) > 0.3) { side = k.x > 0 ? R : L; x = k.x > 0 ? RW : 0; }
    if (side < 2 && Math.abs(h.x - x) > 2.4) return null; const why = this.why(h.r, side) || (side === U && h.y < 1.2 ? 'high' : side === D && (h.y > 0.3 && h.r.w <= 0.2 || this.hole(h.r)) ? 'stand' : ''); return { side: side, x: x, why: why };
  }
  get running(): number { return this.men.filter((m) => m.st === 'run' || m.st === 'pass').length; }
  goalNow(): [Goal, number, number] | null { return this.s.goals[this.goal] ?? null; }
  /** The room a goal lies in, wherever that room stands by now. */
  roomOf(i: number): Room { return this.rooms.find((r) => r?.id === i)!; }

  step(k: Keys): void {
    if (this.over) return; this.t += DT; const h = this.hero; this.turn(); if (this.door) this.door.age += DT; if (this.s.dark) { const row = this.s.rows - 1 - Math.floor(this.t / this.s.dark); if (row !== this.darkRow && row >= 0 && this.t > this.s.dark) { this.darkRow = row; this.say('dark', h.r, h.x, h.y, row); } }
    for (const r of this.rooms) if (r) { r.cool = Math.max(0, r.cool - DT); for (let s = 0; s < 4; s++) r.thick[s] = Math.max(0, r.thick[s] - DT); } this.flows(); this.heroStep(k); for (const m of this.men) this.manStep(m); this.others(); this.goals();
  }
  isDark(r: Room): boolean { return !!this.s.dark && this.t > this.s.dark && Math.floor(r.pos / this.s.cols) > this.s.rows - 1 - Math.floor(this.t / this.s.dark); }

  // ───────── the girl and her door ─────────
  private heroStep(k: Keys): void {
    const h = this.hero; h.cd = Math.max(0, h.cd - DT); h.safe = Math.max(0, h.safe - DT); h.t -= DT; h.back = Math.max(0, h.back - DT);
    if (h.st === 'held') { if (h.t <= 0) this.again(); return; }
    if (h.st === 'pass') { if (h.t <= 0) this.arrive(k); return; }
    if (h.st === 'place') { h.vx = 0; if (h.t <= 0) { h.st = 'free'; if (this.door) { this.door.age = 0; h.safe = Math.max(h.safe, 0.1); this.say('open', this.door.r, this.door.x, this.door.side === U ? TOP : 0); } } }
    if (h.st === 'pull') { h.vx = 0; if (h.t <= 0) { h.st = 'free'; this.takeAway(); } }
    if (h.st === 'stun' && h.t <= 0) h.st = 'free';
    const inHand = !this.door && !this.thief && h.st !== 'place', deep = h.r.w > 0.45, fast = deep ? (inHand ? 4 : 2.6) : this.old?.st === 'on' ? 4.2 : this.thief ? 5.4 : 5, can = h.st === 'free';
    h.shield = can && k.hold && inHand && this.old?.st !== 'on'; const v = can ? (Math.abs(k.x) > 0.2 ? Math.sign(k.x) * Math.min(1, Math.abs(k.x) * 1.3) * fast * (h.shield ? 0.5 : 1) * (h.r.w > 0.2 && !deep ? 0.7 : 1) : 0) : h.st === 'stun' ? h.vx * 0.94 : 0;
    h.vx += (v - h.vx) * (h.ground ? 0.35 : 0.16); if (Math.abs(k.x) > 0.2 && can && !(h.shield && h.vx * h.face < 0)) h.face = Math.sign(k.x);
    const wind = this.push(h.r); if (wind) h.vx += wind.v * DT * (wind.wet ? 9 : 16) * (h.ground ? 1 : 1.5); if (h.r.p.t === 'wind' && !h.ground) h.vx += Math.sign(h.vx) * 7 * DT; if (this.steamOn(h.r) && Math.abs(h.x - RW / 2) < 0.95 && !(this.has('tin') && h.shield) && h.st !== 'stun') { h.st = 'stun'; h.t = 0.5; h.vx = Math.sign(h.x - RW / 2 || -h.face) * 7; h.vy = 3; this.say('steam'); } if (this.hot(h.r) && Math.abs(h.x - RW / 2) < 0.55 && h.y < 0.75 && !(this.has('tin') && h.shield) && h.st !== 'stun') { h.st = 'stun'; h.t = 0.5; h.vx = Math.sign(h.x - RW / 2 || -h.face) * 6; h.vy = 4; this.say('burn'); }
    if (can && k.jump) { const up = this.links(h.r).find((q) => q.side === U && Math.abs(q.x - h.x) < 1); if (up) { this.go(U, up.x, up.to); return; } if (h.ground) { h.vy = V * (inHand ? 1 : 1.05) * (this.old?.st === 'on' ? 0.94 : 1); h.ground = false; this.say('jump'); } }
    if (can && k.y > 0.6) { const up = this.links(h.r).find((q) => q.side === U && Math.abs(q.x - h.x) < 0.8); if (up && h.y > 0.9) { this.go(U, up.x, up.to); return; } }
    const was = h.vy, ground = this.fall(h); if (ground && !h.ground && was < -9) { this.say('land'); if (was < -13 && !this.has('pad') && h.r.w < 0.2 && h.st === 'free') { h.st = 'stun'; h.t = 0.28; h.vx = 0; } } h.ground = ground;
    if (h.st === 'free') { for (const q of this.links(h.r)) if (q.door ? !(h.st as string === 'pull') : true) { if (q.side < 2 && (h.y < 1.5 || h.r.w > 0.2) && (q.side ? h.x > RW - 0.95 && k.x > 0.25 : h.x < 0.95 && k.x < -0.25)) { this.go(q.side, q.x, q.to); return; } if (q.side === D && ground && Math.abs(h.x - q.x) < 0.55 && h.back <= 0 && (h.y < 0.3 || h.r.w > 0.2)) { this.go(D, q.x, q.to); return; } } this.shoulder(); }
    if (k.push && can) { this.low = k.y < -0.55; this.shove(); } if (k.door && can) this.use(k); h.call = this.door && k.keep && h.st === 'free' && !this.near() ? h.call + DT : 0; if (h.call > 1.1) { h.call = 0; this.door = null; this.say('fetch'); this.doorBack(); }
  }
  private near(): boolean { const d = this.links(this.hero.r).find((q) => q.door), reach = this.has('handle') ? 4.2 : 2.3; return !!d && Math.abs(d.x - this.hero.x) < reach; }
  private use(k: Keys): void {
    const h = this.hero; if (this.thief) { this.say('nodoor'); return; } if (this.door) { if (this.door.age < 0) return; if (!this.near()) { this.say('far'); return; } h.st = 'pull'; h.t = this.has('pulley') ? 0.18 : 0.25; h.face = Math.sign((this.links(h.r).find((q) => q.door)?.x ?? h.x) - h.x) || h.face; this.say('grab'); return; }
    if (this.turnT > 0) { this.say('turning'); return; } if (this.s.puts && this.puts >= this.s.puts) { this.say('noputs'); return; } const a = this.aim(k); if (!a) { this.say('walk'); return; }
    if (a.why) { const lord = this.men.find((m) => m.st === 'edge' && m.r === h.r && m.side === a.side); if (!lord) { this.say('no', h.r, a.x, h.y, a.side, a.why); return; } }
    const lord = this.men.find((m) => m.st === 'edge' && m.r === h.r && m.side === a.side); if (lord) { lord.st = 'home'; lord.t = 9; this.say('home', h.r, a.x, 1); return; }
    this.door = { r: h.r, side: a.side, x: a.x, age: -1 }; h.st = 'place'; h.t = this.has('oil') ? 0.22 : 0.3; this.door.age = -h.t - 0.001; if (a.side < 2) h.face = a.side ? 1 : -1; this.puts++; this.say('put', h.r, a.x, a.side === U ? TOP : 0, a.side);
  }
  private go(side: Side, x: number, to: Room): void { const h = this.hero; h.st = 'pass'; h.t = 0.25; h.side = side; h.to = to; h.up = side === U; if (side > 1) h.x += (x - h.x) * 0.7; h.vx = h.vy = 0; this.say('pass', h.r, x, side === U ? TOP : 0, side); }
  private arrive(k: Keys): void {
    const h = this.hero, from = h.r, to = h.to!; h.r = to; h.to = null; h.since = this.t; h.st = 'free'; h.t = 0; h.ground = true; this.walls++; from.last = h.side; to.last = back(h.side); if (h.side === L) h.x = RW - 0.75; else if (h.side === R) h.x = 0.75; else if (h.side === D) { h.y = TOP - 1.35; h.vy = -1; h.ground = false; } else { h.y = 0; h.back = 0.5; h.x += h.x < RW / 2 ? 1.05 : -1.05; if (this.hole(to)) h.x = (Math.abs(k.x) > 0.3 ? k.x < 0 : h.x < RW / 2) ? 0.75 : RW - 0.75; } if (h.side < 2) h.y = 0;
    if (!to.seen) { to.seen = true; } if (this.old?.st === 'on') { this.old.r = to; } this.say('in', to, h.x, h.y, h.side); const d = this.door;
    if (d && this.has('double') && !h.dbl && h.side < 2 && k.x * (h.side ? 1 : -1) > 0.5 && !this.why(to, h.side) && !this.s.puts) { h.dbl = true; this.takeAway(true); this.door = { r: to, side: h.side, x: h.side ? RW : 0, age: 0 }; h.x = h.side ? RW - 1.1 : 1.1; this.say('double', to, h.x, 1); } else h.dbl = false;
  }
  /** The door is pulled out of the wall; whoever was running at it meets the wall. */
  private takeAway(quick = false): void {
    const d = this.door; if (!d) return; const q = this.beside(d.r, d.side)!; let n = 0; for (const m of this.men) {
      if (m.st === 'pass' && m.to && this.sameDoor(m)) { if (m.k === 'fat') { m.st = 'stuck'; m.t = 6; m.x = m.side === R ? RW - 0.6 : m.side === L ? 0.6 : m.x; m.y = 0; this.say('stuck', m.r, m.x, 1); } else { m.st = 'slam'; m.t = 1.6; n++; this.say('slam', m.r, m.x, m.y, m.side); } }
      else if (m.st === 'run' && (m.r === d.r || m.r === q)) { const s = m.r === d.r ? d.side : back(d.side), x = s < 2 ? (s ? RW : 0) : d.x; if (m.r !== this.hero.r && Math.abs(m.x - x) < 3.6) { m.st = 'slam'; m.t = 1.6; m.side = s; m.x = s === L ? 0.45 : s === R ? RW - 0.45 : x; m.vx = 0; if (s > 1) m.y = 0; n++; this.say('slam', m.r, m.x, m.y, s); } }
    }
    this.door = null; this.clean++; this.close = n; this.say('pull', this.hero.r, this.hero.x, this.hero.y, n); if (!quick) for (const m of this.men) if (m.k === 'lord' && m.st === 'wait') { m.st = 'count'; m.t = 3; }
  }
  private doorBack(): void { this.door = null; for (const m of this.men) if (m.k === 'lord' && m.st === 'wait') { m.st = 'count'; m.t = 3; } }
  private sameDoor(m: Man): boolean { const d = this.door!; return (m.r === d.r && m.side === d.side) || (m.r === this.beside(d.r, d.side) && m.side === back(d.side)); }
  private shoulder(): void { const h = this.hero, r = h.r; for (const s of [L, R] as Side[]) { const q = this.beside(r, s); if (!q || r.fell & bit(s)) continue; if (!((r.p.f ?? 0) & bit(s) || (q.p.f ?? 0) & bit(back(s)))) continue; if (s ? h.x > RW - 0.62 && h.vx > 2 : h.x < 0.62 && h.vx < -2) { r.fell |= bit(s); q.fell |= bit(back(s)); this.say('fake', r, s ? RW : 0, 1, s); } } }
  private shove(): void {
    const h = this.hero; if (this.old && this.old.r === h.r && this.old.st !== 'walk') { if (this.old.st === 'on' && this.low) { this.old.st = 'sit'; this.old.x = clamp(h.x + h.face * 0.8, 0.6, RW - 0.6); this.old.y = h.y; h.cd = 0.3; this.say('down'); return; } if (this.old.st !== 'on' && Math.abs(this.old.x - h.x) < 1.2) { this.old.st = 'on'; this.say('carry'); return; } }
    if (this.door || this.thief || h.cd > 0) return; h.cd = 0.7; this.say('shove'); for (const m of this.men) if (m.r === h.r && (m.st === 'run' || m.st === 'blow' || m.st === 'brick') && (m.x - h.x) * h.face > -0.4 && Math.abs(m.x - h.x) < 1.7 && Math.abs(m.y - h.y) < 1.4) { m.st = 'stun'; m.t = m.k === 'fat' ? 0.9 : 1.25; m.vx = h.face * (this.has('spring') ? 13 : 8.5) * (m.k === 'fat' ? 0.6 : 1); m.vy = 4; this.say('hit', m.r, m.x, 1); }
    for (const q of this.dolls) if (q.r === h.r && (q.x - h.x) * h.face > 0 && Math.abs(q.x - h.x) < 1.7) { q.t = 3; this.say('hit', q.r, q.x, 1); } for (const b of this.balls) if (b.r === h.r && !b.mine && (b.x - h.x) * h.face > 0 && Math.abs(b.x - h.x) < 1.6) { b.vx = h.face * 11; b.mine = true; this.say('bat'); }
  }
  private catch(): void { const h = this.hero; if (h.safe > 0 || h.st === 'held' || h.st === 'pass') return; h.st = 'held'; h.t = 1.5; h.vx = 0; this.caught++; if (this.old?.st === 'on') this.old.st = 'sit'; this.say('caught'); }
  private again(): void {
    const h = this.hero; h.r = this.home; h.x = RW / 2; h.y = 0; h.vx = h.vy = 0; h.st = 'free'; h.safe = 2; h.shield = false; if (!this.thief) this.door = null; this.balls = []; for (const m of this.men) { if (m.k === 'lord') { m.st = 'count'; m.t = 7; } else { m.st = 'away'; m.t = 5 + 2.2 * m.id + this.rnd(); m.to = null; } }
    for (const q of this.dolls) { q.r = q.own; q.x = RW / 2; q.y = 0; q.go = false; q.t = 1; } if (this.old && this.goalAt('old')) { this.old.st = 'sit'; this.old.r = this.home; this.old.x = RW / 2 + 1.2; this.old.y = 0; } if (this.s.puts) { this.over = 'again'; } this.say('again');
  }
  private goalAt(g: Goal): boolean { return this.s.goals.slice(0, this.goal).some((q) => q[0] === g); }

  // ───────── the men ─────────
  private off(m: Man, t: number): void { m.st = 'away'; m.t = t * (this.isDark(this.hero.r) ? 0.65 : 1); m.to = null; m.vx = 0; }
  private manStep(m: Man): void {
    const h = this.hero; m.t -= DT; if (m.k === 'lord' && this.lord(m)) return;
    if (m.st === 'away') { if (m.t > 0) return; const r = h.to ?? h.r; if (h.st === 'held' || this.t - this.lastMan < 1.3 || r.w > 0.3 || (Math.abs(h.x - r.p.h) < 1.2 && m.t > -1.2)) return; this.lastMan = this.t; m.r = r; m.x = r.p.h; m.y = 0; m.vx = m.vy = 0; m.st = 'rattle'; m.t = 0.9; m.side = L; this.say('rattle', r, m.x, 0.6); return; }
    if (m.st === 'rattle') { if (m.t <= 0) { m.st = 'run'; this.say('out', m.r, m.x, 0.6, m.id, m.k); if (m.k === 'whistle') m.blown = 1.4; } return; }
    if (m.st === 'stuck') { if (m.t <= 0) this.off(m, 5); return; } if (m.st === 'slam') { if (m.t <= 0) { m.st = 'leave'; m.y = 0; } return; }
    if (m.st === 'pass') { if (m.t <= 0) { m.r = m.to!; m.to = null; m.st = 'run'; if (m.side === L) m.x = RW - 0.7; else if (m.side === R) m.x = 0.7; else if (m.side === D) m.y = TOP - 1.4; else m.y = 0; m.vy = 0; if (m.rung) this.followed++; this.say('follow', m.r, m.x, m.y); } return; }
    if (m.st === 'stun') { m.vx *= 0.95; this.fall(m); if (m.t <= 0) m.st = 'run'; return; }
    if (m.st === 'blow') { m.vx = 0; if (m.t <= 0) { m.st = 'run'; for (const q of this.men) if (q.st === 'away') q.t = Math.min(q.t, 1.5 + this.rnd()); this.say('blown', m.r, m.x, 1.5); } return; }
    if (m.st === 'brick') { m.vx = 0; if (m.t <= 0) { m.r.thick[m.side] = 30; m.r.last = -1; m.st = 'run'; this.say('bricked', m.r, m.x, 1, m.side); } return; }
    const wash = this.push(m.r); if (wash?.wet && Math.abs(wash.v) > 1) { this.say('washed', m.r, m.x, 0.5); this.off(m, 8); return; } if (m.r.w > 0.35) { this.say('washed', m.r, m.x, 0.5); this.off(m, 6); return; }
    const v = SPEED[m.k]; let to = -1;
    if (m.st === 'leave') { to = m.r.p.h; if (Math.abs(m.x - to) < 0.25) { this.say('gone', m.r, m.x, 0.5); this.off(m, (m.ups && m.k === 'ladder' ? 1.6 : 4.2) + 3 * this.rnd()); return; } }
    else if (m.r === h.r && h.st !== 'pass') {
      to = h.x; if (m.k === 'whistle' && m.blown > 0) { m.blown -= DT; if (m.blown <= 0) { m.st = 'blow'; m.t = 0.8; this.say('blow', m.r, m.x, 1.4); return; } }
      if (m.k === 'mason' && m.r.last >= 0 && m.r.last < 2 && !m.r.thick[m.r.last] && Math.abs(m.x - h.x) > 2 && ways(this.s, this.plans, m.r.pos).filter(([s]) => !this.why(m.r, s)).length >= 3) { const x = m.r.last ? RW - 0.6 : 0.6; to = x; if (Math.abs(m.x - x) < 0.3) { m.st = 'brick'; m.side = m.r.last as Side; m.t = 2; return; } }
      if (h.y > m.y + 1 && Math.abs(m.x - h.x) < 1) { m.hop += DT; if (m.hop > 0.55) { m.hop = 0; m.vy = V; } } else m.hop = 0;
      const dx = h.x - m.x; if (Math.abs(dx) < 0.55 && Math.abs(h.y - m.y) < 1.05 && h.safe <= 0) { if (h.shield && -dx * h.face > 0) { m.st = 'stun'; m.t = m.k === 'small' ? 1.4 : 0.9; m.vx = -Math.sign(dx) * (m.k === 'small' ? 9 : 6); m.vy = 3; this.say('block', m.r, m.x, 1); return; } this.catch(); if (this.hero.st === 'held') for (const q of this.men) if (q.r === m.r && q.st === 'run') { q.st = 'leave'; } return; }
    } else {
      const q = this.links(m.r).find((n) => n.to === (h.to ?? h.r)) ?? (this.links(m.r).find((n) => !n.door)); if (q && (h.st !== 'held')) { to = q.side < 2 ? (q.side ? RW : 0) : q.x; if (Math.abs(m.x - to) < 0.75 && (q.side !== U || m.k === 'ladder' || m.r.p.c || m.hop > 0.9)) { if (this.has('bell') && q.door && !this.bell) { this.bell = true; m.st = 'stun'; m.t = 1; m.vx = 0; this.say('ring', m.r, m.x, 1); return; } m.st = 'pass'; m.rung = q.door; m.side = q.side; m.to = q.to; m.hop = 0; m.t = q.door ? (m.k === 'fat' ? 1 : m.k === 'small' ? 0.12 : 0.4) + (this.has('bolt') ? 1.5 : 0) : 0.2; return; } if (Math.abs(m.x - to) < 0.75) m.hop += DT; }
      else { m.ups = h.up; m.st = 'leave'; return; }
    }
    const dx = to - m.x; m.face = Math.sign(dx) || m.face; m.vx += (Math.abs(dx) < 0.1 ? 0 : Math.sign(dx) * v * (m.st === 'leave' ? 0.7 : 1) - m.vx) * 0.2; if (wash) m.vx += wash.v * DT * 14; if (this.steamOn(m.r) && Math.abs(m.x - RW / 2) < 0.9) { m.st = 'stun'; m.t = 1; m.vx = Math.sign(m.x - RW / 2) * 7; } this.fall(m);
    const d = this.links(m.r).find((q) => q.side === D && Math.abs(q.x - m.x) < 0.5); if (d && m.y < 0.1) { m.st = 'pass'; m.rung = d.door; m.side = D; m.to = d.to; m.t = 0.1; }
  }
  private bell = false; private low = false;
  /** The owner of the house has a door of his own. True when that was all for this step. */
  private lord(m: Man): boolean {
    const h = this.hero; if (m.st === 'wait') return true; if (m.st === 'home') { if (m.t <= 0) { m.st = 'count'; m.t = 3; } return true; }
    if (m.st === 'count') { if (m.t > 0 || h.st === 'pass' || h.st === 'held') return true; const r = h.r, first: Side = h.face > 0 ? R : L, list = ([first, back(first), U] as Side[]).filter((s) => s !== m.side || m.to === null).filter((s) => s === U || !this.why(r, s)), s = list[0] ?? U; m.r = r; m.side = s; m.to = r; m.st = 'edge'; m.t = 1.5; this.say('edge', r, s === U ? RW / 2 : s ? RW : 0, s === U ? TOP : 1, s); return true; }
    if (m.st === 'edge') { if (m.t > 0) return true; m.st = 'run'; m.x = m.side === U ? RW / 2 : m.side ? RW - 0.7 : 0.7; m.y = m.side === U ? TOP - 1.4 : 0; m.vx = m.vy = 0; m.hop = 0; this.say('lord', m.r, m.x, m.y); return true; }
    if (m.st === 'slam' && m.t > 0 || m.st === 'stun' || m.st === 'pass') return false; if (m.st === 'leave' || (m.r !== h.r && h.st !== 'pass' && !this.links(m.r).some((q) => q.to === h.r))) { m.st = 'count'; m.t = 3; this.say('gone', m.r, m.x, 1); return true; } return m.st === 'slam';
  }

  // ───────── water, wind, dolls, balls, the old man, the thief ─────────
  /** What pushes people in a room now: water or wind through an open way. v > 0 pushes to the right. */
  push(r: Room): { v: number; wet: boolean } | null { for (const q of this.links(r)) { const dw = r.w - q.to.w; if (q.side < 2 && Math.abs(dw) > 0.12) { const out = q.side ? 1 : -1; return { v: out * Math.sign(dw) * clamp(Math.abs(dw) * 6, 1.2, 4), wet: true }; } if (q.side < 2 && (r.p.t === 'wind') !== (q.to.p.t === 'wind')) { const out = q.side ? 1 : -1; return { v: r.p.t === 'wind' ? out * 2.6 : -out * 2.6, wet: false }; } } return null; }
  private flows(): void {
    for (const r of this.rooms) { if (!r) continue; if (r.p.t === 'spring') r.w += (0.85 - r.w) * 0.35 * DT; else if (r.w > 0 && r.p.t !== 'bare') r.w = Math.max(0, r.w - 0.012 * DT); }
    const d = this.door; if (!d || d.age < 0) return; const q = this.beside(d.r, d.side); if (!q) return; const [a, b] = d.side === U ? [q, d.r] : [d.r, q]; if (d.side > 1) { const f = Math.min(a.w, Math.max(0, 0.95 - b.w), 0.42 * DT); a.w -= f; b.w += f; } else { const f = clamp((a.w - b.w) * 0.5, -0.4 * DT, 0.4 * DT); a.w -= f; b.w += f; }
    for (const [m, n] of [[a, b], [b, a]]) if (m.p.t === 'cold' && n.p.t === 'hot') { if (n.cool <= 0) this.say('cooled', n, RW / 2, 1); n.cool = 15; }
  }
  private others(): void {
    const h = this.hero; for (const q of this.dolls) { q.t = Math.max(0, q.t - DT); if (q.r !== h.r) { const l = this.links(q.r).find((n) => n.to === h.r && n.side < 2 && n.door); if (l && q.go) { q.vx = (l.side ? 1 : -1) * 4; this.fall(q); if (l.side ? q.x > RW - 0.7 : q.x < 0.7) { q.r = l.to; q.x = l.side ? 0.7 : RW - 0.7; this.followed++; } } else q.go = false; continue; } const dark = this.isDark(q.r), away = (q.x - h.x) * h.face < 0; q.seen = away ? q.seen + DT : 0; const go = q.t <= 0 && this.t - h.since > 0.7 && (q.seen > 0.45 || dark) && h.st !== 'held' && h.st !== 'pass'; if (go && !q.go) this.say('doll', q.r, q.x, 1); q.go = go; if (!go) { q.vx = 0; this.fall(q); continue; } q.face = Math.sign(h.x - q.x) || 1; q.vx = q.face * (dark ? 2.4 : 3.6); this.fall(q); if (Math.abs(q.x - h.x) < 0.5 && Math.abs(q.y - h.y) < 1 && h.safe <= 0) { if (h.shield && (q.x - h.x) * h.face > 0) q.t = 2; else this.catch(); } }
    for (const g of this.guards) { g.out = Math.max(0, g.out - DT); if (g.r !== h.r || g.out > 0 || h.st === 'held') { g.t = Math.max(g.t, 0.9); continue; } g.face = Math.sign(h.x - g.x) || 1; g.t -= DT; if (g.t <= 0) { g.t = 1.9; this.balls.push({ r: g.r, x: g.x + g.face * 0.6, y: 0.9, vx: g.face * 7, mine: false }); this.say('throw', g.r, g.x, 1); } }
    this.balls = this.balls.filter((b) => { b.x += b.vx * DT; if (b.x < 0.3 || b.x > RW - 0.3) { const l = this.links(b.r).find((q) => q.side === (b.x > 1 ? R : L)); if (l) { b.r = l.to; b.x = b.x > 1 ? 0.4 : RW - 0.4; return true; } this.say('ball', b.r, b.x, b.y); return false; } if (!b.mine && b.r === h.r && Math.abs(b.x - h.x) < 0.45 && Math.abs(b.y - h.y - 0.7) < 0.75 && h.st !== 'pass' && h.safe <= 0) { if (h.shield && b.vx * h.face < 0) { b.vx *= -1.4; b.mine = true; this.say('bat'); return true; } if (h.st !== 'held') { h.st = 'stun'; h.t = 0.6; h.vx = Math.sign(b.vx) * 4; this.say('bonk'); } return false; } if (b.mine) { const g = this.guards.find((q) => q.r === b.r && Math.abs(q.x - b.x) < 0.5 && q.out <= 0); if (g) { g.out = 6; this.say('guard', g.r, g.x, 1); return false; } const m = this.men.find((q) => q.r === b.r && q.st === 'run' && Math.abs(q.x - b.x) < 0.5); if (m) { m.st = 'stun'; m.t = 1.4; m.vx = Math.sign(b.vx) * 7; m.vy = 4; this.say('hit', m.r, m.x, 1); return false; } } return true; });
    const o = this.old; if (o) { if (o.st === 'on') { o.r = h.r; o.x = h.x; o.y = h.y; } else { const l = this.links(o.r).find((q) => q.to === h.r && q.side !== U); if (l && o.st === 'sit') { o.st = 'walk'; this.say('walk', o.r, o.x, 1); } if (o.st === 'walk') { if (!l) { o.st = 'sit'; o.vx = 0; } else { const x = l.side < 2 ? (l.side ? RW - 0.5 : 0.5) : l.x; o.vx = Math.abs(x - o.x) < 0.15 ? 0 : Math.sign(x - o.x) * 3; if (Math.abs(x - o.x) < 0.3) { o.t += DT; if (o.t > 0.4) { o.t = 0; o.r = l.to; o.x = l.side < 2 ? (l.side ? 0.9 : RW - 0.9) : o.x; o.y = l.side === D ? 2.4 : 0; o.vy = 0; o.vx = 0; o.st = 'sit'; } } } } else o.vx = 0; this.fall(o); } }
    const f = this.thief; if (f) { const path = this.s.thief!; f.t -= DT; if (f.r === h.r && Math.abs(f.x - h.x) < 0.8 && f.st !== 'done') { this.thief = null; this.say('caughtThief', h.r, h.x, h.y); this.finish(); return; } if (f.st === 'trip') { if (f.t <= 0) { f.st = 'run'; f.t = 2.6 + this.rnd(); } return; } if (f.t <= 0) { f.st = 'trip'; f.t = 1 + 0.12 * Math.min(12, this.t / 10); this.say('trip', f.r, f.x, 0); return; } const next = this.roomOf(path[(f.i + 1) % path.length]); let s = -1; for (const q of [0, 1, 2, 3] as Side[]) if (this.beside(f.r, q) === next) s = q; if (s < 0) { f.i = (f.i + 1) % path.length; return; } const x = s === L ? 0.4 : s === R ? RW - 0.4 : RW / 2; f.x += Math.sign(x - f.x) * Math.min(Math.abs(x - f.x), 5.6 * DT); if (Math.abs(x - f.x) < 0.05) { if (s < 2) { f.r.fell |= bit(s as Side); next.fell |= bit(back(s as Side)); } f.r = next; f.i = (f.i + 1) % path.length; f.x = s === L ? RW - 0.5 : s === R ? 0.5 : f.x; } }
  }
  private steal(): void { const p = this.s.thief!; this.door = null; this.thief = { r: this.roomOf(p[0]), x: RW / 2, y: 0, i: 0, t: 2.5, st: 'run' }; for (let i = 0; i < p.length; i++) { const a = this.roomOf(p[i]), b = this.roomOf(p[(i + 1) % p.length]); for (const s of [L, R] as Side[]) if (this.beside(a, s) === b) { a.fell |= bit(s); b.fell |= bit(back(s)); } } this.say('stolen'); }

  // ───────── the rooms turn, the aims of a stage ─────────
  private turn(): void {
    const q = this.s.turn; if (!q) return; if (this.turnT > 0) { this.turnT = Math.max(0, this.turnT - DT); return; } if (this.t < (this.turnN + 1) * q.every) return; if (this.hero.st === 'pass' || this.hero.st === 'pull' || this.men.some((m) => m.st === 'pass')) return;
    const d = this.door, to = d ? this.beside(d.r, d.side) : null; this.rooms = turned(this.rooms, q.rings); this.rooms.forEach((r, i) => { if (r) r.pos = i; }); this.turnN++; this.turnT = 1; this.say('turn'); for (const r of this.rooms) if (r) r.fell = 0; if (d && (this.beside(d.r, d.side) !== to || this.why(d.r, d.side))) { this.doorBack(); if (this.hero.st === 'place') this.hero.st = 'free'; this.say('snap'); }
  }
  private finish(): void { const g = this.goalNow(); if (!g) return; this.say('got', this.roomOf(g[1]), g[2], 1, this.goal, g[0]); if (g[0] === 'old') { this.old = { r: this.roomOf(g[1]), x: g[2], y: 0, vx: 0, vy: 0, st: 'sit', t: 0 }; } if (g[0] === 'chair') this.chair = true; this.goal++; this.home = this.hero.r; if (this.goal >= this.s.goals.length) { this.over = 'won'; this.hero.st = 'done'; this.say('won'); return; } if (this.s.goals[this.goal][0] === 'door') this.steal(); }
  private goals(): void {
    const h = this.hero, g = this.goalNow(); if (!g || this.over) return; const r = this.roomOf(g[1]); if (this.s.quiet && !this.quiet && h.r.id === this.s.quiet[0] && Math.abs(h.x - this.s.quiet[1]) < 0.9 && h.st === 'free') { this.quiet = true; this.say('quiet', h.r, h.x, 1); }
    if (g[0] === 'door') return; if (g[0] === 'tub') { if (r.w > 0.28) { r.w = Math.max(0, r.w - 0.2); this.finish(); } return; }
    if (this.has('flap') && this.door && this.door.age > 0 && (g[0] === 'bell' || g[0] === 'valve' || g[0] === 'lamp' || g[0] === 'gear') && this.links(h.r).some((q) => q.door && q.to === r)) { this.catT += DT; if (this.catT > 1.3) { this.catT = 0; this.say('cat', r, g[2], 1); const was = this.hero.r; this.finish(); this.home = was; return; } } else this.catT = 0;
    if (h.r !== r || h.st !== 'free' || Math.abs(h.x - g[2]) > 0.8 || h.y > 1.9) return; if (g[0] === 'hotvalve' && r.cool <= 0) return; if (this.old && (g[0] === 'exit' || g[0] === 'friend') && this.old.r !== r) return; this.finish();
  }
}
export { at, far, L, R, U, D, route };
