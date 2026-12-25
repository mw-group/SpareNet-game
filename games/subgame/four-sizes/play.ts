// A place in the garden: what stands there, what lies there, the dish of dew, the ways on. Everything follows from one's size.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CREAM, INK } from './art';
import { clamp, easeBoth, Sheet, Stage, lengthOf } from './kit';
import { COVER, FOOT, LAND, lookOf, Me, near, standing, TALL } from './places';
import { act, blocked, canDo, change, DEEDS, dishAt, DOOR, DRAIN, GRAIN, LADDER, LASTS, LATCH, LEAF, NODE, P, PALM, PLACES, planted, PLOTS, SEEDS, settle, sizes, THINGS, walk, WAYS, waysFrom, type Size, type Way } from './rules';
import { hear } from './sounds';
import { keep, kept, plant, seeds, thingAt, type Kept } from './store';
import { DEED, DONE, HIGH, LAW, PLACE, say, SIZE, THING, W, WHY } from './words';

/** The smaller one is, the lower and slower the world sounds. */
export const DEEPER = [1, 0.8, 0.62, 0.48];
const DISH = -430, PLOT = 440;
/** Where the six things stand that can be changed. */
const SPOT = [-250, 250, 330, -230, 150, 320];
type Dir = 'up' | 'left' | 'right' | 'down';

/** One line on a dark plate; a new one takes the place of the old. */
export class Teller {
  private sheet: Sheet | null = null; private left = 0;
  constructor(private s: Stage, private y = 206) {}
  say(text: string, secs = 5): void { const { s } = this, before = s.sheet; this.sheet?.kill(); s.sheet = this.sheet = new Sheet(); const p = s.plate('chip', 0, this.y, 900, 62, 24), t = s.text(0, this.y, text, 29, CREAM, 25, { width: 850, max: 2 }); if (t.height > 44) { p.kill(); s.plate('chip', 0, this.y, 900, 92, 24); } void s.fade(this.sheet.actors.slice(), 0.2); s.sheet = before; this.left = secs; }
  tick(dt: number): void { if (this.left > 0) { this.left -= dt; if (this.left <= 0) { this.sheet?.kill(); this.sheet = null; } } }
  quiet(): void { this.left = 0; this.sheet?.kill(); this.sheet = null; }
}

/** How much warmth is left: a sun and a bar. Only small ones have one. */
export class Warmth {
  private bar: Actor; private num: Actor; private frost: Actor; private full: number; private wide: number; private last = -1; private puff: Actor;
  constructor(private s: Stage, private size: Size) {
    const { ctx } = s, y = 302; this.full = LASTS[size]; s.plate('chip', 0, y, 340, 58, 20); s.pic('i-warm', -140, y, 21, 0.8); s.box(6, y, 212, 20, '#4b6a55', 21, 3); this.bar = s.box(6, y, 208, 16, '#f4d35e', 22, 2); this.wide = this.bar.scaleX; this.num = s.print(142, y, '0', 28, CREAM, 22, 60); this.frost = s.pic('frost', 0, 0, 18); const f = ctx.screen.full; this.frost.scaleX *= Math.max(1, f.width / 1280); this.frost.scaleY *= Math.max(1, f.height / 720); this.puff = s.pic('breath', 0, 0, 7, 0.8); this.puff.alpha = 0;
  }
  private clock = 0;
  set(cold: number, dt: number, x: number, y: number): void {
    const k = clamp(1 - cold / this.full, 0, 1); this.bar.scaleX = this.wide * Math.max(0.01, k); this.bar.x = 6 - 104 * (1 - k); const n = Math.max(0, Math.ceil(this.full - cold)); if (n !== this.last) { this.last = n; this.num.setText(String(n)); }
    this.frost.alpha = clamp((0.6 - k) * 1.5, 0, 0.9); this.clock += dt * (k < 0.34 ? 0.5 : 1); const q = (this.clock * 0.45) % 1; this.puff.x = x + 40 + q * 50; this.puff.y = y + q * 26; this.puff.alpha = k < 0.6 ? Math.sin(q * Math.PI) * (1 - k) * 0.9 : 0;
  }
}

export function placeScene(ctx: Ctx): void {
  const k = kept(ctx); if (k.trip.length) { ctx.goto('trip'); return; } if (k.got.length >= THINGS.length && !k.ended) { ctx.goto('end'); return; }
  new Here(ctx, k);
}

class Here {
  private s: Stage; private L: number; private me: Me; private tell: Teller; private warm: Warmth | null = null; private busy = false; private look: ReturnType<typeof lookOf>; private back: Actor[] = []; private finger: { a: Actor; x: number; y: number } | null = null; private still = 0; private hinted = false; private clock = 0; private live: { a: Actor; kind: string; x: number; y: number }[] = [];
  private grip: { all: Actor[]; at: [number, number][]; dir: Dir; done: number; pulls: number; held: boolean; from: { x: number; y: number }; add: number; end: () => void; sheet: Sheet } | null = null; private things = new Map<number, Actor[]>(); private hud = new Sheet();
  constructor(private ctx: Ctx, private k: Kept) {
    const s = this.s = new Stage(ctx), st = k.s, at = st.at, L = this.L = s.lang, l = this.look = lookOf(at), z = near(at, st.size), bg = `b-${l.bg}-${st.size}`, gr = `g-${l.ground}-${st.size}`, land = PLACES[at] + '@' + z; ctx.platform.mayLeave(true); clear(ctx, bg, gr, land, 'front0', 'front1', 'frost');
    ctx.audio.music('garden', { volume: 0.32 - 0.05 * st.size, fade: 1.5 }); ctx.audio.loop('air', { volume: 0.16, rate: DEEPER[st.size] }); if (l.life === 'bee') ctx.audio.loop('bees', { volume: 0.12, rate: DEEPER[st.size] });
    this.back = [s.pic(bg, 0, 0, 0)]; const lm = standing(s, land, 0, FOOT + 4, 2); this.back.push(lm, s.pic(gr, 0, LAND, 3)); const front = ['yard', 'glass', 'pond', 'tree', 'burrow'].includes(l.bg) ? 'front0' : 'front1';
    for (const q of [-1, 1]) { const a = s.pic(front, q * 830, -330, 9, 0.8 + 0.25 * st.size); a.scaleX *= -q; }
    this.life(); this.dish(); this.plot(); this.deeds(); this.lost(); this.me = new Me(s, st.size, 6); this.me.x = clamp((l.x || 0) - 190, -330, 330); if (k.shown.includes('_in')) this.me.x = -330; s.pic('shadow', 0, 0, 5.5, TALL[st.size] * 0.8).state.me = true; this.shade = s.sheet.actors[s.sheet.actors.length - 1]; this.me.pose('stand');
    this.ways(); this.tell = new Teller(s); if (st.size >= NODE) this.warm = new Warmth(s, st.size); this.top();
    ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(Math.min(dt, 0.1)) }); if (!k.been.includes(at)) k.been.push(at); keep(ctx, k); void L; this.greet();
  }
  private shade: Actor;
  private t(key: string, ...v: (string | number)[]): string { return say(W[key], this.L, ...v); }
  private save(): void { keep(this.ctx, this.k); }
  private once(key: string): boolean { if (this.k.shown.includes(key)) return false; this.k.shown.push(key); this.save(); return true; }
  private again(): void { this.save(); this.ctx.goto('place'); }

  // ───────── What stands here ─────────

  private life(): void {
    const { s, k } = this, kind = this.look.life, z = [0.8, 1.15, 1.6, 2][k.s.size]; if (!kind) return; const put = (n: string, x: number, y: number, layer: number, scale: number): Actor => { const a = s.pic(n, x, y, layer, scale); this.live.push({ a: a, kind: kind, x: x, y: y }); return a; };
    if (kind === 'sparrow') put('sparrow0', 560, FOOT + 40 * z, 4, z * 0.75); if (kind === 'fish') { if (k.s.at !== P.leaf) return; } if (kind === 'bee') for (const [x, y] of [[-240, 60], [330, 20]]) put('bee', x, y, 4, z * 0.42); if (kind === 'ant') for (const x of [-520, -330, 380]) put('ant0', x, FOOT + 34 * z * 0.6, 4, z * 0.55);
    if (kind === 'snail') { const a = put('snail', 480, FOOT + 60 * z * 0.6, 4, z * 0.6); s.press([a], 180, 130, 'snail', () => { this.tell.say(this.t('s' + (k.got.length % 3))); }, { quiet: true }); }
  }
  private dish(): void {
    const { s, k } = this, z = [0.62, 0.95, 1.3, 1.6][k.s.size]; if (!dishAt(k.s, k.s.at)) return; const mine = planted(k.s, k.s.at) && ![P.porch, P.attic].includes(k.s.at), a = mine ? s.pic('flower', PLOT, FOOT + 92 * z, 4, z) : s.pic('dish', DISH, FOOT + 40 * z, 4, z);
    s.press([a], Math.max(130, 170 * z), Math.max(110, 100 * z), 'dish', () => this.go(a.x + (mine ? -110 : 110), () => this.pick()), { first: k.got.length === 1 && k.s.size === 0 && !k.shown.includes('turned') });
  }
  private plot(): void {
    const { s, k } = this, i = PLOTS.indexOf(k.s.at); if (i < 0) return; const z = [0.62, 0.95, 1.2, 1.4][k.s.size]; if (planted(k.s, k.s.at)) { if ([P.porch, P.attic].includes(k.s.at)) s.pic('flower', PLOT, FOOT + 92 * z, 4, z); return; } if (k.mode === 2) return;
    const a = s.pic('soilring', PLOT, FOOT + 14, 4, 1), ready = seeds(k) >= SEEDS; if (ready) { const b = s.pic('i-seed', PLOT, FOOT + 64, 4.2, 0.95); b.state.bob = FOOT + 64; this.bobs.push(b); }
    s.press([a], 170, 120, 'plot', () => { if (!ready) { this.tell.say(this.t('fewseeds')); return; } this.go(PLOT - 120, () => { plant(this.k); hear(this.ctx, 'grow', { volume: 0.6 }); this.tell.say(this.t('planted')); this.busy = true; const f = s.pic('flower', PLOT, FOOT, 4.3, z), h = f.scaleX; void s.run(1.4, (q) => { const e = easeBoth(q); f.scaleX = f.scaleY = h * Math.max(0.02, e); f.y = FOOT + 92 * z * e; }).then(() => s.run(1.2, () => undefined)).then(() => this.again()); this.save(); }); }, { quiet: !ready });
  }
  private bobs: Actor[] = [];
  private deeds(): void {
    const { s, k } = this, st = k.s; DEEDS.forEach((d, i) => {
      if (d.at !== st.at) return; const over = !!(st.deeds & (1 << i)), z = [0.75, 1.1, 1.5, 1.9][st.size]; if (over) { if (i === LADDER) s.pic('d3', SPOT[3], FOOT + 86, 3.5, 1); if (i === DRAIN) s.pic('d5', SPOT[5], FOOT + 66 * z, 3.6, z); return; } if (i === LEAF && k.mode === 1) return;
      const list = i === DOOR ? [0, 1, 2].map((q) => s.pic('d4', SPOT[4] + q * 96, FOOT + 180, 4, 1.25)) : [s.pic('d' + i, SPOT[i], FOOT + [215, 66, 24, 90, 0, 66][i] * (i === LATCH || i === LADDER ? 1 : z), 4, z)];
      this.shiny(SPOT[i] + (i === DOOR ? 96 : 0), FOOT + (i === LATCH ? 265 : 150)); s.press(list, i === DOOR ? 300 : Math.max(130, 170 * z), i === LADDER ? 190 : 130, 'deed' + i, () => this.go(SPOT[i] - 120 * TALL[st.size], () => {
        if (!canDo(st, i)) { this.nope('tapdry'); return; } if (st.size !== d.size) { this.nope(st.size > d.size ? 'heavyT' : 'narrow'); return; }
        const dir: Dir = [LATCH, LEAF, DOOR].includes(i) ? 'up' : i === LADDER ? 'down' : 'right'; this.hold(i === DOOR ? [list[0]] : list, dir, i === DOOR ? 1 : i === DRAIN ? 2 : 1, () => {
          if (i === DOOR) { this.hold([list[1]], 'up', 1, () => this.hold([list[2]], 'up', 1, () => this.did(i), true), true); return; } this.did(i);
        }, true, this.say3(DEED[i]));
      }));
    });
  }
  private say3(t: [string, string, string]): string { return t[this.L]; }
  private did(i: number): void { const n = act(this.k.s, i); if (!n) return; this.k.s = n; this.k.still = 0; this.save(); hear(this.ctx, i === DRAIN ? 'drain' : 'open', { volume: 0.6 }); this.tell.say(DONE[i][this.L], 4.5); this.me.pose('jump'); this.busy = true; void this.s.run(3.4, () => undefined).then(() => this.again()); }
  private shiny(x: number, y: number): void { const a = this.s.pic('gleam', x, y, 4.6, 0.7); a.state.bob = y; this.bobs.push(a); }

  // ───────── What was lost ─────────

  private lost(): void {
    const { s, k } = this, st = k.s; for (const i of thingAt(st.at)) {
      if (k.got.includes(i)) continue; const size = THINGS[i].size, x = this.look.x, [cover, dir] = COVER[i], diff = size - st.size; // more than nought: it lies in a crack too small for one's hand
      if (diff > 0) { const a = s.pic('gleam', x, FOOT + 40, 4.4, 0.8); a.state.bob = FOOT + 40; this.bobs.push(a); s.press([a], 120, 110, 'thing' + i, () => this.go(x - 110, () => this.nope('tinyT'))); continue; }
      const z = diff === 0 ? 1.12 : diff === -1 ? 2 : 2.8, hang = i === 20 || i === 8 ? 150 : 0, y = FOOT + hang + 56 * z, thing = s.pic('t' + i, x, y - 8 * z, 4, z * 0.8), lid = s.pic(cover, x, y, 4.2, z); lid.alpha = cover === 'c-web' ? 0.95 : 1; thing.x += dir === 'left' ? 26 * z : dir === 'right' ? -26 * z : 0; if (dir === 'up') thing.x += 34 * z; this.shiny(x, y + 70 * z); this.things.set(i, [thing, lid]);
      s.press([lid, thing], 130 * z, 130 * z, 'thing' + i, () => this.go(x - 95 * z - 20, () => { if (diff < 0) { this.push(); this.nope('heavyT'); return; } this.hold([lid], dir, 1, () => this.found(i, thing), true); }), { first: true });
    }
  }
  private push(): void { this.me.pose('push'); }
  private found(i: number, thing: Actor): void {
    const { s, k, ctx } = this, L = this.L; k.got.push(i); k.still = 0; k.s = settle(k.s); this.save(); ctx.platform.event('level_end', { found: k.got.length }); this.busy = true; hear(ctx, 'granted', { volume: 0.55 }); this.me.pose('up'); this.tell.say(this.t('got', THING[i][0][L]), 4.5);
    const x = thing.x, y = thing.y, w = thing.scaleX; thing.layer = 30; const bird = k.s.size >= PALM ? s.pic('sparrow0', 700, 330, 31, 1) : null; void s.run(0.7, (q) => { const e = easeBoth(q); thing.x = x * (1 - e); thing.y = y + (40 - y) * e; thing.scaleX = thing.scaleY = w + (w * 0.9 + 0.35 * w) * e; })
      .then(() => s.run(1.3, () => undefined)).then(() => s.run(bird ? 1.5 : 0.7, (q) => { const e = easeBoth(q); if (bird) { bird.setImage('sparrow' + (Math.floor(q * 12) % 2)); if (q < 0.5) { bird.x = 700 - 700 * easeBoth(q * 2); bird.y = 330 - 210 * easeBoth(q * 2); } else { const v = easeBoth(q * 2 - 1); bird.x = -760 * v; bird.y = 120 + 230 * v; bird.scaleX = -Math.abs(bird.scaleX); thing.x = bird.x; thing.y = bird.y - 80; } } else { thing.x = -20 - 400 * e; thing.y = 40 + 262 * e; thing.scaleX = thing.scaleY = w * 2.2 * (1 - e * 0.8); } }))
      .then(() => { if (k.got.length === 3 && this.once('seeds')) { this.tell.say(this.t('seeds'), 6); return s.run(3.4, () => undefined); } return undefined; }).then(() => this.again());
  }

  // ───────── Hands ─────────

  /** Something is held: it follows the finger along one direction; each tap or push of the stick moves it a third. */
  private hold(all: Actor[], dir: Dir, pulls: number, end: () => void, close: boolean, text?: string): void {
    const s = this.s; this.busy = true; this.grip = { all: all, at: all.map((a) => [a.x, a.y]), dir: dir, done: 0, pulls: pulls, held: this.ctx.input.pointer.down, from: { x: this.ctx.input.pointer.x, y: this.ctx.input.pointer.y }, add: 0, end: end, sheet: new Sheet() }; this.me.pose(dir === 'up' ? 'up' : 'push'); void close;
    const key = dir === 'up' ? 'liftit' : dir; this.tell.say(text ? text : this.t(key), 30); const before = s.sheet; s.sheet = this.grip.sheet; const a = s.pic('point', all[0].x, all[0].y - 30, 40); s.sheet = before; this.finger = { a: a, x: all[0].x, y: all[0].y - 30 }; s.steer = true;
  }
  private pull(dt: number): void {
    const g = this.grip!, { input } = this.ctx, p = input.pointer, v = { up: [0, 1], down: [0, -1], left: [-1, 0], right: [1, 0] }[g.dir], st = input.stick('walk');
    if (p.pressed) { g.held = true; g.from = { x: p.x, y: p.y }; g.add = g.done; } if (g.held && p.down) { const d = (p.x - g.from.x) * v[0] + (p.y - g.from.y) * v[1]; g.done = clamp(Math.max(g.done, g.add + d / 150), 0, g.pulls); } if (g.held && !p.down) { g.held = false; if (Math.hypot(p.x - g.from.x, p.y - g.from.y) < 14) { g.add = Math.min(g.pulls, Math.floor(g.done * 3 + 1.02) / 3); this.auto = g.add; hear(this.ctx, 'rub', { volume: 0.35, rate: DEEPER[this.k.s.size] }); } }
    const along = st.x * v[0] + st.y * v[1]; if (along > 0.4) g.done = Math.min(g.pulls, g.done + dt * 1.5); if (input.pressed('use') || input.pressed('try') || input.pressed('grab')) this.auto = Math.min(g.pulls, g.done + 0.34); if (this.auto > g.done) g.done = Math.min(this.auto, g.done + dt * 2.4);
    const turn = g.pulls === 2; g.all.forEach((a, i) => { if (turn) a.angle = -g.done * 170; else { a.x = g.at[i][0] + v[0] * g.done * 130; a.y = g.at[i][1] + v[1] * g.done * 110; } }); const q = (this.clock * 0.8) % 1; if (this.finger) { this.finger.a.x = this.finger.x + v[0] * q * 110; this.finger.a.y = this.finger.y + v[1] * q * 110; this.finger.a.alpha = 1 - q * 0.6; }
    if (g.done >= g.pulls - 0.01) { this.auto = 0; g.sheet.kill(); this.finger = null; this.grip = null; this.s.steer = false; this.busy = false; this.tell.quiet(); this.me.pose('stand'); hear(this.ctx, 'put', { volume: 0.45, rate: DEEPER[this.k.s.size] }); if (!turn && g.dir !== 'up') void this.s.run(0.3, (e) => g.all.forEach((a) => { if (a.alive) a.alpha = 1 - e; })); this.s.calm = 0.3; g.end(); }
  }
  private auto = 0;
  private nope(key: string): void { hear(this.ctx, 'nope', { volume: 0.4 }); this.tell.say(WHY[key][this.L], 6); }
  /** Walks to x, then does it. */
  private go(x: number, then: () => void): void {
    if (this.busy) return; this.busy = true; this.finger?.a.kill(); this.finger = null; const { me, s } = this, from = me.x, to = clamp(x, -600, 600), d = Math.abs(to - from), n = this.k.s.size; me.face = to < from - 4 ? -1 : 1; let seen = 0, foot = me.stride;
    void s.run(Math.max(0.05, d / 620), (q) => { const p = from + (to - from) * q; me.x = p; me.step(d * q - seen); seen = d * q; if (me.stride !== foot) { foot = me.stride; hear(this.ctx, this.stepSound(), { volume: 0.3, rate: DEEPER[n] }); } }).then(() => { me.face = 1; me.pose('stand'); this.busy = false; then(); });
  }
  private stepSound(): string { return stepOn(this.look.ground); }

  // ───────── The dew ─────────

  private pick(): void {
    const { s, k } = this, list = sizes(k.s), step = 230, x0 = -((list.length - 1) * step) / 2, high = [330, 190, 118, 84]; this.tell.quiet(); hear(this.ctx, 'drip', { volume: 0.5 });
    s.open((close) => {
      const v = s.box(0, 0, 2400, 1500, '#dff2ea', 50); v.alpha = 0.97; s.press([v], 10, 10, 'shade', () => undefined, { keys: true, quiet: true }); s.print(0, 300, this.t('how'), 46, INK, 52, 900); s.box(0, -146, x0 * -2 + 300, 8, '#8a9a63', 51, 2);
      list.forEach((z, i) => { const x = x0 + i * step, now = z === k.s.size, face = s.plate(now ? 'pick' : 'card', x, 20, 206, 430, 51), m = s.pic('me-stand', x, -142 + high[z] / 2, 53, high[z] / 252); s.print(x, -168, SIZE[z][this.L], 32, INK, 53, 190); s.box(x, -142, 160, 5, '#8a9a63', 52); s.print(x, 206, HIGH[z][this.L], 27, INK, 53, 190); if (!now) s.press([face, m], 206, 430, 'size' + (z + 1), () => { close(); this.turn(z); }, { first: i === (k.s.size === 0 ? 1 : 0) }); });
      s.button(0, -290, 260, 82, this.t('close'), 52, 'close', close, { back: true, size: 32 });
    });
  }
  private turn(z: Size): void {
    const n = change(this.k.s, z); if (!n || this.busy) return; this.busy = true; const smaller = z > this.k.s.size, { s, me } = this; this.k.s = n; this.once('turned'); this.save(); hear(this.ctx, 'change', { volume: 0.6, rate: smaller ? 0.8 : 1.2 }); const v = s.box(0, 0, 2400, 1500, '#dff2ea', 45), w = this.back.map((a) => [a.scaleX, a.scaleY, a.x, a.y]); v.alpha = 0;
    const cx = me.x, cy = FOOT; void s.run(1.3, (q) => { const e = easeBoth(q), g = smaller ? 1 + 0.9 * e : 1 - 0.1 * e; this.back.forEach((a, i) => { a.scaleX = w[i][0] * g; a.scaleY = w[i][1] * g; a.x = cx + (w[i][2] - cx) * g; a.y = cy + (w[i][3] - cy) * g; }); v.alpha = clamp((q - 0.6) * 2.5, 0, 1); }).then(() => this.again());
  }

  // ───────── The ways ─────────

  private ways(): void {
    const { s, k } = this, st = k.s, list = waysFrom(st.at), n = list.length, w = Math.min(236, (1236 - (n - 1) * 12) / n), y = -297;
    list.forEach((v, i) => {
      const x = (i - (n - 1) / 2) * (w + 12), id = WAYS.indexOf(v), no = blocked(st, v), known = no && k.tried.includes(id * 4 + st.size), kind = wayKind(v), all = s.button(x, y, w, 100, '', 12, (v.jump ? 'leap' : 'way') + v.to, () => this.leave(v), { look: known ? 'dull' : undefined, first: false }), ix = x - w / 2 + 34;
      const cost = st.size >= NODE && !no; all.push(s.pic(known ? 'i-no' : 'i-' + { walk: v.to === P.gap || v.to === P.crack ? 'hole' : 'go', water: 'water', up: 'up', down: 'down', jump: 'jump' }[kind], ix, y + (cost ? 16 : 3), 13, 0.68)); if (cost) all.push(s.print(ix, y - 27, String(v.secs[st.size]), 25, INK, 13, 56));
      const name = PLACE[PLACES[v.to]][this.L]; all.push(s.text(x + 26, y + 3, name, Math.min(27, (w - 58) / Math.max(...name.split(' ').map(lengthOf), 1)), INK, 13, { width: w - 70, max: 2 }).actor);
    });
  }
  private leave(v: Way): void {
    const { k, me, s } = this, id = WAYS.indexOf(v), no = blocked(k.s, v), key = id * 4 + k.s.size, right = v.to >= k.s.at; if (this.busy) return;
    if (k.mode === 1 && no === 'leaf') { this.tell.say(this.t('noleaf')); return; }
    if (no) { this.go(right ? 430 : -430, () => { if (!k.tried.includes(key)) k.tried.push(key); this.save(); this.busy = true; const sink = no === 'sink'; me.pose(sink ? 'fall' : 'push'); if (sink) hear(this.ctx, 'splash', { volume: 0.5 }); void s.run(0.9, (q) => { const e = Math.sin(q * Math.PI); if (sink) me.foot = FOOT - 95 * e; else me.x = (right ? 430 : -430) + (right ? 1 : -1) * 34 * e; me.pose(sink ? 'fall' : 'push'); }).then(() => { me.foot = FOOT; me.pose('stand'); this.busy = false; this.nope(no); }); }); return; }
    if (k.s.size >= NODE && walk(k.s, v) === 'cold' && this.once('cold')) { this.tell.say(this.t('cold')); return; }
    this.go(right ? 600 : -600, () => { k.trip = [id]; this.save(); this.ctx.goto('trip'); });
  }

  // ───────── The edge of the screen ─────────

  private top(): void {
    const { s, k } = this, y = 302; s.sheet = this.hud = Object.assign(new Sheet(), { actors: [] }) as Sheet; const w = 226; s.plate('chip', -505, y, w, 58, 20); s.print(-505, y, PLACE[PLACES[k.s.at]][this.L], 30, CREAM, 21, w - 20); const n = seeds(k); if (n > 0 || k.s.plots) { s.plate('chip', -326, y, 104, 58, 20); s.pic('i-seed', -352, y, 21, 0.62); s.print(-308, y, String(n), 30, CREAM, 21, 50); }
    s.button(278, y, 132, 66, k.got.length + '/24', 20, 'list', () => this.ctx.goto('list'), { icon: 'i-list', size: 25 }); if (k.been.length > 2) s.button(426, y, 146, 66, this.t('plan'), 20, 'plan', () => this.ctx.goto('plan'), { icon: 'i-map', size: 25 }); s.button(568, y, 96, 66, '', 20, 'menu', () => this.menu(), { icon: 'i-menu' });
  }
  private menu(): void { const { s } = this; s.open((close) => { s.plate('veil', 0, 0, 2400, 1500, 60); s.print(0, 180, this.t('menu'), 60, INK, 61, 800); s.button(0, 40, 460, 104, this.t('on'), 61, 'close', close, { look: 'primary', first: true, back: true, size: 38 }); s.button(0, -100, 460, 92, this.t('leave'), 61, 'leave', () => this.ctx.goto('title'), { size: 32 }); }); }
  private point(x: number, y: number): void { this.finger = { a: this.s.pic('point', x, y, 40), x: x, y: y }; }

  /** What there is to say on coming in. */
  private greet(): void {
    const { k, s } = this, st = k.s; const know = (st.knows & 1 && !k.shown.includes('knows1')) ? 1 : (st.knows & 2 && !k.shown.includes('knows2')) ? 2 : 0;
    if (know) { this.once('knows' + know); const z = know + 1; hear(this.ctx, 'granted', { volume: 0.5 }); s.open((close) => { const v = s.box(0, 0, 2400, 1500, '#dff2ea', 50); v.alpha = 0.96; s.pic('drop@3.4', -330, 20, 51); s.pic('me-stand', -330, 0, 52, z === 2 ? 0.9 : 0.6); s.text(210, 200, this.t(z === 2 ? 'learn2' : 'learn3'), 32, INK, 52, { width: 620 }); s.print(210, 92, this.t('learned', SIZE[z][this.L] + ' · ' + HIGH[z][this.L]), 42, '#2f6a64', 52, 640); s.text(210, -30, LAW[z][this.L], 32, INK, 52, { width: 620 }); s.text(210, -146, this.t('atdish'), 28, '#4e6a4c', 52, { width: 620 }); s.button(210, -262, 320, 100, this.t('good'), 52, 'good', close, { look: 'primary', first: true, back: true, size: 38 }); }); return; }
    if (k.cat) { k.cat = false; this.save(); this.tell.say(this.t(k.mode === 2 && k.cats === 1 ? 'chlost' : 'catdone'), 6); return; }
    if (st.at === P.porch && k.got.length === 0 && k.mode === 0) { this.tell.say(this.t('first'), 40); this.point(this.look.x + 30, FOOT - 20); return; } if (k.got.length === 1 && !k.shown.includes('turned') && st.at === P.porch) { this.tell.say(this.t('firstdew'), 40); this.point(DISH + 30, FOOT - 30); return; }
    if (!k.shown.includes('firstgo') && k.shown.includes('turned')) { this.once('firstgo'); this.tell.say(LAW[1][this.L], 6); this.ctx.time.after(6, () => { if (!this.busy) this.tell.say(this.t('firstgo'), 8); }); return; }
    if (k.mode && !k.got.length && this.once('rule' + k.mode + k.ends.join())) this.tell.say(this.t(k.mode === 1 ? 'ch1on' : 'ch2on'), 6); else if (st.size === GRAIN && this.once('law3')) this.tell.say(LAW[3][this.L], 7); else if (st.size === NODE && this.once('law2')) this.tell.say(LAW[2][this.L], 7);
  }
  private tick(dt: number): void {
    this.clock += dt; this.tell.tick(dt); const { ctx, k } = this, inp = ctx.input; for (const b of this.bobs) if (b.alive) b.y = (b.state.bob as number) + Math.sin(this.clock * 1.6 + b.x) * 5; if (this.finger && !this.grip) this.finger.a.y = this.finger.y + Math.sin(this.clock * 3) * 8; this.shade.x = this.me.x; this.shade.y = FOOT - 2;
    for (const v of this.live) { if (v.kind === 'bee') { v.a.x = v.x + Math.sin(this.clock * 0.5 + v.x) * 60; v.a.y = v.y + Math.sin(this.clock * 1.1 + v.x) * 22; } if (v.kind === 'ant') { v.a.x = ((v.x + this.clock * 34 + 760) % 1520) - 760; v.a.setImage('ant' + (Math.floor(this.clock * 4) % 2)); } if (v.kind === 'snail') v.a.x = v.x - ((this.clock * 1.2) % 40); if (v.kind === 'sparrow') v.a.y = v.y + Math.max(0, Math.sin(this.clock * 1.3)) ** 12 * 14; }
    if (this.warm) this.warm.set(k.s.cold, dt, this.me.x, this.me.foot + 170 * this.me.scale); if (this.grip) { this.pull(dt); return; }
    if (this.s.depth === 0 && !this.busy) { if (inp.pressed('list')) { ctx.goto('list'); return; } if (inp.pressed('plan') && k.been.length > 2) { ctx.goto('plan'); return; } if (inp.pressed('back')) { this.menu(); return; } if (dishAt(k.s, k.s.at)) for (let i = 0; i < 4; i++) if (inp.pressed('s' + (i + 1)) && sizes(k.s).includes(i as Size) && i !== k.s.size) { const z = i as Size; this.go(planted(k.s, k.s.at) && ![P.porch, P.attic].includes(k.s.at) ? PLOT - 110 : DISH + 110, () => this.turn(z)); return; } }
    this.still += dt; if (this.still > 60 && !this.hinted && !this.busy && k.got.length) { this.hinted = true; this.tell.say(this.t('look'), 9); }
  }
}

export const stepOn = (ground: string): string => ({ soil: 'mud', wood: 'plank', stone: 'stone', leaf: 'soft', bark: 'plank', fur: 'soft', straw: 'soft', iron: 'stone', wax: 'soft', clay: 'stone', water: 'drip' })[ground] ?? 'mud';
const UPS: [string, string][] = [['green', 'shelf'], ['shelf', 'beam'], ['lantern', 'top'], ['pear', 'hollow'], ['hollow', 'eaves'], ['porch', 'attic']];
/** Along the ground, over water, up, down, or a jump. */
export function wayKind(v: Way): 'walk' | 'water' | 'up' | 'down' | 'jump' { const a = PLACES[v.from], b = PLACES[v.to]; if (v.jump) return 'jump'; if (v.water) return 'water'; if (UPS.some(([p, q]) => p === a && q === b)) return 'up'; if (UPS.some(([p, q]) => p === b && q === a)) return 'down'; return 'walk'; }
