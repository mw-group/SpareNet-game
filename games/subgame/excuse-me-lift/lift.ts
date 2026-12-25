// Excuse Me, My Floor, the rules: a box of 3.2 by 2.6 metres, a door that opens for two seconds, round people who push. No pictures.
// Metres and seconds. The middle of the box is 0, 0; the door is in the left wall, sometimes in the right one.

export const KINDS = ['office', 'child', 'lady', 'strong', 'cart', 'vase', 'dog', 'water', 'twin', 'sleepy', 'choir', 'sofa'] as const;
export type Kind = typeof KINDS[number];
export const BODY: Record<Kind, { r: number; m: number }> = { office: { r: 0.23, m: 1 }, child: { r: 0.17, m: 0.6 }, lady: { r: 0.21, m: 0.8 }, strong: { r: 0.29, m: 1.6 }, cart: { r: 0.36, m: 2.6 }, vase: { r: 0.26, m: 1 }, dog: { r: 0.22, m: 1 }, water: { r: 0.3, m: 2 }, twin: { r: 0.19, m: 0.7 }, sleepy: { r: 0.24, m: 1.1 }, choir: { r: 0.22, m: 1 }, sofa: { r: 0.23, m: 1 } };
export const STOPS = 34, RIDE = 3, RUSH = 27, DOOR = 0.55, HALL = 1.05;
export function dice(seed: number): () => number { let s = (seed * 2654435761) >>> 0 || 7; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

// ── The fifteen buildings ──
export interface House { floors: number; crowd: [number, number]; guests: Partial<Record<Kind, number>>; gap: [number, number]; second?: [number, number]; need: number; open?: number; size?: number; both?: number; sides?: boolean; full?: number; quiet?: boolean; helpful?: boolean; choirEvery?: number }
export const HOUSES: House[] = [
  { floors: 6, crowd: [4, 6], guests: { lady: 1 }, gap: [3, 4], need: 6 },
  { floors: 7, crowd: [6, 8], guests: { lady: 1, child: 2 }, gap: [3, 4], need: 7 },
  { floors: 8, crowd: [8, 8], guests: { cart: 1, lady: 2 }, gap: [3, 4], need: 7 },
  { floors: 9, crowd: [8, 10], guests: { child: 3, sleepy: 1, lady: 1 }, gap: [2, 4], need: 8 },
  { floors: 10, crowd: [10, 10], guests: { strong: 2, sleepy: 2 }, gap: [2, 4], need: 7 },
  { floors: 12, crowd: [11, 12], guests: { cart: 1, strong: 2, lady: 2 }, gap: [2, 3], need: 9, full: 14 },
  { floors: 9, crowd: [10, 10], guests: { vase: 3, lady: 1 }, gap: [2, 3], need: 10 },
  { floors: 12, crowd: [11, 12], guests: { dog: 1, twin: 2, water: 1 }, gap: [2, 3], need: 10 },
  { floors: 8, crowd: [13, 14], guests: { child: 3 }, gap: [2, 3], need: 9, sides: true },
  { floors: 14, crowd: [12, 12], guests: { sleepy: 3, vase: 1 }, gap: [2, 4], second: [4, 6], need: 9 },
  { floors: 13, crowd: [13, 14], guests: { water: 2, twin: 4 }, gap: [2, 4], second: [4, 6], need: 9 },
  { floors: 10, crowd: [8, 10], guests: { choir: 6, vase: 1 }, gap: [2, 4], second: [4, 6], need: 10, quiet: true, choirEvery: 6 },
  { floors: 15, crowd: [12, 13], guests: { cart: 2, strong: 2 }, gap: [2, 4], second: [3, 6], need: 11, both: 4 },
  { floors: 16, crowd: [9, 10], guests: { lady: 4, dog: 1 }, gap: [2, 4], second: [4, 6], need: 11, open: 1.9, size: 0.9, helpful: true },
  { floors: 20, crowd: [8, 9], guests: { sofa: 2, cart: 1, water: 1 }, gap: [2, 4], second: [4, 6], need: 11 },
];
/** The hundred floors after the last building: everybody may come. */
export const TOWER: House = { floors: 100, crowd: [7, 14], guests: { lady: 1, child: 1, strong: 1, sleepy: 1, dog: 1, vase: 1, water: 1, cart: 1 }, gap: [2, 4], second: [4, 6], need: 0 };
/** The floor at a stop: up to the top and down again. */
export const floorAt = (h: House, stop: number): number => { const n = h.floors - 1, k = ((stop % (2 * n)) + 2 * n) % (2 * n); return 1 + (k <= n ? k : 2 * n - k); };
export const upAt = (h: House, stop: number): boolean => floorAt(h, stop + 1) > floorAt(h, stop);
/** Who comes in at a stop, for how many stops. Written down once for a building, so everybody meets the same day. */
export interface Come { kind: Kind; ride: number }
export function diary(h: House, seed: number, stops = STOPS): Come[][] {
  const r = dice(seed), all: Come[][] = [], leave: Kind[][] = Array.from({ length: stops + 60 }, () => []), now: Partial<Record<Kind, number>> = {}; let n = 0;
  for (let s = 0; s < stops; s++) {
    for (const k of leave[s]) { n--; now[k] = (now[k] ?? 0) - 1; } const list: Come[] = [], put = (kind: Kind, ride: number): void => { list.push({ kind: kind, ride: ride }); n++; now[kind] = (now[kind] ?? 0) + 1; leave[s + ride].push(kind); };
    const grow = h.crowd[0] + (h.crowd[1] - h.crowd[0]) * Math.min(1, s / (h.floors > 99 ? 40 : 12)), want = Math.round(grow + (r() - 0.5) * 2) + (s >= RUSH ? 1 : 0), most = s ? 4 : 9; if (h.choirEvery && s % h.choirEvery === 2 && !now.choir) { const ride = 2 + Math.floor(r() * 2); for (let i = 0; i < (h.guests.choir ?? 0); i++) put('choir', ride); }
    const wish = (Object.keys(h.guests) as Kind[]).filter((k) => k !== 'choir' && k !== 'sofa' && (now[k] ?? 0) < (h.guests[k] ?? 0)); for (let i = wish.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [wish[i], wish[j]] = [wish[j], wish[i]]; }
    for (const k of wish) { if (list.length >= most || n >= want + 1) break; const ride = k === 'cart' ? 4 + Math.floor(r() * 4) : 2 + Math.floor(r() * 5); put(k, ride); if (k === 'twin' && list.length < most) put(k, ride); } while (list.length < most && n < want) put('office', 2 + Math.floor(r() * 5)); all.push(list);
  } return all;
}

// ── People ──
export interface Man { id: number; kind: Kind; player: number; r: number; m: number; x: number; y: number; vx: number; vy: number; face: number; goal: number; state: 'in' | 'wait' | 'out'; hx: number; hy: number; turn: boolean; side: number; aside: number; ax: number; ay: number; awake: number; pal: number; look: number; helped: boolean; walked: number; late: number; dogX: number; dogY: number; at: number; pressed: number }
export interface Task { stop: number; floor: number }
export interface Kit { sole: number; bag: number; voice: number; watch: number }
export interface Player { n: number; bot: number; kit: Kit; tasks: Task[]; done: number; points: number; calls: number; stairs: number; back: number; beat: number; quick: number; inside: boolean; wrong: number; missed: number; shouts: number; frozen: number; x: number; y: number; squeeze: boolean; man: Man; sofaT: number; aiX: number; aiY: number; aiLate: number; aiForgot: boolean; aiStop: number; touched: Set<number>; vaseOk: boolean }
export interface Input { x: number; y: number; call: boolean; squeeze: boolean }
export type News = { kind: 'open' | 'shut' | 'done' | 'wrong' | 'missed' | 'call' | 'vase' | 'board' | 'full' | 'rush' | 'lady' | 'wake' | 'bump' | 'bucket' | 'beat' | 'slip' | 'note' | 'sofa' | 'over' | 'leave' | 'sorry' | 'left'; who: number; n?: number };
export interface Bucket { x: number; y: number; t: number }

export class Lift {
  readonly h: House; readonly book: Come[][]; men: Man[] = []; players: Player[] = []; stop = 0; phase: 'ride' | 'open' = 'ride'; t = 0; clock = 0; span: number; news: News[] = []; buckets: Bucket[] = []; readonly w: number; readonly d: number; doors: [boolean, boolean] = [true, false]; still = 0; sofa = -1; over = false; readonly stops: number; endless: boolean; doorK = 0; private r: () => number; private ids = 0; private held = 0; private rung = false; double = false;
  constructor(h: House, players: { bot?: number; kit?: Kit }[], seed: number, endless = false) {
    this.h = h; this.r = dice(seed + 99); this.endless = endless; this.stops = endless ? 9999 : STOPS; this.book = diary(h, seed, endless ? 400 : STOPS + 1); const k = h.size ?? 1; this.w = 1.6 * k; this.d = 1.3 * k; this.span = RIDE; if (h.guests.sofa) this.sofa = 0;
    players.forEach((p, i) => { const kit = p.kit ?? { sole: 0, bag: 0, voice: 0, watch: 0 }, man = this.man('office', 0, i); man.r = 0.24 - 0.01 * kit.bag; man.x = -0.3 + 0.55 * (i % 2); man.y = i < 2 ? 0.3 : -0.4; man.state = 'in'; this.players.push({ n: i, bot: p.bot ?? -1, kit: kit, tasks: [], done: 0, points: 0, calls: 1, stairs: 0, back: 0, beat: 0, quick: 0, inside: true, wrong: 0, missed: 0, shouts: 0, frozen: 0, x: 0, y: 0, squeeze: false, man: man, sofaT: 0, aiX: 0, aiY: 0, aiLate: 0, aiForgot: false, aiStop: -1, touched: new Set(), vaseOk: true }); this.men.push(man); this.fill(this.players[i]); });
    // The first guests are already standing in it.
    for (const c of this.book[0]) { const q = this.man(c.kind, c.ride); q.state = 'in'; this.home(q); q.x = q.hx; q.y = q.hy; this.men.push(q); this.extras(q); } for (let i = 0; i < 90; i++) this.solve(1 / 60);
  }
  private man(kind: Kind, goal: number, player = -1): Man { const b = BODY[kind]; return { id: this.ids++, kind: kind, player: player, r: b.r, m: b.m, x: 0, y: 0, vx: 0, vy: 0, face: 0, goal: goal, state: 'wait', hx: 0, hy: 0, turn: false, side: 0, aside: 0, ax: 0, ay: 0, awake: 0, pal: -1, look: Math.floor(this.r() * 4), helped: false, walked: 0, late: 0, dogX: 0, dogY: 0, at: 0, pressed: 0 }; }
  private extras(q: Man): void { if (q.kind === 'dog') { q.dogX = q.x + 0.4; q.dogY = q.y; } }
  floor(stop = this.stop): number { return floorAt(this.h, stop); }
  /** The stop that is reached next, or the one we stand at. */
  get next(): number { return this.phase === 'ride' ? this.stop + 1 : this.stop; }
  /** Which doors open at a stop: left, right. */
  sidesAt(stop: number): [boolean, boolean] { if (this.h.both && stop % this.h.both === 0) return [true, true]; if (this.h.sides) return upAt(this.h, stop) ? [true, false] : [false, true]; return [true, false]; }
  private side(q: Man, sides = this.sidesAt(this.next)): number { return sides[0] && sides[1] ? q.x < 0 ? -1 : 1 : sides[0] ? -1 : 1; }
  /** A place to stand: the emptiest of a few, not in the doorway. */
  private home(q: Man): void { let best = -1; for (let i = 0; i < 9; i++) { let x = (this.r() * 2 - 1) * (this.w - q.r - 0.03), y = (this.r() * 2 - 1) * (this.d - q.r - 0.03); if (q.kind === 'cart') { x = -this.w + 0.55 + this.r() * 0.9; y = (this.r() < 0.5 ? -1 : 1) * (this.d - q.r - 0.02); } if (this.sofa >= 0 && x > this.w - 0.85 - q.r) x = this.w - 0.85 - q.r; let near = 9; for (const o of this.men) if (o !== q && o.state === 'in') near = Math.min(near, Math.hypot((o.player < 0 ? o.hx : o.x) - x, (o.player < 0 ? o.hy : o.y) - y) - o.r - q.r); if (Math.abs(y) < 0.6 && x < -this.w + 0.75) near -= 0.35; if (near > best || best === -1) { best = near; q.hx = x; q.hy = y; } } }
  private fill(p: Player): void { const want = this.h.second ? 2 : 1; while (p.tasks.length < want) { const g = p.tasks.length ? this.h.second ?? this.h.gap : this.h.gap, from = this.phase === 'ride' && this.clock === 0 ? 0 : this.stop + (p.inside ? 0 : 1); let s = from + g[0] + Math.floor(this.r() * (g[1] - g[0] + 1)); while (p.tasks.some((q) => q.floor === floorAt(this.h, s))) s++; if (this.sofa >= 0 && this.stop < 5 && !p.tasks.length && p.done === 0 && !p.tasks.length) { /* the sofa comes later */ } p.tasks.push({ stop: s, floor: floorAt(this.h, s) }); } p.tasks.sort((a, b) => a.stop - b.stop); }
  /** Is this the floor of an errand? */
  due(p: Player, stop = this.next): boolean { return p.tasks.some((q) => q.stop === stop); }

  step(dt: number, inputs: (Input | undefined)[]): void {
    if (this.over) return; this.clock += dt; if (this.still > 0) { this.still -= dt; for (const q of this.men) { q.vx *= 0.8; q.vy *= 0.8; } return; } this.t += dt;
    if (this.phase === 'ride') { this.doorK = Math.max(0, this.doorK - dt * 5); if (this.t >= this.span) this.open(); } else { this.doorK = Math.min(1, this.doorK + dt * 6); if (this.t >= this.span) this.shut(); }
    for (const b of this.buckets) b.t -= dt; this.buckets = this.buckets.filter((b) => b.t > 0);
    for (const p of this.players) this.hand(p, p.bot >= 0 ? this.think(p, dt) : inputs[p.n] ?? { x: 0, y: 0, call: false, squeeze: false }, dt); for (const q of this.men) if (q.player < 0) this.mind(q, dt);
    this.solve(dt); this.leave();
  }
  // ── The door ──
  private open(): void {
    this.stop++; this.phase = 'open'; this.t = 0; this.span = this.h.open ?? 2.2; this.doors = this.sidesAt(this.stop); this.rung = false; this.held = 0; const come = this.book[this.stop] ?? []; let k = 0; const two = this.doors[0] && this.doors[1]; for (const c of come) { const s = two ? k % 2 ? 1 : -1 : this.doors[0] ? -1 : 1, q = this.man(c.kind, this.stop + c.ride); q.side = s; q.x = s * (this.w + 0.42 + 0.34 * Math.floor(k / 3)); q.y = ((k % 3) - 1) * 0.5; q.face = s < 0 ? 0 : Math.PI; q.at = 0.35 + k * 0.1; this.men.push(q); this.extras(q); k++; } if (this.sofa === 0 && this.stop === 26) { this.sofa = 0.001; this.span = 4.4; this.news.push({ kind: 'sofa', who: -1 }); }
    for (const p of this.players) if (!p.inside && p.back <= this.stop) { const s = this.doors[0] ? -1 : 1, q = p.man; p.inside = true; q.state = 'wait'; q.x = s * (this.w + (p.quick > 1 ? 0.34 : 0.62)); q.y = p.quick > 1 ? 0 : 0.72 - 0.5 * p.n; q.vx = q.vy = 0; q.face = s < 0 ? 0 : Math.PI; this.men.push(q); this.news.push({ kind: 'board', who: p.n }); } this.news.push({ kind: 'open', who: -1 });
    if (this.stop === RUSH && !this.endless) { this.double = true; this.news.push({ kind: 'rush', who: -1 }); }
  }
  get weight(): number { return this.men.reduce((a, q) => a + (Math.abs(q.x) < this.w ? q.m : 0), 0); }
  private shut(): void {
    // Too heavy: the bell rings and the door waits for somebody to step out.
    if (this.h.full && this.weight > this.h.full && this.held < 2.6) { this.held += 0.25; this.span += 0.25; if (!this.rung) { this.rung = true; this.news.push({ kind: 'full', who: -1 }); } if (this.held > 1.4) { const q = this.men.filter((a) => a.player < 0 && a.state === 'in').sort((a, b) => Math.abs(b.x) - Math.abs(a.x)).find((a) => a.x * (this.doors[0] ? -1 : 1) > 0); if (q) { q.goal = this.stop; q.turn = true; } } return; }
    this.phase = 'ride'; this.t = 0; this.span = RIDE; this.news.push({ kind: 'shut', who: -1 });
    for (const p of this.players) { const q = p.man; if (!p.inside) continue; if (Math.abs(q.x) > this.w) { this.out(p); continue; } q.state = 'in'; if (this.due(p, this.stop)) { p.tasks = p.tasks.filter((k) => k.stop !== this.stop); p.missed++; this.news.push({ kind: 'missed', who: p.n }); this.fill(p); } }
    for (const p of this.players) for (const k of p.tasks) if (k.stop < this.stop) k.stop = this.stop + 1;
    this.men = this.men.filter((q) => q.player >= 0 || Math.abs(q.x) < this.w + 0.02); for (const q of this.men) if (q.player < 0) { if (q.state === 'wait') { q.state = 'in'; } q.x = clamp(q.x, -this.w + q.r, this.w - q.r); if (q.goal <= this.stop) { q.goal = this.stop + 1; q.late++; } } if (this.sofa > 1) this.sofa = -1;
    if (this.stop >= this.stops - 0) { this.over = true; this.news.push({ kind: 'over', who: -1 }); }
  }
  /** Somebody has stepped far enough out of the door. */
  private leave(): void { if (this.phase !== 'open') return; for (const p of this.players) if (p.inside && p.man.state === 'in' && Math.abs(p.man.x) > this.w + 0.3) this.out(p); this.men = this.men.filter((q) => q.player >= 0 || q.state !== 'out' || Math.abs(q.x) < this.w + HALL + 0.3); for (const q of this.men) { if (q.player >= 0 && q.state === 'wait' && Math.abs(q.x) < this.w - 0.1) q.state = 'in'; if (q.player < 0 && q.state === 'in' && Math.abs(q.x) > this.w + 0.1 && q.goal <= this.stop) { q.state = 'out'; this.news.push({ kind: 'left', who: q.id }); if (q.kind === 'water') { this.buckets.push({ x: Math.sign(q.x) * (this.w + 0.12), y: q.y > 0 ? 0.3 : -0.3, t: 1.2 }); this.news.push({ kind: 'bucket', who: q.id }); } } } }
  private out(p: Player): void {
    const ok = p.man.state === 'in' && this.due(p, this.stop), late = p.man.state === 'wait'; p.inside = false; this.men = this.men.filter((q) => q !== p.man); p.beat = 0; p.quick = 0; p.stairs = this.clock;
    if (ok) { p.tasks = p.tasks.filter((k) => k.stop !== this.stop); p.done++; p.points += this.double ? 2 : 1; p.calls = Math.min(3, p.calls + 1); p.back = this.stop + 1; this.news.push({ kind: 'done', who: p.n, n: this.double ? 2 : 1 }); this.notes(p); } else if (late) { p.back = this.stop + 1; this.news.push({ kind: 'leave', who: p.n }); } else { p.wrong++; p.back = this.stop + 2; this.news.push({ kind: 'wrong', who: p.n }); }
    for (const k of [...p.tasks]) if (k.stop < p.back) { k.stop = p.back + 1 + (k.stop % 2); k.floor = floorAt(this.h, k.stop); } p.touched.clear(); p.vaseOk = true; this.fill(p); for (const a of p.tasks) { while (p.tasks.some((b) => b !== a && b.stop === a.stop)) a.stop++; a.floor = floorAt(this.h, a.stop); } p.tasks.sort((a, b) => a.stop - b.stop);
  }
  /** Small kindnesses, counted for the notes on the wall. */
  private notes(p: Player): void { const here = this.men.filter((q) => q.player < 0 && Math.abs(q.x) < this.w + HALL), gone = (k: Kind): boolean => here.some((q) => q.kind === k && q.goal <= this.stop), say = (k: Kind): void => { this.news.push({ kind: 'note', who: p.n, n: KINDS.indexOf(k) }); }; for (const k of ['office', 'child', 'cart', 'choir', 'twin', 'water'] as Kind[]) if (gone(k)) say(k); if (p.vaseOk && here.some((q) => q.kind === 'vase')) say('vase'); if (here.some((q) => q.kind === 'dog')) say('dog'); }
  /** A press in time on the stairs. */
  beat(p: Player): void { if (p.inside || p.beat > 1 || this.phase !== 'ride') return; const at = [1, 2][p.beat], off = Math.abs(this.t - at); if (this.t < at - 0.45) return; p.beat++; if (off < 0.24) { p.quick++; this.news.push({ kind: 'beat', who: p.n }); } else this.news.push({ kind: 'slip', who: p.n }); }

  // ── Who wants to go where ──
  private hand(p: Player, i: Input, dt: number): void {
    const q = p.man; if (!p.inside) { if (i.call) this.beat(p); return; } p.squeeze = i.squeeze; const r = 0.24 - 0.01 * p.kit.bag - (i.squeeze ? 0.05 : 0); q.r += clamp(r - q.r, -dt * 0.4, dt * 0.25); const l = Math.hypot(i.x, i.y), k = l > 1 ? 1 / l : 1, onSofa = this.sofa === 0 && q.x > this.w - 0.8 - 0.05, v = 1.3 * (i.squeeze ? 0.6 : 1) * (onSofa ? 0.45 : 1); q.vx += (i.x * k * v - q.vx) * Math.min(1, dt * 10); q.vy += (i.y * k * v - q.vy) * Math.min(1, dt * 10); if (l > 0.25) q.face = turn(q.face, Math.atan2(i.y, i.x), dt * 9); q.walked += Math.hypot(q.vx, q.vy) * dt; if (onSofa) { p.sofaT += dt; if (p.sofaT > 2) { p.sofaT = -99; this.news.push({ kind: 'note', who: p.n, n: 11 }); } }
    if (i.call) { if (p.calls > 0) { p.calls--; p.shouts++; this.call(q, 1 + (this.h.quiet ? 0 : 2) + p.kit.voice, p); this.news.push({ kind: 'call', who: p.n }); } else this.news.push({ kind: 'sorry', who: p.n }); }
  }
  /** Those in front step to the sides. */
  call(q: Man, most: number, p?: Player): void { const s = this.phase === 'open' || this.next ? this.side(q) : -1, ax = s * (this.w + 0.1) - q.x, ay = -q.y * 0.8, l = Math.hypot(ax, ay) || 1, fx = ax / l, fy = ay / l; this.men.filter((o) => o !== q && o.player < 0 && Math.abs(o.x) < this.w).map((o) => ({ o: o, on: (o.x - q.x) * fx + (o.y - q.y) * fy, off: (o.x - q.x) * -fy + (o.y - q.y) * fx, d: Math.hypot(o.x - q.x, o.y - q.y) })).filter((v) => v.on > -0.1 && v.d < 1.15).sort((a, b) => a.d - b.d).slice(0, most).forEach((v) => { const o = v.o, k = v.off >= 0 ? 1 : -1; o.aside = 0.9; o.ax = -fy * k; o.ay = fx * k; if (o.kind === 'sleepy') { o.awake = 7; if (p) { this.news.push({ kind: 'wake', who: o.id }); this.news.push({ kind: 'note', who: p.n, n: 9 }); } } if (o.kind === 'strong' && p) this.news.push({ kind: 'note', who: p.n, n: 3 }); }); }
  private mind(q: Man, dt: number): void {
    const open = this.phase === 'open', last = q.goal <= this.next, sides = this.sidesAt(this.next), s = q.state === 'in' && last ? this.side(q, sides) : q.side || -1; let x = 0, y = 0, v = 0.35; q.awake -= dt;
    if (q.state === 'out') { x = Math.sign(q.x); y = q.y > 0 ? 0.35 : -0.35; v = 1.2; }
    else if (q.state === 'wait') { q.at -= dt; const busy = this.men.some((o) => o !== q && o.state !== 'wait' && (o.goal <= this.stop && o.player < 0 || o.player >= 0) && Math.sign(o.x) === s && Math.abs(o.x) > this.w - 0.7 && Math.abs(o.y) < 0.7); if (open && q.at <= 0 && (!busy || this.t > 1.05)) { if (!q.helped) { q.helped = true; this.home(q); } if (Math.abs(q.x) > this.w - 0.15) { x = s * (this.w - 0.35) - q.x; y = clamp(q.y, -0.25, 0.25) - q.y; v = 1.15; } else { q.state = 'in'; } } }
    else if (last && open) { q.turn = true; const e = s * (this.w + 0.5), g = Math.abs(q.y) > DOOR - q.r - 0.03 && Math.abs(q.x) < this.w - 0.02; x = g ? s * (this.w - q.r - 0.04) - q.x : e - q.x; y = g ? -q.y * 1.4 : -q.y * 0.5; v = q.kind === 'lady' ? 0.85 : q.kind === 'child' ? this.t > 0.9 ? 1.6 : 0.3 : q.kind === 'sleepy' && q.awake <= 0 ? 0.55 : 1.15; }
    else if (last && this.t > 1.2) { if (!q.turn) { q.turn = true; } if (q.kind !== 'child' && q.kind !== 'sleepy') { x = s * (this.w - 0.5) - q.x; y = q.y * 0.4 - q.y; v = 0.32; } }
    else { x = q.hx - q.x; y = q.hy - q.y; const l = Math.hypot(x, y); v = l > 0.5 ? 0.6 : l * 1.1; if (q.kind === 'sleepy' && q.awake <= 0) { let near: Man | null = null, m = 9; for (const o of this.men) { const d = Math.hypot(o.x - q.x, o.y - q.y); if (o !== q && d < m) { m = d; near = o; } } if (near && m < 1) { x = near.x - q.x; y = near.y - q.y; v = 0.16; } } }
    if (q.aside > 0) { q.aside -= dt; x = q.ax; y = q.ay; v = 0.75 / Math.sqrt(q.m); } const l = Math.hypot(x, y) || 1; q.vx += (x / l * v - q.vx) * Math.min(1, dt * 7); q.vy += (y / l * v - q.vy) * Math.min(1, dt * 7); const f = q.turn && q.state === 'in' ? Math.atan2(-q.y, s * (this.w + 0.6) - q.x) : v > 0.25 && l > 0.05 ? Math.atan2(y, x) : q.face; q.face = turn(q.face, f, dt * 5); q.walked += Math.hypot(q.vx, q.vy) * dt;
    if (q.kind === 'dog') { const dx = q.x + 0.42 * Math.cos(q.id) - q.dogX, dy = q.y + 0.42 * Math.sin(q.id * 2.3) - q.dogY; if (q.state === 'in' && !q.turn) { q.dogX += dx * dt * 0.7; q.dogY += dy * dt * 0.7; } const d = Math.hypot(q.dogX - q.x, q.dogY - q.y); if (d > 0.52) { q.dogX = q.x + (q.dogX - q.x) / d * 0.52; q.dogY = q.y + (q.dogY - q.y) / d * 0.52; } if (Math.abs(q.x) < this.w) { q.dogX = clamp(q.dogX, -this.w + 0.12, this.w - 0.12); q.dogY = clamp(q.dogY, -this.d + 0.12, this.d - 0.12); } }
    // The old lady calls for whoever has to get off next.
    if (q.kind === 'lady' && this.phase === 'open' && this.t > 0.15 && !q.helped && q.state === 'in') { const p = this.players.find((a) => a.inside && a.man.state === 'in' && this.due(a, this.stop) && Math.hypot(a.man.x - q.x, a.man.y - q.y) < (this.h.helpful ? 2 : 1.1)); if (p && (this.h.helpful || this.stop < 5 || this.r() < 0.4)) { this.call(p.man, 4); this.news.push({ kind: 'lady', who: q.id }); this.news.push({ kind: 'note', who: p.n, n: 2 }); } q.helped = true; } if (q.kind === 'lady' && this.phase === 'ride') q.helped = false;
  }

  // ── Pushing ──
  private solve(dt: number): void {
    const l = this.men, open = this.phase === 'open' && this.doorK > 0.5; for (const q of l) { q.pressed *= 0.8; q.x += q.vx * dt; q.y += q.vy * dt; }
    const firm = (q: Man): number => q.player >= 0 ? (Math.hypot(q.vx, q.vy) > 0.2 ? 1.05 * Math.pow(1.11, this.players[q.player].kit.sole) : 0.8) : q.state === 'in' && !q.turn ? q.m * 2.6 : q.state === 'out' || open && q.turn ? q.m * 1.5 : q.m, give = (q: Man): number => q.player >= 0 || q.turn || q.state !== 'in' || q.aside > 0 ? 1 : 0.32;
    for (let n = 0; n < 4; n++) {
      for (let i = 0; i < l.length; i++) for (let j = i + 1; j < l.length; j++) { const a = l[i], b = l[j]; if (a.state === 'out' && Math.abs(a.x) > this.w + 0.4 || b.state === 'out' && Math.abs(b.x) > this.w + 0.4) continue; const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 0.001, need = a.r + b.r; if (d >= need) continue; const o = Math.min(0.02, (need - d) * 0.55), wa = 1 / firm(a), wb = 1 / firm(b), s = o / (wa + wb), ux = dx / d, uy = dy / d; a.x -= ux * s * wa * give(a); a.y -= uy * s * wa * give(a); b.x += ux * s * wb * give(b); b.y += uy * s * wb * give(b); a.pressed += o; b.pressed += o; if (n === 0) this.touch(a, b, ux, uy); }
      for (const p of this.players) if (p.inside) for (const q of l) if (q.kind === 'dog' && q.player < 0) this.leash(p.man, q); for (const b of this.buckets) for (const q of l) { const dx = q.x - b.x, dy = q.y - b.y, d = Math.hypot(dx, dy) || 0.01, need = q.r + 0.15; if (d < need) { q.x += dx / d * (need - d); q.y += dy / d * (need - d); } }
      for (const q of l) this.wall(q, open);
    } if (this.sofa > 0) this.slide(dt);
  }
  private touch(a: Man, b: Man, ux: number, uy: number): void { const p = a.player >= 0 ? a : b.player >= 0 ? b : null; if (!p) return; const o = p === a ? b : a, s = p === a ? 1 : -1, hit = (p.vx * ux + p.vy * uy) * s; if (o.kind === 'vase' && o.player < 0 && hit > 0.75 && this.still <= 0 && o.awake <= 0) { this.still = 1; o.awake = 4; this.players[p.player].vaseOk = false; this.news.push({ kind: 'vase', who: o.id }); } else if (hit > 0.9 && o.at < this.clock) { o.at = this.clock + 1.5; this.news.push({ kind: 'bump', who: o.id, n: p.player }); } }
  private leash(q: Man, d: Man): void { const ax = d.x, ay = d.y, bx = d.dogX - ax, by = d.dogY - ay, l2 = bx * bx + by * by || 0.001, k = clamp(((q.x - ax) * bx + (q.y - ay) * by) / l2, 0.1, 1), dx = q.x - ax - bx * k, dy = q.y - ay - by * k, e = Math.hypot(dx, dy) || 0.01, need = q.r + (k > 0.95 ? 0.13 : 0.02); if (e < need) { const o = Math.min(0.03, need - e); q.x += dx / e * o; q.y += dy / e * o; d.dogX -= dx / e * o * 0.2; d.dogY -= dy / e * o * 0.2; } }
  private wall(q: Man, open: boolean): void {
    const w = this.w, d = this.d, r = q.r, s = Math.sign(q.x) || 1, way = open && (s < 0 ? this.doors[0] : this.doors[1]); if (Math.abs(q.x) < w - r || q.state === 'in' && !way && Math.abs(q.x) < w + 0.3) { q.y = clamp(q.y, -d + r, d - r); q.x = clamp(q.x, -w + r, w - r); }
    else if (Math.abs(q.x) < w + r && way) { // In the doorway: the two posts are round corners.
      if (Math.abs(q.y) > DOOR - r) { if (Math.abs(q.x) < w && Math.abs(q.y) > DOOR) { q.x = s * Math.min(Math.abs(q.x), w - r); q.y = clamp(q.y, -d + r, d - r); } else if (Math.abs(q.x) >= w && Math.abs(q.y) > DOOR + 0.02) q.x = s * Math.max(Math.abs(q.x), w + r); else { const py = Math.sign(q.y) * DOOR, dx = q.x - s * w, dy = q.y - py, e = Math.hypot(dx, dy) || 0.01; if (e < r) { q.x += dx / e * (r - e); q.y += dy / e * (r - e); } if (Math.abs(q.x) < w) q.y = clamp(q.y, -d + r, d - r); } }
    } else if (!way) q.x = s * Math.max(Math.abs(q.x), w + r); if (Math.abs(q.x) > w) q.y = clamp(q.y, -1.2, 1.2); if (Math.abs(q.x) > w + HALL && q.player >= 0) q.x = s * (w + HALL);
    if (this.sofa === 0 && q.player < 0 && Math.abs(q.x) < w && q.x > w - 0.8 - r) q.x = w - 0.8 - r;
  }
  /** The sofa goes out through the door; whoever stands in its way is moved aside. */
  private slide(dt: number): void { if (this.phase !== 'open' || this.t < 0.5) return; this.sofa += dt * 1.15; const x = this.w - 0.4 - this.sofa; for (const q of this.men) { const h = 0.95, k = 0.42; if (q.x > x - h - q.r && q.x < x + h + q.r && Math.abs(q.y) < k + q.r) q.y += (q.y >= 0 ? 1 : -1) * Math.min(0.03, k + q.r - Math.abs(q.y)); } if (this.sofa > 3.6) this.sofa = 9; }

  // ── The computer's players, also used to try every building ──
  think(p: Player, dt: number): Input {
    const q = p.man, n = this.next, due = this.due(p, n), open = this.phase === 'open', skill = p.bot; if (!p.inside) return { x: 0, y: 0, call: this.phase === 'ride' && Math.abs(this.t - [1, 2][Math.min(1, p.beat)]) < 0.05 && this.r() < 0.4 + 0.5 * skill, squeeze: false }; if (p.aiStop !== n) { p.aiStop = n; p.aiForgot = this.r() > 0.35 + 0.65 * skill; p.aiLate = this.r() * 2.4 * (1 - skill); const s = this.sidesAt(n), side = s[0] && s[1] ? q.x < 0 ? -1 : 1 : s[0] ? -1 : 1; p.aiX = side * (this.w - 0.32); let up = q.y >= 0 ? 1 : -1; const load = (u: number): number => this.men.reduce((a, o) => a + (o !== q && o.x * side > this.w - 0.95 && o.y * u > 0.3 ? o.m : 0), 0); if (skill > 0.5 && load(up) > load(-up) + 1.2) up = -up; p.aiY = up * (0.8 + (this.r() - 0.5) * 0.6 * (1 - skill)); }
    let x = 0, y = 0, call = false; const go = (a: number, b: number): void => { const dx = a - q.x, dy = b - q.y, d = Math.hypot(dx, dy); if (d > 0.05) { x = dx / d * Math.min(1, d * 4); y = dy / d * Math.min(1, d * 4); } }, s = Math.sign(p.aiX);
    if (q.state === 'wait') { if (this.t > 0.7) go(s * (this.w - 0.7), q.y * 0.3); } else if (due && open) { if (this.t > 0.15 + 0.35 * (1 - skill)) { if (Math.abs(q.y) > DOOR - q.r && Math.abs(q.x) < this.w) go(s * (this.w - q.r - 0.05), 0); else go(s * (this.w + 1), q.y * 0.5); if (Math.abs(q.x) < this.w - 0.15 && this.t > 0.7 && p.calls > 0 && this.r() < dt * 3 * skill) call = true; } } else if (due && !p.aiForgot && this.t > 0.3 + p.aiLate) go(p.aiX, p.aiY); else if (!due && Math.abs(q.x) > this.w - 0.6 && Math.sign(q.x) === s) go(s * (this.w - 0.95), (q.y >= 0 ? 1 : -1) * 0.85); return { x: x, y: y, call: call, squeeze: false };
  }
}
/** Turns an angle towards another by at most `by`. */
export function turn(a: number, b: number, by: number): number { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + clamp(d, -by, by); }
export const KITS: Record<keyof Kit, number[]> = { sole: [24, 45, 75, 120, 190], bag: [40, 80, 140], voice: [50, 110], watch: [62, 100] };
export const pay = (house: number, ok: boolean): number => Math.round((30 + 7 * house) * (ok ? 1 : 0.5));
