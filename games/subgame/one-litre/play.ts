// On the road: hold to burn, let go to roll. One of the twelve roads, or the road without an end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { paint } from '../../../engine/api/paint';
import { outline, PAL, prepare } from './art';
import { LINES, type Driver } from './lines';
import { endless, LIFT, ROADS } from './roads';
import { helpSheet, resultSheet } from './sheets-ui';
import { hear } from './sounds';
import { canBuy, keep, looks, memory, nextRoad, won, type Memory } from './store';
import { FULL, PLAIN, Track, Truck, WARP } from './truck';
import { Panel } from './ui';
import { PX, View, type Shown } from './view';
import { TEXT, langOf, part, pick, type Words } from './words';

export type Setup = { road: number } | { far: true };
const DRIVERS: Driver[] = ['hui', 'feng', 'qin'], TINT: Record<Driver, string> = { qin: '#3f7fc4', hui: '#e0aa3e', feng: '#d8503a' }, SW = 1080, SX = -50, SY = 306, PAGE = 4000;
let count = 0;
/** How another driver gets along: metres at every half second of the truck. */
function record(track: Track, burn: [number, number][]): number[] { const t = new Truck(track), out = [0]; let push = false; for (let i = 0; i < 4000 && t.x < track.len; i++) { for (let k = 0; k < 10; k++) { if (t.v < 0.6 && t.t > 3) push = true; else if (t.v > 5) push = false; t.fuel = Math.max(t.fuel, 50); t.step(0.05, push || burn.some(([a, b]) => t.x >= a && t.x < b)); } out.push(t.x); } return out; }
export class Play {
  readonly truck: Truck;
  readonly track: Track;
  private ctx: Ctx;
  private w: Words;
  private mem: Memory;
  private road: number;
  private view: View;
  private hud: Panel;
  private over: Panel | null = null;
  private strip: Panel | null = null;
  private stripUntil = 0;
  private ghosts: number[][] = [];
  private begun = false;
  private ended = false;
  private told = new Set<string>();
  private page = 0;
  private bands: Actor[] = [];
  private outline: Actor | null = null;
  private dots: Actor[] = [];
  private halo!: Actor;
  private reach: Actor;
  private reachWait = 0;
  private petrol: Actor;
  private ml: Actor;
  private speed: Actor;
  private clock: Actor | null = null;
  private limit: Actor;
  private sign: { plate: Actor; badge: Actor; num: Actor; far: Actor; alarm: Actor } | null = null;
  private pedal: Actor[];
  private brake: Actor[];
  private loops: { set(on: boolean, v: number): void; stop(): void };
  private stopped = 0;
  private holding: 'burn' | 'brake' | 'look' | '' = '';
  private wasMate = false;
  private brakes = 0;
  private slowest = 99;
  constructor(ctx: Ctx, setup: Setup) {
    this.ctx = ctx; this.w = TEXT[langOf(ctx)]; const mem = (this.mem = memory(ctx)); this.road = 'road' in setup ? setup.road : -1; const r = this.road >= 0 ? ROADS[this.road] : endless(), { w } = this;
    this.track = new Track(r); this.truck = new Truck(this.track, this.road < 0 || mem.plain ? PLAIN : mem.kit); const flags = this.road >= 0 && mem.flags ? LINES[this.road][mem.flags].burn.map(([, b]) => ({ m: b, who: mem.flags as Driver })) : [];
    if (this.road >= 0) this.ghosts = DRIVERS.map((d) => record(this.track, LINES[this.road][d].burn)); this.view = new View(ctx, this.track, r.land, r.light, this.road < 0 ? 'truck-00' : looks(mem, !!r.mass), this.road >= 0 ? DRIVERS : [], flags, this.road < 0 ? mem.stones : []);
    prepare(ctx, ['glass', 'glass-back', 'petrol', 'pedal', 'pedal-on', 'brake', 'brake-on', 'badge', 'pause', 'clock', 'drop', 'kang', 'hand']);
    const h = (this.hud = new Panel(ctx, 40, 0.1)); h.plate(SX, SY, SW + 34, 96, 'glass'); this.strips(); this.dots = [...(this.road >= 0 ? DRIVERS.map((d) => TINT[d]) : []), PAL.amber].map((color, i, a) => { const last = i === a.length - 1; if (last) this.halo = h.keep(ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 13, color: '#ffffff' }, layer: 45 })); return h.keep(ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: last ? 9 : 6, color }, layer: last ? 46 : 44 })); });
    this.reach = h.text(0, 0, '▲', 22, { color: '#ffe6a8' }, 4); this.reach.alpha = 0;
    h.button(592, SY, 76, 76, 'main', () => this.pause()); h.picture(592, SY + 1, 'pause', 40);
    // The bottle: glass, petrol, the line that has to be left.
    h.picture(-570, 52, 'glass-back', 104, 268, 0); this.petrol = h.picture(-570, 0, 'petrol', 84, 180, 1); h.picture(-570, 52, 'glass', 104, 268, 2); if (r.need) { const y = -72 + 180 * (r.need / FULL); h.keep(ctx.world.spawn({ x: -570, y, shape: { kind: 'rect', width: 96, height: 5, color: PAL.red }, layer: 44 })); h.plate(-484, y, 66, 34, 'alarm', 2); h.text(-484, y, String(r.need), 24, { color: '#ffffff' }); } h.plate(-556, -112, 144, 50, 'glass'); this.ml = h.text(-556, -112, '', 28, { color: '#ffffff' });
    h.plate(478, 212, 304, 82, 'glass'); this.speed = h.text(394, 212, '0', 50, { color: '#ffffff' }); h.text(486, 204, 'km/h', 27, { color: '#c4d4d6' }); h.picture(576, 212, 'badge', 70); this.limit = h.text(576, 212, '70', 32, { color: PAL.ink });
    if (r.time) { h.plate(-410, 226, 160, 54, 'glass'); h.picture(-462, 226, 'clock', 36); this.clock = h.text(-392, 226, '', 30, { color: '#ffffff' }); }
    this.pedal = ['pedal', 'pedal-on'].map((n) => h.picture(530, -272, n, 190, 132, 3)); this.brake = ['brake', 'brake-on'].map((n) => h.picture(-556, -272, n, 128, 128, 3)); h.picture(530, -266, 'drop', 44, 46, 5);
    const loop = (n: string): { volume: number; rate: number; stop(): void } => ctx.audio.loop(n, { volume: 0 }) as never, engine = loop('engine'), wind = loop('wind'), tyre = loop('tyre'); let e = 0;
    this.loops = { set: (on, v) => { e += ((on ? 1 : 0) - e) * 0.2; engine.volume = 0.6 * e; engine.rate = 0.85 + v * 0.028; const u = Math.min(1, v / 19); wind.volume = 0.75 * u * u * (on ? 0.5 : 1); wind.rate = 0.8 + 0.4 * u; tyre.volume = 0.5 * Math.min(1, v / 9) * (on ? 0.6 : 1); tyre.rate = 0.7 + 0.5 * u; }, stop: () => { engine.stop(); wind.stop(); tyre.stop(); } };
    ctx.platform.mayLeave(false); ctx.platform.event('level_start', this.road >= 0 ? { level: this.road + 1 } : { far: true }); if (this.road >= 0) { mem.tries[this.road] = (mem.tries[this.road] ?? 0) + 1; keep(ctx); } this.intro();
  }
  /** The drawing of the whole road on top; the endless road shows four kilometres at a time. */
  private strips(): void { const { ctx, track: t, hud: h } = this, from = this.page * PAGE, len = this.road >= 0 ? t.len : PAGE, n = `strip${++count}`; if (count > 1) paint(ctx).drop(`strip${count - 1}`); let lo = 1e9, hi = -1e9; for (let x = from; x <= from + len; x += 20) { lo = Math.min(lo, t.height(x)); hi = Math.max(hi, t.height(x)); } const top = Math.max(hi - lo, 30); outline(ctx, n, SW, 54, (u) => (t.height(from + u * len) - lo) / top, t.road.zones.map((z) => [(z.from - from) / len, (z.to - from) / len] as [number, number]).filter(([a, b]) => b > 0 && a < 1), '#8fa9ad', '#52707a'); h.drop(this.outline); this.outline = h.picture(SX, SY + 10, n, SW, 54, 1); for (const a of this.bands) h.drop(a); this.bands = [h.keep(ctx.world.spawn({ x: SX, y: SY - 28, shape: { kind: 'rect', width: SW, height: 12, color: '#ffffff30', radius: 3 }, layer: 42 }))]; this.nums = this.nums.filter((a) => { h.drop(a); return false; }); let last = -9999; for (const z of t.road.zones) { const x = this.stripX((z.from + z.to) / 2); if (z.to > from && z.from < from + len && x - last > 36) { last = x; this.nums.push(h.text(x, SY + 30, String(z.limit), 25, { color: '#ffd9d0' }, 6)); } } }
  private nums: Actor[] = [];
  private stripX(m: number): number { const from = this.page * PAGE, len = this.road >= 0 ? this.track.len : PAGE; return SX - SW / 2 + SW * Math.max(0, Math.min(1, (m - from) / len)); }
  private stripY(m: number): number { const t = this.track, from = this.page * PAGE, len = this.road >= 0 ? t.len : PAGE; if (this.range[0] !== this.page) { let lo = 1e9, hi = -1e9; for (let x = from; x <= from + len; x += 20) { lo = Math.min(lo, t.height(x)); hi = Math.max(hi, t.height(x)); } this.range = [this.page, lo, Math.max(hi - lo, 30)]; } return SY - 13 + ((t.height(m) - this.range[1]) / this.range[2]) * 44; }
  private range: [number, number, number] = [-1, 0, 1];
  private say(text: string, seconds = 4, face = false): void { const t = pick(this.ctx, text); this.strip?.close(); const p = (this.strip = new Panel(this.ctx, 46, 0)), a = p.text(face ? 40 : 0, 0, t, 28, { color: '#ffffff', width: 700 }); a.y = 142 - a.height / 2; const W = a.width + (face ? 150 : 56); p.plate(0, a.y, W, Math.max(a.height + 26, face ? 86 : 0), 'glass'); if (face) p.picture(-W / 2 + 48, a.y, 'kang', 78); this.stripUntil = this.ctx.time.now + seconds; }
  private once(key: string, text: string, seconds?: number, face = false): boolean { if (this.told.has(key)) return false; this.told.add(key); this.say(text, seconds, face); return true; }
  private intro(): void {
    const { ctx, w, road } = this, r = this.track.road, p = (this.strip = new Panel(ctx, 46, 0)); this.stripUntil = ctx.time.now + 1e6; const mid = 40, a = p.text(mid + 60, 76, part(road >= 0 ? w.news[road] : w.farLine), 30, { color: PAL.ink, width: 680 }), t = p.text(mid + 60, 0, road >= 0 ? `${road + 1}  ${w.names[road]}` : w.far, 38, { color: PAL.blue, font: 'title', fit: 620 }), n = p.text(mid + 60, 0, road >= 0 ? w.need(r.need, r.time) : this.mem.stones.length ? w.farBest((Math.max(...this.mem.stones.map((s) => s.m)) / 1000).toFixed(1)) : w.ml, 27, { color: PAL.red, fit: 640 }); if (road < 0 && !this.mem.stones.length) p.drop(n);
    const H = a.height + 150, y = 166 - H / 2; t.y = y + H / 2 - 40; a.y = y + 4; n.y = y - H / 2 + 38; p.plate(mid, y, 860, H, 'sheet'); p.picture(mid - 352, y, 'kang', 112); const go = p.text(0, -238, pick(ctx, w.ignite), 34, { color: '#ffffff', fit: 700 }); go.x = 130; p.plate(130, -238, go.width + 56, 70, 'warm');
    if (road === 0) { const h = p.picture(566, -300, 'hand', 80, 96, 12), run = (): void => { if (!h.alive) return; void h.tween({ y: -286 }, 0.8, 'in-out').then(() => (h.alive ? h.tween({ y: -306 }, 0.8, 'in-out') : undefined)).then(run); }; run(); } if (this.mem.flags && road >= 0) p.text(130, -300, w.flagsOn(w.who[this.mem.flags]), 24, { color: '#ffffff', fit: 640 }), p.plate(130, -300, 680, 42, 'glass');
  }
  private pause(): void {
    if (this.over || this.ended) return; const { ctx, w } = this, p = (this.over = new Panel(ctx, 80, 0.15)), close = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); }; ctx.platform.mayLeave(true); this.holding = ''; this.loops.set(false, 0); this.loops.set(false, 0); hear(ctx, 'page'); const again = (): void => ctx.goto('play', this.road >= 0 ? { road: this.road } : { far: true });
    p.veil('#0c1a20a0'); p.plate(0, 0, 540, 610, 'sheet'); p.text(0, 246, w.pause, 46, { color: PAL.blue, font: 'title', fit: 460 });
    ([[w.resume, close, 'main'], [w.help, () => { p.open = false; const q = helpSheet(ctx, () => { this.over = p; p.open = true; }); this.over = q; }, 'side'], [w.restart, again, 'side'], [w.roads, () => ctx.goto('roads'), 'side'], [w.home, () => ctx.goto('title'), 'side']] as [string, () => void, string][]).forEach(([t, fn, k], i) => p.button(0, 154 - i * 94, 400, 76, k, fn, t, 31)); p.back = close;
  }
  /** What is held now: finger, mouse, keys or gamepad. */
  hands(dt: number): { burn: boolean; brake: boolean } {
    const { input } = this.ctx, p = input.pointer; if (input.pressed('pause') || input.pressed('back')) { this.pause(); return { burn: false, brake: false }; }
    if (p.pressed) { if (this.hud.hit(p.x, p.y)) { this.hud.touch(dt); return { burn: false, brake: false }; } this.holding = Math.hypot(p.x + 556, p.y + 272) < 100 ? 'brake' : p.y > SY - 60 ? 'look' : 'burn'; } else this.hud.touch(dt); if (!p.down) this.holding = '';
    if (this.holding === 'look' && !this.begun) { const len = this.road >= 0 ? this.track.len : PAGE, to = Math.max(0, Math.min(len, ((p.x - SX + SW / 2) / SW) * len)); this.view.at += (to - this.view.at) * Math.min(1, dt * 7); this.seeking = true; } else if (!this.begun && this.view.at > 0) { this.view.at *= Math.max(0, 1 - dt * 5); if (this.view.at < 0.5) this.view.at = 0; }
    const s = input.stick('move').x; return { burn: this.holding === 'burn' || input.down('ok') || input.down('gas') || s > 0.5, brake: this.holding === 'brake' || input.down('swap') || input.down('stop') || s < -0.5 };
  }
  private seeking = false;
  update(dt: number): void {
    if (this.over) { this.over.update(dt); return; } dt = Math.min(dt, 0.1); const { ctx, truck: t, track, w } = this; if (this.strip && ctx.time.now > this.stripUntil) { this.strip.close(); this.strip = null; }
    let held = this.ended ? { burn: false, brake: false } : this.hands(dt); if (this.over) return; if (held.burn && held.brake) held = { burn: false, brake: true };
    if (!this.begun && held.burn) { this.begun = true; this.view.at = 0; this.strip?.close(); this.strip = null; }
    const was = t.on, fuel = t.fuel; if (this.begun) { let left = dt * WARP; while (left > 1e-6) { const s = Math.min(0.04, left); left -= s; t.step(s, held.burn, held.brake); if (!this.ended && this.road >= 0 && t.x >= track.len) { this.arrive(); held = { burn: false, brake: false }; } } this.view.at = t.x; }
    if (t.on && !was) hear(ctx, 'ignite'); if (!t.on && was && !this.ended) { hear(ctx, 'cut'); if (t.fuel <= 0 && fuel > 0) hear(ctx, 'lost', { volume: 0.4 }); } if ((t.mate || t.braking) && !this.wasMate && t.v > 2) { hear(ctx, 'brake'); if (t.mate && this.brakes++ < 2) this.once(`mate${this.brakes}`, w.mate[0], 3.5, true); } this.wasMate = t.mate || t.braking; this.loops.set(t.on, t.v);
    if (this.begun && !this.ended) { this.teach(); if (t.fuel <= 0 && t.still) { this.stopped += dt; if (this.stopped > 0.7) this.dry(); } }
    this.show(dt, held); const sec = t.t * 2, i = Math.floor(sec), list: Shown[] = this.ghosts.map((g) => { const a = g[Math.min(i, g.length - 1)], b = g[Math.min(i + 1, g.length - 1)]; return { x: a + (b - a) * (sec - i) + (i >= g.length - 1 ? (i - g.length + 1) * 3 : 0), v: 0, on: false }; }); list.push({ x: t.x, v: t.v, on: t.on }); this.view.update(dt, list, this.begun || this.track.wind(0) ? track.wind(t.x) : 0); list.forEach((s, k) => { const d = this.dots[k]; d.x = this.stripX(s.x); d.y = this.stripY(Math.min(s.x, track.len)) + 4; if (k === list.length - 1) { this.halo.x = d.x; this.halo.y = d.y; } });
  }
  /** What is said on the way: only what has just become true. */
  private teach(): void {
    const { truck: t, track, w, road, mem } = this, v = t.v * 3.6, crest = track.slope(t.x) < 0.002 && track.slope(t.x - 90) > 0.02;
    if (crest && !t.on && t.v > 0.5) { if (!this.told.has(`c${Math.floor(t.x / 400)}`)) { this.told.add(`c${Math.floor(t.x / 400)}`); hear(this.ctx, 'crest', { volume: 0.7 }); if (road === 0 || v < 14) this.once('crest', road === 0 ? w.crest : w.mate[3], 3.5, road !== 0); } }
    if (road === 0) { if (t.on && v > 42) this.once('letgo', w.letgo, 5); if (!t.on && t.x > 300 && this.told.has('letgo')) this.once('reach', w.reach, 5); const z = track.ahead(t.x); if (z && z.from - t.x < 420 && v > z.limit - 6) this.once('ahead', w.ahead, 4); }
    if (t.still && t.fuel > 0 && t.t > 5) this.once('still', w.dryTip, 4); if (road > 1 && track.slope(t.x) > 0.03 && v < 12 && !t.on && mem.tries[road] < 3) this.once('dad', t.x % 2 > 1 ? w.mate[1] : w.mate[2], 3, true); if (track.road.time && t.t / WARP > track.road.time) this.once('late', w.late, 5);
  }
  private lines = 0;
  private show(dt: number, held: { burn: boolean; brake: boolean }): void {
    const { truck: t, track, hud: h, w, ctx } = this, v = t.v * 3.6, u = Math.max(0.004, t.fuel / FULL); this.petrol.scaleY = this.petrol.scaleX * u; this.petrol.y = -72 + 90 * u; this.ml.setText(`${Math.ceil(t.fuel)} ${w.ml}`); this.speed.setText(String(Math.round(v))); const lim = track.limit(t.x); this.limit.setText(String(lim)); if (this.clock) this.clock.setText(`${Math.max(0, Math.ceil(track.road.time - t.t / WARP))}`);
    this.pedal[0].alpha = held.burn ? 0 : 1; this.pedal[1].alpha = held.burn ? 1 : 0; const b = held.brake || t.mate; this.brake[0].alpha = b ? 0 : 1; this.brake[1].alpha = b ? 1 : 0;
    // The next sign, from seven hundred metres.
    const z = track.ahead(t.x), near = z && z.from - t.x < 700 && z.limit < lim + 1 ? z : null; if (!!near !== !!this.sign) { if (this.sign) { for (const a of Object.values(this.sign)) h.drop(a); this.sign = null; } else this.sign = { plate: h.plate(196, 212, 232, 82, 'glass'), alarm: h.plate(196, 212, 232, 82, 'alarm', 0.5), badge: h.picture(126, 212, 'badge', 66), num: h.text(126, 212, '', 30, { color: PAL.ink }), far: h.text(236, 212, '', 32, { color: '#ffffff' }) }; }
    if (near && this.sign) { this.sign.num.setText(String(near.limit)); this.sign.far.setText(`${Math.max(0, Math.round((near.from - t.x) / 10) * 10)} ${w.m}`); this.sign.alarm.alpha += ((v > near.limit + 2 && near.from - t.x < 350 ? 1 : 0) - this.sign.alarm.alpha) * Math.min(1, dt * 6); }
    if (this.road < 0 && Math.floor(t.x / PAGE) !== this.page) { this.page = Math.floor(t.x / PAGE); this.strips(); this.lines = 0; }
    const from = this.page * PAGE, list = t.burnt.filter(([, e]) => e > from); while (this.bands.length - 1 < list.length) this.bands.push(h.keep(ctx.world.spawn({ x: 0, y: SY - 28, shape: { kind: 'rect', width: 100, height: 12, color: PAL.amber }, layer: 43 }))); list.forEach(([a, e], i) => { if (i < list.length - 1 && i < this.lines) return; const x0 = this.stripX(a), x1 = Math.max(x0 + 3, this.stripX(e)), q = this.bands[i + 1]; q.x = (x0 + x1) / 2; q.scaleX = (x1 - x0) / 100; }); this.lines = Math.max(0, list.length - 1);
    // Where it would roll to from here: shown on the first road, and to whoever ran dry twice.
    this.reachWait -= dt; if (this.reachWait <= 0) { this.reachWait = 0.12; const want = this.begun && !this.ended && t.v > 1.5 && (this.road === 0 || (this.mem.dry[this.road] ?? 0) >= 2 || this.road < 0); this.reach.alpha = want ? 1 : 0; if (want) { this.reach.x = this.stripX(t.reach()); this.reach.y = SY - 40; } } void PX; void this.slowest; void this.seeking;
  }
  private arrive(): void {
    if (this.ended) return; this.ended = true; const { ctx, truck: t, track, mem, road } = this, r = track.road, sec = t.t / WARP, left = Math.round(t.fuel), ok = sec <= r.time && left >= r.need, used = FULL - left, had = mem.used[road], first = !won(mem, road), got = ok ? left : Math.round(left / 2), qin = used < LINES[road].qin.used && ok; mem.barrel += got; const all = ok && first && nextRoad(mem) === road && road === ROADS.length - 1;
    if (ok) { mem.dry[road] = 0; if (had === undefined || used < had) { mem.used[road] = used; mem.lines[road] = t.burnt.map(([a, b]) => [Math.round(a), Math.round(b)]); } if (qin) mem.qin[road] = Math.max(mem.qin[road] ?? 0, mem.plain ? 2 : 1); } else mem.dry[road] = (mem.dry[road] ?? 0) + 1; keep(ctx); ctx.platform.event(ok ? 'level_clear' : 'level_fail', { level: road + 1, left }); ctx.platform.mayLeave(true); this.strip?.close(); this.strip = null;
    ctx.time.after(1.3, () => { this.loops.stop(); hear(ctx, ok ? 'done' : 'lost'); this.over = resultSheet(ctx, { road, ok, sec, left, got, qin, better: ok && had !== undefined ? had - used : 0, burnt: t.burnt, track, all, shop: canBuy(mem) }); });
  }
  private dry(): void {
    if (this.ended) return; this.ended = true; const { ctx, mem, road, truck: t, w, track } = this; ctx.platform.mayLeave(true); this.loops.stop(); this.strip?.close(); this.strip = null;
    if (road >= 0) { mem.barrel += LIFT; mem.dry[road] = (mem.dry[road] ?? 0) + 1; keep(ctx); ctx.platform.event('level_fail', { level: road + 1, metres: Math.round(t.x) }); hear(ctx, 'lost'); this.over = resultSheet(ctx, { road, ok: false, dry: true, sec: t.t / WARP, left: 0, got: LIFT, qin: false, better: 0, burnt: t.burnt, track, all: false, shop: canBuy(mem) }); return; }
    const best = Math.max(0, ...mem.stones.map((s) => s.m)), m = Math.round(t.x), record = m > best, d = new Date(), day = `${d.getMonth() + 1}/${d.getDate()}`; mem.stones = [...mem.stones, { m, day }].sort((a, b) => b.m - a.m).slice(0, 8); keep(ctx); ctx.platform.event('level_clear', { metres: m }); hear(ctx, record ? 'done' : 'cut'); const p = (this.over = new Panel(ctx, 80, 0.5)); prepare(ctx, ['stone']);
    p.veil('#0c1a2070'); p.plate(0, 0, 720, 440, 'sheet'); p.picture(-256, 96, 'stone', 118, 105); p.text(-256, 90, day, 28, { color: PAL.ink }); p.text(60, 146, w.farEnd, 34, { color: PAL.ink, fit: 460 }); p.text(60, 78, `${(m / 1000).toFixed(2)} ${w.km}`, 62, { color: PAL.blue, font: 'title', fit: 460 }); p.text(0, -20, record ? w.record : w.farBest((best / 1000).toFixed(2)), 27, { color: record ? PAL.red : PAL.ink, fit: 640 }); p.button(150, -136, 330, 88, 'main', () => ctx.goto('play', { far: true }), w.again, 34); p.button(-180, -136, 260, 88, 'side', () => ctx.goto('roads'), w.roads, 28); p.back = () => ctx.goto('roads');
  }
  leave(): void { this.loops.stop(); }
}
