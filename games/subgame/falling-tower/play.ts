// One climb on the screen: draws what tilt.ts holds, takes hands from fingers, keys and pads, and says what happened.
//
// Everything of the tower has a place in the upright tower, in pixels; `at` turns it with the lean around the camera. People and
// chains stay upright. A tower that leans the other way is the same picture mirrored.
import type { Actor, Ctx } from '../../../engine/api/core';
import { BAND, K, PAL, SIDE, SLAB, nine, pic, plate, prepare, ofTower, sizeOf } from './art';
import { Desk, type Sheet } from './desk';
import { hear, tune, type Tune } from './sounds';
import { load, store, type Kept, type Snap } from './store';
import { BEAT, Climb, H, LAST, W, WAY, hands, type Hand, type News, type Way } from './tilt';
import { FOLK, HELP, WAYS, W as T, say, type T3 } from './words';

export interface Visit { tower: number; trip: number; turned: boolean; from?: Snap }
export interface Outcome { tower: number; trip: number; turned: boolean; over: 'won' | 'few' | 'half'; got: number[]; need: number }
export const theme = (font = 'text') => ({ font, ink: PAL.ink, plate, nine, hear });
type P = [number, number];
/** Height of a floor with its slab; the inside of a room from left to right. */
const RISE = H * K + SLAB, IL = (-W * K) / 2, IR = (W * K) / 2, FEET = BAND * 0.45;
const mid = (a: P, b: P, u: number): P => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u];
const ground = (f: number): number => f * RISE - RISE / 2 + SLAB;
/** A place on the line of the ground: the strip of the floor, then up the strip of the right wall. */
const spot = (f: number, q: number): P => { const y = ground(f) + FEET; return q <= W ? [IL + 13 + ((IR - 21 - IL - 13) * q) / W, y] : [IR - 21, y + ((H * K - FEET - 8) * (q - W)) / H]; };
interface Part { a: Actor; x: number; y: number; /** Own turn, or null for what stays upright. */ turn: number | null }
interface Room { f: number; parts: Part[]; hatch: { off: Part; on: Part; ways: Way[] }[]; lamp?: { chain: Part; lamp: Part }; box?: Part; chair?: Part; sash?: Part; who?: Part & { p: number } }
interface Pad { x: number; y: number; r: number; back: Actor; face: Actor; what: 'jump' | 'grab' | 'call' }
interface Lane { lo: number; hi: number; on: Actor; off: Actor; icon: Actor; way: Way | null }
const LANE = { x0: -196, x1: 252, y: 332, step: 31 };

export class Play {
  readonly sim: Climb; private keep: Kept; private desk: Desk; private base: Sheet; private flip: number; private rooms = new Map<number, Room>(); private cam: P = [0, 0]; private lean = 0; private co = 1; private si = 0; private t = 0; private done = false; private pausing = false;
  private skies: Actor[] = []; private far: Actor; private foot: Actor; private bank: Actor; private roof: Part; private light: Actor; private girl: Actor; private shade: Actor; private ring: Actor; private pips: Actor[] = []; private zzz: Actor; private bell: Actor;
  private trail: P[] = []; private tail: { id: number; a: Actor; at: P }[] = []; private stride = 0; private last: P = [0, 0]; private face = 1; private calling = 0; private flown = 0;
  private pads: Pad[] = []; private hold = new Map<number, number>(); private thumb: { id: number; x: number; y: number } | null = null; private dish: Actor; private knob: Actor; private finger: Actor | null = null; private latch = false; private sitBtn!: ReturnType<Sheet['button']>;
  private lanes: Lane[] = []; private bar: Actor | null = null; private needle!: Actor; private deg!: Actor; private count!: Actor; private floorT!: Actor; private line: { back: Actor; text: Actor; t: number } | null = null; private queue: T3[] = []; private name: { back: Actor; text: Actor; id: number } | null = null; private creak = 1; private lastTune: Tune = 'low';

  constructor(private ctx: Ctx, readonly trip: Visit) {
    const keep = (this.keep = load(ctx)), { world } = ctx, s = trip.from; this.flip = trip.turned ? -1 : 1; this.sim = new Climb({ tower: trip.tower, trip: trip.trip, bag: keep.bag, turned: trip.turned, t: s?.t, f: s?.f, got: s?.got });
    const put = (n: string, layer: number, k = 1): Actor => this.put(n, layer, k); void world;
    for (let i = 0; i < 4; i++) { const a = put('sky-' + i, i * 0.1); a.x = a.y = 0; this.skies.push(a); } this.far = put('far', 1); this.foot = put('base', 3); this.bank = put('base', 3); this.bank.scaleX = -1; const top = this.sim.tower.floors.length; this.roof = { a: put('roof-' + trip.tower, 9), x: 0, y: top * RISE - RISE / 2 + 112, turn: 0 }; this.light = put('light', 11); this.light.alpha = 0.6;
    this.shade = put('shadow', 17); this.girl = put('girl-stand', 21, 0.88); this.ring = put('beat', 23); for (let i = 0; i < 6; i++) this.pips.push(world.spawn({ x: 0, y: -2000, shape: { kind: 'circle', radius: 8, color: PAL.sun }, layer: 24 })); this.zzz = put('zzz', 40); this.bell = put('bell', 40);
    this.desk = new Desk(ctx, theme()); this.base = this.desk.sheet(100); this.base.own = true; this.dish = this.base.pic(pic(ctx, 'dish'), 0, 0, 210, 210, 1); this.knob = this.base.pic(pic(ctx, 'knob'), 0, 0, 100, 100, 2); this.dish.visible = this.knob.visible = false; this.hud();
    for (const id of this.sim.got) this.follow(id); this.settle(); this.last = this.place(); this.cam = this.aim(); if (!keep.tips.includes('move')) { const d = ctx.input.device; this.queue.push(d === 'touch' ? T.tMoveT : d === 'pad' ? T.tMoveP : T.tMoveK); if (d === 'touch') this.finger = this.base.pic(pic(ctx, 'finger'), -430, -250, 78, 95, 6); }
    tune(ctx, keep.sound, 'low'); ctx.platform.event('level_start', { level: trip.trip + 1 }); void prepare(ctx, ofTower(trip.tower)); this.draw(0);
  }
  private put(n: string, layer: number, k = 1): Actor { const z = sizeOf(n); return this.ctx.world.spawn({ x: 0, y: -2000, image: pic(this.ctx, n), size: { width: z.w * k, height: z.h * k }, layer }); }

  // ───────── Rooms ─────────
  private build(f: number): Room {
    const { sim: s } = this, h = s.tower.floors[f], y0 = ground(f), r: Room = { f, parts: [], hatch: [] }, add = (n: string, x: number, y: number, layer: number, turn: number | null = 0, k = 1): Part => { const p: Part = { a: this.put(n, layer, k), x, y, turn }; r.parts.push(p); return p; };
    add(`room-${this.trip.tower}-${f % 3}`, 0, f * RISE, 10); if (h.gap !== null) add('gap', spot(f, h.gap)[0], y0 + 22, 12, 0, 0.85); if (h.window) r.sash = add('sash', IR - 21, spot(f, W + 2.6)[1], 12, 90, 0.8);
    // Hatches lie in the floor above, or on its wall, where the ways come out. Two ways may share one.
    for (const w of h.ways) { const q = WAY[w].out, old = r.hatch.find((o) => Math.abs(WAY[o.ways[0]].out - q) < 0.6); if (old) { old.ways.push(w); continue; } const [x, y] = q > W ? [IR - 24, y0 + RISE + 2] : [spot(f + 1, q)[0], y0 + RISE - 1]; r.hatch.push({ off: add('hatch', x, y, 12, 0, 0.8), on: add('hatch-on', x, y, 12.5, 0, 0.8), ways: [w] }); }
    for (const w of h.ways) { const a = this.way(f, w, 0), b = this.way(f, w, 1), m = mid(a, b, 0.5); if (w === 'S') add('stairs', m[0], m[1] - 8, 13); else if (w === 'P') add('pole', a[0], y0 + 196, 13); else if (w === 'C') add('flap', m[0], y0 + 172, 13); else if (w === 'E') for (let i = 0; i < 5; i++) add('ledge', IR - 30, y0 + 66 + i * 64, 13, 0, 0.9); else if (w === 'W') add('carpet', IR - 21, y0 + 190, 12); else if (w === 'L') r.lamp = { chain: add('chain', 0, 0, 15, null, 0.82), lamp: add('lamp', 0, 0, 16, null) }; else r.box = add('cabinet', 0, y0 + 166, 14); }
    if (h.chair) r.chair = add('chair', 0, y0 + 58, 16); if (h.who && !s.got.includes(s.who[f])) { const p = s.who[f]; r.who = Object.assign(add(`p${this.trip.tower * 8 + p}-wait`, 0, 0, 18, null, 0.88), { p }); } return r;
  }
  private settle(): void { const n = this.sim.tower.floors.length, f = this.sim.f; for (let i = Math.max(0, f - 2); i <= Math.min(n - 1, f + 2); i++) if (!this.rooms.has(i)) this.rooms.set(i, this.build(i)); for (const [i, r] of this.rooms) if (Math.abs(i - f) > 2) { r.parts.forEach((p) => p.a.kill()); this.rooms.delete(i); } this.chart(); }
  /** The lamp hangs from the ceiling and straight down in the world. */
  private lampAt(f: number): { top: P; end: P } { const a = (this.sim.lean * Math.PI) / 180, x = spot(f, 4.6)[0], y = ground(f) + H * K - 6, l = 2.6 * K; return { top: [x, y], end: [x + Math.sin(a) * l, y - Math.cos(a) * l] }; }
  private way(f: number, w: Way, s: number): P {
    const a = spot(f, this.sim.foot(w) > W && w !== 'W' ? W + 0.2 : this.sim.foot(w)), b = spot(f + 1, WAY[w].out); if (w === 'L') { const e = this.lampAt(f).end, m: P = [e[0], e[1] - 6]; return s < 0.4 ? mid(a, m, s / 0.4) : mid(m, b, (s - 0.4) / 0.6); } return mid(a, b, s);
  }
  /** Where the girl's feet are, in the tower. */
  private place(): P { const s = this.sim, f = s.f; if (s.mode === 'way') return this.way(f, s.way, s.s); if (s.mode === 'top') return [spot(f, 4.5 + 4.4 * Math.sin((s.lean * Math.PI) / 180))[0] + (SIDE * s.lean) / 90, ground(f) + 6]; return spot(f, s.q); }
  private at(x: number, y: number): P { const u = x - this.cam[0], v = y - this.cam[1]; return [(u * this.co + v * this.si) * this.flip, -u * this.si + v * this.co - 16]; }
  private set(p: Part): void { const [x, y] = this.at(p.x, p.y); p.a.x = x; p.a.y = y; const on = Math.abs(x) < 1100 && Math.abs(y) < 820; p.a.visible = on; if (p.turn !== null) { p.a.angle = (p.turn - this.lean) * this.flip; p.a.scaleX = this.flip; } }
  private aim(): P { const [x, y] = this.place(), f = this.sim.f; return [x * 0.4, f * RISE + (y - f * RISE) * 0.36]; }

  // ───────── The strip above ─────────
  private hud(): void {
    const { base: s, ctx } = this; s.plate('bar', -472, 306, 316, 88, 0); s.pic(pic(ctx, 'face'), -590, 307, 58, 58, 2); this.count = s.text(-556, 307, '', 40, { at: 'left', color: PAL.cream }); s.pic(pic(ctx, 'mini-' + this.trip.tower), -424, 307, 32, 72, 2); this.floorT = s.text(-402, 307, '', 30, { at: 'left', color: PAL.cream }); s.button(582, 306, 96, 80, 'side', '', () => this.pause(), { icon: pic(ctx, 'pause') }); s.plate('bar', 446, 306, 150, 88, 0); this.deg = s.text(446, 307, '0°', 40, { color: PAL.glow }); this.needle = s.put(ctx.world.spawn({ x: LANE.x0, y: 290, shape: { kind: 'rect', width: 5, height: 100, color: PAL.cream }, layer: 106 }));
    const keys = ctx.input.device === 'pad' ? ['A', 'X', 'Y'] : ['Z', 'X', 'C'], show = ctx.input.device !== 'touch'; ([[526, -236, 90, 'jump'], [344, -284, 68, 'grab'], [560, -52, 62, 'call']] as const).forEach(([x, y, r, what], i) => { const back = s.pic(plate(ctx, i ? 'round' : 'round-main', r * 2, r * 2), x, y, r * 2, r * 2, 1), face = s.pic(pic(ctx, what === 'call' ? 'shout' : what), x, y + r * 0.24, r * 0.94, r * 0.94, 2), t = s.text(x, y - r * 0.52, say(ctx, T[what]), 26, { color: PAL.cream, up: 4 }); if (t.width > r * 1.35) t.scaleX = t.scaleY = (r * 1.35) / t.width; this.pads.push({ x, y, r, back, face, what }); if (show) s.text(x + r * 0.86, y + r * 0.72, keys[i], 28, { color: PAL.cream, outline: { color: PAL.night, width: 8 }, up: 5 }); });
    this.sitBtn = s.button(0, -304, 300, 84, 'lit', say(ctx, T.sit) + (show ? `  ${keys[2]}` : ''), () => { this.latch = !this.latch; }, { size: 34, icon: pic(ctx, 'sit') }); s.show(this.sitBtn, false);
  }
  /** Which ways this floor has, and between which angles: a line for each, and one for whoever waits. */
  private chart(): void {
    const { sim: s, ctx, base } = this; for (const l of this.lanes) for (const a of [l.on, l.off, l.icon]) a.kill(); this.lanes = []; this.bar?.kill(); this.bar = null; if (s.mode === 'top') { this.needle.visible = false; return; }
    const p = s.person, who = p >= 0 && !s.got.includes(p) ? s.here.who : null, rows: [Way | null, number, number][] = s.here.ways.map((w) => [w, WAY[w].lo - s.wide, WAY[w].hi + s.wide]); if (who) rows.push([null, who.lo - s.wide, who.hi + s.wide]); const h = rows.length * LANE.step + 28, y = 354 - h / 2; this.bar = base.plate('bar', 22, y, 580, h, 0); const X = (a: number): number => LANE.x0 + ((LANE.x1 - LANE.x0) * Math.max(0, Math.min(90, a))) / 90;
    rows.forEach(([w, lo, hi], i) => { const ly = 354 - 14 - LANE.step * (i + 0.5), wide = X(hi) - X(lo), rect = (c: string, hh: number, up: number): Actor => base.put(ctx.world.spawn({ x: (X(lo) + X(hi)) / 2, y: ly, shape: { kind: 'rect', width: wide, height: hh, color: c, radius: 5 }, layer: 100 + up })); const n = w ? 'w-' + w : 'f' + (this.trip.tower * 8 + p); this.lanes.push({ way: w, lo, hi, off: rect(w ? '#7f98a0' : '#a99a86', 13, 2), on: rect(w ? PAL.sun : PAL.rose, 21, 3), icon: base.pic(pic(ctx, w ? n + '-lit' : n), LANE.x0 - 34, ly, w ? 31 : 32, w ? 31 : 37, 3) }); }); this.needle.visible = true;
  }

  // ───────── What happens ─────────
  update(dt: number): void {
    const { ctx, sim: s } = this; if (this.desk.stack.length > 1) { if (this.pausing && ctx.input.pressed('pause')) { this.desk.top!.back!(); return; } this.desk.update(dt); return; } if (ctx.input.pressed('pause') && !this.done) { this.pause(); return; } this.t += dt;
    if (!this.done) { const h = this.input(dt); s.step(Math.min(dt, 0.05), h); for (const n of s.news) this.told(n); this.watch(dt); if (s.over) { this.done = true; ctx.time.after(1.5, () => this.leave()); } }
    this.draw(dt);
  }
  private input(dt: number): Hand {
    const { input } = this.ctx, s = this.sim, v = input.stick('move'); let x = Math.abs(v.x) > 0.2 ? v.x : 0, y = Math.abs(v.y) > 0.2 ? v.y : 0; const h: Hand = { go: 0, up: 0, jump: input.pressed('jump'), tug: input.pressed('grab'), grab: input.down('grab'), call: input.pressed('call'), callHeld: input.down('call') }; let press = input.down('jump');
    if (!this.desk.update(dt, false)) for (const f of input.pointers) {
      if (f.pressed) { const i = this.pads.findIndex((p) => Math.hypot(p.x - f.x, p.y - f.y) < p.r + 12); if (i >= 0) { this.hold.set(f.id, i); const w = this.pads[i].what; if (w === 'jump') h.jump = true; else if (w === 'grab') h.tug = true; else h.call = true; } else if (!this.thumb && f.x < 120 && f.y < 240) this.thumb = { id: f.id, x: f.x, y: f.y }; }
      if (this.thumb?.id === f.id) { if (!f.down) this.thumb = null; else { let dx = f.x - this.thumb.x, dy = f.y - this.thumb.y; const d = Math.hypot(dx, dy); if (d > 90) { this.thumb.x += dx * (1 - 90 / d); this.thumb.y += dy * (1 - 90 / d); dx *= 90 / d; dy *= 90 / d; } if (d > 16) { x = dx / 72; y = dy / 72; } this.dish.x = this.thumb.x; this.dish.y = this.thumb.y; this.knob.x = this.thumb.x + dx * 0.7; this.knob.y = this.thumb.y + dy * 0.7; } } if (!f.down && !f.pressed) this.hold.delete(f.id);
    }
    for (const i of this.hold.values()) { const w = this.pads[i].what; if (w === 'jump') press = true; else if (w === 'grab') h.grab = true; else h.callHeld = true; } this.dish.visible = this.knob.visible = !!this.thumb; const c = (n: number): number => Math.max(-1, Math.min(1, n)); x = c(x) * this.flip; y = c(y);
    // On a way the stick counts along it, however it lies in the world; the jump button climbs too.
    if (s.mode === 'way') { const a = this.way(s.f, s.way, Math.max(0, s.s - 0.05)), b = this.way(s.f, s.way, Math.min(1, s.s + 0.05)), u = b[0] - a[0], w = b[1] - a[1], ex = u * this.co + w * this.si, ey = -u * this.si + w * this.co, l = Math.hypot(ex, ey) || 1, d = (x * ex + y * ey) / l; h.up = press ? 1 : Math.abs(d) > 0.25 ? c(d * 1.5) : 0; } else { h.go = Math.abs(x) >= Math.abs(y) * 0.6 ? x : 0; if (s.q > W && s.lean < 60 && !h.go) h.go = y; h.up = s.q > W && s.lean < 60 && y > 0 ? (y > 0.6 ? 0.7 : 0) : y; }
    if (h.go || h.jump || h.tug || h.up) this.latch = false; if (this.latch) h.callHeld = true; if (h.go && this.learn('move')) { this.finger?.kill(); this.finger = null; if (this.line) this.line.t = Math.min(this.line.t, 0.5); } return h;
  }
  private learn(k: string): boolean { if (this.keep.tips.includes(k)) return false; this.keep.tips.push(k); store(this.ctx, this.keep); return true; }
  private tip(k: string, t: T3): void { if (this.learn(k)) this.queue.push(t); }
  /** Something said right away, in place of what stands there. */
  private tell(t: T3): void { this.queue = [t]; if (this.line) this.line.t = 0; }
  private follow(p: number): void { const id = this.trip.tower * 8 + p; this.tail.push({ id, a: this.put(`p${id}-a`, 20 - this.tail.length * 0.1, 0.84), at: this.place() }); }
  private told(n: News): void {
    const { ctx, sim: s, trip } = this;
    if (n.k === 'jump' || n.k === 'land' || n.k === 'gap' || n.k === 'back' || n.k === 'hit' || n.k === 'slide' || n.k === 'call' || n.k === 'warn') hear(ctx, n.k); else if (n.k === 'way') hear(ctx, 'climb'); else if (n.k === 'open') { hear(ctx, 'open'); if (n.way === 'W') this.tip('wall', T.tWall); } else if (n.k === 'tug') hear(ctx, 'pull'); else if (n.k === 'pull') { hear(ctx, 'beat'); this.flown = 0.3; } else if (n.k === 'sit') hear(ctx, 'sit');
    if (n.k === 'call') this.calling = 0.5; if (n.k === 'warn') this.tip('box', T.tBox); if (n.k === 'early') { hear(ctx, 'no'); this.tell(T.early); } if (n.k === 'gone') { hear(ctx, 'no'); this.tell(T.gone); } if (n.k === 'full') { hear(ctx, 'no'); this.tell(T.full); }
    if (n.k === 'got') { hear(ctx, 'got'); const p = n.who ?? s.got[s.got.length - 1]; for (const r of this.rooms.values()) if (r.who?.p === p) { this.follow(p); this.tail[this.tail.length - 1].at = [r.who.x, r.who.y]; r.who.a.kill(); r.parts = r.parts.filter((q) => q.a !== r.who!.a); r.who = undefined; } this.chart(); if (s.got.length >= hands(s.bag) && s.got.length < 8) this.tip('hands', T.tHands); else this.tip('way', T.tWay); }
    if (n.k === 'floor') { hear(ctx, 'floor'); this.latch = false; this.settle(); this.keep.seen[trip.tower] = Math.max(this.keep.seen[trip.tower], s.f); this.keep.snap = { tower: trip.tower, trip: trip.trip, turned: trip.turned, t: s.t, f: s.f, got: [...s.got] }; store(ctx, this.keep); if (s.f === 1) this.tip('chart', T.tChart); } if (n.k === 'top') { hear(ctx, 'top'); this.settle(); this.keep.seen[trip.tower] = s.tower.floors.length; store(ctx, this.keep); if (s.t < LAST - 6) this.tell(T.tTop); } if (n.k === 'over') { hear(ctx, 'thud'); this.keep.snap = null; store(ctx, this.keep); }
  }
  /** Advice before a thing met for the first time; the sounds of the tower itself. */
  private watch(dt: number): void {
    const { ctx, sim: s } = this, a = s.lean, h = s.here, run = s.mode === 'run'; if (run) { const p = s.person, open = h.ways.some((w) => s.open(w)); if (p >= 0 && !s.got.includes(p)) { const d = Math.abs(s.at[p] - s.q); if (d < 1.3 && s.ready(p) === 0) this.tip('pull', T.tPull); else if (d > 2 && s.f > 1 && s.ready(p) === 0) this.tip('call', T.tCall); } else if (this.t > 7) this.tip('way', T.tWay); if (h.gap !== null && Math.abs(h.gap - s.q) < 1.8) this.tip('gap', T.tGap); if (!open && h.ways.includes('L') && a < 14) this.tip('lamp', T.noYet); if (h.ways.includes('L') && s.open('L')) this.tip('lamp2', T.tLamp); if (h.ways.includes('S') && !s.open('S')) this.tip('stair', T.noStair); if (a > s.grip + 2 && s.q < W - 1) this.tip('slip', T.tSlip); if (s.stuck) { if (!this.line && !this.queue.length && this.stuckTold !== s.f) { this.stuckTold = s.f; this.queue.push(T.stuck); } } }
    if ((this.creak -= dt * (s.sitting ? 2 : 1)) <= 0) { this.creak = 4.2 - a / 30 + ctx.random.next(); if (LAST - s.t > 10) hear(ctx, a > 45 ? 'groan' : 'creak', 0.6 + a / 150, 0.85 + ctx.random.next() * 0.25); } const want: Tune = LAST - s.t < 10 ? 'wind' : a > 34 ? 'steep' : 'low'; if (want !== this.lastTune) { this.lastTune = want; tune(ctx, this.keep.sound, want); }
  }
  private stuckTold = -1;

  // ───────── The picture ─────────
  private draw(dt: number): void {
    const { ctx, sim: s } = this; this.lean = s.lean; const r = (s.lean * Math.PI) / 180; this.co = Math.cos(r); this.si = Math.sin(r); const to = this.aim(), k = Math.min(1, dt * 5); this.cam = [this.cam[0] + (to[0] - this.cam[0]) * k, this.cam[1] + (to[1] - this.cam[1]) * k];
    // The evening goes on with the lean: each sky fades into the next.
    const part = (s.lean / 90) * 3; this.skies.forEach((q, i) => { q.alpha = i ? Math.max(0, Math.min(1, part - i + 1)) : 1; }); const px = IR + SIDE, py = -RISE / 2, [fx, fy] = this.at(px, py), up = -fy; this.far.x = 0; this.far.y = Math.max(-420, -110 - up * 0.05); this.foot.x = fx - 330 * this.flip; this.foot.y = fy - 118; this.foot.scaleX = this.flip; this.bank.x = fx + (this.sim.tower.floors.length * RISE + 420) * this.flip; this.bank.y = fy - 118; this.bank.scaleX = -this.flip; for (const q of [this.foot, this.bank]) q.visible = Math.abs(q.x) < 1300 && Math.abs(q.y) < 600; this.set(this.roof);
    const f = Math.min(s.f, s.tower.floors.length - 1), [lx, ly] = this.at(IL + 190 + ((W * K - 380) * s.lean) / 90, f * RISE + 10); this.light.x = lx; this.light.y = ly; this.light.angle = -s.lean * this.flip; this.light.scaleX = this.flip; this.light.visible = s.mode !== 'top'; for (const q of this.rooms.values()) this.room(q); this.people(dt); this.strip();
    if (this.line && (this.line.t -= dt) <= 0) { this.line.back.kill(); this.line.text.kill(); this.line = null; } if (!this.line && this.queue.length && !this.done) { const text = ctx.world.spawn({ x: 0, y: 172, text: { text: say(ctx, this.queue.shift()!), size: 30, font: 'text', bold: true, color: PAL.ink }, layer: 121 }); if (text.width > 960) text.scaleX = text.scaleY = 960 / text.width; const w = Math.round((Math.min(960, text.width) + 76) / 20) * 20; this.line = { text, back: ctx.world.spawn({ x: 0, y: 170, image: plate(ctx, 'hint', w, 78), size: { width: w, height: 78 }, layer: 120 }), t: this.finger ? 30 : 4.8 }; } if (this.finger) this.show();
  }
  private room(r: Room): void {
    const { sim: s, ctx } = this, f = r.f, now = f === s.f; if (r.lamp) { const { top, end } = this.lampAt(f), m = mid(top, end, 0.5); [r.lamp.chain.x, r.lamp.chain.y] = m; r.lamp.chain.a.scaleY = 0.86; [r.lamp.lamp.x, r.lamp.lamp.y] = [end[0], end[1]]; }
    if (r.box) { const x = now ? s.box : s.lean < 34 ? 1.2 : 8, back = s.lean >= 34; r.box.x = spot(f, Math.max(1.2, x))[0]; r.box.a.setImage(pic(ctx, back ? 'cabinet-back' : 'cabinet')); } if (r.chair) { const h = s.tower.floors[f].chair, x = now ? s.chair : s.lean < h ? 1.4 : W - 0.6; r.chair.x = spot(f, x < 0 ? W - 0.6 : x)[0]; } if (r.sash) r.sash.a.setImage(pic(ctx, s.lean > 58 ? 'gap' : 'sash'));
    if (r.who) { const p = r.who, [x, y] = spot(f, s.at[p.p]); p.x = x; p.y = y; p.a.setImage(pic(ctx, `p${this.trip.tower * 8 + p.p}-${s.pull[p.p] > 0 ? 'a' : 'wait'}`)); }
    for (const p of r.parts) this.set(p); for (const h of r.hatch) { const w = h.ways.find((q) => s.open(q)), left = w ? WAY[w].hi + s.wide - s.lean : 0, on = !!w && now; h.on.a.visible = on && h.on.a.visible; h.off.a.visible = !on && h.off.a.visible; if (on) { h.on.a.alpha = left < 3 && WAY[w!].hi < 90 ? 0.55 : 0.86 + Math.sin(this.t * 4) * 0.14; h.on.a.scaleY = left < 3 && WAY[w!].hi < 90 ? 0.6 : 1; } }
    if (r.who) { r.who.a.y += 52; r.who.a.scaleX = (s.at[r.who.p] > s.q ? -1 : 1) * this.flip; }
  }
  private people(dt: number): void {
    const { sim: s, ctx, t } = this, foot = this.place(), d = Math.hypot(foot[0] - this.last[0], foot[1] - this.last[1]), go = d > dt * 24 && !this.done; if (d > 0) { const was = Math.floor(this.stride / 62); this.stride += Math.min(d, 40); if (go && Math.floor(this.stride / 62) !== was && s.hop <= 0) hear(ctx, s.mode === 'way' ? 'climb' : 'step', 1 + s.got.length * 0.12, 0.92 + ctx.random.next() * 0.16); }
    const w0 = this.at(this.last[0], this.last[1]), w1 = this.at(foot[0], foot[1]); if (Math.abs(w1[0] - w0[0]) > dt * 14) this.face = Math.sign(w1[0] - w0[0]); this.last = foot; const end = this.trail[this.trail.length - 1]; if (!end || Math.hypot(foot[0] - end[0], foot[1] - end[1]) > 7) { this.trail.push(foot); if (this.trail.length > 90) this.trail.shift(); } this.calling -= dt; this.flown -= dt;
    const p = s.pulling, step = Math.floor(this.stride / 26) % 4, slip = !go && s.mode === 'run' && s.slope() > s.grip, img = s.mode === 'hang' ? 'hang' : s.mode === 'down' ? 'down' : s.sitting || (s.mode === 'top' && !go && s.lean < 86) ? 'sit' : s.mode === 'way' ? (s.way === 'S' || s.way === 'C' ? ['run0', 'run1', 'run2', 'run1'][step] : step % 2 ? 'climb1' : 'climb0') : p >= 0 ? (this.flown > 0 ? 'pull1' : 'pull0') : s.hop > 0 ? 'jump' : this.calling > 0 ? 'call' : go ? ['run0', 'run1', 'run2', 'run1'][step] : slip ? 'run1' : 'stand';
    if (p >= 0) this.face = (s.at[p] > s.q ? 1 : -1) * this.flip; const [x, y] = w1, hop = s.hop > 0 && s.mode === 'run' ? s.hop * K * 0.8 : 0; this.girl.setImage(pic(ctx, 'girl-' + img)); this.girl.x = x; this.girl.y = y + 53 + hop - (s.mode === 'hang' ? 58 : 0); this.girl.scaleX = this.face; this.shade.x = x; this.shade.y = y; this.shade.visible = s.mode === 'run';
    // Those who hold hands stand along the way she came.
    this.tail.forEach((q, i) => { const u = this.trail[Math.max(0, this.trail.length - 1 - (i + 1) * 6)] ?? foot, m = Math.min(1, dt * 9), dx = u[0] - q.at[0], dy = u[1] - q.at[1]; q.at = [q.at[0] + dx * m, q.at[1] + dy * m]; const [a, b] = this.at(q.at[0], q.at[1]), run = Math.hypot(dx, dy) > 12 || go; q.a.setImage(pic(ctx, `p${q.id}-${run && Math.floor(this.stride / 30 + i) % 2 ? 'b' : 'a'}`)); q.a.x = a - (this.trail.length < (i + 1) * 6 ? this.face * 30 * (i + 1) : 0); q.a.y = b + 51 + (run ? Math.abs(Math.sin(this.stride / 24 + i)) * 4 : 0); q.a.scaleX = this.face; q.a.visible = Math.abs(a) < 900; });
    // The ring closes on every beat; the dots fill while pulling.
    const pull = p >= 0 ? s.pull[p] / s.heavy(p) : 0, near = p >= 0 ? this.at(...spot(s.f, s.at[p])) : null; this.ring.visible = !!near; if (near) { const u = (s.t % BEAT) / BEAT; this.ring.x = near[0]; this.ring.y = near[1] + 62; this.ring.scaleX = this.ring.scaleY = 1.9 - u * 0.95; this.ring.alpha = 0.35 + u * 0.65; } this.pips.forEach((a, i) => { a.visible = !!near; if (near) { a.x = near[0] + (i - 2.5) * 22; a.y = near[1] + 150; a.alpha = pull * 6 > i ? 1 : 0.28; } });
    // The name of whoever waits here.
    const me = s.person, wait = me >= 0 && !s.got.includes(me) && s.mode === 'run' && Math.abs(s.at[me] - s.q) < 2.4 && p < 0, id = this.trip.tower * 8 + me; if (this.name && (!wait || this.name.id !== id)) { this.name.back.kill(); this.name.text.kill(); this.name = null; } if (wait && !this.name) { const text = ctx.world.spawn({ x: 0, y: 0, text: { text: say(ctx, FOLK[id][0]), size: 27, font: 'text', bold: true, color: PAL.cream }, layer: 31 }), w = Math.round((text.width + 44) / 20) * 20; this.name = { id, text, back: ctx.world.spawn({ x: 0, y: 0, image: plate(ctx, 'bar', w, 62), size: { width: w, height: 62 }, layer: 30 }) }; } if (this.name) { const [a, b] = this.at(...spot(s.f, s.at[me])); this.name.back.x = this.name.text.x = a; this.name.back.y = this.name.text.y = b + 140; }
    this.zzz.visible = s.sitting; this.zzz.x = x + 58; this.zzz.y = y + 120 + Math.sin(t * 3) * 6; this.bell.visible = this.calling > 0; this.bell.x = x + 62 * this.face; this.bell.y = y + 88; this.bell.scaleX = this.face;
  }
  private strip(): void {
    const { sim: s, ctx } = this, a = s.lean; this.needle.x = LANE.x0 + ((LANE.x1 - LANE.x0) * a) / 90; const n = this.lanes.length; if (n) { this.needle.y = 354 - (n * LANE.step + 28) / 2; this.needle.scaleY = (n * LANE.step + 6) / 100; } for (const l of this.lanes) { const on = a >= l.lo && a <= l.hi; l.on.visible = on; l.icon.alpha = on ? 1 : 0.5; } this.deg.setText(`${Math.floor(a)}°`); this.count.setText(`${s.got.length}/${s.need}`); this.floorT.setText(`${Math.min(s.f + 1, s.tower.floors.length)}/${s.tower.floors.length}`);
    const sit = s.stuck || s.mode === 'top' || s.sitting; if (this.sitBtn.off === sit) this.base.show(this.sitBtn, sit && !this.done); const p = s.person, near = p >= 0 && !s.got.includes(p) && s.ready(p) === 0 && Math.abs(s.at[p] - s.q) < 1.3, here = s.mode === 'run' && s.here.ways.some((w) => w !== 'W' && s.open(w) && Math.abs(s.foot(w) - s.q) < 0.85);
    this.pads.forEach((q, i) => { const want = (q.what === 'jump' && here) || (q.what === 'grab' && near), k = ([...this.hold.values()].includes(i) ? 0.93 : 1) * (want ? 1 + Math.sin(this.t * 7) * 0.05 : 1), img = q.what === 'jump' ? 'round-main' : q.what === 'grab' && near ? 'round-main' : 'round'; q.back.setImage(plate(ctx, img, q.r * 2, q.r * 2)); q.back.scaleX = q.back.scaleY = q.face.scaleX = q.face.scaleY = k; });
  }
  /** The finger shows the gesture on the very dish that will appear under one's own. */
  private show(): void { const x = -430, y = -200, d = Math.sin(this.t * 2.2) * 58; if (this.thumb) { this.finger!.visible = false; return; } this.dish.visible = this.knob.visible = this.finger!.visible = true; this.dish.x = x; this.dish.y = this.knob.y = y; this.knob.x = x + d; this.finger!.x = x + d + 8; this.finger!.y = y - 40; }
  private pause(): void {
    const { ctx } = this, s = this.desk.over(PAL.ink, 0.6); this.pausing = true; const shut = (): void => { this.pausing = false; s.close(); }; s.back = shut; s.plate('paper', 0, 0, 640, 620); s.text(0, 226, say(ctx, T.rest), 48, { font: 'title' }); s.button(0, 130, 440, 92, 'main', say(ctx, T.resume), shut, { size: 35, color: PAL.cream }); const label = (): string => `${say(ctx, T.music)}  ${say(ctx, this.keep.sound ? T.on : T.off)}`;
    s.button(0, 30, 440, 80, 'side', say(ctx, T.fresh), () => { this.keep.snap = null; store(ctx, this.keep); ctx.goto('play', { ...this.trip, from: undefined } satisfies Visit); }, { size: 30 }); const m = s.button(0, -60, 440, 80, 'side', label(), () => { this.keep.sound = !this.keep.sound; store(ctx, this.keep); tune(ctx, this.keep.sound, this.lastTune); m.parts[1].setText(label()); }, { size: 30 }); s.button(0, -150, 440, 80, 'side', say(ctx, T.help), () => helpSheet(this.desk, ctx), { size: 30 }); s.button(0, -240, 440, 80, 'side', say(ctx, T.leave), () => ctx.goto('canyon'), { size: 30 });
  }
  private leave(): void { const { sim: s, ctx, trip } = this; ctx.goto('done', { tower: trip.tower, trip: trip.trip, turned: trip.turned, over: s.over || 'half', got: [...s.got], need: s.need } satisfies Outcome); }
}
export function helpSheet(desk: Desk, ctx: Ctx): void {
  const s = desk.over(PAL.ink, 0.6); s.back = () => s.close(); s.plate('paper', 0, 0, 1230, 700); s.text(0, 292, say(ctx, T.help), 44, { font: 'title' }); HELP.forEach(([n, h], i) => { const y = 214 - i * 88, z = sizeOf(n), k = 70 / Math.max(z.w, z.h); if (n === 'grab') s.plate('round', -536, y, 80, 80, 2); s.pic(pic(ctx, n), -536, y, z.w * k, z.h * k, 3); const t = s.text(-476, y, say(ctx, h), 26, { width: 1020, align: 'left' }); if (t.height > 84) t.scaleX = t.scaleY = 84 / t.height; t.x = -476 + (t.width * t.scaleX) / 2; });
  (Object.keys(WAYS) as Way[]).forEach((w, i) => { const x = -540 + (i % 4) * 210, y = -226 - Math.floor(i / 4) * 58; s.pic(pic(ctx, 'w-' + w), x, y, 46, 46, 3); const t = s.text(x + 30, y, `${say(ctx, WAYS[w])} ${WAY[w].lo}–${WAY[w].hi}°`, 25, { at: 'left' }); if (t.width > 150) { const k = 150 / t.width; t.scaleX = t.scaleY = k; t.x = x + 30 + 75; } }); s.button(440, -262, 250, 92, 'main', say(ctx, T.ok), () => s.close(), { size: 36, color: PAL.cream });
}
