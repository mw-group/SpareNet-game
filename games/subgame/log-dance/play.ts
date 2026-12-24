// Last One Dry: one match on the log. Every beat both sides choose; the beat shows it.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, HAMMER, TURNS, TWO, YOU, need, type Pose } from './art';
import { BEAT, HABITS, RIVALS, Round, SLOW, against, choose, dice, load, type Gear, type Move, type Rival, type Step } from './log';
import { LAYER, Notes, sk, store, write, type Store } from './ui';
import { MOVES, T, langOf, say, type Lang } from './words';

export type Mode = { kind: 'rival'; n: number; bare: boolean } | { kind: 'own'; r: Rival } | { kind: 'two'; streak: number; side: 0 | 1 } | { kind: 'lesson' };
export interface Beat { a: Move; b: Move; habit: boolean }
export interface End { won: number; lost: number; last: Beat[]; full: boolean }
const LOGY = -106, FEET = -58, SPOT = 165, FIG = 64;
type Phase = 'hop' | 'beat' | 'fall' | 'over';

/** The river with its bank and the turning log; the first page uses it too. */
export class River {
  private water: Actor; private logs: Actor[] = []; private t = 0; private turn = 0; private look: number; private wave = 0; readonly log: Actor; speed = 1;
  constructor(ctx: Ctx, look: number, dy = 0) {
    this.look = look; need(ctx, ['bank-' + look, `water-${look}-0`, `water-${look}-1`, 'wake', ...Array.from({ length: TURNS }, (_, i) => 'log-' + i)]); ctx.world.spawn({ x: 0, y: 146 + dy, image: 'bank-' + look, size: { width: 1008, height: 336 }, layer: LAYER.sky }); this.water = ctx.world.spawn({ x: 0, y: -148 + dy, image: `water-${look}-0`, size: { width: 1008, height: 256 }, layer: LAYER.water });
    this.log = ctx.world.spawn({ x: 0, y: LOGY + dy, image: 'log-0', size: { width: 624, height: 96 }, layer: LAYER.log }); this.logs = [this.log]; ctx.world.spawn({ x: 0, y: LOGY - 48 + dy, image: 'wake', size: { width: 680, height: 40 }, layer: LAYER.log + 2 });
  }
  update(dt: number): void { this.t += dt; if (this.t > 0.7) { this.t = 0; this.wave = 1 - this.wave; this.water.setImage(`water-${this.look}-${this.wave}`); } const was = Math.floor(this.turn); this.turn = (this.turn + dt * (1.5 + this.speed * 2.6)) % TURNS; if (Math.floor(this.turn) !== was) for (const l of this.logs) l.setImage('log-' + (TURNS - 1 - Math.floor(this.turn))); }
}

export class Play {
  readonly mode: Mode; private ctx: Ctx; private s: Store; private lang: Lang; private on: { pause: () => void; end: (e: End) => void }; private river: River; private notes: Notes; private rnd = dice(Date.now() % 1e9);
  private round!: Round; private rival: Rival; private gear: Gear[]; private won = 0; private lost = 0; private phase: Phase = 'hop'; private t = 0; private ticked = false; private want: [Move, Move] = [1, 1]; private said = [false, false]; private sandals = false; private full = false;
  private who: [number, number]; private men: Actor[] = []; private pose = ['', '']; private acting = 0; private mill = 0; private lamps: Actor[] = []; private drops: Actor[] = []; private pips: Actor[][] = [[], []]; private nums: Actor[] = []; private bar: Actor; private score: Actor[][] = [[], []]; private past: Beat[] = []; private strip: Actor[] = []; private keys: { a: Actor; b: Actor; c: Actor; side: number; m: Move }[] = []; private shown: Actor[] = []; private lesson = 0; private hand: Actor | null = null; private stop = 0; private tag: Actor[] = []; private plate!: Actor;
  constructor(ctx: Ctx, s: Store, mode: Mode, on: Play['on']) {
    this.ctx = ctx; this.s = s; this.mode = mode; this.on = on; this.lang = langOf(ctx); const l = this.lang, two = mode.kind === 'two', n = mode.kind === 'rival' ? mode.n : -1; this.rival = mode.kind === 'own' ? mode.r : RIVALS[Math.max(0, n)]; this.gear = mode.kind === 'rival' && !mode.bare ? s.gear : []; this.sandals = this.gear.includes('sandals'); this.who = [YOU, two ? TWO : mode.kind === 'lesson' ? HAMMER : n >= 0 ? n : TWO];
    this.river = new River(ctx, n < 0 ? (mode.kind === 'lesson' ? 0 : 1) : Math.floor(n / 4)); this.notes = new Notes(ctx); need(ctx, ['lamp-0', 'lamp-1', 'lamp-2', 'drop', 'tile-0', 'tile-1', 'tile-2', 'hidden', 'b-pause', 'finger', 'splash-0', 'splash-1', 'splash-2', 'beats', 'wet-' + Math.min(17, this.who[0]), 'wet-' + Math.min(17, this.who[1]), ...this.gear.map((g) => 'g-' + g)]); for (const w of this.who) need(ctx, ['full', 'arms', 'one', 'mill-0', 'mill-1', 'stomp', 'ride', 'dig', 'fall', 'cheer'].map((p) => `p${w}-${p}`)); need(ctx, this.who.map((w) => 'hat-' + Math.min(17, w)));
    for (const i of [0, 1]) { const a = ctx.world.spawn({ x: i ? SPOT : -SPOT, y: FIG, image: `p${this.who[i]}-full`, size: { width: 288, height: 256 }, layer: LAYER.man }); if (i) a.scaleX = -1; this.men.push(a); }
    // The plate at the top: speed, what a wobble costs now, the time until the beat, rounds won.
    sk.panel({ x: 0, y: 236, width: 440, height: 58, style: 'plate', layer: LAYER.hud }); for (let i = 0; i < 5; i++) this.lamps.push(ctx.world.spawn({ x: -128 + i * 38, y: 241, image: 'lamp-0', size: { width: 36, height: 36 }, layer: LAYER.hud + 1 })); for (let i = 0; i < 3; i++) this.drops.push(ctx.world.spawn({ x: 78 + i * 28, y: 241, image: 'drop', size: { width: 24, height: 30 }, layer: LAYER.hud + 1 })); this.bar = ctx.world.spawn({ x: 0, y: 213, shape: { kind: 'rect', width: 420, height: 7, color: C.yellow }, layer: LAYER.hud + 1 });
    for (const i of [0, 1]) for (let k = 0; k < 2; k++) this.score[i].push(ctx.world.spawn({ x: (i ? 1 : -1) * (190 - 0) + (i ? -1 : 1) * k * 0 + 0, y: 241, image: 'hat-' + Math.min(17, this.who[1 - i]), size: { width: 48, height: 35 }, layer: LAYER.hud + 1 })); for (const i of [0, 1]) this.score[i].forEach((a, k) => { a.x = (i ? 1 : -1) * (252 + k * 52); a.alpha = 0; });
    const pause = ctx.world.spawn({ x: -438, y: 234, image: 'b-pause', size: { width: 60, height: 60 }, layer: LAYER.hud + 2 }); pause.onTap(() => { if (this.phase !== 'over') this.on.pause(); });
    // Steps of steadiness under each of them, on the water.
    for (const i of [0, 1]) { const x = i ? SPOT : -SPOT; sk.panel({ x, y: -186, width: 238, height: 38, style: 'plate', layer: LAYER.hud }); for (let k = 0; k < 6; k++) this.pips[i].push(ctx.world.spawn({ x: x - 94 + k * 27, y: -186, shape: { kind: 'rect', width: 20, height: 20, color: i ? C.light : C.red }, layer: LAYER.hud + 1 })); this.nums.push(write(ctx, x + 92, -186, '6', 20, C.white, LAYER.hud + 1, { font: 'num' })); }
    this.plate = sk.panel({ x: 0, y: -239, width: 596, height: 58, style: 'plate', layer: LAYER.hud }); this.plate.alpha = 0;
    for (const side of two ? [0, 1] : [0]) for (const m of [0, 1, 2] as Move[]) { const x = side ? 404 : -404, y = 128 - m * 122, a = sk.panel({ x, y, width: 136, height: 114, style: ['red', 'yellow', 'blue'][m], layer: LAYER.hud }), b = ctx.world.spawn({ x, y: y + 20, image: 'm' + m, size: { width: 66, height: 66 }, layer: LAYER.hud + 1 }), c = write(ctx, x, y - 30, say(MOVES[m], l), 22, m === 1 ? C.ink : C.white, LAYER.hud + 1, { room: 124 }); need(ctx, ['m0', 'm1', 'm2']); b.setImage('m' + m); this.keys.push({ a, b, c, side, m }); }
    this.start(); if (mode.kind === 'lesson') for (const k of this.keys) for (const a of [k.a, k.b, k.c]) a.alpha = 0;
  }
  private start(): void {
    this.round = new Round(this.gear, this.mode.kind === 'rival' || this.mode.kind === 'own' ? this.rival.grab : 0, this.sandals); this.past = []; this.phase = 'hop'; this.t = 0; this.stop = this.mode.kind === 'lesson' ? 0.6 : 1.7; for (const i of [0, 1]) { const a = this.men[i]; a.angle = 0; a.alpha = 1; a.x = (i ? 1 : -1) * (SPOT + 150); a.y = FIG - 30; this.set(i, 'arms'); void a.tween({ x: (i ? 1 : -1) * SPOT, y: FIG }, 0.5, 'out'); } this.hud(); if (this.mode.kind !== 'lesson') { this.notes.say(say(T.round, this.lang, this.won + this.lost + 1), 1.4); this.ctx.audio.play('hop', { volume: 0.5 }); } this.row();
  }
  private set(i: number, p: Pose): void { const n = `p${this.who[i]}-${p}`; if (this.pose[i] !== n) { this.pose[i] = n; this.men[i].setImage(n); } }
  private stand(): void { for (const i of [0, 1]) { const s = this.round.side[i].steady; this.set(i, s >= 5 ? 'full' : s >= 3 ? 'arms' : s === 2 ? 'one' : this.mill ? 'mill-1' : 'mill-0'); } }
  private hud(): void { const v = this.round.v, L = load(v); this.lamps.forEach((a, i) => a.setImage(i < v ? (v >= 5 ? 'lamp-2' : 'lamp-1') : 'lamp-0')); this.drops.forEach((a, i) => { a.alpha = i < L ? 1 : 0; }); for (const i of [0, 1]) { const s = this.round.side[i].steady; this.pips[i].forEach((a, k) => { a.alpha = k < s ? 1 : 0.16; }); this.nums[i].setText(String(s)); } this.river.speed = v; for (const i of [0, 1]) this.score[i].forEach((a, k) => { a.alpha = k < (i ? this.lost : this.won) ? 1 : 0; }); }
  /** The last beats, both sides, on the plate at the bottom. */
  private row(): void { this.plate.alpha = this.past.length ? 1 : 0; for (const a of this.strip) a.kill(); this.strip = []; this.past.slice(-16).forEach((b, i) => { const x = -270 + i * 36; for (const [m, y] of [[b.a, -226], [b.b, -252]] as const) this.strip.push(this.ctx.world.spawn({ x, y, image: 'tile-' + m, size: { width: 25, height: 25 }, layer: LAYER.hud + 1 })); }); }
  press(side: 0 | 1, m: Move): void {
    if (this.phase !== 'beat') return; if (this.mode.kind === 'lesson') { if (m !== against(this.lesson as Move) || this.t < 0.3) return; this.want[0] = m; this.resolve(); return; } this.want[side] = m; this.said[side] = true; this.ctx.audio.play('tap', { volume: 0.3 }); this.lit();
  }
  /** Alone you see your choice; with two at one screen nobody does. */
  private lit(): void { const two = this.mode.kind === 'two', les = this.mode.kind === 'lesson'; for (const k of this.keys) { const mine = this.said[k.side] && (two || this.want[k.side] === k.m), dim = les ? k.m !== against(this.lesson as Move) : this.said[k.side] && !mine; for (const a of [k.a, k.b, k.c]) a.alpha = dim ? (les ? 0 : 0.35) : two && this.said[k.side] ? 0.7 : 1; } }
  private ask(): void {
    this.phase = 'beat'; this.t = 0; this.ticked = false; this.want = [1, 1]; this.said = [false, false]; this.lit(); if (this.mode.kind !== 'lesson') return; const m = against(this.lesson as Move); this.words(say([T.l1, T.l2, T.l3][this.lesson], this.lang)); this.hand?.kill(); this.hand = this.ctx.world.spawn({ x: -404 + 74, y: 128 - m * 122 - 30, image: 'finger', size: { width: 72, height: 88 }, layer: LAYER.note + 3 }); void this.hand.tween({ y: 128 - m * 122 - 6 }, 0.6, 'out');
  }
  private words(text: string): void { for (const a of this.tag) a.kill(); this.tag = []; if (!text) return; const t = write(this.ctx, 0, 140, text, 26, C.white, LAYER.note + 2, { width: 560 }); this.tag = [t, sk.panel({ x: 0, y: 140, width: 640, height: t.height + 34, style: 'strip', layer: LAYER.note })]; for (const a of this.tag) a.y = 251 - t.height / 2; }
  private resolve(): void {
    const g = this.round, les = this.mode.kind === 'lesson'; if (this.mode.kind !== 'two') { const v = g.view(1), h = les ? null : HABITS[this.rival.habit](v); this.want[1] = les ? (this.lesson as Move) : choose(this.rival, v, this.rnd); this.past.push({ a: this.want[0], b: this.want[1], habit: !!h && h[this.want[1]] >= 0.6 }); } else this.past.push({ a: this.want[0], b: this.want[1], habit: false });
    if (les) g.v = 3; const s: Step = g.step(this.want[0], this.want[1]); this.sandals = g.sandals; this.show(s); this.hud(); this.row(); this.t = 0; this.ticked = false; this.acting = this.beat * 0.55; (['a', 'b'] as const).forEach((k, i) => this.set(i, (['stomp', 'ride', 'dig'] as const)[s[k]])); if (s.da < -1) this.set(0, 'mill-0'); if (s.db < -1) this.set(1, 'mill-0');
    this.ctx.audio.play(['stomp', 'ride', 'dig'][s.a], { volume: 0.5 }); if (s.a !== s.b) this.ctx.audio.play(['stomp', 'ride', 'dig'][s.b], { volume: 0.34, rate: 0.84 }); if (s.da < 0 || s.db < 0) this.ctx.audio.play('wobble', { volume: 0.4, rate: s.da < 0 ? 0.85 : 1.15 });
    s.save.forEach((n, i) => { if (n) { this.notes.say(say(T[n as 'grab' | Gear], this.lang), 1.5); if (i === 0 || n === 'grab') this.ctx.audio.play('save', { volume: 0.5 }); } }); if (les) { this.hand?.kill(); this.hand = null; this.phase = 'hop'; this.stop = 1.3; this.t = 0; this.lesson++; this.words(''); if (this.lesson > 2) { this.words(say(T.l4, this.lang)); this.stop = 2.2; } return; }
    if (s.over >= 0) this.splash(s.over as 0 | 1 | 2); else { this.want = [1, 1]; this.said = [false, false]; this.ctx.time.after(0.12, () => { if (this.phase === 'beat') this.lit(); }); }
  }
  /** What both did, side by side over the middle of the log. */
  private show(s: Step): void {
    for (const a of this.shown) a.kill(); this.shown = []; const put = (m: Move, x: number, d: number): void => { const lost = d < 0, a = this.ctx.world.spawn({ x, y: 74, image: 'tile-' + m, size: { width: 96, height: 96 }, layer: LAYER.man + 2 }); a.scaleX = a.scaleY = 0.7; void a.tween({ scaleX: lost ? 0.78 : 1, scaleY: lost ? 0.78 : 1 }, 0.12, 'back'); if (lost) a.alpha = 0.75; this.shown.push(a); if (d) { const t = write(this.ctx, x, 6, (d > 0 ? '+' : '') + d, 30, d < 0 ? '#ff9a8c' : '#b7f0a0', LAYER.man + 3, { font: 'num', outline: { color: C.ink, width: 8 } }); this.shown.push(t); } }; put(s.a, -54, s.da); put(s.b, 54, s.db);
  }
  private splash(o: 0 | 1 | 2): void {
    this.phase = 'fall'; this.t = 0; this.stop = 2.5; this.lit(); const wet = o === 2 ? [0, 1] : [1 - o]; for (const i of [0, 1]) if (!wet.includes(i)) this.set(i, 'cheer'); if (o === 0) this.won++; if (o === 1) this.lost++; if (o !== 2 && this.round.side[o].steady === 6) this.full = this.full || o === 0;
    for (const i of wet) { const d = i ? 1 : -1, a = this.men[i], n = Math.min(17, this.who[i]); this.set(i, 'fall'); void a.tween({ x: d * (SPOT + 70), y: FIG - 190, angle: -d * 20 }, 0.5, 'in').then(() => { a.alpha = 0; this.ctx.audio.play('splash', { volume: 0.7 }); const x = d * (SPOT + 70), b = this.ctx.world.spawn({ x, y: -120, image: 'splash-0', size: { width: 280, height: 200 }, layer: LAYER.man + 1 }); [1, 2].forEach((f) => this.ctx.time.after(f * 0.13, () => b.setImage('splash-' + f))); this.ctx.time.after(0.46, () => { b.kill(); const h = this.ctx.world.spawn({ x, y: -196, image: 'wet-' + n, size: { width: 160, height: 120 }, layer: LAYER.log + 3 }); this.shown.push(h); void h.tween({ y: -128 }, 0.4, 'out'); }); const c = this.ctx.world.spawn({ x: x - d * 60, y: 120, image: 'hat-' + n, size: { width: 104, height: 76 }, layer: LAYER.man + 2 }); this.shown.push(c); void c.tween({ y: -164, angle: d * 14, x: x - d * 96 }, 1.4, 'in').then(() => this.ctx.audio.play('plop', { volume: 0.5 })); }); }
    this.notes.say(say(o === 2 ? T.both : o === 0 || this.mode.kind === 'two' ? T.dry : T.splash, this.lang), 1.8); this.ctx.time.after(0.7, () => this.hud());
  }
  private get beat(): number { return this.s.slow ? SLOW : BEAT; }
  update(dt: number, open: boolean): void {
    if (!open) return; const { input } = this.ctx; this.river.update(dt); this.notes.update(dt); if (this.phase === 'over') return; if (input.pressed('pause')) { this.on.pause(); return; }
    const two = this.mode.kind === 'two'; for (const f of input.pointers) if (f.pressed) for (const k of this.keys) if (Math.abs(f.x - (k.side ? 404 : -404)) < 78 && Math.abs(f.y - (128 - k.m * 122)) < 61) this.press(k.side as 0 | 1, k.m);
    (['up', 'mid', 'low'] as const).forEach((n, m) => { if (input.pressed(n + '1')) this.press(0, m as Move); if (input.pressed(n + '2')) this.press(two ? 1 : 0, m as Move); });
    this.mill += dt; if (this.mill > 0.6) this.mill = 0; this.t += dt; if (this.acting > 0) { this.acting -= dt; if (this.acting <= 0 && this.phase !== 'fall') this.stand(); } else if (this.phase === 'beat') for (const i of [0, 1]) if (this.round.side[i].steady === 1) this.set(i, this.mill > 0.3 ? 'mill-1' : 'mill-0');
    const les = this.mode.kind === 'lesson'; this.bar.scaleX = this.phase === 'beat' && !les ? Math.max(0, 1 - this.t / this.beat) : 0;
    if (this.phase === 'hop') { if (this.t >= this.stop) { if (les && this.lesson > 2) { this.phase = 'over'; this.words(''); this.on.end({ won: 1, lost: 0, last: [], full: false }); return; } this.stand(); this.ask(); if (!les) this.ctx.audio.play('tick', { volume: 0.4 }); } return; }
    if (this.phase === 'beat') { if (les) return; if (!this.ticked && this.t > this.beat / 2) { this.ticked = true; this.ctx.audio.play('tick', { volume: 0.3 }); } if (this.t > this.beat * 0.62) for (const a of this.shown) a.alpha = Math.max(0, 1 - (this.t / this.beat - 0.62) * 4); if (this.t >= this.beat) this.resolve(); return; }
    if (this.phase === 'fall' && this.t >= this.stop) { for (const a of this.shown) a.kill(); this.shown = []; if (this.won > 1 || this.lost > 1) { this.phase = 'over'; this.on.end({ won: this.won, lost: this.lost, last: this.past, full: this.full }); } else this.start(); }
  }
  /** Where the soles are. */
  static readonly feet = FEET;
}
export const keep = store;
