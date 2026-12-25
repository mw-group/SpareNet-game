// Between two places: walking, standing on water, climbing, falling. How it goes follows from the size, not from the way.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, picture } from './art';
import { clamp, easeBoth, Stage } from './kit';
import { FOOT, LAND, lookOf, Me, standing } from './places';
import { DEEPER, stepOn, Teller, Warmth, wayKind } from './play';
import { fresh, GRAIN, LASTS, LEAF, NODE, PALM, settle, WAYS, type Way } from './rules';
import { hear } from './sounds';
import { keep, kept, type Kept } from './store';
import { say, W } from './words';

/** One layer of the land, laid beside its mirror image without end. */
class Band {
  private list: Actor[]; constructor(s: Stage, name: string, y: number, layer: number, private slow: number) { this.list = [0, 1, 2].map(() => s.pic(name, 0, y, layer)); }
  move(way: number): void { const off = way * this.slow, first = Math.floor((off - 850) / 1698 + 0.5); this.list.forEach((a, i) => { const n = first + i; a.x = n * 1698 - off; a.scaleX = Math.abs(a.scaleX) * (n % 2 ? -1 : 1); }); }
}
/** The seconds of the garden are not the seconds of the player: long ways are told shorter, a way one knows shorter still. */
export const lasting = (secs: number, known: boolean): number => { const t = 0.92 * secs ** 0.74 + 1; return known ? Math.min(t, 3.2) : t; };
/** How high and how long each size jumps: the smaller, the more the air carries. */
const LEAP = [760, 780, 720, 560], PULL = [2300, 1950, 1350, 720], SPEED = 330;

export function tripScene(ctx: Ctx): void { const k = kept(ctx); if (!k.trip.length) { ctx.goto('place'); return; } new Trip(ctx, k, WAYS[k.trip[0]]); }

interface Thing { a: Actor; kind: string; at: number; lane: number; done: boolean }

class Trip {
  private s: Stage; private me: Me; private tell: Teller; private warm: Warmth | null = null; private kind: ReturnType<typeof wayKind>; private size: number; private secs: number; private span: number; private known: boolean; private pos = 0; private far = 0; private extra = 0; private dir = 1; private list: Thing[] = []; private bands: Band[] = []; private over = false; private L: number;
  private vy = 0; private air = 0; private halt = 0; private stuck = 0; private ride = 0; private rideBy = ''; private carrier: Actor | null = null; private lane = 0; private lx = 0; private wall: Actor[] = []; private dimples: Actor | null = null; private fish: Actor | null = null; private umb: Actor | null = null; private floor: Actor | null = null; private clock = 0; private ground: string; private late = false; private drops: Actor[] = []; private last = 0; private shade: Actor | null = null; private lastSpeed = 1; private wasDown = true;
  constructor(private ctx: Ctx, private k: Kept, private w: Way) {
    const s = this.s = new Stage(ctx), size = this.size = k.s.size, a = lookOf(w.from), b = lookOf(w.to), kind = this.kind = wayKind(w); this.L = s.lang; s.steer = true; s.menu = false; ctx.platform.mayLeave(true); this.secs = w.secs[size]; this.known = k.walked.includes(k.trip[0] * 4 + size); this.span = lasting(this.secs, this.known);
    const bgs = kind === 'jump' || kind === 'down' ? a : b, bg = `b-${bgs.bg}-${size}`; this.ground = kind === 'water' ? 'water' : a.ground === 'iron' || a.ground === 'wood' ? b.ground : a.ground; const gr = `g-${this.ground}-${size}`; clear(ctx, bg, gr, 'frost', 'front0', 'w-bark', 'w-wood', 'w-stone'); ctx.audio.loop('air', { volume: kind === 'jump' ? 0.34 : 0.18, rate: DEEPER[size] });
    this.me = new Me(s, k.s.size, 6); this.tell = new Teller(s, 190);
    if (kind === 'up' || kind === 'down') { s.pic(bg, 0, 0, 0); const n = 'w-' + (a.bg === 'glass' || b.bg === 'attic' || a.bg === 'attic' ? 'wood' : b.bg === 'pond' || a.bg === 'pond' ? 'stone' : 'bark'); this.wall = [0, 1, 2].map(() => s.pic(n, 0, 0, 2, 1.005)); }
    else if (kind === 'jump') { s.pic(bg, 0, 0, 0); const g = lookOf(w.to); picture(ctx, `g-${g.ground}-${size}`); this.floor = s.pic(`g-${g.ground}-${size}`, 0, -900, 3); for (let i = 0; i < 9; i++) { const d = s.pic(i % 3 ? 'c-leaf' : 'gust', ((i * 317) % 1100) - 550, ((i * 211) % 800) - 400, i % 2 ? 2 : 7, 0.4 + (i % 3) * 0.25); d.state.v = 0.6 + (i % 4) * 0.25; this.drops.push(d); } if (size === PALM && k.s.deeds & (1 << LEAF)) this.umb = s.pic('umbrella', 0, 0, 5.9, 1.15); }
    else { this.bands = [new Band(s, bg, 0, 0, 0.12), new Band(s, gr, LAND, 3, 1)]; if (['yard', 'glass', 'pond', 'tree'].includes(bgs.bg)) for (let i = 0; i < 3; i++) { const f = s.pic('front0', 0, -330, 9, 0.7 + size * 0.2); f.state.front = i; this.drops.push(f); } if (kind === 'water') { this.dimples = s.pic('dimple', 0, FOOT, 5.8, 1.3); this.fish = s.pic('fish', 700, -300, 3.5, 1.4); } else this.shade = s.pic('shadow', 0, FOOT - 2, 5.5, this.me.scale * 0.8); }
    this.lay(); if (size >= NODE) this.warm = new Warmth(s, k.s.size); if (kind !== 'jump') s.button(-560, 302, 120, 66, '', 20, 'turn', () => this.turn(), { icon: 'i-back', back: true });
    const tip = kind === 'jump' ? (size >= NODE && !k.shown.includes('fall') ? 'fall' : k.shown.includes('steer') ? '' : 'steer') : kind === 'up' || kind === 'down' ? (k.shown.includes('lanes') ? '' : 'lanes') : size > 0 && this.list.length && !k.shown.includes('jumpit') ? 'jumpit' : ''; if (tip) { k.shown.push(tip); this.tell.say(this.t(tip), 5); }
    keep(ctx, k); ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(Math.min(dt, 0.05)) }); this.me.x = kind === 'walk' || kind === 'water' ? -250 : 0; this.me.pose('stand'); this.tick(0);
  }
  private t(key: string): string { return say(W[key], this.L); }

  /** What lies on the way: a pebble for the hand-high one is a drop's shadow for the grain. */
  private lay(): void {
    const { s, size, kind } = this; if (size === 0 || this.known || kind === 'jump') return; const total = this.span * SPEED, gap = 620, n = Math.floor((total - 700) / gap) + (total > 900 ? 1 : 0);
    const pick = size === PALM ? ['pebble', 'twig', 'pebble'] : size === NODE ? (kind === 'water' ? ['ripple', 'drop', 'ripple'] : ['drop', 'ant', 'pebble', 'drop']) : kind === 'water' ? ['ripple', 'gust', 'drop'] : ['drop', 'gust', 'pebble', 'gust'];
    for (let i = 0; i < n; i++) { const up = kind === 'up' || kind === 'down', name = up ? (size === PALM ? (i % 2 ? 'twig' : 'ant') : i % 3 === 2 ? 'ant' : 'drop') : pick[(i + this.w.to) % pick.length], z = name === 'drop' ? (size === GRAIN ? 1.15 : 0.7) : name === 'ant' ? (size === GRAIN ? 1.3 : 0.95) : name === 'gust' ? 0.95 : 0.9, a = up ? s.pic(name === 'ant' ? 'ant0' : name, 0, 0, 5, z) : name === 'gust' ? s.pic('gust', 0, FOOT + 170, 5, z) : standing(s, name === 'ant' ? 'ant0' : name, 0, FOOT + (name === 'drop' ? 58 : name === 'ripple' ? 26 : 43) * z, 5, z); if (up && name === 'ant') a.angle = kind === 'up' ? -90 : 90; this.list.push({ a: a, kind: name, at: 760 + i * gap + ((i * 97) % 120), lane: [0, 1, -1, 1, 0, -1][(i + this.w.from) % 6], done: false }); }
  }
  private get cold(): number { if (this.size < NODE) return 0; const total = this.span * SPEED, gone = (this.far + (this.dir < 0 ? this.far - this.pos : 0)) / total; return this.k.s.cold + this.secs * gone + this.extra; }
  private turn(): void { if (this.over || this.dir < 0 || this.kind === 'jump') return; this.dir = -1; this.ride = 0; this.stuck = 0; this.me.face = -1; this.tell.quiet(); for (const o of this.list) o.done = true; }

  private tick(dt: number): void {
    this.clock += dt; this.tell.tick(dt); if (this.over) return; const { kind, me } = this, total = this.span * SPEED;
    if (kind === 'jump') { this.fall(dt); return; } if (kind === 'up' || kind === 'down') this.climb(dt); else this.walk(dt);
    this.far = Math.max(this.far, this.pos); if (this.warm) this.warm.set(this.cold, dt, me.x, me.foot + 170 * me.scale); const cold = this.cold; if (cold > LASTS[this.size] + 0.01) { this.freeze(); return; } if (cold > LASTS[this.size] * 0.67 && !this.late && this.size >= NODE) { this.late = true; if (this.dir > 0) this.tell.say(this.t('late'), 4); }
    if (this.pos >= total && this.dir > 0) this.arrive(this.w.to); else if (this.pos <= 0 && this.dir < 0) this.arrive(this.w.from);
  }
  /** Did the player press just now: finger, mouse, key or gamepad? */
  private hit(): { x: number } | null { const { input } = this.ctx, p = input.pointer; if (this.s.calm > 0) return null; if (p.pressed && p.y < 240) return { x: p.x }; return input.pressed('use') || input.pressed('try') || input.pressed('grab') ? { x: 0 } : null; }

  // ───────── On the ground and on the water ─────────

  private walk(dt: number): void {
    const { me, ctx } = this, st = ctx.input.stick('walk'), up = st.y > 0.6, jump = this.hit() || (up && !this.wasDown); this.wasDown = up; if (st.x < -0.7 && this.clock > 0.8) this.turn(); let v = this.dir > 0 ? SPEED : -SPEED * 1.7;
    if (this.stuck > 0) { v = 0; me.pose('stuck'); if (jump) { this.stuck--; hear(ctx, 'drip', { volume: 0.5, rate: 0.7 + 0.1 * this.stuck }); if (this.stuck <= 0) { this.halt = 0.2; if (this.carrier) { const d = this.carrier; this.carrier = null; void this.s.run(0.3, (q) => { if (d.alive) d.alpha = 1 - q; }); } } } }
    else if (this.halt > 0) { this.halt -= dt; v *= 0.12; me.pose('push'); }
    else if (this.ride > 0) { const by = this.rideBy; v = by === 'back' ? -SPEED * 0.8 : by === 'gust' ? SPEED * 2.4 : SPEED * 1.9; this.ride -= Math.abs(v) * dt; me.pose(by === 'gust' ? 'fall' : 'sit'); const h = by === 'gust' ? 120 + 40 * Math.sin(this.clock * 3) : 52; me.foot += (FOOT + h - me.foot) * Math.min(1, dt * 8); if (this.carrier) { this.carrier.x = me.x; if (by !== 'gust') this.carrier.setImage('ant' + (Math.floor(this.clock * 8) % 2)); } if (this.ride <= 0) { this.air = me.foot - FOOT; this.vy = 0; if (this.carrier) { const d = this.carrier; this.carrier = null; void this.s.run(0.4, (q) => { if (d.alive) d.alpha = 1 - q; }); } } }
    else { if (jump && this.air <= 0) { this.vy = LEAP[this.size]; this.air = 1; hear(ctx, 'hop', { volume: 0.3, rate: DEEPER[this.size] }); } if (this.air > 0) { this.vy -= PULL[this.size] * dt; this.air += this.vy * dt; if (this.air <= 0) { this.air = 0; this.vy = 0; hear(ctx, stepOn(this.ground), { volume: 0.4, rate: DEEPER[this.size] }); } } me.foot = FOOT + Math.max(0, this.air); if (this.air > 0) me.pose(this.vy > 0 ? 'jump' : 'fall'); else { me.step(Math.abs(v) * dt); if (me.stride !== this.last) { this.last = me.stride; hear(ctx, stepOn(this.ground), { volume: 0.24, rate: DEEPER[this.size] }); } } }
    this.pos = Math.max(0, this.pos + v * dt); this.lastSpeed = v; if (dt === 0) me.pose('stand');
    const cam = this.pos; for (const b of this.bands) b.move(cam); for (const f of this.drops) { const i = f.state.front as number, x = ((i * 1100 - cam * 1.5) % 3300 + 3300) % 3300; f.x = x - 1100; }
    for (const o of this.list) { o.a.x = o.at - cam + me.x; if (o.kind === 'gust') o.a.y = FOOT + 170 + Math.sin(this.clock * 1.5 + o.at) * 12; if (o.kind === 'ant' && !o.done) o.a.setImage('ant' + (Math.floor(this.clock * 5) % 2)); if (o.a === this.carrier) o.a.x = me.x; o.a.visible = Math.abs(o.a.x) < 1100; if (!o.done && Math.abs(o.a.x - me.x) < (o.kind === 'gust' ? 90 : 44) && this.ride <= 0 && this.stuck <= 0) this.meet(o); }
    if (this.shade) { this.shade.x = me.x; this.shade.alpha = 1 - clamp((me.foot - FOOT) / 260, 0, 0.7); } if (this.dimples) { this.dimples.x = me.x + 4; this.dimples.visible = me.foot < FOOT + 6; this.dimples.scaleY = Math.abs(this.dimples.scaleX) * (0.8 + 0.2 * Math.sin(this.clock * 4)); } if (this.fish) { this.fish.x = 900 - ((this.clock * 90) % 1900); this.fish.y = -290 + Math.sin(this.clock * 0.7) * 14; }
  }
  private meet(o: Thing): void {
    const { me, ctx } = this, high = me.foot - FOOT, tall = o.kind === 'drop' ? 70 : 42; if (o.kind === 'gust') { if (high < 24) { if (o.a.x < me.x - 60) o.done = true; if (!this.k.shown.includes('ridewind')) { this.k.shown.push('ridewind'); this.tell.say(this.t('ridewind'), 5); } return; } o.done = true; this.ride = 420; this.rideBy = 'gust'; this.extra = Math.max(-3, this.extra - 1.5); hear(ctx, 'whoosh', { volume: 0.5 }); return; }
    if (high > tall) return; o.done = true;
    if (o.kind === 'drop') { hear(ctx, 'splash', { volume: 0.45, rate: DEEPER[this.size] }); if (this.extra < 4) this.extra += 2; if (this.size === GRAIN) { this.stuck = 3; me.foot = FOOT + 24; this.air = 0; this.vy = 0; this.carrier = o.a; o.a.layer = 7; this.tell.say(this.t('stuck'), 4); } else { this.halt = 0.8; void this.s.run(0.4, (q) => { o.a.alpha = 1 - q; }); } return; }
    if (o.kind === 'ant') { const back = o.at % 2 === 1; this.rideBy = back ? 'back' : 'ant'; this.ride = back ? 170 : 460; this.carrier = o.a; o.a.scaleX = Math.abs(o.a.scaleX) * (back ? -1 : 1); this.air = 0; this.tell.say(this.t('a' + (Math.floor(o.at / 7) % 3)), 3.5); hear(ctx, 'mud', { volume: 0.4, rate: 1.4 }); return; }
    this.halt = 0.55; hear(ctx, 'nope', { volume: 0.35, rate: DEEPER[this.size] });
  }

  // ───────── Up and down ─────────

  private climb(dt: number): void {
    const { me, ctx } = this, h = this.hit(), st = ctx.input.stick('walk'), push = Math.abs(st.x) > 0.5; if (h && h.x) this.lane = clamp(this.lane + (h.x > me.x ? 1 : -1), -1, 1); if (push && !this.wasDown) this.lane = clamp(this.lane + Math.sign(st.x), -1, 1); this.wasDown = push; this.lx += (this.lane * 178 - this.lx) * Math.min(1, dt * 9); me.x = this.lx; me.foot = -120;
    let v = this.dir > 0 ? SPEED : -SPEED * 1.7; if (this.stuck > 0) { v = 0; me.pose('stuck'); if (h) { this.stuck--; hear(ctx, 'drip', { volume: 0.5 }); if (this.stuck <= 0 && this.carrier) { const d = this.carrier; this.carrier = null; void this.s.run(0.3, (q) => { if (d.alive) d.alpha = 1 - q; }); } } } else if (this.halt > 0) { this.halt -= dt; v = -60; me.pose('stuck'); } else { const n = Math.floor(this.pos / 46); me.face = n % 2 ? 1 : -1; me.pose(n % 2 ? 'up' : 'jump'); if (n !== this.last) { this.last = n; if (n % 2) hear(ctx, 'rub', { volume: 0.18, rate: DEEPER[this.size] }); } } if (dt === 0) me.pose('up');
    this.pos = Math.max(0, this.pos + v * dt); const sign = this.kind === 'up' ? -1 : 1, cam = this.pos * sign * 0.8; this.wall.forEach((a, i) => { a.y = ((((cam + i * 800) % 2400) + 3600) % 2400) - 1200; });
    for (const o of this.list) { const y = (o.at - this.pos) * -sign * 0.8 * (o.kind === 'twig' ? 1 : 1.25); o.a.x = o.a === this.carrier ? me.x : o.lane * 178; o.a.y = o.a === this.carrier ? me.foot + 90 : -20 + y; o.a.visible = Math.abs(o.a.y) < 520; if (o.kind === 'ant') o.a.setImage('ant' + (Math.floor(this.clock * 5) % 2)); if (o.done || Math.abs(y) > 60 || Math.abs(o.a.x - me.x) > 92 || this.stuck > 0) continue; o.done = true; if (o.kind === 'drop') { if (this.extra < 4 && this.size >= NODE) this.extra += 2; hear(ctx, 'splash', { volume: 0.45, rate: DEEPER[this.size] }); if (this.size === GRAIN) { this.stuck = 3; this.carrier = o.a; o.a.layer = 7; this.tell.say(this.t('stuck'), 4); } else { this.halt = 0.6; void this.s.run(0.4, (q) => { o.a.alpha = 1 - q; }); } } else { this.halt = 0.6; hear(ctx, 'nope', { volume: 0.35, rate: DEEPER[this.size] }); } }
  }

  // ───────── Falling: the small ones float ─────────

  private fall(dt: number): void {
    const { me, ctx } = this, T = this.known ? 2.4 : 2.6 + this.size * 0.7, p = ctx.input.pointer, st = ctx.input.stick('walk'); this.pos += dt; const q = clamp(this.pos / T, 0, 1), to = p.down ? clamp(p.x, -420, 420) : me.x + st.x * 200; me.x += (to - me.x) * Math.min(1, dt * 3); const sway = Math.sin(this.clock * [3, 2.2, 1.7, 1.2][this.size]) * [0, 16, 30, 46][this.size]; me.foot = 130 - easeBoth(Math.min(1, q * 3)) * 170 + (q > 0.78 ? -(q - 0.78) / 0.22 * (FOOT * -1 - 40) : 0); const x = me.x; me.x = x + sway; me.pose('fall'); if (this.umb) { this.umb.x = me.x + 6; this.umb.y = me.foot + 268 * me.scale; } me.x = x;
    const speed = [900, 620, 420, 260][this.size]; for (const d of this.drops) { d.y += speed * (d.state.v as number) * dt * (q > 0.86 ? 0.4 : 1); if (d.y > 470) { d.y = -470; d.x = (((d.x + 733) % 1100) + 1100) % 1100 - 550; } d.angle += dt * 20 * (d.state.v as number); } if (this.floor) this.floor.y = LAND - 560 * (1 - easeBoth(clamp((q - 0.66) / 0.34, 0, 1)));
    if (this.warm) this.warm.set(this.k.s.cold + this.secs * q, dt, me.x, me.foot + 170 * me.scale); if (q >= 1) { hear(ctx, this.size >= NODE ? 'soft' : 'mud', { volume: 0.5, rate: DEEPER[this.size] }); me.foot = FOOT; me.pose('stand'); this.over = true; if (this.umb) this.umb.visible = false; void this.s.run(0.5, () => undefined).then(() => { this.far = this.span * SPEED; this.arrive(this.w.to); }); }
  }

  // ───────── Arriving ─────────

  private arrive(at: number): void {
    this.over = true; const { k, ctx } = this, key = k.trip[0] * 4 + this.size, cold = this.kind === 'jump' ? k.s.cold + this.secs : this.cold; if (this.size >= NODE && cold > LASTS[this.size] + 0.01) { this.over = false; this.freeze(); return; } if (at === this.w.to && !k.walked.includes(key)) { k.walked.push(key); const back = WAYS.findIndex((v) => v.from === this.w.to && v.to === this.w.from); if (back >= 0) k.walked.push(back * 4 + this.size); }
    k.s = settle({ ...k.s, at: at, cold: this.size >= NODE ? Math.max(0, cold) : 0 }); k.trip = at === this.w.to ? k.trip.slice(1) : []; if (!k.been.includes(at)) k.been.push(at); if (k.trip.length) { const n = WAYS[k.trip[0]]; if (n.from !== at) k.trip = []; } keep(ctx, k); ctx.goto(k.trip.length ? 'trip' : 'place');
  }
  private freeze(): void {
    if (this.over) return; this.over = true; const { me, s, k, ctx } = this; me.pose('cold'); k.trip = []; k.s = fresh(k.s); k.cats++; k.cat = true; keep(ctx, k); hear(ctx, 'purr', { volume: 0.5 }); this.tell.quiet(); const cat = s.pic('catwalk0', -900, FOOT + 134 * 1.5, 12, 1.5), x0 = me.x, y0 = me.foot;
    void s.run(1.1, () => undefined).then(() => s.run(1.8, (q) => { cat.setImage('catwalk' + (Math.floor(q * 8) % 2)); cat.x = -900 + (x0 - 330 + 900) * easeBoth(q); })).then(() => s.run(2.2, (q) => { cat.setImage('catwalk' + (Math.floor(q * 10) % 2)); cat.x = x0 - 330 + q * 1300; me.x = cat.x + 330; me.foot = y0 + 60 * Math.min(1, q * 5); me.pose('cold'); })).then(() => ctx.goto('place'));
  }
}
