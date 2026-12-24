// Ringpond: one pond on the screen. The rules live in rules.ts; this file shows them and listens to the player.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { BACK, C, OPENING, Ripples, U, forget, need, sx, sy, ux, uy } from './art';
import { FROGS, PONDS, type FrogId, type Page as Picture, type Pond } from './ponds';
import { Water, every, sideAt, type Frog, type Ring } from './rules';
import { LAYER, Notes, encode, keptOf, sk, store, write, type Kept, type Store } from './ui';
import { NAMES, PICTURES_OF, T, TALK, WAYS, langOf, say, type Lang } from './words';

export const WHITE = 5;
const FROG = 86, BUD = 112, BLOOM = 128, BANK = -386, IDS = Object.keys(FROGS) as FrogId[];
interface BudView { a: Actor; glow: string; open: number; kind: string; hold: number; shown: string }
interface FrogView { a: Actor; f: Frog; pose: string; since: number }
interface Zone { x: number; y: number; w: number; h: number; fn: () => void; grab?: FrogId }
interface Grip { id: number; frog?: Frog; bud?: number; x0: number; y0: number; dx: number; dy: number; moved: boolean; offer?: FrogId; since: number; ring?: boolean }
export interface Asks { pause(): void; album(): void; notebook(p: Play): void; sign(p: Picture, done: boolean): void; done(p: Play): void; score(p: Play): void }

export class Play {
  readonly water: Water;
  readonly pond: Pond;
  readonly kept: Kept;
  readonly lang: Lang;
  readonly notes: Notes;
  private ripples: Ripples;
  private fx: Fx;
  private buds: BudView[] = [];
  private frogs = new Map<Frog, FrogView>();
  private signs: Actor[][] = [];
  private zones: Zone[] = [];
  private offers: Actor[] = [];
  private offered = '';
  private dewText: Actor;
  private dewLeaf: Actor;
  private shownDew = -1;
  private extra: { leaf?: Actor; cloud?: Actor; wheels?: Actor[] } = {};
  private grip: Grip | null = null;
  private lastRing = -1;
  private picked: Frog | null = null;
  private dots: Actor[] = [];
  private pick: Actor | null = null;
  private label: Actor[] = [];
  private promise: number[] = [];
  private stale = 0;
  private slowOn = false;
  private holdSlow = false;
  private tags: Actor[] = [];
  private cursor: Actor | null = null;
  private cx = 0; private cy = 0; private carry: Frog | null = null;
  private saved = 0;
  private quiet = 0;
  private lead: { a: Actor; b: Actor; step: number; t: number } | null = null;
  private fly: { a: Actor; pts: [number, number][]; t: number } | null = null;
  private talk = new Map<FrogId, number>();
  private shelf = 0;
  private age = 0;
  readonly ctx: Ctx; readonly s: Store; readonly n: number;
  private ask: Asks;

  constructor(ctx: Ctx, s: Store, n: number, ask: Asks) {
    this.ctx = ctx; this.s = s; this.n = n; this.ask = ask;
    this.lang = langOf(ctx); this.notes = new Notes(ctx); this.fx = fx(ctx, { layer: LAYER.air });
    this.pond = n === WHITE ? { id: 'white', buds: s.white.buds, most: 6, frogs: IDS, signs: [], dear: 0 } : PONDS[n];
    this.kept = n === WHITE ? { frogs: s.white.frogs, pool: IDS, signs: [], t: 0 } : keptOf(s, n);
    if (n !== WHITE) s.ponds[n] = this.kept;
    this.water = new Water(this.pond);
    this.water.frogs = this.kept.frogs; this.water.t = this.kept.t; this.water.dew = s.dew;
    this.water.knows((Object.keys(s.pages) as Picture[]).filter((p) => { const i = this.pond.signs.indexOf(p as never); return i < 0 || this.kept.signs[i]; }));
    for (let i = 0; i < 6; i++) if (i !== n) forget(ctx, 'pond-' + i);
    need(ctx, ['pond-' + n, 'drop', 'dewleaf', 'grass', 'b-pause', 'b-album', 'pick', 'dot', 'dot-on', 'cursor', 'fly']);
    ctx.world.spawn({ x: 0, y: 0, image: 'pond-' + n, size: BACK, layer: LAYER.back });
    this.ripples = new Ripples(ctx, n, LAYER.water);
    this.water.buds.forEach(() => this.addBud());
    for (const f of this.water.frogs) { this.water.dozing.add(f); this.addFrog(f); }
    this.dewLeaf = ctx.world.spawn({ x: 196, y: 440, image: 'dewleaf', size: { width: 132, height: 62 }, layer: LAYER.hud });
    if (n !== WHITE) ctx.world.spawn({ x: 162, y: 442, image: 'drop', size: { width: 22, height: 26 }, layer: LAYER.hud + 1 });
    this.dewText = write(ctx, 208, 441, '0', 27, '#fffdf0', LAYER.hud + 1, { outline: { color: '#33573a', width: 4 } });
    this.dewLeaf.visible = n !== WHITE; this.dewText.visible = n !== WHITE;
    this.button('b-pause', -236, 440, () => ask.pause());
    this.button('b-album', 236, -440, () => ask.album());
    if (n >= 1) this.button('b-fly', -236, -440, () => this.dragonfly());
    if (n >= 2) this.button('b-slow', -180, -440, () => { this.slowOn = !this.slowOn; });
    if (n === WHITE) { this.button('b-note', 180, -440, () => ask.score(this)); this.button('b-bud', 0, 440, () => this.moreBuds()); for (const e of [-1, 1]) { const x = e * 128, y = -430; sk.panel({ x, y, width: 36, height: 44, style: 'quiet', layer: LAYER.hud }); write(ctx, x, y + 1, e < 0 ? '<' : '>', 24, C.ink, LAYER.hud + 1); this.zones.push({ x, y, w: 48, h: 60, fn: () => this.turnShelf(e) }); } }
    else if (n >= 3) this.button('b-note', 180, -440, () => ask.notebook(this));
    this.pond.signs.forEach((_, i) => this.sign(i));
    if (this.pond.moving === 'leaf') { need(ctx, ['leaf']); this.extra.leaf = ctx.world.spawn({ x: 0, y: 0, image: 'leaf', size: { width: 104, height: 88 }, layer: LAYER.float }); }
    if (this.pond.moving === 'cloud') { need(ctx, ['shade']); this.extra.cloud = ctx.world.spawn({ x: 0, y: 0, image: 'shade', size: { width: 290, height: 290 }, layer: LAYER.float }); }
    if (this.pond.moving === 'wheel') { need(ctx, ['wheel']); this.extra.wheels = [-262, 262].map((x) => ctx.world.spawn({ x, y: 0, image: 'wheel', size: { width: 66, height: 196 }, layer: LAYER.float })); }
    ctx.audio.music('air', { volume: 0.35 });
    ctx.platform.event('level_start', { pond: this.pond.id, frogs: this.water.frogs.length });
    if (n === 0 && !s.seen.open) this.startLead();
    else if (!s.seen['pond' + n]) { s.seen['pond' + n] = true; const l = [T.newYard, T.newMill, T.newTemple, T.newMirror, T.newMoon, T.newWhite][n]; this.notes.say(say(l, this.lang), 7); if (n === 2) this.notes.say(say(T.slowHow, this.lang), 5, true); }
    else this.notes.say(say([T.yard, T.mill, T.temple, T.mirror, T.moon, T.white][n], this.lang), 2.4);
    if (n > 0 && n < WHITE && this.kept.signs.every(Boolean)) this.path();
    if (n === 0 && this.kept.signs.every(Boolean)) this.path();
  }

  // ───────── Things on the screen ─────────
  private button(image: string, x: number, y: number, fn: () => void): void {
    need(this.ctx, [image]);
    this.ctx.world.spawn({ x, y, image, size: { width: 54, height: 54 }, layer: LAYER.hud });
    this.zones.push({ x, y, w: 58, h: 58, fn: () => { this.ctx.audio.play('tap', { volume: 0.7 }); fn(); } });
  }
  private sign(i: number): void {
    const { ctx } = this, x = -148 + i * 84, y = 438, p = this.pond.signs[i], done = this.kept.signs[i];
    need(ctx, ['sign', 'sign-done', 'badge-' + p]);
    this.signs[i] = [ctx.world.spawn({ x, y, image: done ? 'sign-done' : 'sign', size: { width: 82, height: 78 }, layer: LAYER.hud }), ctx.world.spawn({ x, y: y + 1, image: 'badge-' + p, size: { width: 56, height: 56 }, layer: LAYER.hud + 1 })];
    if (!done) this.signs[i][1].alpha = 0.82;
    this.zones.push({ x, y, w: 82, h: 78, fn: () => { ctx.audio.play('tap', { volume: 0.7 }); this.ask.sign(p, this.kept.signs[i]); } });
  }
  private turn(i: number): void {
    const [a, b] = this.signs[i], { ctx } = this;
    this.kept.signs[i] = true;
    ctx.audio.play('sign', { volume: 0.8 });
    for (const q of [a, b]) void q.tween({ scaleX: 0.02 }, 0.28, 'in').then(() => { if (q === a) a.setImage('sign-done'); if (!q.alive) return; q.alpha = 1; void q.tween({ scaleX: 1 }, 0.34, 'back'); });
    this.fx.burst({ look: 'soft', count: 14, life: [0.8, 1.4], speed: [30, 90], size: [16, 0], color: ['#fff3c4', '#f6c76a'], alpha: [0.9, 0.8, 0], drag: 1.5 }, a.x, a.y, { layer: LAYER.hud + 2 });
    this.notes.say(say(T.sign, this.lang), 3.6);
    if (this.kept.signs.every(Boolean)) {
      if (this.s.open < Math.min(PONDS.length - 1, this.n + 1)) this.s.open = this.n + 1;
      if (this.n === PONDS.length - 1) this.s.done = true;
      ctx.platform.event('level_end', { pond: this.pond.id, won: true, minutes: Math.round(this.water.t / 60), frogs: this.water.frogs.length });
      this.save();
      ctx.time.after(2.6, () => { this.path(); this.ask.done(this); });
    }
  }
  private pathShown = false;
  /** The way to the next pond lies open. */
  private path(): void {
    if (this.pathShown) return;
    this.pathShown = true;
    const { ctx } = this, x = 128, y = -372, last = this.n === PONDS.length - 1;
    sk.panel({ x, y, width: 256, height: 40, style: 'main', layer: LAYER.hud });
    write(ctx, x, y + 1, last ? say(T.white, this.lang) : say(T.follow, this.lang), 19, '#fffaf0', LAYER.hud + 1, { room: 232 });
    this.zones.unshift({ x, y, w: 256, h: 44, fn: () => { ctx.audio.play('steps', { volume: 0.7 }); this.go(last ? WHITE : this.n + 1); } });
  }
  go(n: number): void { this.save(); this.s.at = n; store(this.ctx, this.s); this.ctx.goto('play', { pond: n }); }

  private addBud(): void {
    const b = this.water.buds[this.buds.length], kind = b.lily ? 'lily' : 'lotus', rest = b.lily ? 'bud-lily' : 'bud';
    need(this.ctx, [rest, rest + '-warm', ...Array.from({ length: OPENING + 1 }, (_, i) => `${kind}-${i}`)]);
    this.buds.push({ a: this.ctx.world.spawn({ x: sx(b.x), y: sy(b.y), image: rest, size: { width: BUD, height: BUD }, layer: LAYER.bud }), glow: rest, open: 0, kind, hold: -9, shown: rest });
  }
  private addFrog(f: Frog): FrogView {
    need(this.ctx, [`frog-${f.id}-sit`, `frog-${f.id}-knock`, `frog-${f.id}-sleep`]);
    const v: FrogView = { a: this.ctx.world.spawn({ x: 0, y: 0, image: `frog-${f.id}-sit`, size: { width: FROG, height: FROG }, layer: LAYER.frog }), f, pose: 'sit', since: -9 };
    this.frogs.set(f, v);
    return v;
  }
  private dropFrog(f: Frog): void { this.frogs.get(f)?.a.kill(); this.frogs.delete(f); const i = this.water.frogs.indexOf(f); if (i >= 0) this.water.frogs.splice(i, 1); if (this.picked === f) this.choose(null); }
  /** Seats all frogs anew (the notebook, a score from a friend). */
  seat(l: Frog[]): void {
    for (const f of l) { const m = this.water.frogs.find((q) => q.id === f.id); if (m) Object.assign(m, { x: f.x, y: f.y, beat: f.beat, off: f.off, face: f.face }); }
    this.stale = 0; this.choose(null); this.ctx.audio.play('place', { volume: 0.6 }); this.save();
  }
  save(): void {
    this.s.dew = this.n === WHITE ? this.s.dew : this.water.dew; this.kept.t = this.water.t;
    if (this.n === WHITE) this.s.white = { buds: this.water.buds.map((b) => ({ x: b.x, y: b.y })), frogs: this.water.frogs };
    store(this.ctx, this.s); this.saved = 0;
  }
  get score(): string { return encode(this.water.buds, this.water.frogs.filter((f) => !f.off)); }
  private moreBuds(): void {
    if (this.water.buds.length >= 6) return;
    const [x, y] = this.free(50, 70, null); this.water.addBud({ x, y }); this.pond.buds.push({ x, y }); this.addBud(); this.stale = 0; this.save();
  }

  // ───────── The frogs in the grass ─────────
  private offer(): void {
    const w = this.water, white = this.n === WHITE, list = white ? IDS.filter((id) => !w.frogs.some((f) => f.id === id)) : this.kept.pool, room = this.n === 0 ? 1 : 2;
    const can = !w.full && (white || w.dew >= w.price), show = w.full ? [] : white ? [0, 1].map((i) => list[(this.shelf + i) % list.length]) : list.slice(0, room), key = `${show.join()}|${can}|${w.price}|${this.grip?.offer ?? ''}`;
    if (key === this.offered) return;
    const rise = can && this.offered.split('|')[1] === 'false';
    this.offered = key;
    for (const a of this.offers) a.kill();
    this.offers = []; this.zones = this.zones.filter((z) => !z.grab);
    const { ctx } = this;
    show.forEach((id, i) => {
      if (this.grip?.offer === id) return;
      const x = show.length > 1 ? (i ? 56 : -56) : 0, y = -414;
      need(ctx, [`frog-${id}-sit`, `frog-${id}-sleep`]);
      const a = ctx.world.spawn({ x, y: can ? y : y - 8, image: `frog-${id}-${can ? 'sit' : 'sleep'}`, size: { width: 88, height: 88 }, layer: LAYER.hud });
      if (!can) a.alpha = 0.8;
      if (rise) { a.y = y - 40; void a.tween({ y }, 0.5, 'back'); }
      this.offers.push(a);
      this.zones.push({ x, y, w: 104, h: 88, grab: id, fn: () => undefined });
    });
    if (show.length) {
      const g = ctx.world.spawn({ x: 0, y: -446, image: 'grass', size: { width: 250, height: 74 }, layer: LAYER.hud + 1 }); this.offers.push(g);
      if (!white) { const p = sk.panel({ x: 0, y: -466, width: 132, height: 26, style: 'strip', layer: LAYER.hud + 2 }); this.offers.push(p, write(ctx, 0, -465, say(T.come, this.lang, w.price), 17, can ? '#ffe9ac' : '#d8e6dc', LAYER.hud + 3, { room: 120 })); }
    }
    if (rise && !this.s.seen.frog) { this.s.seen.frog = true; this.notes.say(say(T.first, this.lang), 6); }
  }
  private invite(id: FrogId, x: number, y: number): Frog | null {
    const w = this.water, white = this.n === WHITE;
    if (w.full || (!white && w.dew < w.price)) return null;
    const [fx0, fy0] = this.free(x, y, null), f: Frog = { id, x: fx0, y: fy0, beat: FROGS[id].beat, ...(id === 'parasol' ? { face: 90 } : {}) };
    if (!white) { w.dew -= w.price; this.kept.pool.splice(this.kept.pool.indexOf(id), 1); }
    w.frogs.push(f); this.addFrog(f); this.stale = 0;
    this.ctx.platform.event('frog', { pond: this.pond.id, id, count: w.frogs.length });
    return f;
  }
  /** The nearest place where a frog or a bud can lie without covering another. */
  private free(x: number, y: number, me: Frog | number | null): [number, number] {
    const clamp = (): void => { x = Math.max(6, Math.min(94, x)); y = Math.max(7, Math.min(132, y)); };
    for (let turn = 0; turn < 24; turn++) {
      clamp();
      let ok = true;
      const push = (ox: number, oy: number, r: number, i: number): void => { let dx = x - ox, dy = y - oy; const d = Math.hypot(dx, dy); if (d >= r) return; if (d < 0.1) { dx = Math.cos(i + turn); dy = Math.sin(i + turn); } const l = Math.hypot(dx, dy); x = ox + (dx / l) * (r + 0.2); y = oy + (dy / l) * (r + 0.2); ok = false; };
      this.water.frogs.forEach((f, i) => { if (f !== me && !f.off) push(f.x, f.y, 10, i); });
      this.water.buds.forEach((b, i) => { if (i !== me) push(b.x, b.y, 9.5, i + 9); });
      if (ok) break;
    }
    clamp();
    return [x, y];
  }

  // ───────── The hand ─────────
  private frogAt(x: number, y: number): Frog | null {
    let best: Frog | null = null, least = 40;
    for (const v of this.frogs.values()) { const d = Math.hypot(v.a.x - x, v.a.y - 4 - y); if (d < least) { least = d; best = v.f; } }
    return best;
  }
  private down(id: number, x: number, y: number): void {
    this.quiet = 0;
    const dot = this.dots.findIndex((d) => Math.hypot(d.x - x, d.y - y) < 21);
    if (dot >= 0 && this.picked) { this.setBeat(dot); return; }
    const z = this.zones.find((q) => Math.abs(q.x - x) < q.w / 2 && Math.abs(q.y - y) < q.h / 2);
    if (z && !z.grab) { z.fn(); return; }
    if (z?.grab) {
      const w = this.water;
      if (w.dew < w.price && this.n !== WHITE) { this.notes.say(`${say(NAMES[z.grab], this.lang)}${WAYS[z.grab] ? '  ·  ' + say(WAYS[z.grab]!, this.lang) : ''}\n${say(T.come, this.lang, w.price)}`, 2.6); return; }
      if (this.n === WHITE || this.n > 0) { const l = WAYS[z.grab]; this.notes.say(say(NAMES[z.grab], this.lang) + (l ? '  ·  ' + say(l, this.lang) : ''), 3); }
      this.grip = { id, offer: z.grab, x0: x, y0: y, dx: 0, dy: 0, moved: false, since: this.age };
      this.ctx.audio.play('take', { volume: 0.5 });
      return;
    }
    const f = this.frogAt(x, y);
    if (f) { const v = this.frogs.get(f)!; this.grip = { id, frog: f, x0: x, y0: y, dx: v.a.x - x, dy: v.a.y - y, moved: false, since: this.age }; return; }
    if (this.picked) this.choose(null);
    if (this.n === WHITE) { const i = this.buds.findIndex((b) => Math.hypot(b.a.x - x, b.a.y - y) < 26); if (i >= 0) { this.grip = { id, bud: i, x0: x, y0: y, dx: this.buds[i].a.x - x, dy: this.buds[i].a.y - y, moved: false, since: this.age }; return; } }
    if (y > 400 || y < BANK + 14 || Math.abs(x) > 266) return;
    this.touch(x, y);
    this.grip = { id, x0: x, y0: y, dx: 0, dy: 0, moved: false, since: this.age, ring: true };
  }
  /** A ring by hand, four a second at most. */
  private touch(x: number, y: number): void {
    if (this.age - this.lastRing < 0.25) return;
    this.lastRing = this.age;
    this.water.hand(ux(x), uy(y));
    this.ctx.audio.play('drop' + this.ctx.random.int(1, 3), { volume: 0.55 });
    this.fx.burst({ look: 'drop', count: 5, life: [0.25, 0.45], speed: [40, 90], angle: 90, spread: 140, gravity: 260, size: [9, 3], color: '#e8fbf6', face: 'flight' }, x, y);
    if (this.lead) this.led(x, y);
  }
  private move(x: number, y: number): void {
    const g = this.grip; if (!g) return;
    if (!g.moved && Math.hypot(x - g.x0, y - g.y0) > 9) { g.moved = true; if (g.frog) { this.ctx.audio.play('take', { volume: 0.5 }); this.choose(null); } }
    if (!g.moved) { if (g.ring && this.age - g.since > 0.45 && this.n >= 2) this.holdSlow = true; return; }
    if (g.ring) { this.holdSlow = false; return; }
    if (g.offer) {
      if (y < BANK + 30) return;
      const f = this.invite(g.offer, ux(x), uy(y + 26));
      if (!f) { this.grip = null; return; }
      g.frog = f; g.offer = undefined; g.dx = 0; g.dy = 26; this.offered = '';
    }
    if (g.frog) this.carryTo(g.frog, x + g.dx, y + g.dy);
    if (g.bud !== undefined) { const b = this.water.buds[g.bud]; [b.x, b.y] = [Math.max(6, Math.min(94, ux(x + g.dx))), Math.max(4, Math.min(132, uy(y + g.dy)))]; this.stale = 0; }
  }
  private carryTo(f: Frog, x: number, y: number): void {
    const ashore = y < BANK + 22;
    f.off = ashore || undefined;
    f.x = Math.max(6, Math.min(94, ux(x))); f.y = ashore ? uy(BANK) : Math.max(7, Math.min(132, uy(y)));
    this.water.dozing.delete(f); this.stale = Math.min(this.stale, 0.12);
  }
  private up(): void {
    const g = this.grip; this.grip = null; this.holdSlow = false; this.offered = '';
    if (!g) return;
    if (g.offer) { const f = this.invite(g.offer, 50 + this.ctx.random.range(-22, 22), 70 + this.ctx.random.range(-30, 20)); if (f) { this.ctx.audio.play('place', { volume: 0.6 }); this.save(); } return; }
    if (g.frog) { if (g.moved) this.letGo(g.frog); else this.tapFrog(g.frog); }
    if (g.bud !== undefined) {
      const b = this.water.buds[g.bud];
      if (!g.moved) this.touch(this.buds[g.bud].a.x, this.buds[g.bud].a.y);
      else if (b.y < 6 && this.water.buds.length > 1) { this.water.buds.splice(g.bud, 1); this.pond.buds.splice(g.bud, 1); this.buds.splice(g.bud, 1)[0].a.kill(); this.water.rings = []; }
      else [b.x, b.y] = this.free(b.x, b.y, g.bud);
      this.save();
    }
  }
  private letGo(f: Frog): void {
    if (f.off && this.n === WHITE) this.dropFrog(f);
    else if (f.off) this.notes.say(`${say(NAMES[f.id], this.lang)}  ·  ${say(T.ashore, this.lang)}`, 2);
    else [f.x, f.y] = this.free(f.x, f.y, f);
    this.ctx.audio.play('place', { volume: 0.6 }); this.stale = 0;
    if (this.n >= 2 && !this.s.seen.beat) { this.s.seen.beat = true; this.notes.say(say(T.beat, this.lang), 5, true); }
    this.save();
  }
  private tapFrog(f: Frog): void {
    this.water.dozing.delete(f);
    if (this.picked === f && f.id === 'parasol') { f.face = ((f.face ?? 90) + 315) % 360; this.stale = 0; this.save(); this.choose(f); return; }
    if (this.picked === f) { this.choose(null); return; }
    this.choose(f);
  }
  private choose(f: Frog | null): void {
    this.picked = f;
    for (const a of [...this.dots, ...this.label]) a.kill();
    this.dots = []; this.label = []; this.pick?.kill(); this.pick = null;
    if (!f) return;
    const v = this.frogs.get(f)!, { ctx } = this, beats = this.n >= 2 && !f.off;
    this.pick = ctx.world.spawn({ x: v.a.x, y: v.a.y, image: 'pick', size: { width: beats ? 100 : 84, height: beats ? 100 : 84 }, layer: LAYER.frog + 9 });
    if (beats) for (let i = 0; i < 8; i++) { const a = Math.PI / 2 - (i * Math.PI) / 4; this.dots.push(ctx.world.spawn({ x: v.a.x + Math.cos(a) * 57, y: v.a.y + Math.sin(a) * 57, image: i === f.beat ? 'dot-on' : 'dot', size: { width: 29, height: 29 }, layer: LAYER.air + 2 })); }
    const n = (this.talk.get(f.id) ?? ctx.random.int(0, 2)) + 1, lines = TALK[f.id]; this.talk.set(f.id, n);
    const way = WAYS[f.id], text = `${say(NAMES[f.id], this.lang)}\n${way && n % 2 ? say(way, this.lang) : say(lines[n % lines.length], this.lang)}`, below = v.a.y > 210, dy = beats ? 116 : 78;
    const t = write(ctx, 0, 0, text, 18, C.ink, LAYER.air + 4, { width: 250 }), w = t.width + 34, x = Math.max(-262 + w / 2, Math.min(262 - w / 2, v.a.x)), y = v.a.y + (below ? -dy : dy);
    t.x = x; t.y = y;
    this.label = [t, sk.panel({ x, y, width: w, height: t.height + 18, style: 'quiet', layer: LAYER.air + 3 })];
  }
  private setBeat(i: number): void {
    const f = this.picked; if (!f || this.n < 2) return;
    f.beat = (i + 8) % 8; this.stale = 0;
    this.dots.forEach((d, k) => d.setImage(k === f.beat ? 'dot-on' : 'dot'));
    this.ctx.audio.play('frog-' + f.id, { volume: 0.5 }); this.s.seen.beat = true; this.save();
  }

  // ───────── Keys and gamepad: a mark that touches things ─────────
  private keys(dt: number): void {
    const { input } = this.ctx, v = input.stick('move');
    if (input.device === 'touch' || this.ctx.input.pointer.down) { if (this.cursor) { this.cursor.kill(); this.cursor = null; if (this.carry) { this.letGo(this.carry); this.carry = null; } } }
    const l = Math.hypot(v.x, v.y), any = l > 0.2 || input.pressed('ok') || input.pressed('next');
    if (any && !this.cursor) this.cursor = this.ctx.world.spawn({ x: this.cx, y: this.cy, image: 'cursor', size: { width: 44, height: 44 }, layer: LAYER.hud + 12 });
    if (!this.cursor) return;
    if (l > 0.2) { this.held = Math.min(1, this.held + dt * 2.2); const s = (150 + 330 * this.held) * dt; this.cx = Math.max(-262, Math.min(262, this.cx + v.x * s)); this.cy = Math.max(-470, Math.min(470, this.cy + v.y * s)); } else this.held = 0;
    this.cursor.x = this.cx; this.cursor.y = this.cy;
    if (this.carry) this.carryTo(this.carry, this.cx, this.cy);
    if (input.pressed('next') && !this.carry) { const l2 = this.water.frogs; if (l2.length) { const f = l2[(l2.indexOf(this.picked as Frog) + 1) % l2.length], a = this.frogs.get(f)!.a; this.cx = a.x; this.cy = a.y; this.choose(f); } }
    if (input.pressed('ok')) {
      if (this.carry) { this.letGo(this.carry); this.carry = null; return; }
      const z = this.zones.find((q) => Math.abs(q.x - this.cx) < q.w / 2 && Math.abs(q.y - this.cy) < q.h / 2), f = this.frogAt(this.cx, this.cy);
      if (z?.grab) { const n = this.invite(z.grab, 50, 40); if (n) { this.carry = n; this.offered = ''; this.cx = sx(n.x); this.cy = sy(n.y); this.ctx.audio.play('take', { volume: 0.5 }); } else this.down(-1, this.cx, this.cy); }
      else if (f) { this.carry = f; this.choose(null); this.ctx.audio.play('take', { volume: 0.5 }); }
      else this.down(-1, this.cx, this.cy);
      if (this.grip?.id === -1) this.grip = null;
    }
    const f = this.carry ?? this.picked;
    if (f && this.n >= 2) {
      for (let i = 0; i < 8; i++) if (input.pressed('beat' + (i + 1))) { this.picked = f; this.setBeat(i); }
      const turn = (input.pressed('later') ? 1 : 0) - (input.pressed('sooner') ? 1 : 0);
      if (turn) { this.picked = f; this.setBeat(f.beat + turn); }
    }
  }
  private held = 0;

  // ───────── The first minute ─────────
  private startLead(): void {
    need(this.ctx, ['hand', 'spot']);
    const at = this.leadAt(0);
    this.lead = { a: this.ctx.world.spawn({ x: at[0] + 10, y: at[1] - 30, image: 'hand', size: { width: 54, height: 63 }, layer: LAYER.air + 5 }), b: this.ctx.world.spawn({ x: at[0], y: at[1], image: 'spot', size: { width: 44, height: 44 }, layer: LAYER.air }), step: 0, t: 0 };
    this.notes.say(say(T.newYard, this.lang), 60);
  }
  private leadAt(i: number): [number, number] { const b = this.pond.buds[0]; return i ? [sx(b.x - 8), sy(b.y - 9)] : [sx(b.x + 18), sy(b.y - 21)]; }
  private led(x: number, y: number): void {
    const l = this.lead; if (!l) return;
    const near = (i: number): boolean => { const p = this.leadAt(i); return Math.hypot(p[0] - x, p[1] - y) < 60; };
    if (l.step === 0 || near(0)) { l.step = 1; l.t = 0; }
  }
  private guide(dt: number): void {
    const l = this.lead; if (!l) return;
    l.t += dt;
    // The second ring must start this much after the first.
    const b = this.pond.buds[0], far = (i: number): number => { const p = this.leadAt(i); return Math.hypot(ux(p[0]) - b.x, uy(p[1]) - b.y) / 20; }, gap = far(0) - far(1);
    if (l.step === 1 && l.t > gap + 1.6) { l.step = 0; l.t = 0; this.notes.say(say(T.again, this.lang), 60); }
    const p = this.leadAt(l.step), dip = l.step ? Math.max(0, 1 - Math.abs(l.t - gap) / 0.28) : Math.max(0, Math.sin(l.t * 2.4)) ** 3;
    l.a.x = p[0] + 10; l.a.y = p[1] - 34 + (1 - dip) * 16; l.a.scaleX = l.a.scaleY = 1.08 - 0.12 * dip; l.b.x = p[0]; l.b.y = p[1]; l.b.alpha = 0.35 + 0.65 * dip;
  }

  // ───────── The dragonfly ─────────
  /** Flies along the line where the rings of two frogs meet. */
  private dragonfly(): void {
    const w = this.water, l = w.frogs.filter((f) => !f.off && FROGS[f.id].every === undefined);
    this.fly?.a.kill();
    const a = this.ctx.world.spawn({ x: -290, y: 200, image: 'fly', size: { width: 64, height: 44 }, layer: LAYER.air + 6 }), pts: [number, number][] = [];
    if (l.length < 2) { for (let i = 0; i <= 40; i++) pts.push([-300 + i * 15, 60 + 90 * Math.sin(i * 0.22)]); this.notes.say(say(T.flyNone, this.lang), 3); }
    else {
      const one = this.picked && l.includes(this.picked) ? this.picked : l[this.ctx.random.int(0, l.length - 1)], two = l.filter((f) => f !== one).sort((p, q) => Math.hypot(p.x - one.x, p.y - one.y) - Math.hypot(q.x - one.x, q.y - one.y))[0];
      const v = (f: Frog): number => FROGS[f.id].speed ?? 20, dx = two.x - one.x, dy = two.y - one.y, d = Math.hypot(dx, dy) || 1, mx = (one.x + two.x) / 2, my = (one.y + two.y) / 2;
      const late = ((one.beat - two.beat) * 0.5 + 6) % 4 - 2, off = (x: number, y: number): number => Math.hypot(x - one.x, y - one.y) / v(one) + late - Math.hypot(x - two.x, y - two.y) / v(two);
      for (let s = -70; s <= 70; s += 3) {
        const x0 = mx - (dy / d) * s, y0 = my + (dx / d) * s; let lo = -90, hi = 90;
        const at = (k: number): [number, number] => [x0 + (dx / d) * k, y0 + (dy / d) * k];
        if (off(...at(lo)) > 0 || off(...at(hi)) < 0) continue;
        for (let i = 0; i < 18; i++) { const m = (lo + hi) / 2; if (off(...at(m)) < 0) lo = m; else hi = m; }
        const [x, y] = at(lo); if (x > 0 && x < 100 && y > 2 && y < 138) pts.push([sx(x), sy(y)]);
      }
      this.notes.say(pts.length > 3 ? say(T.fly, this.lang) : say(T.flyNone, this.lang), 3);
      if (pts.length < 4) for (let i = 0; i <= 40; i++) pts.push([-300 + i * 15, 60 + 90 * Math.sin(i * 0.22)]);
    }
    this.fly = { a, pts, t: 0 };
  }
  private flying(dt: number): void {
    const f = this.fly; if (!f) return;
    f.t += dt;
    const k = (f.t - 0.6) / 5, n = f.pts.length - 1, at = Math.max(0, Math.min(1, k)) * n, i = Math.min(n - 1, Math.floor(at)), p = f.pts[i], q = f.pts[i + 1] ?? p;
    let x = p[0] + (q[0] - p[0]) * (at - i), y = p[1] + (q[1] - p[1]) * (at - i);
    if (k < 0) { x += (k * 5) * 300; y += -k * 200; } else if (k > 1) { x += (k - 1) * 1500; y += (k - 1) * 900; }
    const ang = (Math.atan2(y - f.a.y, x - f.a.x) * 180) / Math.PI - 90; if (Math.hypot(x - f.a.x, y - f.a.y) > 0.5) f.a.angle = ang;
    f.a.x = x; f.a.y = y; f.a.scaleX = 0.86 + 0.14 * Math.sin(f.t * 16);
    if (k > 0 && k < 1 && Math.floor(f.t * 9) !== Math.floor((f.t - dt) * 9)) this.fx.burst({ look: 'dot', count: 1, life: 4.5, size: [6, 5], sizeVary: 0, color: '#ffe7a6', alpha: [0.95, 0.8, 0] }, x, y, { layer: LAYER.air - 1 });
    if (k > 1.35) { f.a.kill(); this.fly = null; }
  }

  // ───────── Every frame ─────────
  update(dt: number, live: boolean): void {
    dt = Math.min(dt, 0.1);
    this.age += dt;
    const { input } = this.ctx;
    if (live && this.age > 0.25) {
      if (input.pressed('pause')) { this.ask.pause(); return; }
      if (input.pressed('slow') && this.n >= 2) this.slowOn = !this.slowOn;
      if (input.pressed('fly') && this.n >= 1) this.dragonfly();
      for (const p of input.pointers) {
        if (p.pressed) { if (!this.grip) this.down(p.id, p.x, p.y); else if (this.grip.ring || this.grip.frog) { if (!this.frogAt(p.x, p.y) && p.y > BANK + 14 && p.y < 400) { this.lastRing = Math.min(this.lastRing, this.age - 0.2); this.touch(p.x, p.y); } } }
        if (this.grip?.id === p.id) { if (p.down) this.move(p.x, p.y); else this.up(); }
      }
      this.keys(dt);
    } else if (this.grip) this.up();
    if (!live) { this.notes.update(dt); return; }
    const w = this.water, slow = this.slowOn || this.holdSlow;
    // Sleeping frogs wake when a ring of the hand touches them, or by and by.
    if (w.dozing.size) {
      for (const r of w.rings) if (r.from === 'hand') for (const f of [...w.dozing]) if (Math.hypot(f.x - r.x, f.y - r.y) < (w.t - r.at) * r.speed + 3) this.wake(f);
      if (this.age > 7 && Math.floor(this.age) !== Math.floor(this.age - dt)) this.wake([...w.dozing][0]);
    }
    w.update(dt * (slow ? 0.25 : 1));
    for (const n of w.news) {
      if (n.kind === 'knock') this.knock(n.ring);
      else if (n.kind === 'wave') this.ctx.audio.play('wave', { volume: 0.35 });
      else if (n.kind === 'nod') this.nod(n.bud);
      else if (n.kind === 'open' || n.kind === 'more') this.bloom(n.bud, n.count, n.kind === 'more');
      else this.found(n.page);
    }
    w.news.length = 0;
    if ((this.stale -= dt) <= 0) { this.stale = this.grip?.frog || this.carry ? 0.12 : 0.6; this.promise = w.promise(); }
    this.show(dt, slow);
    this.guide(dt); this.flying(dt); this.offer(); this.notes.update(dt);
    if ((this.quiet += dt) > 180 && w.frogs.length > 1 && this.n >= 1) { this.quiet = 0; this.dragonfly(); }
    if ((this.saved += dt) > 6) this.save();
  }
  private wake(f: Frog): void { if (!this.water.dozing.delete(f)) return; const v = this.frogs.get(f); if (v) { v.a.scaleY = 0.86; void v.a.tween({ scaleY: 1 }, 0.4, 'back'); } }
  private knock(r: Ring): void {
    const f = this.water.frogs.find((q) => q.id === r.from), v = f && this.frogs.get(f);
    if (!v) return;
    v.since = this.age;
    const many = this.water.frogs.length;
    this.ctx.audio.play('frog-' + r.from, { volume: 0.72 * (many > 6 ? 0.8 : 1) });
  }
  private nod(i: number): void {
    const { a } = this.buds[i], s = this.s;
    a.angle = 0; void a.tween({ angle: 7, scaleY: 0.92 }, 0.16, 'out').then(() => { if (a.alive) void a.tween({ angle: 0, scaleY: 1 }, 0.5, 'in-out'); });
    this.ctx.audio.play('nod', { volume: 0.4 });
    if (!s.seen.nod) { s.seen.nod = true; this.notes.say(say(T.nod, this.lang), 60); }
  }
  private bloom(i: number, count: number, more: boolean): void {
    const b = this.buds[i], bud = this.water.buds[i], { ctx } = this;
    if (count >= 3 && b.kind === 'lotus') { need(ctx, Array.from({ length: OPENING + 1 }, (_, k) => `rich-${k}`)); b.kind = 'rich'; } else if (!more && b.kind === 'rich') b.kind = 'lotus';
    b.hold = this.age;
    ctx.audio.play('open' + Math.min(4, count), { volume: 0.6, rate: [1, 1.122, 0.8909, 1.3348, 0.7492][i % 5] });
    this.fx.burst({ look: 'soft', count: 4 + count * 3, life: [0.7, 1.3], speed: [20, 60], size: [10, 0], color: bud.lily ? '#fff8d8' : count > 2 ? '#ffd9a2' : '#ffd3d3', alpha: [0, 0.9, 0], drag: 1 }, b.a.x, b.a.y);
    if (this.n !== WHITE) for (let k = 0; k < Math.min(6, (more ? 1 : count - 1) * (bud.lily ? 2 : 1)); k++) {
      const d = ctx.world.spawn({ x: b.a.x + ctx.random.range(-14, 14), y: b.a.y + ctx.random.range(-10, 10), image: 'drop', size: { width: 18, height: 21 }, layer: LAYER.air + 1 });
      d.alpha = 0;
      ctx.time.after(0.35 + k * 0.09, () => { d.alpha = 1; void d.tween({ x: 162, y: 442 }, 0.75, 'in').then(() => { d.kill(); ctx.audio.play('dew', { volume: 0.3, rate: 1 + k * 0.08 }); this.dewLeaf.scaleY = 0.93; void this.dewLeaf.tween({ scaleY: 1 }, 0.25); }); });
    }
    if (this.lead) { this.lead.a.kill(); this.lead.b.kill(); this.lead = null; this.s.seen.open = true; this.s.seen.pond0 = true; this.notes.clear(); this.save(); }
  }
  private found(p: Picture): void {
    const i = this.pond.signs.indexOf(p as never), known = !!this.s.pages[p];
    if (!known) { this.s.pages[p] = { pond: this.n, frogs: this.water.frogs.filter((f) => !f.off).map((f) => ({ ...f })) }; this.ctx.platform.event('picture', { id: p, pond: this.pond.id }); }
    if (i >= 0 && !this.kept.signs[i]) this.turn(i);
    else if (!known) { this.ctx.audio.play('page', { volume: 0.6 }); this.notes.say(say(T.page, this.lang, say(PICTURES_OF[p], this.lang)), 3.4, true); }
    if (p === 'beat10' || p === 'fullbeat') { if (p === 'fullbeat') this.notes.say(say(T.whole, this.lang), 4, true); this.fx.burst({ look: 'soft', count: 60, life: [2, 3.6], speed: [30, 130], area: 60, size: [20, 0], color: ['#fff6cf', '#f6cf7d'], alpha: [0, 0.8, 0], drag: 0.8 }, 0, 30); }
    this.save();
  }

  private show(dt: number, slow: boolean): void {
    const w = this.water, dew = w.dew;
    if (dew !== this.shownDew) { this.shownDew = dew; this.dewText.setText(String(dew)); }
    this.buds.forEach((b, i) => {
      const u = w.buds[i], open = this.age - b.hold < (slow ? 4 : 1) * (w.rest(u) - 0.55);
      b.a.x = sx(u.x); b.a.y = sy(u.y);
      b.open = Math.max(0, Math.min(1, b.open + (open ? dt / 0.8 : -dt / 0.55)));
      const rest = u.lily ? 'bud-lily' : 'bud', image = b.open > 0.02 ? `${b.kind}-${Math.min(OPENING, Math.round(b.open * OPENING))}` : this.promise[i] ? rest + '-warm' : rest;
      if (image !== b.shown) { const big = image.includes('-') && /\d$/.test(image), was = /\d$/.test(b.shown); b.shown = image; if (big !== was) { const old = b.a; b.a = this.ctx.world.spawn({ x: old.x, y: old.y, image, size: big ? { width: BLOOM, height: BLOOM } : { width: BUD, height: BUD }, layer: LAYER.bud }); old.kill(); } else b.a.setImage(image); }
    });
    let ashore = 0;
    const calm = [...this.frogs.values()];
    for (const v of calm) {
      const { f, a } = v, grab = this.grip?.frog === f || this.carry === f, age = this.age - v.since, pose = f.off || w.dozing.has(f) ? 'sleep' : age < 0.26 ? 'knock' : 'sit';
      if (pose !== v.pose) { v.pose = pose; a.setImage(`frog-${f.id}-${pose}`); }
      let x = sx(f.x), y = sy(f.y) + 4;
      if (f.off && !grab) { x = -232 + ashore++ * 46; y = BANK + 6; }
      const k = grab ? 1 : Math.min(1, dt * 14); a.x += (x - a.x) * (a.x === 0 && a.y === 0 ? 1 : k); a.y += (y - a.y) * (a.x === 0 && a.y === 0 ? 1 : k);
      a.scaleX += ((f.off && !grab ? 0.62 : grab ? 1.12 : 1) - a.scaleX) * Math.min(1, dt * 12);
      if (!f.off || grab) a.scaleY = a.scaleX * (pose === 'knock' ? 0.97 : 1 + 0.012 * Math.sin(this.age * 1.7 + f.x)); else a.scaleY = a.scaleX;
      a.layer = grab ? LAYER.air + 1 : LAYER.frog + (140 - f.y) * 0.05;
    }
    if (this.picked && this.pick) {
      const a = this.frogs.get(this.picked)!.a, dx = a.x - this.pick.x, dy = a.y - this.pick.y;
      for (const o of [this.pick, ...this.dots, ...this.label]) { o.x += dx; o.y += dy; }
      const e = every(this.picked.id), now = Math.floor((w.t % e) * 2) % 8;
      this.dots.forEach((d, i) => { const s = i === now ? 1.22 : 1; d.scaleX = d.scaleY = d.scaleX + (s - d.scaleX) * Math.min(1, dt * 14); });
    }
    const { leaf, cloud, wheels } = this.extra;
    if (leaf && w.leaf) { leaf.x = sx(w.leaf.x); leaf.y = sy(w.leaf.y); leaf.angle = w.t * 2; }
    if (cloud && w.cloud) { cloud.x = sx(w.cloud.x); cloud.y = sy(w.cloud.y); }
    if (wheels) { const s = sideAt(w.t), push = Math.min(1, (w.t % 8) * 1.6); wheels.forEach((a, i) => { const on = (i ? 1 : -1) === s; a.x = (i ? 262 : -262) + (on ? (i ? -9 : 9) * (1 - push) : i ? 16 : -16); a.alpha = on ? 1 : 0.6; }); }
    this.ripples.draw(w.rings, w.t, w.leaf);
    // Slow look: every ring carries the name of its frog.
    const l = slow ? w.rings.filter((r) => !r.side && r.from !== 'hand' && w.t - r.at > 0.5).slice(-12) : [];
    while (this.tags.length < l.length) this.tags.push(write(this.ctx, 0, 0, '', 15, '#fff6da', LAYER.float + 5, { outline: { color: '#173f46', width: 3 } }));
    this.tags.forEach((t, i) => {
      const r = l[i]; t.visible = !!r; if (!r) return;
      const text = say(NAMES[r.from as FrogId], this.lang), R = (w.t - r.at) * r.speed * U, a = ((r.face ?? 60 + r.x * 3) * Math.PI) / 180;
      if (t.state.text !== text) { t.state.text = text; t.setText(text); }
      t.x = sx(r.x) + Math.cos(a) * R; t.y = sy(r.y) + Math.sin(a) * R;
      t.visible = Math.abs(t.x) < 262 && t.y < 385 && t.y > -368;
    });
  }
  /** More frogs to choose from in the white pond. */
  private turnShelf(e: number): void { this.shelf = (this.shelf + e * 2 + 28) % 14; this.offered = ''; this.ctx.audio.play('page', { volume: 0.4 }); }
}
