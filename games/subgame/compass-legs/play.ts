// A road being walked: the low screen with Yoichi on it, the line above, the line below, the breather, the swing on the rope.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, CLOGS, OX, OY, PAL, S, ground, nine, pic, plate, spr } from './art';
import { Desk, type Sheet } from './desk';
import { MAPS, ROADS } from './maps';
import { LONG, MUD, SHORT, SOLE, SPIN, Walk, at, parse, pay, type Event, type Land } from './road';
import { Canvas, Glass, ROWS, ink, mix } from './screen';
import { hear, tune } from './sounds';
import { DAY_AFTER, dayMaps, few, load, next, open, slipsOf, store, today, total, type Best, type Kept } from './store';
import { ROADN, W, say, type T3 } from './words';
import { WAYS } from './ways';

export const theme = () => ({ font: 'text', ink: PAL.cream, plate, nine, hear: (ctx: Ctx, n: string) => hear(ctx, n) });
export interface How { road?: number; day?: string; guide?: boolean }
export interface Result { road: number; day?: string; steps: number; slips: number; time: number; coins: number; won: boolean; first: boolean; stamps: [boolean, boolean]; fresh: [boolean, boolean]; faster: boolean }
export const lateOf = (road: number): number => Math.min(1, Math.max(0, (road - 5) / 14));
/** The sea around the low screen: the same water, painted once. */
export function sea(ctx: Ctx, late: number): void { ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 4000, height: 2600, color: '#' + [0, 8, 16].map((s) => ((mix(C.water, C.deep, 0.25 + late * 0.75) >>> s) & 255).toString(16).padStart(2, '0')).join('') }, layer: -20 }); }

/** Yoichi over his two feet; the feet are in pixels. `up`: how far the second one hovers. */
export function yoichi(ctx: Ctx, g: Canvas, ax: number, ay: number, bx: number, by: number, clog: number, o: { up?: number; dir?: number; flip?: boolean; wet?: boolean; lift?: number } = {}): void {
  const { up = 2, lift = 0 } = o, mx = (ax + bx) / 2, my = (ay + by) / 2 - lift, hip = my - 7, skin = ink('#efbb8c'), shade = ink('#c98a62'), turn = (x: number, y: number, u: number, v: number): number => ((Math.round((Math.atan2(v - y, u - x) / Math.PI) * 4) % 8) + 8) % 8;
  g.disc(mx, my + 3, 6, C.ink, 0.22, 0.45); g.disc(bx, by + 2, 4, C.ink, 0.25, 0.5);
  const foot = (x: number, y: number, u: number): void => { g.mid(spr(ctx, `clog-${clog}-${turn(mx, my, x, y)}`), x, y - u); }, leg = (x: number, y: number, side: number, u: number): void => { const kx = mx + (x - mx) * 0.55, ky = hip + (y - u - hip) * 0.42 - 2; for (const [c, w] of [[C.ink, 5], [side < 0 ? shade : skin, 3]] as const) { g.line(mx + side * 2, hip, kx, ky, c, w); g.line(kx, ky, x, y - u - 1, c, w); } };
  const a = ax <= bx ? -1 : 1, first = ay < by; if (first) { foot(ax, ay, 0); leg(ax, ay, a, 0); foot(bx, by, up); leg(bx, by, -a, up); } else { foot(bx, by, up); leg(bx, by, -a, up); foot(ax, ay, 0); leg(ax, ay, a, 0); }
  if (o.wet) g.blit(spr(ctx, 'man-wet'), mx - 12, hip - 24); else g.blit(spr(ctx, 'man-' + (o.dir ?? 2)), mx - 9, hip - 22, o.flip);
}
interface Drop { x: number; y: number; vx: number; vy: number; g: number; t: number; c: number; s: number }

export class Play {
  readonly keep: Kept; private maps: number[]; private at = 0; private L!: Land; w!: Walk; private base!: Canvas; private old: Canvas | null = null; private glass: Glass; private desk: Desk; private hud: Sheet;
  mode: 'walk' | 'rope' | 'wet' | 'out' = 'walk'; private t = 0; private since = 0; private steps = 0; private slips = 0; private time = 0; private held = false; private bits: Drop[] = []; private stamp = 0; private combo = 0; private lastStep = 0; private lamp = 0; private prints: [number, number][][] = []; private pausing = false; private from: [number, number] = [0, 0]; private hinted = 0; private paid = 0; private bugsAway: { x: number; y: number; vx: number; vy: number; t: number }[] = [];
  private tClock: Actor; private tSteps: Actor; private tHint: Actor; private hintBack: Actor; private trousers: Actor[] = []; private pips: Actor[] = []; private wetSheet: Sheet | null = null; private hintText = '';
  constructor(readonly ctx: Ctx, readonly how: How) {
    this.keep = load(ctx); this.maps = how.day ? dayMaps(how.day) : ROADS[how.road ?? 0]; sea(ctx, this.late); this.glass = new Glass(ctx, 0); this.desk = new Desk(ctx, theme()); const s = (this.hud = this.desk.sheet(60)); s.own = true;
    s.plate('strip', 0, 592, 712, 88, 0); const name = s.text(-336, 594, how.day ? this.say(W.day) : `${(how.road ?? 0) + 1}  ${this.say(ROADN[how.road ?? 0])}`, 30, { at: 'left' }); if (name.width > 250) { name.scaleX = name.scaleY = 250 / name.width; name.x = -336 + 125; }
    if (!how.day) for (let i = 0; i < slipsOf(this.keep); i++) this.trousers.push(s.pic(pic(ctx, 'pants'), -42 + i * 46, 593, 44, 44, 3)); else s.pic(pic(ctx, 'wetpants'), -20, 593, 44, 44, 3); this.tClock = s.text(264, 594, '0.0', 32, { at: 'right', font: 'number' }); s.button(312, 592, 76, 72, 'side', '', () => this.pause(), { icon: pic(ctx, 'pause') });
    s.plate('strip', 0, -596, 712, 80, 0); s.pic(pic(ctx, `clog-${this.keep.clog}-0`), -318, -596, 48, 48, 3); this.tSteps = s.text(-288, -594, '0', 32, { at: 'left', font: 'number' }); this.maps.forEach((_, i) => this.pips.push(s.pic(pic(ctx, 'dull'), 322 - (this.maps.length - 1 - i) * 34, -596, 34, 54, 3))); this.hintBack = s.plate('paper', 0, -596, 712, 80, 5); this.tHint = s.text(0, -594, '', 28, { width: 690, color: PAL.light, up: 7 }); this.hint(null);
    this.begin(0); this.keep.runs++; store(ctx, this.keep); ctx.platform.event('level_start', { road: how.road ?? -1, day: !!how.day }); tune(ctx, this.keep.sound, how.day ? 0.4 : this.late);
  }
  private get late(): number { return this.how.day ? 0.6 : lateOf(this.how.road ?? 0); } private get n(): number { return this.how.road ?? 0; } /** The very first road cannot be lost. */ private get limit(): number { return this.how.day || (this.n === 0 && !this.keep.best[0]) ? 999 : slipsOf(this.keep); }
  private say(t: T3, ...v: (string | number)[]): string { return say(this.ctx, t, ...v); }
  private begin(i: number): void { this.at = i; const m = this.maps[i]; this.L = parse(MAPS[m].rows); this.base = ground(this.ctx, this.L, MAPS[m].floor, this.late, false, m); this.w = new Walk(this.L, SOLE[this.keep.sole], (e, x, y) => this.heard(e, x, y)); this.lamp = 0; this.since = 0; this.bugsAway = []; this.teach(); }
  /** The one thing that is new on this road, until the road has been walked once. */
  private teach(): void { const n = this.n; this.hinted = 0; if (this.how.day || this.keep.best[n]) { this.hint(null); return; } const kinds = new Set(MAPS[this.maps[this.at]].rows.join('')), t: Record<number, T3> = { 0: this.ctx.input.device === 'keys' ? W.key : W.tap, 1: W.ink, 3: W.hold, 5: W.hold, 6: W.wall, 7: W.bug, 9: W.mud, 10: W.lock }; const x = t[n]; if (!x || (n === 1 && !kinds.has('o')) || (n === 6 && !kinds.has('#')) || (n === 9 && !kinds.has('m')) || (n === 10 && !kinds.has('k')) || (n === 7 && this.at > 0) || ((n === 3 || n === 5) && this.at > 0)) this.hint(null); else this.hint(this.say(x)); }
  private hint(t: string | null): void { this.hintText = t ?? ''; this.hintBack.visible = this.tHint.visible = !!t; if (t) this.tHint.setText(t); }
  private X(x: number): number { return OX + (x + 0.5) * S; } private Y(y: number): number { return OY + (y + 0.5) * S; }
  private splash(x: number, y: number, c: number, n: number, force = 1): void { for (let i = 0; i < n; i++) { const a = (i / n) * 6.283 + 0.3, v = (14 + ((i * 7) % 5) * 5) * force; this.bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v * 0.6 - 26 * force, g: 130, t: 0.45, c, s: i % 3 ? 1 : 2 }); } }
  private heard(e: Event, x: number, y: number): void {
    const { ctx } = this, X = this.X(x), Y = this.Y(y), c = at(this.L, x, y);
    if (e === 'down' || (e === 'step' && this.stamp <= 0)) { const kind = c === 'm' ? 'mud' : { mat: 'mat', yard: 'mat', plank: 'plank', board: 'plank', stone: 'stone' }[MAPS[this.maps[this.at]].floor], now = this.since; if (now - this.lastStep < 1.15) this.combo++; else this.combo = 0; this.lastStep = now; hear(ctx, 'step-' + kind, 1, 1 + Math.min(6, this.combo) * 0.035); this.stamp = 0.16; this.splash(X, Y + 2, c === 'm' ? C.silt : C.light, 5, 0.45); }
    if (e === 'step') { this.stamp = 0; this.hinted++; if (this.n === 0 && this.hinted === 3) this.hint(null); if (Math.hypot(this.L.fin[0] - x, this.L.fin[1] - y) < 1 && (this.w.got & this.L.need) !== this.L.need) { this.hint(this.say(W.left)); this.hinted = -4; } else if (this.hintText === this.say(W.left) && this.hinted > -2) this.hint(null); }
    if (e === 'ripple') hear(ctx, 'ripple'); if (e === 'lift') { this.stamp = 0; hear(ctx, 'stretch'); if (this.n === 3) this.hinted = 9; } if (e === 'wall') { hear(ctx, 'wall'); this.splash(X, Y - 4, C.cream, 4, 0.5); }
    if (e === 'slip' || e === 'sink') { hear(ctx, 'splash'); hear(ctx, 'hey', 0.8, 0.95 + (this.slips % 3) * 0.06); this.combo = 0; this.splash(X, Y, e === 'sink' ? C.silt : C.shine, 14, 1.2); this.slips++; const p = this.trousers[slipsOf(this.keep) - this.slips]; if (p) { p.setImage(pic(ctx, 'wetpants')); void p.tween({ scaleX: 1.35, scaleY: 1.35 }, 0.12, 'out').then(() => { if (p.alive) void p.tween({ scaleX: 1, scaleY: 1 }, 0.2, 'in-out'); }); } }
    if (e === 'bug') { hear(ctx, 'bug'); const dx = x - this.w.px, dy = y - this.w.py, l = Math.hypot(dx, dy) || 1; this.bugsAway.push({ x: X, y: Y, vx: (dx / l - (dy / l) * this.w.d) * 80, vy: (dy / l + (dx / l) * this.w.d) * 80 - 40, t: 0 }); this.splash(X, Y, ink('#8fe0a0'), 6, 0.7); }
    if (e === 'ink') { hear(ctx, 'ink'); this.splash(X, Y, C.ink, 9, 0.8); } if (e === 'key') { hear(ctx, 'key'); this.splash(X, Y, ink('#ffd23f'), 12, 1); const m = this.maps[this.at]; this.base = ground(ctx, this.L, MAPS[m].floor, this.late, true, m); }
    if (e === 'home') { hear(ctx, 'lamp'); this.pips[this.at]?.setImage(pic(ctx, 'lamp')); this.splash(this.X(this.L.fin[0]), this.Y(this.L.fin[1]) - 16, C.lamp, 14, 1.1); }
  }
  pause(): void {
    if (this.pausing || this.mode === 'out' || this.mode === 'wet') return; const { ctx } = this; this.pausing = true; ctx.platform.mayLeave(true); const s = this.desk.over(PAL.ink, 0.6), shut = (): void => { this.pausing = false; this.held = true; ctx.platform.mayLeave(false); s.close(); }; s.back = shut; s.plate('paper', 0, 0, 520, 640); s.text(0, 246, this.say(W.pause), 46, { font: 'title' }); s.button(0, 136, 400, 96, 'main', this.say(W.goOn), shut, { size: 34, font: 'title' }); s.button(0, 26, 400, 88, 'side', this.say(W.again), () => ctx.goto('play', this.how), { size: 30, icon: pic(ctx, 'again') });
    const lab = (): string => `${this.say(W.music)}  ${this.say(this.keep.sound ? W.on : W.off)}`, b = s.button(0, -76, 400, 88, 'side', lab(), () => { this.keep.sound = !this.keep.sound; store(ctx, this.keep); tune(ctx, this.keep.sound, this.late); b.parts[1].setText(lab()); }, { size: 30 }); s.button(0, -178, 400, 88, 'side', this.say(W.roads), () => ctx.goto(this.how.day ? 'day' : 'roads'), { size: 30, icon: pic(ctx, 'map') }); s.text(0, -266, this.say([W.hint1, W.hint2, W.hint3][this.keep.runs % 3]), 24, { width: 460, color: '#b9c3e6' });
  }
  update(dt: number): void {
    dt = Math.min(dt, 0.05); const { ctx, w } = this; this.t += dt; if (this.pausing) { this.desk.update(dt); this.draw(0); return; } const p = ctx.input.pointer, down = ctx.input.down('ok') || p.down;
    if (this.mode === 'wet') { this.desk.update(dt); this.draw(dt); return; }
    if (ctx.input.pressed('pause') || ctx.input.pressed('back')) { this.pause(); return; } if (p.pressed && p.x > 262 && p.y > 540) { this.held = true; this.pause(); return; }
    if (!down) { if (this.mode === 'walk' && w.state !== 'trip') w.release(); this.held = false; }
    if (this.mode === 'walk') {
      if ((p.pressed || ctx.input.pressed('ok')) && !this.held) w.press(); this.since += dt; const s0 = w.slips; w.tick(dt); void s0; this.time += dt; if (this.stamp > 0) this.stamp -= dt;
      if (this.slips >= this.limit && w.state !== 'home') this.soaked(); else if (w.state === 'home' && (this.lamp += dt) > 0.55) { this.steps += w.steps; this.prints.push([...w.prints]); if (this.at + 1 < this.maps.length) { this.old = this.base; this.from = [this.X(w.px), this.Y(w.py)]; this.mode = 'rope'; this.since = 0; this.begin(this.at + 1); hear(ctx, 'rope'); } else this.finish(); }
    } else if (this.mode === 'rope') { this.time += dt; if ((this.since += dt) >= 1) { this.mode = 'walk'; this.since = 0; this.lastStep = -9; this.old = null; this.held = down; hear(ctx, 'step-plank', 0.7); } }
    this.tClock.setText(this.time.toFixed(1)); const n = this.steps + (this.mode === 'walk' && w.state !== 'home' ? w.steps : this.mode === 'walk' && this.at === this.prints.length ? w.steps : 0); this.tSteps.setText(String(n)); this.draw(dt);
  }
  /** Too many slips: he wrings his trousers at the roadside; one press and the road begins again. */
  private soaked(): void {
    const { ctx, keep } = this; this.mode = 'wet'; this.hint(null); this.paid = pay(this.n, false, false); keep.coins += this.paid; store(ctx, keep); ctx.platform.event('level_end', { road: this.n, won: false, steps: this.steps + this.w.steps, slips: this.slips }); hear(ctx, 'wring');
    const s = (this.wetSheet = this.desk.sheet(160)); const dy = this.w.py > 8 ? 700 : 0; s.plate('paper', 0, dy - 432, 700, 400, 0); s.text(0, dy - 290, this.say(W.wet), 34, { font: 'title', width: 640 }); s.pic(pic(ctx, 'coin'), -40, dy - 350, 40, 40, 4); s.text(-8, dy - 349, '+' + this.paid, 30, { at: 'left', font: 'number' }); s.button(0, dy - 440, 440, 104, 'main', this.say(W.again), () => ctx.goto('play', { ...this.how, guide: this.how.guide }), { size: 42, font: 'title' }); const shop = this.keep.sole < 4 && keep.coins >= [60, 150, 300, 480][keep.sole]; s.button(-154, dy - 560, 290, 88, 'side', this.say(W.roads), () => ctx.goto('roads'), { size: 28, icon: pic(ctx, 'map') }); s.button(154, dy - 560, 290, 88, shop ? 'lit' : 'side', this.say(W.shop), () => ctx.goto('shop'), { size: 28, icon: pic(ctx, 'sole') }); s.back = () => ctx.goto('roads'); s.eager = true;
  }
  private finish(): void {
    const { ctx, keep, n, how } = this; this.mode = 'out'; const b: Best = { steps: this.steps, slips: this.slips, time: Math.round(this.time * 10) / 10 }; ctx.platform.event('level_end', { road: how.day ? -1 : n, won: true, ...b }); let r: Result;
    if (how.day) { const old = keep.days[how.day], faster = !old || total(b) < total(old), coins = old ? 0 : 15; if (faster) keep.days[how.day] = { ...b, prints: this.prints.map((q) => q.map(([x, y]) => [Math.round(x * 10) / 10, Math.round(y * 10) / 10])) }; else old.steps = Math.min(old.steps, b.steps); for (const d of Object.keys(keep.days).sort().slice(0, -14)) delete keep.days[d]; keep.coins += coins; r = { road: -1, day: how.day, ...b, coins, won: true, first: !old, stamps: [false, false], fresh: [false, false], faster }; }
    else { const old = keep.best[n], had: [boolean, boolean] = [few(keep, n), !!old && old.slips === 0], coins = pay(n, true, !!old); keep.best[n] = old ? { steps: Math.min(old.steps, b.steps), slips: Math.min(old.slips, b.slips), time: Math.min(old.time, b.time) } : b; keep.coins += coins; const now: [boolean, boolean] = [few(keep, n), keep.best[n]!.slips === 0]; r = { road: n, ...b, coins, won: true, first: !old, stamps: now, fresh: [now[0] && !had[0], now[1] && !had[1]], faster: !!old && b.time < old.time }; }
    store(ctx, keep); ctx.time.after(0.35, () => (!how.day && n === ROADS.length - 1 && !keep.ended ? ctx.goto('end', r) : ctx.goto('result', r)));
  }
  private draw(dt: number): void {
    const g = this.glass, { w, ctx } = this;
    if (this.mode === 'rope' && this.old) { const k = this.since, e = k < 0.5 ? 2 * k * k : 1 - 2 * (1 - k) * (1 - k), sh = Math.round(e * ROWS); for (let y = 0; y < ROWS; y++) { const src = y - sh; if (src >= 0) g.d.set(this.old.d.subarray(src * g.w, (src + 1) * g.w), y * g.w); else g.d.set(this.base.d.subarray((src + ROWS) * g.w, (src + ROWS + 1) * g.w), y * g.w); } this.things(g, sh - ROWS, dt); const tx = this.X(w.px) + 16, ty = this.Y(w.py), x = this.from[0] + (tx - this.from[0]) * e, y = this.from[1] + (ty - this.from[1]) * e - Math.sin(k * Math.PI) * 26, sw = Math.sin(k * Math.PI * 2) * 7; g.line(x + sw * 0.4, -2, x + sw, y - 34, C.light, 1); yoichi(ctx, g, x - 9 + sw, y - 2, x + 9 + sw * 1.8, y, this.keep.clog, { dir: 0, up: 4 }); this.sprinkle(g, dt); g.show(); return; }
    g.d.set(this.base.d); this.water(g); this.things(g, 0, dt); const px = this.X(w.px), py = this.Y(w.py), fx = this.X(w.x), fy = this.Y(w.y), home = w.state === 'home', trip = w.state === 'trip';
    // Chalk of the last steps, and of the best walk of the day.
    if (this.how.day) for (const [x, y] of this.keep.days[this.how.day]?.prints[this.at] ?? []) g.ring(this.X(x), this.Y(y), 4, C.cream, 2.4, 0.4); w.prints.slice(-7, -1).forEach(([x, y], i) => g.ring(this.X(x), this.Y(y), 4, C.cream, 3, 0.15 + i * 0.07));
    if (this.how.guide) { const way = WAYS[this.maps[this.at]][1]; way.forEach(([x, y, long], i) => { if (i < w.steps) return; const X = this.X(x), Y = this.Y(y); g.disc(X, Y, 6, long ? C.lamp : C.cream, 0.75); g.ring(X, Y, 7, C.ink, 1.3); for (let q = 0; q <= i; q++) g.box(Math.round(X) - i + q * 2 - (i ? 0 : 0), Math.round(Y) - 2, 1, 5, C.ink); }); }
    if (!home && this.mode !== 'wet') {
      // Around the standing foot chalk; in mud a ring that runs out; behind the swinging foot a fading arc; under it what it would land on.
      if (at(this.L, w.px, w.py) === 'm') { const left = 1 - w.mud / MUD; g.disc(px, py, 9, C.mud, 0.5, 0.8); for (let i = 0; i < 40 * left; i++) { const a = -1.571 + (i / 40) * 6.283; g.box(Math.round(px + Math.cos(a) * 9), Math.round(py + Math.sin(a) * 8), 2, 2, left < 0.4 ? C.red : C.cream); } } else g.ring(px, py, 8, C.cream, 2.1, 0.85);
      if (!trip) { const r = w.r * S; if (w.state === 'long') { g.ring(px, py, LONG * S, C.lamp, 5, 0.8, this.t * 0.4); } for (let i = 0; i < 22; i++) { const a = w.a - w.d * SPIN * 0.3 * (i / 21), k = 0.75 * (1 - i / 22); for (const o of [-1, 0, 1]) if (o === 0 || i < 9) g.tint(Math.round(px + Math.cos(a) * (r + o)), Math.round(py + Math.sin(a) * (r + o)), C.cream, k * (o ? 0.5 : 1)); } const c = at(this.L, w.x, w.y), firm = c !== '~' && c !== '#' && c !== 'D', q = w.state === 'press' ? 1 - Math.min(1, w.wait / 0.12) * 0.4 : 1; g.ring(fx, fy + 1, w.state === 'press' && !firm ? 5 + w.wait * 30 : 7 * q, firm ? C.light : C.shine, firm ? 1.5 : 2.5, firm ? 1 : 0.9, 0, 0.8); }
    }
    if (this.n === 0 && !this.how.day && !this.keep.best[0] && this.hinted < 3 && this.mode === 'walk') { const k = 0.5 + 0.5 * Math.sin(this.t * 2.6), X = 122, Y = 276; g.disc(X, Y + 2, 17, C.ink, 0.6); g.disc(X, Y, 16, mix(C.wine, C.red, 0.3 + k * 0.7)); g.disc(X, Y - 1, 13, mix(C.red, C.lamp, k * 0.8)); g.ring(X, Y, 18 + k * 3, C.light, 3, 0.3 + k * 0.5); g.mid(spr(ctx, `clog-${this.keep.clog}-2`), X, Y); }
    const dx = w.x - w.px, dy = w.y - w.py; if (trip || this.mode === 'wet') { const k = trip ? w.wait / 0.6 : 1, q = SHORT * S * 0.55 * k; yoichi(ctx, g, px, py, px + Math.cos(w.a) * q, py + Math.sin(w.a) * q, this.keep.clog, { up: this.mode === 'wet' ? 0 : 3, wet: true }); } else yoichi(ctx, g, px, py, fx, fy, this.keep.clog, { up: w.state === 'press' || home ? 0 : 3, dir: home ? 2 : Math.abs(dx) > Math.abs(dy) * 1.1 ? 1 : dy * w.d > 0 ? 2 : 0, flip: dx * 1 + 0 < 0, lift: home ? Math.abs(Math.sin(this.lamp * 9)) * 4 : 0 });
    this.sprinkle(g, dt); g.show();
  }
  private water(g: Canvas): void { for (let i = 0; i < 26; i++) { const x = (i * 67) % 176, y = 26 + ((i * 101) % 270), k = Math.sin(this.t * 0.7 + i * 1.7); if (k < 0.2) continue; const j = OX + Math.floor((x - OX) / S), c = at(this.L, Math.floor((x - OX) / S), Math.floor((y - OY) / S)); void j; if (c === '~' && at(this.L, Math.floor((x + 6 - OX) / S), Math.floor((y - OY) / S)) === '~') for (let q = 0; q < 6; q++) g.tint(x + q, y, C.shine, k * 0.45); } }
  private things(g: Canvas, oy: number, dt: number): void {
    const { L, w, ctx } = this, ready = (w.got & L.need) === L.need, f = L.fin, X = this.X(f[0]), Y = this.Y(f[1]) + oy; L.drops.forEach(([x, y], k) => { if (!((w.got >> (L.bugs.length + k)) & 1)) { const u = this.X(x), v = this.Y(y) + oy; g.ring(u, v, 8 + Math.sin(this.t * 3) * 0.8, C.cream, 3, 0.8); g.mid(spr(ctx, 'ink'), u, v); } }); L.bugs.forEach(([x, y], k) => { if (!((w.got >> k) & 1)) g.mid(spr(ctx, 'beetle'), this.X(x), this.Y(y) + oy + Math.round(Math.sin(this.t * 2 + k)), k % 2 === 1); });
    if (!(w.got & L.key)) MAPS[this.maps[this.at]].rows.forEach((r, y) => { const x = r.indexOf('k'); if (x >= 0) { const u = this.X(x), v = this.Y(y) + oy; g.ring(u, v, 9, C.light, 3, 0.8, this.t * 0.6); g.mid(spr(ctx, 'key'), u, v - 1 + Math.round(Math.sin(this.t * 2.4))); } });
    if (ready) { for (const [r, k] of [[34, 0.07], [25, 0.1], [16, 0.16]]) g.disc(X, Y - 8, r + Math.sin(this.t * 1.6) * 1, C.lamp, k); } g.ring(X, Y, S, ready ? C.lamp : C.stone, 3, 0.9); g.blit(spr(ctx, ready ? 'lamp' : 'dull'), X - 9, Y - 24);
    for (const b of this.bugsAway) { b.t += dt; b.x += b.vx * dt; b.y += b.vy * dt; b.vy += 60 * dt; if (b.t < 1.2) g.mid(spr(ctx, 'beetle'), b.x, b.y + oy, Math.floor(b.t * 12) % 2 === 1); }
  }
  private sprinkle(g: Canvas, dt: number): void { this.bits = this.bits.filter((b) => (b.t -= dt) > 0); for (const b of this.bits) { b.x += b.vx * dt; b.y += b.vy * dt; b.vy += b.g * dt; g.box(Math.round(b.x), Math.round(b.y), b.s, b.s, b.c); } }
}
export { CLOGS, DAY_AFTER, next, open, today };
