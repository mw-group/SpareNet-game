// One flight: up, down, two tools, five others in the same sky.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { dice, draw, RACES, type Race } from './races';
import { helpSheet, resultSheet, type Result } from './sheets-ui';
import { SKIES } from './skies';
import { hear } from './sounds';
import { GOOD, keep, memory, owned, reached, SKINS, weekNumber, type Memory, type Tool } from './store';
import { Panel } from './ui';
import { FLOOR, HERO, View } from './view';
import { choose, FULL, Flight, fly, lengthOf, PLAIN, ROPE_TIME, windAt, windOf, zoneAt, type Gear, type Sky } from './wind';
import { langOf, pick, TEXT, type Words } from './words';

export type Setup = { race: number; leg?: number } | { week: true } | { calm: number };
interface Mind { who: string; f: Flight; next: number; want: number | null }
const LEN = 640;
/** The sky somebody meets: the three of a race take turns; the week has one of its own. */
export function skyOf(s: Setup, m: Memory): { race: Race; sky: Sky; limit: number; set: number; gear: Gear } {
  if ('week' in s) { const n = weekNumber(), race = RACES[4 + (n * 5) % 11]; for (let k = 0; ; k++) { const sky = draw(race, 900000 + n * 20 + k), t = fly(sky, FULL, 1), eye = fly(sky, FULL, 0); if (k > 12 || (eye > t * 1.05 && t < 170)) return { race, sky, limit: Math.round(t * 1.1), set: 0, gear: FULL }; } }
  if ('calm' in s) { const race: Race = { ...RACES[5], region: s.calm as 0, kind: 'lift2' }, sky = draw({ ...RACES[5] }, 5005 + s.calm * 7), t = fly(sky, PLAIN, 1, 0, dice(3), 0); return { race, sky, limit: Math.round(t * 1.02), set: 0, gear: PLAIN }; }
  const race = RACES[s.race], q = SKIES[s.race], set = s.leg !== undefined ? (m.legs[s.leg]?.set ?? 0) : (m.tries[s.race] ?? 0) % 3; return { race, sky: draw(race, q.seeds[set]), limit: q.limit, set, gear: m.gear };
}
export class Play {
  private ctx: Ctx;
  private w: Words;
  private mem: Memory;
  private setup: Setup;
  private race: Race;
  private sky: Sky;
  private limit: number;
  private set: number;
  private f: Flight;
  private view: View;
  private hud: Panel;
  private pre: Panel | null = null;
  private over: Panel | null = null;
  private tip: Panel | null = null;
  private tipLeft = 0;
  private bubble: Panel | null = null;
  private bubbleLeft = 0;
  private bubbleWho = '';
  private talkIn = 9;
  private others: Mind[] = [];
  private flying = false;
  private finished = 0;
  private want: number | null = null;
  private mine = false;
  private clock: Actor | null = null;
  private shown = -99;
  private cans: Actor[] = [];
  private dots: { who: string; a: Actor }[] = [];
  private kit: { t: Tool; left: number; badge: Actor | null; pic: Actor; x: number }[] = [];
  private aim: Actor;
  private hand: Actor | null = null;
  private burn: { stop(): void; volume: number } | null = null;
  private air: { volume: number }[] = [];
  private log: [number, number, number][] = [];
  private zone = 0;
  private told = new Set<string>();
  private glass = -1;
  private spin = 0;
  /** Seconds without fuel and without wind; `gone`: came down on the way. */
  private stuck = 0;
  private gone = false;
  constructor(ctx: Ctx, setup: Setup) {
    this.ctx = ctx; this.setup = setup; this.w = TEXT[langOf(ctx)]; const m = (this.mem = memory(ctx)), { race, sky, limit, set, gear } = skyOf(setup, m); this.race = race; this.sky = sky; this.limit = limit; this.set = set; const calm = 'calm' in setup; this.f = new Flight(sky, gear, calm ? 0 : undefined); if ('race' in setup && setup.leg !== undefined && m.legs[setup.leg]) { const l = m.legs[setup.leg]; this.f.x = sky.stations[setup.leg]; this.f.t = l.t; this.f.fuel = l.fuel; this.f.used = sky.stations.slice(0, setup.leg + 1); }
    this.view = new View(ctx, sky, race.region, m.skin, race.kind === 'fog'); this.hud = new Panel(ctx, 40, 0.2); this.aim = ctx.world.spawn({ x: HERO, y: 0, shape: { kind: 'rect', width: 170, height: 5, color: '#fff8e8d0', radius: 2 }, layer: 11.5 }); this.aim.alpha = 0; this.air = [ctx.audio.loop('open', { volume: 0.8 }), ctx.audio.loop('wide', { volume: 0 })]; this.meet(); this.build(); this.view.update(0, this.f, this.bagsLeft); this.minds(0); ctx.platform.mayLeave(true); this.before();
  }
  private get n(): number { return 'race' in this.setup ? this.setup.race : -1; }
  private get bagsLeft(): number { return this.kit.find((k) => k.t === 'bag')?.left ?? 0; }
  private meet(): void { const { sky, w } = this, i = this.n, list = i === 0 ? ['mona'] : i === 1 ? ['mona', 'otto'] : i === 2 ? ['mona', 'toby', 'yu', 'shin'] : ['mona', 'toby', 'yu', 'shin', 'fen', 'otto'], gear = this.f.gear; for (const who of list) { const f = new Flight(sky, { ...PLAIN, burner: 1 }, 'calm' in this.setup ? 0 : undefined); f.wait = (who === 'fen' ? 6.5 : 0.4 + list.indexOf(who) * 0.35) + gear.basket; if ('calm' in this.setup && who === 'toby') continue; if (who === 'fen') f.fuel += 1; this.others.push({ who, f, next: 0, want: 0 }); this.view.add(who, f, w.who[who]); } if (this.f.t > 0) { const end = this.f.t; for (const o of this.others) while (o.f.t < end && !o.f.done) this.think(o, 0.25); } }
  /** Each of them has a way of flying that never changes. */
  private think(o: Mind, dt: number): void {
    const { f } = o, n = this.sky.layers; if (f.t >= o.next && !f.done) { o.next = f.t + (o.who === 'toby' ? 0.7 : 1.5); const z = zoneAt(this.sky, f.x).i, better = (a: number, b: number): number => (windOf(this.sky, z, a, f.t) > windOf(this.sky, z, b, f.t) ? a : b); if (o.who === 'toby') o.want = choose(f, 0); else if (o.who === 'mona') o.want = choose(f, 1, 3.2); else if (o.who === 'fen') o.want = choose(f, 1); else if (o.who === 'yu') o.want = n > 3 ? better(3, 4) : n - 1; else if (o.who === 'shin') o.want = n > 3 ? better(1, 2) : better(0, 1); else o.want = Math.floor(n / 2); if (f.fuel <= 0 && (o.want ?? 0) > f.h) o.want = null; } f.step(dt, o.want);
  }
  private minds(dt: number): void { if (dt) for (const o of this.others) this.think(o, dt); }
  // ───── what lies over the sky ─────
  private build(): void {
    const { hud: h, ctx, w } = this; prepare(ctx, ['pause', 'can', 'canoff', 'ribbon', 'bag', 'rope', 'glass', 'done', 'land', 'bell']); h.button(596, 318, 76, 68, 'side', () => this.pause()); h.picture(596, 321, 'pause', 40); h.plate(-510, 320, 236, 62, 'strip'); h.plate(-476, -322, 300, 62, 'strip'); h.plate(26, -322, LEN + 50, 46, 'strip'); h.keep(ctx.world.spawn({ x: 26, y: -322, shape: { kind: 'rect', width: LEN, height: 8, color: '#fff8e860', radius: 4 }, layer: 42 })); const all = lengthOf(this.sky); let from = 0; for (const z of this.sky.zones.slice(0, -1)) { from += z.len; h.keep(ctx.world.spawn({ x: this.px(from / all), y: -322, shape: { kind: 'rect', width: 4, height: 20, color: '#fff8e8a0' }, layer: 42 })); } for (const s of this.sky.stations) h.picture(this.px(s / all), -312, 'land', 34, 34, 3);
    for (const who of ['me', ...this.others.map((o) => o.who)].reverse()) { const c = { me: PAL.red, mona: '#f2a5b6', toby: '#4f90e6', yu: '#ffe04a', shin: '#f0a020', fen: '#b8c2d0', otto: '#c98a50' }[who]!; this.dots.push({ who, a: h.keep(ctx.world.spawn({ x: 0, y: -322, shape: { kind: 'circle', radius: who === 'me' ? 14 : 9, color: c }, layer: who === 'me' ? 45 : 44 })) }); } void w; this.score();
  }
  private px(k: number): number { return 26 - LEN / 2 + LEN * k; }
  private score(): void {
    const { hud: h, f, w } = this, t = Math.max(0, Math.floor((f.done || f.t) - f.gear.basket)); if (t !== this.shown) { this.shown = t; h.drop(this.clock); this.clock = h.text(-510, 321, `${t} / ${this.limit} ${w.sec}`, 32, { color: t > this.limit ? '#ff9d86' : PAL.cream, fit: 210 }); } const all = lengthOf(this.sky); for (const d of this.dots) { const x = d.who === 'me' ? f.x : this.others.find((o) => o.who === d.who)!.f.x; d.a.x = this.px(x / all); }
    const most = Math.max(6 + f.gear.burner, Math.ceil(f.fuel - 0.02)), left = f.fuel; while (this.cans.length > most) h.drop(this.cans.pop()!); while (this.cans.length < most) this.cans.push(h.picture(0, -321, 'can', 34, 34, 4)); const d = Math.min(38, 270 / most); this.cans.forEach((a, i) => { a.x = -476 - ((most - 1) * d) / 2 + i * d; const v = Math.max(0, Math.min(1, left - i)); a.alpha = v <= 0.01 ? 0.18 : 0.4 + 0.6 * v; a.scaleX = a.scaleY = 0.72 * (v <= 0.01 ? 0.8 : 0.82 + 0.18 * v) * 1.35; });
  }
  private say(text: string, time = 5, key = ''): void { if (key) { if (this.told.has(key)) return; this.told.add(key); } this.tip?.close(); const p = (this.tip = new Panel(this.ctx, 41, 0)), t = p.text(60, 318, pick(this.ctx, text), 28, { color: PAL.cream, fit: 780 }); p.plate(60, 318, t.width + 50, 58, 'strip'); this.tipLeft = time; }
  private speak(who: string, text: string): void { const at = this.view.placeOf(who); if (!at || at.x > 520 || at.x < -560) return; this.bubble?.close(); const p = (this.bubble = new Panel(this.ctx, 30, 0)), t = p.text(0, 0, text, 25, { color: PAL.ink, fit: 420 }); p.plate(0, 0, t.width + 40, t.height + 24, 'say'); this.bubbleWho = who; this.bubbleLeft = 3.6; hear(this.ctx, 'say', { rate: who === 'otto' ? 0.7 : who === 'toby' ? 1.2 : who === 'mona' ? 1.05 : 0.9 }); }
  /** Before the flight: what is special here, the time to beat, which two tools. */
  private before(): void {
    const { ctx, w, mem } = this, n = this.n, own = 'calm' in this.setup ? (['bag'] as Tool[]) : 'week' in this.setup ? owned(mem) : owned(mem), p = (this.pre = new Panel(ctx, 60, 0.3)), pickTwo = own.length > 2; if (!mem.tools.length || mem.tools.some((t) => !own.includes(t))) mem.tools = mem.tools.filter((t) => own.includes(t)); for (const t of [...own].reverse()) if (mem.tools.length < 2 && !mem.tools.includes(t)) mem.tools.push(t); const chosen = 'calm' in this.setup ? own : mem.tools, H = 236 + (own.length ? 114 : 0), y = 308 - H / 2, legs = n === 15 ? [0, 1, 2].filter((k) => mem.legs[k]) : []; p.plate(60, y, 880, H, 'sheet'); const top = y + H / 2, title = 'week' in this.setup ? w.week : 'calm' in this.setup ? `${w.calm} · ${w.regions[this.setup.calm]}` : `${n + 1}  ${w.names[n]}`, line = 'week' in this.setup ? w.weekLine : 'calm' in this.setup ? w.calmLine : w.news[n]; p.text(-348, top - 48, title, 40, { font: 'text', color: PAL.red, align: 'left', fit: 540 }); const old = 'week' in this.setup ? mem.weeks[weekNumber()] : 'calm' in this.setup ? mem.calm[this.setup.calm] : mem.best[n]; p.text(470, top - 48, w.toBeat(this.limit) + (old ? ` · ${w.best(old)}` : ''), 26, { color: PAL.ink, align: 'right', fit: 330 }); p.text(-348, top - 106, line, 27, { color: PAL.ink, align: 'left', fit: 820 });
    own.forEach((t, i) => { const x = -250 + i * 202, ty = top - 190, on = chosen.includes(t), b = p.plate(x, ty, 196, 104, on ? 'on' : 'side', 2), a = p.picture(x, ty + 22, t, 54, 54), l = p.text(x, ty - 29, w.tools[t], 24, { color: PAL.ink, fit: 180 }); if (pickTwo) p.spot(x, ty, 196, 104, () => { if (on) return; mem.tools = [...mem.tools.slice(1), t]; keep(ctx); p.close(); this.before(); this.say(w.toolLine[t], 6); }, [b, a, l]); }); if (own.length && own.length < 3) p.text(-250 + own.length * 202 - 80, top - 190, own.map((t) => `${w.tools[t]}: ${w.toolLine[t]}`).join('\n'), own.length > 1 ? 20 : 25, { color: PAL.ink, align: 'left', fit: own.length > 1 ? 420 : 560 });
    const by = y - H / 2 + 57; p.button(-256, by, 184, 78, 'side', () => ctx.goto('map'), w.map, 28); const go = (): void => { p.close(); this.pre = null; this.start(); }; if (legs.length) { p.button(-60, by, 184, 78, 'side', () => ctx.goto('play', { race: 15 }), w.from0, 25); legs.forEach((k, i) => { const x = 84 + i * 98; p.button(x, by, 88, 78, (this.setup as { leg?: number }).leg === k ? 'on' : 'side', () => ctx.goto('play', { race: 15, leg: k }), '', 19); p.picture(x - 16, by + 3, 'land', 42, 42); p.text(x + 20, by + 2, String(k + 1), 32, { color: PAL.ink }); }); p.button(410, by, 150, 88, 'main', go, w.lift, 32); } else p.button(300, by, 330, 88, 'main', go, w.lift, 38); p.first = p.buttons.length - 1; p.back = () => ctx.goto('map');
  }
  private start(): void {
    const { ctx, w, mem, hud: h } = this, tools = 'calm' in this.setup ? (['bag'] as Tool[]) : [...mem.tools]; this.flying = true; ctx.platform.mayLeave(false); ctx.platform.event('start', { race: this.n + 1 }); this.kit = tools.map((t, i) => { const x = 572 - (tools.length - 1 - i) * 128, left = t === 'ribbon' || t === 'bag' ? 3 : 1; const b = h.button(x, -274, 116, 116, 'side', () => this.use(t)), pic = h.picture(x, -268, t, 72, 72); void b; return { t, left, badge: h.text(x + 38, -314, t === 'glass' ? '' : String(left), 27, { color: PAL.red }), pic, x }; }); this.f.bags = this.bagsLeft; this.burn = ctx.audio.loop('burn', { volume: 0 });
    if (this.n === 0 && !mem.best[0]) { prepare(ctx, ['hand']); this.hand = ctx.world.spawn({ x: 40, y: 140, image: 'hand', size: { width: 110, height: 110 }, layer: 39 }); this.say(w.steer, 60); } else if (this.n === 1) this.say(w.long, 7); else if (this.sky.stations.length) this.say(w.landTip, 6); else if (this.sky.flip === 'low') this.say(w.bellTip, 6);
  }
  private use(t: Tool): void {
    const k = this.kit.find((q) => q.t === t), { f, ctx } = this; if (!k || !this.flying || this.finished) return; if (t === 'glass') { this.say(this.w.toolLine.glass, 4); return; } if (k.left <= 0 || (t === 'rope' && f.rope > 0) || f.rest > 0) return; k.left--; this.hud.drop(k.badge); k.badge = this.hud.text(k.x + 38, -314, String(k.left), 27, { color: PAL.red }); if (!k.left) k.pic.alpha = 0.25; hear(ctx, t); if (t === 'bag') { f.bag(); f.bags = k.left; this.view.drop('bag'); } if (t === 'rope') f.rope = ROPE_TIME; if (t === 'ribbon') { this.view.drop('ribbon'); const at = Math.min(this.sky.layers - 1, Math.round(f.h)), l = [at, at - 1, at - 2, at - 3].filter((q) => q >= 0); this.view.reveal(f.zone, l, f.t, 7); this.view.reveal(f.zone + 1, l, f.t, 9); }
  }
  hands(): void {
    const { input } = this.ctx, p = input.pointer; if (input.pressed('pause')) { this.pause(); return; } if (this.finished) { this.want = null; return; } if (input.pressed('t1') && this.kit[0]) this.use(this.kit[0].t); if (input.pressed('t2') && this.kit[1]) this.use(this.kit[1].t); if (p.pressed) this.mine = !this.hud.press(p.x, p.y); if (!p.down) this.mine = false; const y = input.stick('move').y, up = y > 0.4 || input.down('ok'), low = y < -0.4 || input.down('back'); this.want = up ? this.sky.layers - 1 : low ? 0 : this.mine && p.down ? this.view.heightAt(p.y) : null; if (this.want !== null && this.hand && this.f.h > 0.45) { this.hand.kill(); this.hand = null; this.say(this.w.long, 7); }
  }
  private talk(dt: number): void {
    this.talkIn -= dt; if (this.talkIn > 0) return; this.talkIn = 7 + this.ctx.random.next() * 5; const { f, sky, w } = this, near = this.others.filter((o) => { const a = this.view.placeOf(o.who)!; return !o.f.done && o.f.wait <= 0 && a.x > -480 && a.x < 420; }); if (!near.length) return; const o = near[Math.floor(this.ctx.random.next() * near.length)], z = f.zone, here = windAt(sky, z, o.f.h, f.t), l = Math.round(o.f.h), up = l + 1 < sky.layers ? windOf(sky, z, l + 1, f.t) : -9, down = l > 0 ? windOf(sky, z, l - 1, f.t) : -9, line = this.spin++ % 2 ? w.says[o.who][Math.floor(this.ctx.random.next() * w.says[o.who].length)] : up > here + 4 && up >= down ? w.above : down > here + 4 ? w.below : here > 11 ? w.here : here < 6 ? w.slowHere : w.says[o.who][0]; this.speak(o.who, line);
  }
  update(dt: number): void {
    const { f, ctx, w, sky } = this; if (this.over) { this.over.update(dt); this.quiet(); return; } if (this.pre) { this.pre.update(dt); this.fade(dt); return; } if (!this.flying) return; this.hud.update0(dt); this.hands(); if (this.over) return; const step = Math.min(0.1, dt), was = f.t, fuel = f.fuel, rest = f.rest > 0; this.clockwork(step); if (this.finished) { this.finished += dt; f.h = Math.max(0, f.h - dt * 0.8); }
    this.view.update(step, f, this.bagsLeft, this.finished * 9); this.score(); this.fade(dt); this.aim.alpha = this.mine && this.want !== null && Math.abs(this.want - f.h) > 0.05 ? 0.9 : 0; if (this.want !== null) this.aim.y = this.view.y(this.want) + 6;
    if (this.finished) { if (this.finished > 2.2) this.result(); return; } this.log.push([f.x, f.h, f.t]); if (this.burn) this.burn.volume = f.burning ? 0.75 : 0; for (const b of sky.bells) if (was < b && f.t >= b) { if (sky.flip === 'low') { hear(ctx, 'bell'); this.say(w.bell, 5); } else this.say(w.dusk, 5); } else if (sky.flip === 'swap' && was < b - 8 && f.t >= b - 8) this.say(w.duskTip, 4);
    if (f.zone !== this.zone) { this.zone = f.zone; if (this.n < 3) this.say(w.ground, 4); } if (fuel > 1 && f.fuel <= 1 && f.rest <= 0) { hear(ctx, 'can', { volume: 0.7 }); this.say(w.lastCan, 4); } if (fuel > 0 && f.fuel <= 0) this.say(w.empty, 5); if (f.rest > 0 && !rest) { this.say(w.resting, 4); hear(ctx, 'can'); } if (rest && f.rest <= 0) hear(ctx, 'done', { volume: 0.4 });
    if (this.n === 15) sky.stations.forEach((s, k) => { if (f.x >= s && f.rest <= 0 && !this.told.has(`leg${k}`)) { this.told.add(`leg${k}`); const old = this.mem.legs[k]; if (!old || f.t < old.t) { this.mem.legs[k] = { t: f.t, fuel: Math.max(f.fuel, 4), set: this.set }; keep(ctx); } } }); if (this.kit.some((k) => k.t === 'glass') && f.h > 1.7 && this.glass !== f.zone && f.zone + 1 < sky.zones.length) { this.glass = f.zone; this.view.reveal(f.zone + 1, sky.zones[0].wind.map((_, i) => i), f.t, 60); }
    this.talk(dt); if (this.hand) { const k = (f.t % 2) / 2; this.hand.y = 60 + Math.min(1, k * 1.6) * 110; this.hand.alpha = k < 0.85 ? 1 : 0; } const stuck = f.fuel <= 0 && f.rest <= 0 && f.rope <= 0 && f.wait <= 0 && f.speed <= 0.3 && !this.kit.some((k) => k.t !== 'glass' && k.t !== 'ribbon' && k.left > 0); this.stuck = stuck ? this.stuck + step : 0; if (this.stuck > 5 || f.t > this.limit * 2) { f.wait = 1e6; this.gone = true; this.finished = 1.2; this.want = null; this.quiet(); hear(ctx, 'late'); } if (f.done) { this.finished = 0.01; this.want = null; if (this.burn) this.burn.volume = 0; hear(ctx, f.done - f.gear.basket <= this.limit ? 'done' : 'late'); }
  }
  private clockwork(dt: number): void { if (!this.finished) this.f.step(dt, this.want); else this.f.t += dt; this.minds(dt); this.tipLeft -= dt; if (this.tip && this.tipLeft <= 0) { this.tip.close(); this.tip = null; } if (this.bubble) { this.bubbleLeft -= dt; const a = this.view.placeOf(this.bubbleWho); if (this.bubbleLeft <= 0 || !a) { this.bubble.close(); this.bubble = null; } else { const [t, q] = this.bubble.all; const x = Math.max(-420, Math.min(420, a.x)), y = a.y > 170 ? a.y - 110 : a.y + 92; t.x = q.x = x; t.y = y + 1; q.y = y; } } }
  /** The air grows wider in a fast layer. */
  private fade(dt: number): void { const k = this.flying && !this.finished ? Math.max(0, Math.min(1, (Math.abs(this.f.speed) - 9) / 8)) : 0, [a, b] = this.air; a.volume += (0.8 - k * 0.45 - a.volume) * Math.min(1, dt * 1.6); b.volume += (k * 0.9 - b.volume) * Math.min(1, dt * 1.6); }
  private quiet(): void { if (this.burn) this.burn.volume = 0; }
  private result(): void {
    const { ctx, f, mem, sky } = this, time = (f.done || f.t) - f.gear.basket, good = !this.gone && time <= this.limit, before = reached(mem), had = { coins: mem.coins, medals: medals(mem), tools: owned(mem).length }, n = this.n; for (const o of this.others) while (!o.f.done && o.f.t < 400) this.think(o, 0.25); const place = 1 + this.others.filter((o) => o.f.done && o.f.done - f.gear.basket < time).length, secs = Math.ceil(time * 10) / 10; let old: number | undefined, pay = 0;
    if ('week' in this.setup) { old = mem.weeks[weekNumber()]; if (!this.gone && (!old || secs < old)) mem.weeks[weekNumber()] = secs; pay = old ? 20 : 120; if (this.gone) { pay = 20; } } else if ('calm' in this.setup) { old = mem.calm[this.setup.calm]; if (good && (!old || secs < old)) mem.calm[this.setup.calm] = secs; pay = good && !old ? 150 : 40; } else { old = mem.best[n]; pay = Math.round(this.race.pay * (good ? (old ? 0.6 : 1) : 0.45)); if (good && (!old || secs < old)) mem.best[n] = secs; if (this.setup.leg === undefined || good) mem.tries[n] = (mem.tries[n] ?? 0) + 1; } mem.coins += pay; keep(ctx); ctx.platform.event(good ? 'clear' : 'fail', { race: n + 1, seconds: Math.round(time) }); ctx.platform.mayLeave(true); const now = medals(mem), r: Result = { sky, log: this.log, time: secs, limit: this.limit, gone: this.gone, good, fine: time <= this.limit * GOOD, faster: good && (!old || secs < old), place, of: this.others.length + 1, pay, race: n, gear: f.gear, calm: 'calm' in this.setup, tool: owned(mem).length > had.tools ? owned(mem)[had.tools] : null, skin: SKINS.findIndex((s, i) => i > 0 && had.medals < s && now >= s), all: before < 16 && reached(mem) >= 16, from: 'race' in this.setup && this.setup.leg !== undefined ? sky.stations[this.setup.leg] : 0, again: () => ctx.goto('play', this.setup) }; this.tip?.close(); this.tip = null; this.bubble?.close(); this.bubble = null; this.over = resultSheet(ctx, r);
  }
  private pause(): void { const { ctx, w } = this, p = (this.over = new Panel(ctx, 80, 0.2)), shut = (): void => { p.close(); this.over = null; ctx.platform.mayLeave(false); }; this.mine = false; ctx.platform.mayLeave(true); p.veil('#1f2a4a90'); p.plate(0, 0, 580, 600, 'sheet'); p.text(0, 234, w.pause, 46, { color: PAL.red, fit: 480 }); ([[w.resume, shut], [w.help, () => { p.close(); this.over = helpSheet(ctx, () => { this.over = null; this.pause(); }); }], [w.again, () => ctx.goto('play', this.setup)], [w.map, () => ctx.goto('map')]] as [string, () => void][]).forEach(([t, fn], i) => p.button(0, 140 - i * 104, 430, 86, i ? 'side' : 'main', fn, t, 32)); p.back = shut; }
}
export const medals = (m: Memory): number => RACES.filter((_, i) => m.best[i] && m.best[i] <= SKIES[i].limit * GOOD).length;
void FLOOR;
