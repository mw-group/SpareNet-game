// A trip up the mountain, and before it, if enough people have said thank you, the choice of a place for a new bay.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare, type Sky } from './art';
import { GO, KINDS, Lane, TOP, type Kind } from './lane';
import { inCave, nearest, place } from './path';
import { helpSheet, resultSheet } from './sheets-ui';
import { hear } from './sounds';
import { allBays, canDig, dayNumber, keep, memory, nextTrip, today, won, type Memory } from './store';
import { dice, DIG, OLD_TIME, OLD_TRIP, seedOf, timeOf, traffic, TRIPS, type Trip } from './trips';
import { Panel } from './ui';
import { View } from './view';
import { TEXT, langOf, pick, type Words } from './words';

export type Setup = { trip: number; skip?: boolean } | { daily: true; old?: boolean; skip?: boolean } | { move: true };
/** What is delivered on an ordinary day. */
export function dailyTrip(old: boolean): { trip: Trip; time: number; seed: number; cargo: number } { const d = dayNumber(), r = dice(d * 7 + (old ? 3 : 0)); r(); if (old) return { trip: OLD_TRIP, time: OLD_TIME, seed: 40000 + d, cargo: Math.floor(r() * 11) }; const i = 3 + Math.floor(r() * 8); return { trip: { ...TRIPS[i], sky: ([0, 1, 2] as Sky[])[d % 3] }, time: timeOf(i) + 25, seed: 50000 + d, cargo: Math.floor(r() * 11) }; }
export class Play {
  readonly lane: Lane;
  readonly trip: number;
  readonly daily: boolean;
  readonly old: boolean;
  private ctx: Ctx;
  private w: Words;
  private mem: Memory;
  private view: View;
  private time: number;
  private cargo: number;
  private hud: Panel;
  private over: Panel | null = null;
  private strip: Panel | null = null;
  private stripUntil = 0;
  private begun = false;
  private ended = false;
  private holding: 'go' | 'back' | '' = '';
  private fast = false;
  private fastBtn: Actor[] = [];
  private told = new Set<string>();
  private clock!: Actor;
  private score!: Actor;
  private pads: Actor[] = [];
  private dots: Actor[] = [];
  private me!: Actor;
  private meet: Actor;
  private marks: number[] = [];
  private stops = 0;
  private rings: { a: Actor; m: number; t: number }[] = [];
  private engine: { volume: number; rate: number };
  private beep: { volume: number };
  private hand: Actor | null = null;
  private digging: Digger | null = null;
  private quote = 0;
  constructor(ctx: Ctx, setup: Setup) {
    this.ctx = ctx; this.w = TEXT[langOf(ctx)]; const mem = (this.mem = memory(ctx)), moving = 'move' in setup; this.trip = 'trip' in setup ? setup.trip : -1; this.daily = 'daily' in setup; this.old = 'daily' in setup && !!setup.old; const day = this.daily ? dailyTrip(this.old) : null, trip = day?.trip ?? TRIPS[Math.max(0, this.trip)]; this.time = day?.time ?? timeOf(Math.max(0, this.trip)); this.cargo = day?.cargo ?? Math.max(0, this.trip);
    const first = this.trip >= 0 && !won(mem, this.trip); if (first && !('skip' in setup && setup.skip && canDig(mem, this.old))) mem.tries[this.trip] = (mem.tries[this.trip] ?? 0) + 1;
    const len = moving ? TOP : trip.len, own = this.old ? mem.old : mem.bays; this.lane = new Lane(len, allBays(mem, this.old), moving ? [] : traffic(trip, this.trip >= 0 ? seedOf(this.trip, mem.tries[this.trip] ?? 1) : day!.seed)); const willDig = moving || (canDig(mem, this.old) && !('skip' in setup && setup.skip)); this.view = new View(ctx, trip.sky, this.lane, { fog: trip.fog && !willDig, own, person: moving ? undefined : this.cargo, end: len, driver: !moving });
    ctx.audio.loop('night', { volume: 0.7 }); this.engine = ctx.audio.loop('drive', { volume: 0 }) as never; this.beep = ctx.audio.loop('reverse', { volume: 0 }) as never; prepare(ctx, ['up', 'down', 'pause', 'fast', 'horn', 'clock', 'thanks', 'mark', 'hand', `parcel${this.cargo}`]);
    this.meet = ctx.world.spawn({ x: 0, y: 0, image: 'mark', layer: 15 }); this.meet.alpha = 0; this.hud = new Panel(ctx, 40, 0.1); this.view.update(1); this.view.update(1);
    if (willDig) { this.digging = new Digger(ctx, this.view, this.old, moving, len, () => ctx.goto(moving ? 'shop' : 'play', { ...setup, skip: true })); return; }
    this.buildHud(); ctx.platform.mayLeave(false); ctx.platform.event('level_start', this.trip >= 0 ? { level: this.trip + 1 } : { daily: true, old: this.old }); keep(ctx); this.intro();
  }
  private buildHud(): void {
    const { hud: h, lane, w, ctx } = this; h.plate(-548, 318, 164, 60, 'dark'); h.picture(-602, 318, 'clock', 38); this.clock = h.text(-530, 318, '', 32, { color: PAL.cream }); h.plate(-378, 318, 154, 60, 'dark'); h.picture(-424, 318, 'thanks', 48); this.score = h.text(-356, 318, '0', 32, { color: PAL.lamp }); h.button(590, 312, 78, 74, 'side', () => this.pause()); h.picture(590, 314, 'pause', 40);
    // The whole road as a string beside the mountain; knots are bays, lights are lights.
    h.plate(610, 12, 40, 500, 'dark'); h.keep(ctx.world.spawn({ x: 610, y: 12, shape: { kind: 'rect', width: 4, height: 460, color: '#5c78a4', radius: 2 }, layer: 42 })); for (const b of lane.bays) if (b > 0 && b < lane.len) h.keep(ctx.world.spawn({ x: 610, y: this.sy(b), shape: { kind: 'rect', width: 20, height: 5, color: PAL.mist, radius: 2 }, layer: 43 })); h.picture(610, 246, `parcel${this.cargo}`, 38); this.me = h.keep(ctx.world.spawn({ x: 610, y: 0, shape: { kind: 'circle', radius: 9, color: PAL.red }, layer: 46 }));
    const pad = (x: number, y: number, s: number, icon: string): void => { this.pads.push(h.plate(x, y, s, s, 'pad', 1), h.plate(x, y, s, s, 'held', 1.5)); h.picture(x, y + 2, icon, s * 0.5); }; pad(486, -266, 144, 'up'); pad(-556, -280, 112, 'down'); this.pads[1].alpha = this.pads[3].alpha = 0;
    if (this.trip !== 0) { h.button(-428, -290, 100, 90, 'side', () => this.hurry()); this.fastBtn = [h.picture(-428, -288, 'fast', 46)]; } if (this.trip >= 6 || this.daily) { h.button(-316, -290, 100, 90, 'side', () => this.horn()); h.picture(-316, -288, 'horn', 48); } void w;
  }
  private sy(m: number): number { return -218 + (460 * Math.max(0, Math.min(1, m / this.lane.len))); }
  private say(text: string, seconds = 4, who = ''): void { const t = pick(this.ctx, text); this.strip?.close(); this.hand?.kill(); this.hand = null; const p = (this.strip = new Panel(this.ctx, 46, 0)), a = p.text(0, 0, who ? `${who}\n${t}` : t, 28, { color: PAL.cream, width: 760 }); a.y = 262 - a.height / 2; p.plate(0, a.y, a.width + 60, a.height + 28, 'dark'); this.stripUntil = this.ctx.time.now + seconds; }
  private once(key: string, text: string, seconds?: number): boolean { if (this.told.has(key)) return false; this.told.add(key); this.say(text, seconds); return true; }
  private intro(): void {
    const { ctx, w, trip } = this, p = (this.strip = new Panel(ctx, 46, 0)); this.stripUntil = 1e12; const a = p.text(56, 0, trip >= 0 ? w.asks[trip] : w.dailyLine, 28, { color: PAL.ink, width: 660 }), H = a.height + 140, y = 268 - H / 2; a.y = y + 4; p.plate(0, y, 860, H, 'paper'); p.picture(-352, y, `parcel${this.cargo}`, 116); p.text(56, y + H / 2 - 36, trip >= 0 ? w.names[trip] : this.old ? w.old : w.daily, 38, { color: '#a8382a', font: 'title', fit: 640 }); p.text(56, y - H / 2 + 34, w.within(this.time), 27, { color: '#2f5f8a', fit: 640 }); const g = p.text(100, -276, pick(ctx, w.drive), 28, { color: PAL.ink, fit: 640 }); p.plate(100, -276, g.width + 50, 62, 'main');
    if (trip === 0) { const h = (this.hand = ctx.world.spawn({ x: 520, y: -330, image: 'hand', layer: 60 })), run = (): void => { if (!h.alive) return; void h.tween({ y: -310 }, 0.7, 'in-out').then(() => (h.alive ? h.tween({ y: -332 }, 0.7, 'in-out') : undefined)).then(run); }; run(); }
  }
  private hurry(): void { this.fast = !this.fast; }
  private horn(): void { const { ctx, lane, view } = this; hear(ctx, 'horn'); if (lane.cars.some((c) => c.kind === 'sheep' && Math.abs(c.x - lane.x) < 220)) this.once('uncle0', `${this.w.uncleName}\n${this.w.uncle[0]}`, 4); ctx.time.after(0.5, () => { let n = 0; for (const c of lane.cars) if (c.x > lane.x && c.x - lane.x < 300 && c.kind !== 'sheep' && n < 3) { const a = ctx.world.spawn({ x: 0, y: 0, image: 'horn', size: { width: 54, height: 54 }, layer: 32 }); this.rings.push({ a, m: c.x, t: 0 }); if (!n++) hear(ctx, 'answer', { volume: 0.8, rate: c.kind === 'car' ? 1.3 : c.kind === 'bus' ? 0.9 : c.kind === 'timber' ? 0.72 : 1.7 }); } }); void view; }
  private pause(): void {
    if (this.over || this.ended) return; const { ctx, w } = this, p = (this.over = new Panel(ctx, 80, 0.15)), close = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); }; ctx.platform.mayLeave(true); this.holding = ''; this.engine.volume = 0; this.beep.volume = 0; hear(ctx, 'page'); const again = (): void => ctx.goto('play', this.trip >= 0 ? { trip: this.trip } : { daily: true, old: this.old });
    p.veil('#0a1026b0'); p.plate(0, 0, 540, 610, 'sheet'); p.text(0, 246, w.pause, 48, { color: PAL.lamp, font: 'title', fit: 460 }); ([[w.resume, close, 'main'], [w.help, () => { p.open = false; this.over = helpSheet(ctx, () => { this.over = p; p.open = true; }); }, 'side'], [w.restart, again, 'side'], [w.shop, () => ctx.goto('shop'), 'side'], [w.home, () => ctx.goto('title'), 'side']] as [string, () => void, string][]).forEach(([t, fn, k], i) => p.button(0, 154 - i * 94, 400, 76, k, fn, t, 31)); p.back = close;
  }
  /** What is held now: 1 up, -1 back, 0 nothing. */
  hands(dt: number): number {
    const { ctx, lane, view } = this, { input } = ctx, p = input.pointer; if (input.pressed('pause') || input.pressed('back')) { this.pause(); return 0; } if (input.pressed('fast') && this.trip !== 0) this.hurry(); if (input.pressed('horn') && (this.trip >= 6 || this.daily)) this.horn();
    if (p.pressed) {
      if (this.hud.hit(p.x, p.y)) { this.hud.touch(dt); return 0; } const over = (x: number, y: number, r: number): boolean => Math.hypot(p.x - x, p.y - y) < r; this.holding = '';
      if (over(486, -266, 104)) this.holding = 'go'; else if (over(-556, -280, 84)) this.holding = 'back'; else { const m = lane.bays.filter((b) => b > 0 && b <= lane.len + 5).map((b) => { const [x, y] = view.at(b, -14); return { b, d: Math.hypot(p.x - x, p.y - y) }; }).sort((a, b) => a.d - b.d)[0]; if (m && m.d < 78) { if (this.begin()) { lane.to = m.b; hear(ctx, 'tap'); this.mark(m.b); } } else this.holding = p.x < -330 && p.y < -100 ? 'back' : 'go'; }
    } else this.hud.touch(dt); if (!p.down) this.holding = ''; const s = input.stick('move'), v = Math.abs(s.y) > Math.abs(s.x) ? s.y : s.x; return this.holding === 'go' || input.down('ok') || input.down('gas') || v > 0.5 ? 1 : this.holding === 'back' || input.down('rear') || v < -0.5 ? -1 : 0;
  }
  private target: Actor | null = null;
  private mark(m: number): void { this.target?.kill(); const [x, y] = this.view.at(m, -14); this.target = this.ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 40, color: '#ffc95e55' }, layer: 12 }); void this.target.tween({ alpha: 0, scaleX: 1.6, scaleY: 1.6 }, 0.5, 'out'); }
  private begin(): boolean { if (this.ended) return false; if (!this.begun) { this.begun = true; this.strip?.close(); this.strip = null; this.hand?.kill(); this.hand = null; } return true; }
  update(dt: number): void {
    dt = Math.min(dt, 0.1); if (this.digging) { this.digging.update(dt); return; } if (this.over) { this.over.update(dt); return; } const { ctx, lane, view, w } = this; if (this.strip && ctx.time.now > this.stripUntil) { this.strip.close(); this.strip = null; }
    const go = this.ended ? 0 : this.hands(dt); if (this.over) return; if (go) this.begin(); if (go > 0 || lane.to >= 0 || !lane.inBay || (Math.abs(lane.v) > 0.1)) { if (this.fast && (go > 0 || lane.to >= 0)) this.fast = false; }
    const speed = this.fast && lane.inBay && !go ? 3 : 1; if (this.begun && !this.ended) { let left = dt * speed; while (left > 1e-6 && !lane.done) { const s = Math.min(0.05, left); left -= s; lane.step(s, go); this.listen(); } this.teach(); }
    this.engine.volume += ((this.begun && Math.abs(lane.v) > 0.3 ? 0.55 : 0) - this.engine.volume) * 0.15; this.engine.rate = 0.75 + Math.abs(lane.v) * 0.045; this.beep.volume = lane.v < -0.3 && !this.ended ? 0.5 : 0; view.update(dt * (speed > 1 ? 1.6 : 1)); this.show(go);
  }
  private listen(): void {
    const { ctx, lane, w, view, mem } = this; for (const n of lane.news.splice(0)) { const c = lane.cars.find((q) => q.id === n.car); if (n.what === 'bay' && lane.x < 5) continue; else if (n.what === 'bay') { hear(ctx, 'bay', { volume: 0.7 }); this.stops++; if (this.trip === 0) this.once('owes', w.owes, 4); else if (this.trip === 1) this.once('fast', w.fast, 4); } else if (n.what === 'thanks' && c) { hear(ctx, 'thanks'); view.flash(c.id); if (c.kind === 'bus' && this.quote < 1 && this.trip !== 2) { this.quote++; const mine = (this.old ? mem.old : mem.bays).some((b) => Math.abs(b - lane.x) < 5); this.say(mine ? w.zou[2] : w.zou[1], 3.5, w.zouName); } if (c.kind === 'sheep') this.say(w.uncle[2], 3.5, w.uncleName); hear(ctx, 'pass', { volume: 0.5, rate: c.kind === 'car' ? 1.2 : 0.9 }); } else if (n.what === 'yield') { hear(ctx, 'meet', { volume: 0.6, rate: 1.2 }); this.once('yield', w.yields, 4); } else if (n.what === 'forced' && c) { hear(ctx, 'meet'); this.marks.push(Math.round(lane.x)); if (c.kind === 'bus' && this.told.has('f-bus')) this.say(w.zou[0], 3, w.zouName); else if (!this.once(`f-${c.kind}`, w.forced[c.kind], 3.5) && c.kind === 'sheep') this.say(w.uncle[1], 3, w.uncleName); } else if (n.what === 'there') this.arrive(); }
  }
  private teach(): void { const { lane, w, trip, view, mem } = this; for (const c of lane.cars) if (c.x > lane.x && c.x - lane.x < 190 && view.seen(c.x) && !mem.told.includes(c.kind) && !(trip === 0 && !this.told.has('tap'))) { if (this.strip) break; mem.told.push(c.kind); this.say(w.kinds[c.kind], 5); return; } if (trip === 0) { if (lane.t > 0.8 && !this.strip) this.once('watch', w.watch, 4); if (lane.t > 5.2 && !this.strip) this.once('tap', w.tap, 6); if (lane.t > 13 && !this.strip) this.once('meet', w.meet, 5); } if (trip === 6 && lane.t > 6 && !this.strip) this.once('horn', w.horn, 5); }
  private show(go: number): void {
    const { lane, view, hud: h, ctx, mem } = this, left = Math.ceil(this.time - lane.t); this.clock.setText(left < 0 ? `+${-left}` : String(left)); this.score.setText(String(lane.thanks)); this.pads[1].alpha = go > 0 ? 1 : 0; this.pads[3].alpha = go < 0 || lane.forced >= 0 ? 1 : 0; this.me.y = this.sy(lane.x); for (const a of this.fastBtn) a.alpha = this.fast ? 1 : 0.55;
    const list = lane.cars.filter((c) => c.x < lane.len && c.x > lane.x && view.seen(c.x)); while (this.dots.length < list.length) this.dots.push(h.keep(ctx.world.spawn({ x: 610, y: 0, shape: { kind: 'circle', radius: 7, color: PAL.lamp }, layer: 45 }))); this.dots.forEach((d, i) => { const c = list[i]; d.alpha = c ? 1 : 0; if (c) { d.y = this.sy(c.x); d.scaleX = d.scaleY = c.kind === 'car' ? 0.8 : c.kind === 'bike' || c.kind === 'sheep' ? 0.6 : 1.15; } });
    // Where one would meet the next light when leaving now: for the first trip, and for whoever was late twice.
    const help = this.begun && !this.ended && lane.inBay && !go && lane.to < 0 && (this.trip === 0 || (this.trip > 0 && !won(mem, this.trip) && (mem.tries[this.trip] ?? 0) > 2)), next = list.filter((c) => c.kind !== 'bike' && c.state === 'come').sort((a, b) => a.x - b.x)[0]; if (help && next) { const v = KINDS[next.kind as Kind].v, m = lane.x + ((next.x - lane.x) * GO) / (GO + v), [x, y] = view.at(m, 0); this.meet.x = x; this.meet.y = y; this.meet.alpha = 1; } else this.meet.alpha = 0;
    for (const r of this.rings) { r.t += 1 / 60; const [x, y] = view.at(r.m, 46); r.a.x = x; r.a.y = Math.min(300, y); r.a.alpha = Math.max(0, 1.6 - r.t); if (r.t > 1.7) r.a.kill(); } this.rings = this.rings.filter((r) => r.t <= 1.7);
  }
  private arrive(): void {
    if (this.ended) return; this.ended = true; const { ctx, lane, mem, trip, time } = this, sec = lane.t, ok = sec <= time, got = ok ? lane.thanks : Math.floor(lane.thanks / 2), clean = ok && lane.backs < 0.5, first = trip >= 0 && !won(mem, trip); mem.thanks += got; mem.total += got; if (this.marks.length) mem.marks = [...this.marks, ...mem.marks].slice(0, 6); const fresh = clean && trip >= 0 && !mem.clean[trip]; if (ok) { if (trip >= 0) { mem.best[trip] = Math.min(mem.best[trip] ?? 1e9, Math.round(sec)); if (clean) mem.clean[trip] = true; } else if (this.old) mem.oldBest = Math.min(mem.oldBest || 1e9, Math.round(sec)); else mem.daily = { [today()]: Math.round(sec) }; } const all = ok && first && nextTrip(mem) < 0; keep(ctx); ctx.platform.event(ok ? 'level_clear' : 'level_fail', { level: trip + 1, seconds: Math.round(sec) }); ctx.platform.mayLeave(true); this.strip?.close(); this.strip = null; hear(ctx, trip === 11 ? 'bell' : ok ? 'done' : 'late');
    ctx.time.after(1.5, () => { this.over = resultSheet(ctx, { trip, daily: this.daily, old: this.old, cargo: this.cargo, ok, sec: Math.round(sec), time, thanks: lane.thanks, got, clean: fresh || (clean && trip < 0), all, stops: this.stops }); });
  }
}
/** Choosing where the village digs. Also used to move a bay that was dug before. */
class Digger {
  private ctx: Ctx;
  private view: View;
  private old: boolean;
  private moving: boolean;
  private most: number;
  private done: () => void;
  private w: Words;
  private panel: Panel;
  private at = -1;
  private taken = -1;
  private ghost: Actor;
  private spade: Actor;
  private label: Actor[] = [];
  private red: { a: Actor; m: number }[] = [];
  private pads: [number, number, number][] = [[-556, -190, 1], [-556, -296, -1]];
  private busy = false;
  /** Only a finger that came down on this page may choose; the one that opened it may still lie there. */
  private mine = false;
  constructor(ctx: Ctx, view: View, old: boolean, moving: boolean, len: number, done: () => void) {
    this.ctx = ctx; this.view = view; this.old = old; this.moving = moving; this.most = Math.min(TOP - 20, old ? 1000 : Math.max(len, 640)); this.done = done; const w = (this.w = TEXT[langOf(ctx)]), mem = memory(ctx), p = (this.panel = new Panel(ctx, 40, 0.3)); prepare(ctx, ['spade', 'up', 'down', 'mark', 'bay-own']); ctx.platform.mayLeave(true);
    const t = p.text(0, 312, moving ? w.move : w.digTitle, 38, { color: PAL.lamp, font: 'title', fit: 860 }), l = p.text(0, 262, moving ? w.moveLine : w.digLine, 26, { color: PAL.cream, fit: 860 }); p.plate(0, 288, Math.max(t.width, l.width) + 70, 112, 'dark'); this.ghost = ctx.world.spawn({ x: 0, y: 0, image: 'bay-own', layer: 14 }); this.spade = ctx.world.spawn({ x: 0, y: 0, image: 'spade', layer: 16 }); this.ghost.alpha = this.spade.alpha = 0;
    p.button(410, -290, 320, 92, 'main', () => this.dig(), w.dig, 32); p.button(130, -290, 210, 80, 'side', () => (moving ? ctx.goto('shop') : this.skip()), moving ? w.shop : w.later, 26); p.back = () => (moving ? ctx.goto('shop') : this.skip()); for (const [x, y, d] of this.pads) { p.plate(x, y, 100, 92, 'side', 1); p.picture(x, y + 2, d > 0 ? 'up' : 'down', 46); }
    if (!moving) { this.at = this.widest(); if (!old) for (const m of mem.marks) this.red.push({ a: ctx.world.spawn({ x: 0, y: 0, image: 'mark', layer: 13 }), m }); } view.cam = moving ? 120 : place(this.at).y; this.show();
  }
  private skip(): void { this.done(); }
  private bays(): number[] { return allBays(memory(this.ctx), this.old).filter((b) => b !== this.taken); }
  private widest(): number { const all = [0, ...this.bays().filter((b) => b < this.most), this.most].sort((a, b) => a - b); let at = 60, gap = 0; for (let i = 1; i < all.length; i++) if (all[i] - all[i - 1] > gap) { gap = all[i] - all[i - 1]; at = (all[i] + all[i - 1]) / 2; } for (let d = 0; d < 40; d += 2) for (const s of [1, -1]) if (!this.wrong(at + s * d)) return Math.round(at + s * d); return Math.round(at); }
  private near(m: number): [number, number] { const b = [0, ...this.bays()]; return [Math.min(...b.filter((q) => q <= m).map((q) => m - q)), Math.min(...b.filter((q) => q > m).map((q) => q - m), 999)]; }
  private wrong(m: number): string { const [a, b] = this.near(m); return Math.min(a, b) < 30 ? this.w.digNear : inCave(m, 6) ? this.w.digCave : ''; }
  private show(): void { for (const a of this.label.splice(0)) this.panel.drop(a); const m = this.at, on = m >= 0; this.ghost.alpha = on ? 1 : 0; this.spade.alpha = on ? 1 : 0; if (!on) return; const bad = this.wrong(m), [a, b] = this.near(m), t = this.panel.text(80, -196, bad || this.w.digFar(Math.round(a), b > 900 ? Math.round(TOP - m) : Math.round(b)), 27, { color: bad ? '#ffb0a0' : PAL.cream, fit: 760 }); this.label = [t, this.panel.plate(80, -196, t.width + 50, 56, 'dark')]; }
  private dig(): void { const { ctx } = this, mem = memory(ctx); if (this.busy || this.at < 0 || this.wrong(this.at)) { hear(ctx, 'tap', { rate: 0.6 }); return; } this.busy = true; const list = this.old ? mem.old : mem.bays; if (this.moving) list.splice(list.indexOf(this.taken), 1); else mem.thanks -= DIG; list.push(Math.round(this.at)); mem.marks = mem.marks.filter((m) => Math.abs(m - this.at) > 40); keep(ctx); ctx.platform.event('upgrade', { bay: Math.round(this.at) }); hear(ctx, 'dig'); this.view.layBays(allBays(mem, this.old), list); this.ghost.alpha = 0; void this.spade.tween({ angle: 24 }, 0.25, 'in-out').then(() => this.spade.tween({ angle: 0 }, 0.25, 'in-out')); for (const a of this.label.splice(0)) this.panel.drop(a); const t = this.panel.text(80, -196, this.w.dug, 28, { color: PAL.lamp, fit: 760 }); this.panel.plate(80, -196, t.width + 50, 56, 'dark'); ctx.time.after(1.5, () => this.done()); }
  private pick(m: number): void { const mem = memory(this.ctx), list = this.old ? mem.old : mem.bays; if (this.moving && this.taken < 0) { const b = [...list].sort((p, q) => Math.abs(p - m) - Math.abs(q - m))[0]; if (b !== undefined && Math.abs(b - m) < 14) { this.taken = b; this.at = b; hear(this.ctx, 'tap'); this.view.layBays(this.bays(), list.filter((q) => q !== b)); } } else this.at = Math.max(20, Math.min(this.most, m)); this.show(); }
  update(dt: number): void {
    const { ctx, view, panel } = this, { input } = ctx, p = input.pointer; if (this.busy) { view.update(dt, false); return; } if (p.pressed) this.mine = !panel.hit(p.x, p.y); if (p.pressed && panel.hit(p.x, p.y)) panel.update(dt); else { if (!p.pressed) panel.touch(dt); const s = input.stick('move'), v = Math.abs(s.y) > Math.abs(s.x) ? s.y : s.x, mem = memory(ctx), list = this.old ? mem.old : mem.bays; if (input.pressed('back') || input.pressed('pause')) { panel.back?.(); return; }
      if (this.moving && this.taken < 0) { if (input.pressed('ok') && list.length) this.pick(list[0]); if (Math.abs(v) > 0.4) view.cam += v * dt * 420; } else { if (Math.abs(v) > 0.4) { this.at = Math.max(20, Math.min(this.most, this.at + v * dt * 46)); this.show(); view.cam += (place(this.at).y - view.cam) * Math.min(1, dt * 4); } if (input.pressed('ok')) this.dig(); }
      if (p.down) { const pad = this.pads.find(([x, y]) => Math.abs(p.x - x) < 54 && Math.abs(p.y - y) < 50); if (pad) view.cam += pad[2] * dt * 460; else if (this.mine && !panel.hit(p.x, p.y) && p.y < 220) { const m = nearest(p.x, p.y + view.cam, this.most + 20); if (m >= 0 && (p.pressed || !this.moving || this.taken >= 0)) this.pick(m); } } }
    view.cam = Math.max(60, Math.min(place(this.most).y + 60, view.cam)); view.update(dt, false); if (this.at >= 0) { const [x, y] = view.at(this.at, -34), bad = this.wrong(this.at); this.ghost.x = x; this.ghost.y = y; this.ghost.alpha = bad ? 0.35 : 1; this.spade.x = x + 10; this.spade.y = y + 66; } for (const r of this.red) { const [x, y] = view.at(r.m, 4); r.a.x = x; r.a.y = y; }
  }
}
