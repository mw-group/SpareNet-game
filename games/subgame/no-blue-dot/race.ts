// A race: the hill in front, the map in the hand, a compass that starts from the last thumb print and not from you.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pixels, type Pixels } from '../../../engine/api/pixels';
import { PARTS, cuts, pic } from './art';
import { INK, PAL } from './look';
import { MapView, type Mark } from './mapview';
import type { Run, Save, Thumb } from './save';
import { course, sheet, type Sheet } from './sheet';
import { langOf, say, sk, write, type Lang, type Line, type More } from './ui';
import { View, type Eye, type Stand } from './view';
import { MATES, T, WHAT } from './words';
import { G, dist, groundAt, hash, walk, walkTime, world, type P, type Thing, type Walker, type World } from './world';

const TAU = Math.PI * 2, turnTo = (a: number): number => Math.atan2(Math.sin(a), Math.cos(a)), deg = (r: number): number => (r * 180) / Math.PI;
export const clock = (s: number): string => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
export interface Mate { who: number; pts: P[]; at: number[] }
/** Where a fellow runner goes: often to other flags than yours. */
export function mates(w: World, set: number, seed: number): Mate[] {
  return [0, 1].map((n) => { const who = Math.floor(hash(seed, n, 5) * 3) * 2 + n, other = w.sets[(Math.max(0, set) + 1 + n) % 3], own = n === 1 && set === 0, pts: P[] = own ? w.ways.flatMap((q, i) => (hash(seed, i, 7) < 0.5 ? q.safe : q.short)) : [[0, 0] as P, ...other].flatMap((p, i, l) => (i ? Array.from({ length: 20 }, (_, k) => [l[i - 1][0] + ((p[0] - l[i - 1][0]) * k) / 20 + Math.sin(k * 0.5 + i) * 4, l[i - 1][1] + ((p[1] - l[i - 1][1]) * k) / 20 + Math.cos(k * 0.4) * 4] as P) : [])); const at = [0]; for (let i = 1; i < pts.length; i++) at.push(at[i - 1] + walkTime(w, [pts[i - 1], pts[i]]) * 1.12 + 0.02); return { who: who % 6, pts, at }; });
}
export const mateAt = (m: Mate, t: number): P | null => { if (t > m.at[m.at.length - 1]) return null; let i = 1; while (i < m.at.length - 1 && m.at[i] < t) i++; const k = Math.max(0, Math.min(1, (t - m.at[i - 1]) / Math.max(0.01, m.at[i] - m.at[i - 1]))); return [m.pts[i - 1][0] + (m.pts[i][0] - m.pts[i - 1][0]) * k, m.pts[i - 1][1] + (m.pts[i][1] - m.pts[i - 1][1]) * k]; };
export function stands(ctx: Ctx, w: World): Stand[] { const c = cuts(ctx), out: Stand[] = []; for (const t of w.things) if (t.real) for (const [n, dx, dy, s] of PARTS[t.kind] ?? [[t.kind, 0, 0, 1] as [string, number, number, number]]) out.push({ cut: c[n], x: t.x + dx, y: t.y + dy, size: s, flip: t.seed % 2 > 0 }); return out; }

export class Race {
  readonly w: World; readonly m: Walker; readonly map: MapView; private view: View; private lang: Lang; private low: Pixels[] = []; private lowAt = 1; private fine: Pixels | null = null; private still = 0; private seen: Eye | null = null; private ms = 12; private count = 0;
  private stand: Stand[]; private flags: Stand[]; private glint: Stand | null = null; private mate: Mate[]; private pitch = 0; private age = 0; private hud: Actor[] = []; private dial: Actor[] = []; private arrow: Actor; private north: Actor; private tNum: Actor; private tDist: Actor; private tStep: Actor; private note: Actor[] = []; private noteFor = 0; private card: Actor[] = []; private cardFor = 0;
  private up = false; private walkId = -1; private lookId = -1; private base: P = [0, 0]; private last: P = [0, 0]; private stick: Actor; private knob: Actor; private turning = 0; private zooming = 0; private side: Actor[] = []; private mapBtn: Actor; private snapFor = 0; private fitted = false; private since = 0; private crossed = false; private toldFar = false; private toldWrong = false; private toldStream = false; private idle = 0; private helpFor = 0; private foot = 0; private bellIn = 1; private loops: { play: { volume: number; stop(): void }; kind: string }[] = []; private near = 0; private edge: Actor[] = []; private stepErr = 1; private bare = false; over = false; private glow = 0; lesson = 0; private hand: Actor | null = null; private saveIn = 6; private touchUi: Actor[] = [];
  constructor(readonly ctx: Ctx, readonly k: Save, readonly r: Run, readonly to: { pause(): void; keep(): void; done(): void; talk?: () => void }) {
    const lang = this.lang = langOf(ctx), f = ctx.screen.full, W = f.width / 2; this.w = world(COURSE(r.hill)); this.view = new View(this.w, cuts(ctx)); this.m = { x: r.x, y: r.y, a: r.a, steps: r.steps, next: 12 }; this.stand = stands(ctx, this.w); this.stepErr = 0.9 + hash(r.hill, r.leg, 21) * 0.2;
    this.flags = r.flags.map((p) => ({ cut: cuts(ctx).flag, x: p[0] + 1, y: p[1] - 1.2, near: this.w.c.flag, glow: true })); this.mate = mates(this.w, r.set, r.seed); if (r.kind === 'race' && r.set === 0 && r.leg > 0) this.hide(r.leg - 1);
    const bare = r.hill === 0 && r.kind === 'race' && !k.best[0] && r.leg === 0; this.bare = bare; const paper = bare ? course(sheet(this.w, 2.4, r.flags[0]), r.flags.slice(0, 1)) : course(sheet(this.w), r.flags); this.map = new MapView(ctx, paper, 10, 6, 800, 610, 60, { x: this.thumb.x, y: this.thumb.y, zoom: 2.5, turn: r.turn }); this.map.setFlags(bare ? r.flags.slice(0, 1) : r.flags); this.map.onHold = (p) => this.press(p); this.map.lo = 1; this.map.visible = false;
    const T0 = (x: number, y: number, s: string, size: number, color: string, more: More = {}): Actor => { const a = write(ctx, x, y, s, size, color, 41, more); this.hud.push(a); return a; }, plate = (x: number, y: number, w: number, h: number): Actor => { const a = sk.panel({ x, y, width: w, height: h, style: 'note', layer: 40 }); this.hud.push(a); return a; };
    plate(-W + 122, 312, 212, 68); this.tNum = T0(-W + 34, 326, '', 26, INK, { align: 'left' }); this.count = -1; const nx = W < 740 ? -W + 101 : -W + 262, ny = W < 740 ? -124 : -278; plate(nx, ny, 170, 100); this.tDist = T0(nx, ny + 22, '', 32, '#2a68c8'); this.tStep = T0(nx, ny - 20, '', 25, INK);
    this.dial.push(ctx.world.spawn({ x: -W + 96, y: -262, image: pic(ctx, 'needle'), layer: 41 })); this.north = ctx.world.spawn({ x: -W + 96, y: -262, image: pic(ctx, 'north'), layer: 41.2 }); this.north.scaleX = 0.9; this.north.scaleY = 1.42; this.arrow = ctx.world.spawn({ x: -W + 96, y: -262, image: pic(ctx, 'arrow'), layer: 41.4 }); for (const a of [...this.dial]) a.scaleX = a.scaleY = 1.42; this.arrow.scaleX = this.arrow.scaleY = 0.8;
    if (r.blind) { this.arrow.visible = false; this.north.visible = false; for (const a of this.dial) a.visible = false; }
    this.mapBtn = sk.panel({ x: W - 92, y: -266, width: 144, height: 128, style: 'side', layer: 70 }); this.mapBtn.onTap(() => this.raise(!this.up)); const mi = ctx.world.spawn({ x: W - 92, y: -262, image: pic(ctx, 'icon.map'), layer: 71 }); mi.scaleX = mi.scaleY = 1.8; this.hud.push(this.mapBtn, mi);
    const pb = sk.panel({ x: W - 58, y: 310, width: 84, height: 72, style: 'side', layer: 70 }); pb.onTap(() => to.pause()); this.hud.push(pb, ctx.world.spawn({ x: W - 58, y: 310, image: pic(ctx, 'icon.pause'), layer: 71 }));
    ([['icon.left', 488, 176, () => { this.turning = 1; }], ['icon.right', 488, 66, () => { this.turning = -1; }], ['icon.plus', 488, -54, () => { this.zooming = 1; }], ['icon.minus', 488, -154, () => { this.zooming = -1; }]] as [string, number, number, () => void][]).forEach(([im, x, y]) => { const a = sk.panel({ x, y, width: 92, height: 88, style: 'side', layer: 70 }), i = ctx.world.spawn({ x, y, image: pic(ctx, im), layer: 71 }); i.scaleX = i.scaleY = 1.35; a.visible = i.visible = false; this.side.push(a, i); });
    this.stick = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'stick'), layer: 38 }); this.knob = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'knob'), layer: 39 }); this.stick.visible = this.knob.visible = false; this.resize(); this.marks(); this.line();
    for (const [kind, name] of [['wind', this.w.c.hour === 'night' ? 'crickets' : this.w.c.hour === 'rain' ? 'rain' : 'wind'], ['stream', 'stream'], ['pump', 'engine']] as [string, string][]) this.loops.push({ kind, play: ctx.audio.loop(name, { volume: kind === 'wind' ? 0.3 : 0 }) });
    this.lesson = r.hill === 0 && r.kind === 'race' && !k.best[0] && r.leg === 0 && r.steps < 2 ? 1 : 0; if (this.lesson) { this.raise(true); this.map.v.turn = 0; this.teach(); }
  }
  /** The print the arrow starts from. */
  get thumb(): Thumb { return this.r.thumbs[this.r.thumbs.length - 1]; }
  private get goal(): P { return this.r.flags[Math.min(this.r.leg, this.r.flags.length - 1)]; }
  private resize(): void { const f = this.ctx.screen.full; for (const cols of [360, 512, 680]) { const p = pixels(this.ctx, { x: 0, y: 0, width: f.width, height: f.height, cols: Math.round((cols * f.width) / 1280), rows: Math.round((cols * f.height) / 1280), layer: -50, smooth: true }); p.visible = false; this.low.push(p); } this.fine = pixels(this.ctx, { x: 0, y: 0, width: f.width, height: f.height, cols: Math.round((1000 * f.width) / 1280), rows: Math.round((1000 * f.height) / 1280), layer: -49, smooth: true }); this.fine.visible = false; }
  private marks(): void { const l: Mark[] = this.r.thumbs.slice(-4, -1).map((t) => ({ image: 'thumb', at: [t.x, t.y], size: 0.5, alpha: 0.4 })); l.push({ image: 'thumb', at: [this.thumb.x, this.thumb.y], size: 0.8 }); this.map.setMarks(l); }
  private line(): void { const { r, ctx, lang } = this, n = Math.min(r.leg + 1, r.flags.length); if (this.count !== n) { this.count = n; const old = this.tNum; this.tNum = write(ctx, -ctx.screen.full.width / 2 + 34, 326, say(T.flagN, lang, n, r.flags.length), 25, INK, 41, { align: 'left', room: 186 }); this.hud.push(this.tNum); old.kill(); } }
  private shownText = new Map<Actor, string>();
  private text(a: Actor, s: string): void { if (this.shownText.get(a) !== s) { this.shownText.set(a, s); a.setText(s); } }

  // ── Words on the hill ──
  say(l: Line | string, sec = 5, ...v: (string | number)[]): void { this.hush(); const s = typeof l === 'string' ? l : say(l, this.lang, ...v), y = 268, t = write(this.ctx, 0, y, s, 28, INK, 82, { wrap: 700 }), p = sk.panel({ x: 0, y, width: Math.min(760, t.width + 52), height: t.height + 30, style: 'note', layer: 81 }); this.note = [t, p]; this.noteFor = sec; }
  private hush(): void { for (const a of this.note) a.kill(); this.note = []; this.noteFor = 0; }
  /** A small card at the right edge: a sign and its name, or something found. */
  private show(name: string, line: string, image: string | null, sec = 4): void { this.unshow(); const { ctx } = this, x = ctx.screen.full.width / 2 - 190, t = write(ctx, x + (image ? 42 : 0), 122, line, 26, INK, 78, { wrap: image ? 210 : 290 }), h = Math.max(92, t.height + 36), p = sk.panel({ x, y: 122, width: 340, height: h, style: 'note', layer: 77 }); this.card = [t, p]; if (image) { const c = ctx.world.spawn({ x: x - 118, y: 122, image, layer: 78 }); this.card.push(c); } this.cardFor = sec; void name; }
  private unshow(): void { for (const a of this.card) a.kill(); this.card = []; }

  // ── The lesson on the first hill ──
  private teach(): void {
    const d = this.ctx.input.device, by = (t: Line, k: Line, p: Line): Line => (d === 'touch' ? t : d === 'pad' ? p : k); this.hand?.kill(); this.hand = null; const point = (x: number, y: number): void => { if (d === 'touch') { this.hand = this.ctx.world.spawn({ x: x + 22, y: y - 44, image: pic(this.ctx, 'hand'), layer: 90 }); } };
    if (this.lesson === 1) { this.say(by(T.tTurnT, T.tTurnK, T.tTurnP), 999); const off = turnTo(this.map.v.turn - this.want); point(488, off < 0 ? 176 : 66); } else if (this.lesson === 2) { this.say(T.tFits, 3); } else if (this.lesson === 3) { this.say(by(T.tDownT, T.tDownK, T.tDownP), 999); point(this.ctx.screen.full.width / 2 - 92, -266); } else if (this.lesson === 4) this.say(by(T.tRunT, T.tRunK, T.tRunP), 9);
  }
  private get want(): number { return this.m.a - Math.PI / 2; }

  raise(on: boolean): void { if (on === this.up || this.over) return; if (!on && this.lesson === 1) { this.ctx.audio.play('no', { volume: 0.4 }); return; } this.up = on; this.ctx.audio.play(on ? 'mapup' : 'mapdown', { volume: 0.5 }); this.map.visible = on; for (const a of this.side) a.visible = on; if (on) { const g = this.goal, th = this.thumb; this.map.v.x = (th.x + g[0]) / 2; this.map.v.y = (th.y + g[1]) / 2; this.map.v.zoom = Math.max(1.2, Math.min(3.2, 540 / (dist([th.x, th.y], g) + 45))); this.map.touch(); this.hush(); } else if (this.lesson === 2 || this.lesson === 3) { this.lesson = 4; this.teach(); } this.fitted = false; }
  /** "I think I am here." */
  press(p: P): void {
    const { r, m, ctx } = this; if (this.lesson && this.lesson < 4) return; let q = p; const t = this.nearest(p, 7); if (t) q = [t.x, t.y]; r.thumbs.push({ x: q[0], y: q[1], tx: m.x, ty: m.y, t: r.t, leg: r.leg, at: r.track.length }); this.k.prints++; this.since = m.steps; this.stepErr = 0.9 + ctx.random.next() * 0.2; this.toldFar = this.toldWrong = this.toldStream = false; this.crossed = false; ctx.audio.play('thumb', { volume: 0.7 }); this.marks(); const s = ctx.world.spawn({ x: this.map.x, y: this.map.y, image: pic(ctx, 'ring'), layer: 64 }); const [sx, sy] = this.spotOf(q); s.x = sx; s.y = sy; void s.tween({ scaleX: 1.7, scaleY: 1.7, alpha: 0 }, 0.5).then(() => s.kill()); this.say(T.thumb, 1.6); if (!this.k.thumbed) { this.k.thumbed = true; ctx.time.after(1.7, () => { if (!this.over) this.say(T.tGood, 4); }); } this.to.keep();
  }
  private spotOf(p: P): P { const c = Math.cos(this.map.v.turn), s = Math.sin(this.map.v.turn), x = (p[0] - this.map.v.x) * this.map.v.zoom, y = (p[1] - this.map.v.y) * this.map.v.zoom; return [this.map.x + x * c + y * s, this.map.y + y * c - x * s]; }
  private nearest(p: P, r: number, real = false): Thing | null { let best: Thing | null = null, d = r; for (const t of this.w.things) { if (real ? !t.real : !t.map) continue; const q = Math.hypot(t.x - p[0], t.y - p[1]); if (q < d) { d = q; best = t; } } return best; }
  private hide(leg: number): void { const n = this.first + leg; if (this.k.finds.includes(n)) return; const p = this.r.flags[leg]; for (let i = 0; i < 20; i++) { const a = hash(n, i, 3) * TAU, d = 12 + hash(n, i, 4) * 5, x = p[0] + Math.cos(a) * d, y = p[1] + Math.sin(a) * d, g = groundAt(this.w, x, y); if (g === G.grass || g === G.wood) { this.glint = { cut: cuts(this.ctx).glint, x, y, up: 0.3, near: 20, glow: true }; return; } } }
  /** Number of the first flag of this hill among all of them. */
  private get first(): number { let n = 0; for (let i = 0; i < this.r.hill; i++) n += COURSE(i).legs.length; return n; }

  private punch(): void {
    const { r, ctx, k } = this, p = this.goal; ctx.audio.play('punch', { volume: 0.9 }); r.track.push([Math.round(this.m.x * 10) / 10, Math.round(this.m.y * 10) / 10, r.t]); r.leg++; r.thumbs.push({ x: p[0], y: p[1], tx: p[0], ty: p[1], t: r.t, leg: r.leg, at: r.track.length, auto: true }); this.since = this.m.steps; this.toldFar = this.toldWrong = this.toldStream = false; this.crossed = false; this.glint = null; ctx.platform.event('flag', { hill: r.hill, flag: r.leg });
    if (r.leg >= r.flags.length) { this.over = true; if (this.up) { this.up = false; this.map.visible = false; for (const a of this.side) a.visible = false; } this.say(T.home, 9); ctx.audio.play('home', { volume: 0.7 }); this.to.keep(); ctx.time.after(1.9, () => this.to.done()); return; }
    if (this.bare) { this.bare = false; this.map.sheet = course(sheet(this.w), r.flags); this.map.setFlags(r.flags); this.map.touch(); }
    this.marks(); this.line(); this.lesson = this.lesson ? 0 : this.lesson; this.hand?.kill(); this.hand = null; if (r.kind === 'race' && r.set === 0) this.hide(r.leg - 1); this.say(say(T.punch, this.lang) + (this.glint ? '　' + say(T.look, this.lang) : ''), 3.4); if (r.hill === 0 && r.leg === 1 && !k.thumbed && !r.blind) ctx.time.after(3.6, () => { if (!this.over) this.say(T.tArrow, 6); }); this.to.keep();
  }

  update(dt: number): void {
    const { ctx, m, r, w } = this, { input } = ctx, touch = input.device === 'touch', f = ctx.screen.full; this.age += dt; if (this.over) { this.tickNotes(dt); return; } r.t += this.lesson && this.lesson < 4 ? 0 : dt; const mv = input.stick('move'), lk = input.stick('look'); let fwd = mv.y, left = -mv.x, turn = 0, pitch = 0; this.turning = this.zooming = 0;
    // Fingers: the left part walks, the rest looks; on the map they belong to the map.
    for (const p of input.pointers) {
      if (p.pressed) { const b = this.up ? this.side.findIndex((a, i) => i % 2 === 0 && Math.abs(p.x - a.x) < 50 && Math.abs(p.y - a.y) < 48) : -1; if (b >= 0 || this.map.has(p.x, p.y) || (Math.abs(p.x - this.mapBtn.x) < 80 && Math.abs(p.y - this.mapBtn.y) < 72) || (p.x > f.width / 2 - 110 && p.y > 265)) { if (b >= 0) this.held = p.id; continue; } if (touch && p.x < -f.width * 0.1 && this.walkId < 0) { this.walkId = p.id; this.base = [p.x, p.y]; } else if (this.lookId < 0) { this.lookId = p.id; this.last = [p.x, p.y]; } }
      if (p.id === this.held && p.down) { const b = this.side.findIndex((a, i) => i % 2 === 0 && Math.abs(p.x - a.x) < 62 && Math.abs(p.y - a.y) < 56) / 2; if (b === 0) this.turning = 1; else if (b === 1) this.turning = -1; else if (b === 2) this.zooming = 1; else if (b === 3) this.zooming = -1; }
      if (p.id === this.walkId) { const dx = p.x - this.base[0], dy = p.y - this.base[1], l = Math.hypot(dx, dy), q = Math.min(1, l / 62); if (l > 8) { left = (-dx / l) * q; fwd = (dy / l) * q; } this.stick.visible = this.knob.visible = true; this.stick.x = this.base[0]; this.stick.y = this.base[1]; this.knob.x = this.base[0] + (l ? dx / l : 0) * Math.min(l, 62); this.knob.y = this.base[1] + (l ? dy / l : 0) * Math.min(l, 62); }
      if (p.id === this.lookId) { turn -= (p.x - this.last[0]) * 0.0042; pitch += (p.y - this.last[1]) * 0.0007; this.last = [p.x, p.y]; }
    }
    const down = (id: number): boolean => input.pointers.some((p) => p.id === id && p.down); if (this.walkId >= 0 && !down(this.walkId)) { this.walkId = -1; this.stick.visible = this.knob.visible = false; } if (this.lookId >= 0 && !down(this.lookId)) this.lookId = -1; if (this.held >= 0 && !down(this.held)) this.held = -1;
    if (input.pressed('map')) this.raise(!this.up); if (this.over) return; if (input.down('turnl')) this.turning = 1; if (input.down('turnr')) this.turning = -1;
    if (this.up) {
      this.map.aiming = input.device === 'pad' || Math.hypot(lk.x, lk.y) > 0.2 || (this.map.aiming && !touch && this.lookId < 0); if (Math.hypot(lk.x, lk.y) > 0.15) this.map.pan(-lk.x * dt * 420, -lk.y * dt * 420); if (input.pressed('ok') && !(this.lesson && this.lesson < 4)) { this.map.aiming = true; this.press(this.map.centre()); } if (input.pressed('bigger')) this.map.zoomBy(1.25); if (input.pressed('smaller')) this.map.zoomBy(0.8); if (this.zooming) this.map.zoomBy(1 + this.zooming * dt * 1.3); if (this.turning) this.map.turnBy(-this.turning * dt * 1.5);
      const off = turnTo(this.map.v.turn - this.want), fit = Math.abs(off) < 0.17; if (fit && !this.turning && Math.abs(off) > 0.004) this.map.turnBy(-off * Math.min(1, dt * 7)); this.map.fits = fit; if (fit && !this.fitted) { ctx.audio.play('fits', { volume: 0.5 }); if (this.lesson === 1 && !this.turning) { this.lesson = 2; this.teach(); ctx.time.after(3, () => { if (this.lesson === 2) { this.lesson = 3; this.teach(); } }); } } if (fit || Math.abs(off) > 0.25) this.fitted = fit && !(this.lesson === 1 && this.turning !== 0); if (this.lesson === 1) { this.fitted = false; if (this.hand) this.hand.y = (off > 0 ? 66 : 176) - 44 + Math.sin(this.age * 5) * 7; if (fit) { const q = this.map.v.turn; void q; } } this.map.update(dt);
      r.turn = this.map.v.turn;
    } else { turn -= lk.x * dt * 1.9; pitch += lk.y * dt * 0.35; }
    if (this.k.snap) { this.snapSum += turn; this.snapFor -= dt; turn = 0; pitch = 0; this.pitch = 0; if (Math.abs(this.snapSum) > 0.24 && this.snapFor <= 0) { turn = (Math.sign(this.snapSum) * Math.PI) / 6; this.snapSum = 0; this.snapFor = 0.32; } } m.a = turnTo(m.a + turn); this.pitch = Math.max(-0.16, Math.min(0.2, this.pitch + pitch));
    // Legs.
    if (this.lesson && this.lesson < 4) fwd = left = 0; const pace = this.up ? 0.42 : 1, was = m.steps, before = m.a, went = walk(w, m, fwd * pace, left * pace, dt, this.k.lv, () => ctx.random.next()); this.nudge += m.a - before; m.a = before; const give = this.nudge * Math.min(1, dt * 5); m.a += give; this.nudge -= give;
    r.x = m.x; r.y = m.y; r.a = m.a; r.steps = m.steps; this.k.dist += went; const lt = r.track[r.track.length - 1]; if (!lt || Math.hypot(lt[0] - m.x, lt[1] - m.y) > 2.6) r.track.push([Math.round(m.x * 10) / 10, Math.round(m.y * 10) / 10, Math.round(r.t * 10) / 10]);
    if (Math.floor(m.steps / 1.45) !== Math.floor(was / 1.45)) { const g = groundAt(w, m.x, m.y); this.foot ^= 1; ctx.audio.play(g === G.road || g === G.path ? 'step.path' : g === G.board || g === G.rail ? 'step.wood' : g === G.marsh || g === G.stream ? 'step.wet' : g === G.grass ? 'step.grass' : 'step.wood2', { volume: this.up ? 0.2 : 0.38, rate: 0.94 + this.foot * 0.1 }); if (g === G.stream) this.crossed = true; }
    if (went < 0.002) this.idle += dt; else { this.idle = 0; if (this.lesson === 4 && m.steps > 40) this.lesson = 5; }
    const g = this.goal; if (Math.hypot(m.x - g[0], m.y - g[1]) < 3.1) { this.punch(); if (this.over) return; } if (this.glint && Math.hypot(m.x - this.glint.x, m.y - this.glint.y) < 2.6) { const n = this.first + r.leg - 1; this.k.finds.push(n); ctx.audio.play('find', { volume: 0.7 }); this.show('find', say(COURSE(r.hill).legs[r.leg - 1].find, this.lang), null, 5); this.glint = null; this.to.keep(); }
    this.near -= dt; if (this.near <= 0) { this.near = 0.3; this.notice(); } this.helpFor -= dt; if (this.idle > 5 && this.helpFor <= 0 && !this.up && !this.lesson) { this.helpFor = 40; this.idle = 0; const b = r.flags[r.flags.length - 1]; this.say(T.bellAt, 6, say(this.where(b), this.lang)); ctx.audio.play('bell', { volume: 0.3 }); }
    this.compass(); this.sounds(dt); this.tickNotes(dt); this.paint(dt); this.saveIn -= dt; if (this.saveIn <= 0) { this.saveIn = 6; this.to.keep(); }
  }
  private held = -1; private snapSum = 0; private nudge = 0;
  private tickNotes(dt: number): void { if (this.noteFor > 0 && (this.noteFor -= dt) <= 0) this.hush(); if (this.cardFor > 0 && (this.cardFor -= dt) <= 0) this.unshow(); }
  private where(p: P): Line { const a = turnTo(Math.atan2(p[1] - this.m.y, p[0] - this.m.x) - this.m.a); return Math.abs(a) < 0.7 ? T.ahead : Math.abs(a) > 2.4 ? T.behind : a > 0 ? T.left : T.right; }

  /** What one could notice here: a new map sign beside its thing, or that something does not add up. */
  private notice(): void {
    const { m, r, k, ctx, lang } = this, t = this.nearest([m.x, m.y], 9, true); if (t && t.map && t.kind !== 'start' && WHAT[t.kind] && !k.seen.includes(t.kind) && this.lesson === 0 && !this.up) { k.seen.push(t.kind); this.show(t.kind, say(WHAT[t.kind], lang), ['geese', 'corner', 'fencecorner', 'gap', 'bank', 'bend', 'wallcross', 'wallend'].includes(t.kind) ? null : signPic(ctx, t.kind), 4.5); ctx.audio.play('page', { volume: 0.3 }); if (!k.thumbed && r.leg > 0 && !this.note.length) { const d = ctx.input.device; this.say(d === 'touch' ? T.tThumbT : d === 'pad' ? T.tThumbP : T.tThumbK, 7); } }
    const th = this.thumb, walked = m.steps - this.since, need = dist([th.x, th.y], this.goal), off = Math.hypot(th.x - th.tx, th.y - th.ty); if (this.note.length || this.lesson) return;
    if (!this.toldWrong && off > 40 && walked > 70) { this.toldWrong = true; this.say(T.wrong, 6); } else if (!this.toldStream && !this.crossed && this.w.edges.some((e) => e.kind === 'stream' && e.map && e.pts.some((p, i) => { if (!i) return false; const s = cross([th.x, th.y], this.goal, e.pts[i - 1], p); return s >= 0 && walked > s * need + 45; }))) { this.toldStream = true; this.say(T.stream, 6); } else if (!this.toldFar && walked > need * 1.3 + 35) { this.toldFar = true; this.say(ctx.random.chance(0.5) ? T.far : T.lost, 6); }
  }
  private compass(): void { const { m, r, lang } = this, th = this.thumb, b = Math.atan2(this.goal[1] - th.y, this.goal[0] - th.x); this.north.angle = deg(Math.PI / 2 - m.a); this.arrow.angle = deg(b - m.a); this.text(this.tDist, say(T.m, lang, Math.round(dist([th.x, th.y], this.goal) / 5) * 5)); this.text(this.tStep, say(T.steps, lang, Math.round((m.steps - this.since) * this.stepErr))); if (Math.floor(r.t) !== this.sec) { this.sec = Math.floor(r.t); if (!this.tClock) { this.tClock = write(this.ctx, -this.ctx.screen.full.width / 2 + 34, 298, '0:00 / 00:00', 23, PAL.soft, 41, { align: 'left' }); } this.text(this.tClock, `${clock(r.t)} / ${clock(r.par)}`); } }
  private sec = -1; private tClock: Actor | null = null;
  private sounds(dt: number): void {
    const { m, ctx, w, r } = this, bell = r.flags[r.flags.length - 1], db = Math.hypot(bell[0] - m.x, bell[1] - m.y); this.bellIn -= dt; if (this.bellIn <= 0) { this.bellIn = 2.6; if (db < 170) ctx.audio.play('bell', { volume: 0.5 * (1 - db / 175) ** 1.6 }); const gs = w.things.find((t) => t.kind === 'geese'); if (gs) { const d = Math.hypot(gs.x - m.x, gs.y - m.y); if (d < 70 && ctx.random.chance(0.45)) ctx.audio.play('goose', { volume: 0.4 * (1 - d / 75) }); } if (w.c.hour !== 'night' && ctx.random.chance(0.22)) ctx.audio.play('bird', { volume: 0.18, rate: ctx.random.range(0.9, 1.15) }); }
    this.slowS -= dt; if (this.slowS > 0) return; this.slowS = 0.25; let ds = 1e9, sp: P = [0, 0]; for (const e of w.edges) if (e.kind === 'stream') for (const p of e.pts) { const d = Math.hypot(p[0] - m.x, p[1] - m.y); if (d < ds) { ds = d; sp = p; } } const pu = w.things.find((t) => t.kind === 'pump'), dp = pu ? Math.hypot(pu.x - m.x, pu.y - m.y) : 1e9; for (const l of this.loops) { if (l.kind === 'stream') l.play.volume = ds < 45 ? 0.5 * (1 - ds / 45) ** 1.5 : 0; if (l.kind === 'pump') l.play.volume = dp < 130 ? 0.45 * (1 - dp / 130) ** 1.5 : 0; }
    for (const a of this.edge) a.kill(); this.edge = []; if (!this.k.ears || this.up) return; const W = ctx.screen.full.width / 2, put = (l: Line, p: P): void => { const at = this.where(p), x = at === T.left ? -W + 100 : at === T.right ? W - 100 : 0, y = at === T.behind ? -190 : at === T.ahead ? 200 : 30 - this.edge.length * 24, t = write(ctx, x, y, say(l, this.lang), 26, INK, 43); this.edge.push(t, sk.panel({ x, y, width: t.width + 34, height: 46, style: 'note', layer: 42 })); }; if (ds < 45) put(T.water, sp); if (db < 170) put(T.bell, bell); if (pu && dp < 130) put(T.engine, [pu.x, pu.y]);
  }
  private slowS = 0;
  /** Paints what is in front: quickly while moving, once more finely when standing still. */
  private paint(dt: number): void {
    const { m, view, r } = this, eye: Eye = { x: m.x, y: m.y, a: m.a, pitch: this.pitch }, s = this.seen, moved = !s || Math.abs(s.x - eye.x) + Math.abs(s.y - eye.y) > 0.01 || Math.abs(turnTo(s.a - eye.a)) > 0.0006 || Math.abs(s.pitch - eye.pitch) > 0.0006; this.still = moved ? 0 : this.still + dt; const all = [...this.stand, ...this.flags.slice(r.leg, r.leg + 1)]; if (this.glint) all.push(this.glint); let live = false;
    this.mate.forEach((q) => { const p = mateAt(q, r.t); if (!p) return; const d = Math.hypot(p[0] - m.x, p[1] - m.y); if (d < 6 || d > (this.w.c.flag < 20 ? 24 : 150)) return; live = live || Math.abs(turnTo(Math.atan2(p[1] - m.y, p[0] - m.x) - m.a)) < 0.7; all.push({ cut: cuts(this.ctx)[`mate.${q.who}.${Math.floor(r.t * 3.2) % 2}`], x: p[0], y: p[1], near: 150 }); });
    if (moved || (live && this.still > 0.12)) { if (live && !moved) this.still = 0; const p = this.low[this.lowAt], t = performance.now(); view.render(p.data, p.cols, p.rows, eye, all, 0); p.paint(); this.ms += (performance.now() - t - this.ms) * 0.08; if (!p.visible || this.fine?.visible) { this.low.forEach((q) => { q.visible = q === p; }); if (this.fine) this.fine.visible = false; } this.seen = eye; this.fresh++; if (this.fresh > 50) { if (this.ms > 20 && this.lowAt > 0) { this.lowAt--; this.fresh = 0; } else if (this.ms < 6.5 && this.lowAt < 2) { this.lowAt++; this.fresh = 0; this.ms = 12; } } }
    else if (this.still > 0.3 && this.fine && !this.fine.visible && this.ms < 24) { view.render(this.fine.data, this.fine.cols, this.fine.rows, eye, all, 0); this.fine.paint(); this.fine.visible = true; }
  }
  private fresh = 0;
  kill(): void { for (const l of this.loops) l.play.stop(); this.hush(); this.unshow(); this.map.kill(); void this.touchUi; void this.glow; void MATES; }
}
/** Where on a..b (0 to 1) the line c..d crosses it, or -1. */
export function cross(a: P, b: P, c: P, d: P): number { const rx = b[0] - a[0], ry = b[1] - a[1], sx = d[0] - c[0], sy = d[1] - c[1], k = rx * sy - ry * sx; if (Math.abs(k) < 1e-9) return -1; const t = ((c[0] - a[0]) * sy - (c[1] - a[1]) * sx) / k, u = ((c[0] - a[0]) * ry - (c[1] - a[1]) * rx) / k; return t >= 0 && t <= 1 && u >= 0 && u <= 1 ? t : -1; }

import { paint } from '../../../engine/api/paint';
import { COURSES, type Course } from './courses';
import { sign } from './sheet';
const COURSE = (i: number): Course => COURSES[i];
const signed = new Set<string>();
/** A map sign as a picture, for cards and the page of signs. */
export function signPic(ctx: Ctx, kind: string): string { const id = 'sign.' + kind; if (!signed.has(id)) { const q = sign(kind, 4); paint(ctx).write(id, { width: q.w, height: q.w, data: q.d }, { width: 78, height: 78 }); signed.add(id); } return id; }
export type { Sheet };
