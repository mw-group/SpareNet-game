// The Last Night of Tallow Hollow, what is seen of the rules: doors, things that lie about, the dead, hot wax, the gun
// in the hand and the particles. It only looks at the state and never changes it.

import type { Ctx } from '../../../engine/api/core';
import type { ParticleDef } from '../../../engine/api/fx';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import * as E from './effects';
import { Figure3D, Friend3D } from './figures';
import type { Screen } from './kit';
import { buildModels, MUZZLE } from './models';
import { buildPlace, MOODS, type Place } from './place';
import { byHand, EYE, FOES, GUNS, mid, ORDER, type Area, type Event, type Gun, type World } from './rules';
import { Sight } from './sight';
import { gunOf, type Mate } from './together';

const RAD = Math.PI / 180;
/** Where the flame sits on a thing that can be lit. */
const FLAMES: Record<string, [y: number, size: number]> = { candle: [1.16, 1.5], seal: [1.36, 2.4], great: [2.5, 3.4] };
/** What flies off when a shot lands on it; everything else is stone. */
const WOOD = /^(crate|barrel|counter|bench|table|shelf|pew|cart|tree|cabin|bed|door-wood)$/, IRON = /^(boiler|press|stove|lamppost|lantern|bell|vat|door-iron|door-gate)$/, WAXEN = /^(candles?|great|door-wax)$/;
const HAND = { x: 0.2, y: -0.2, z: 0.44 };

export class View {
  readonly stage: Stage3D;
  private s: Screen;
  private world: World;
  private figures: Figure3D[];
  private doors: { hinge: Thing; leaf: Thing; side: number; wax: boolean; turn: number }[];
  private items: { thing: Thing; halo: Thing | null; flames: Thing[]; lies: boolean; what: string }[] = [];
  private balls: { ball: Thing; ring: Thing }[] = [];
  private hand: Thing;
  private guns = {} as Record<Gun, { root: Thing; muzzle: Thing }>;
  private beam: Thing;
  private glow: Thing;
  private kick = 0;
  private flash = 0;
  private lower = 1;
  private shown: Gun | null = null;
  private jab = 0;
  private walked = 0;
  private lastX: number;
  private lastZ: number;
  private melting = 0;
  private place: Place;
  private sight: Sight;
  /** Lanterns that were hit: how far they swing, dying away. */
  private swings = new Map<number, { t: number; most: number; dir: number }>();
  /** Holes and cracks, the oldest makes room. */
  private marks: Thing[] = [];
  private mark = 0;
  /** Cases and boards that fly, lie a while and go. */
  private bits: { thing: Thing; vx: number; vy: number; vz: number; turn: number; low: number; t: number }[] = [];
  private bit = 0;
  private spent = 0;
  private friend: Friend3D | null = null;
  private mate: Mate | null = null;
  private shots = 0;
  /** With two players: how low the eye is after a fall, 0 to 1. */
  private low = 0;

  constructor(ctx: Ctx, s: Screen, area: Area, world: World) {
    this.s = s; this.world = world;
    const mood = MOODS[area.id];
    const stage = (this.stage = stage3d(ctx, { sky: mood.sky, tint: mood.tint, fog: mood.fog, light: { dir: [-0.45, -0.8, 0.5], sun: 0.26, ambient: mood.ambient } }));
    stage.view.fov = 72;
    buildModels(stage);
    for (const [name, high, wide] of [['window-lit', 1.9, 1.24], ['window-dark', 1.9, 1.24], ['window-church', 2.5, 1], ['poster-candle', 1.3, 0.98]] as const) stage.card(name, { image: name, height: high, width: wide, paint: 'cut' });
    stage.card('flame', { image: 'flame', height: 0.24, paint: 'clear' });
    stage.card('halo', { image: 'glow', height: 0.7, width: 0.7, origin: 'middle', paint: 'glow', color: '#ffb45a' });
    stage.card('halo-cold', { image: 'glow', height: 0.7, width: 0.7, origin: 'middle', paint: 'glow', color: '#7fdcff' });
    this.place = buildPlace(stage, area);
    this.sight = new Sight(area, mood.fog.far + 2);
    for (let i = 0; i < 28; i++) this.marks.push(stage.add('hole', { visible: false }));
    for (let i = 0; i < 26; i++) this.bits.push({ thing: stage.add('case-pistol', { visible: false }), vx: 0, vy: 0, vz: 0, turn: 0, low: 0, t: 0 });

    this.doors = area.doors.map((d) => {
      // Two doors side by side open away from each other.
      const twin = area.doors.some((o) => (d.along ? o.x === d.x - 1 && o.z === d.z : o.z === d.z - 1 && o.x === d.x)), side = twin ? -1 : 1;
      const hinge = stage.add(null, { x: mid(d.x) - (d.along ? side : 0), z: mid(d.z) + (d.along ? 0 : side), ry: d.along ? 0 : 90 });
      return { hinge: hinge, leaf: stage.add('door-' + d.look, { parent: hinge, x: side, ry: side < 0 ? 180 : 0 }), side: side, wax: d.look === 'wax', turn: d.along ? 0 : 90 };
    });

    area.items.forEach((it, i) => {
      const kind = it.what.startsWith('note') ? 'note' : it.what.startsWith('valve') ? 'valve' : it.what.startsWith('seal') ? 'seal' : it.what.startsWith('key') ? 'key' : it.what;
      const thing = stage.add('item-' + kind, { x: mid(it.x), z: mid(it.z), scale: byHand(it.what) ? 1 : 1.25 }), f = FLAMES[kind];
      const flames = f ? [stage.add('flame', { face: 'upright', x: mid(it.x), y: f[0], z: mid(it.z), scale: f[1], visible: false }), stage.add('halo', { face: 'viewer', x: mid(it.x), y: f[0] + 0.1, z: mid(it.z), scale: f[1] * 1.6, visible: false })] : [];
      const halo = f ? null : stage.add(it.what === 'ammo-arc' || it.what === 'gun-arc' ? 'halo-cold' : 'halo', { face: 'viewer', x: mid(it.x), y: kind === 'note' ? 0.62 : kind === 'valve' ? 1.2 : 0.4, z: mid(it.z), scale: 2 });
      this.items[i] = { thing: thing, halo: halo, flames: flames, lies: !byHand(it.what), what: it.what };
    });
    this.figures = world.s.foes.map((f) => new Figure3D(stage, f));
    for (let i = 0; i < 6; i++) this.balls.push({ ball: stage.add('ball', { visible: false }), ring: stage.add('ring', { visible: false, y: 0.06 }) });

    this.hand = stage.add(null, { held: true, ...HAND });
    for (const g of ORDER) {
      const root = stage.add('hold-' + g, { parent: this.hand, visible: false, ry: -3, ...(g === 'arc' ? { scale: 0.7, y: -0.05 } : {}) }), [x, y, z] = MUZZLE[g];
      this.guns[g] = { root: root, muzzle: stage.add(g === 'arc' ? 'halo-cold' : 'halo', { face: 'viewer', parent: root, x: x, y: y, z: z + 0.05, visible: false }) };
    }
    this.beam = stage.add('beam', { held: true, visible: false });
    this.glow = stage.add('halo-cold', { face: 'viewer', visible: false });
    this.lastX = world.s.player.x; this.lastZ = world.s.player.z;
  }

  /** The friend is in the picture too. */
  company(mate: Mate): void { this.mate = mate; this.shots = mate.shots; this.friend = new Friend3D(this.stage, mate, MUZZLE); }
  /** The state was put back to an earlier one. */
  renew(): void {
    for (const f of this.figures) f.renew();
    for (const it of this.items) if (it.what.startsWith('valve')) it.thing.ry = 0;
    for (const m of this.marks) m.visible = false;
    this.lastX = this.world.s.player.x; this.lastZ = this.world.s.player.z;
  }

  /** Particles where something happens in the stage, smaller far away. */
  private spark(effect: ParticleDef[], x: number, y: number, z: number): void {
    const p = this.world.s.player, at = this.stage.toScreen(x, y, z), d = Math.hypot(x - p.x, y - EYE, z - p.z);
    if (at && d < 45) this.s.fx.burst(effect, at.x, at.y, { scale: Math.min(2.2, Math.max(0.16, 4 / d)) });
  }

  /** A loose piece starts to fly. */
  private toss(model: string, x: number, y: number, z: number, vx: number, vy: number, vz: number, ry: number, turn: number, low: number, stay: number): void {
    const b = this.bits[this.bit++ % this.bits.length];
    b.thing.visible = true; b.thing.model(model); b.thing.scale(1);
    Object.assign(b.thing, { x: x, y: y, z: z, rx: 0, ry: ry, rz: model === 'board' ? 0 : 90 });
    Object.assign(b, { vx: vx, vy: vy, vz: vz, turn: turn, low: low, t: stay });
  }
  /** Where the hand is in the place: so far to the right, up and ahead of the eye. */
  private fromEye(right: number, up: number, ahead: number): [number, number, number] {
    const p = this.world.s.player, [dx, dy, dz] = this.world.aim(), c = Math.cos(p.yaw * RAD), s = Math.sin(p.yaw * RAD), l = Math.hypot(dx, dz) || 1;
    return [p.x + dx * ahead + c * right - (dx / l) * dy * up, EYE + dy * ahead + l * up, p.z + dz * ahead - s * right - (dz / l) * dy * up];
  }
  private fired(gun: Gun): void {
    const m = MUZZLE[gun], at = this.stage.toScreen(...this.fromEye(HAND.x - 0.02, HAND.y + m[1] + 0.02, HAND.z + m[2]));
    if (at) { this.s.fx.burst(E.fire, at.x, at.y, { scale: gun === 'coach' ? 1.5 : 0.9 }); this.s.fx.burst(gun === 'coach' ? E.barrels : E.barrel, at.x, at.y); }
    if (gun === 'pistol') this.eject('case-pistol', 1);
    else this.spent++;
  }
  /** Empty cases jump out to the right. */
  private eject(model: string, n: number): void {
    const p = this.world.s.player, c = Math.cos(p.yaw * RAD), s = Math.sin(p.yaw * RAD);
    for (let i = 0; i < n; i++) {
      const [x, y, z] = this.fromEye(HAND.x + 0.03, HAND.y + 0.09, HAND.z + 0.12 - i * 0.03), out = 1.1 + i * 0.25, back = -0.25;
      this.toss(model, x, y, z, c * out + s * back, 1.5 + i * 0.2, -s * out + c * back, p.yaw + i * 40, 420, 0.016, 7);
    }
  }
  /** A shot into the place: what flies off depends on what was hit. */
  private struck(e: Extract<Event, { t: 'wall' }>): void {
    const x = e.x + e.nx * 0.05, z = e.z + e.nz * 0.05, pane = e.what === 'wall' ? this.place.windows.find((w) => w.nx === e.nx && w.nz === e.nz && Math.abs(e.nx ? e.x - w.x : e.z - w.z) < 0.2 && Math.abs(e.nx ? e.z - w.z : e.x - w.x) < w.half && e.y > w.y + 0.1 && e.y < w.y + w.high) : undefined;
    this.spark(pane ? E.glass : WOOD.test(e.what) ? E.wood : IRON.test(e.what) ? E.iron : WAXEN.test(e.what) ? E.chips : E.wall, x, e.y, z);
    if (e.what === 'wall' && e.y > 0.3 && (e.nx || e.nz)) {
      const m = this.marks[this.mark++ % this.marks.length], out = pane ? 0.085 : 0.012;
      m.visible = true; m.model(pane ? 'cracks' : 'hole');
      Object.assign(m, { x: e.x + e.nx * out, y: e.y, z: e.z + e.nz * out, ry: e.nx ? e.nx * 90 : e.nz < 0 ? 180 : 0, rz: pane ? (this.mark * 67) % 360 : 0 });
    }
    const hung = this.place.hung.get(e.prop);
    if (hung) { const old = this.swings.get(e.prop), yaw = this.world.s.player.yaw; hung.ry = yaw; this.swings.set(e.prop, { t: 0, most: e.what === 'bell' ? 2.5 : Math.min(16, (old ? old.most * Math.exp(-old.t * 0.7) : 0) + 11), dir: -1 }); }
  }
  private broke(e: Extract<Event, { t: 'broke' }>): void {
    if (e.what !== 'crate') return;
    this.spark(E.planks, e.x, 0.6, e.z);
    for (let i = 0; i < 7; i++) { const a = i * 0.9 + e.prop; this.toss('board', e.x + Math.sin(a) * 0.4, 0.35 + (i % 3) * 0.3, e.z + Math.cos(a) * 0.4, Math.sin(a) * 1.5, 1.6 + (i % 3) * 0.5, Math.cos(a) * 1.5, i * 50, 110, 0.03, 6); }
  }

  on(e: Event): void {
    const foe = 'foe' in e ? this.world.s.foes[e.foe] : null, tall = foe ? FOES[foe.kind].height : 0;
    if (e.t === 'shot') { this.kick = 1; this.flash = 1; this.fired(e.gun); }
    else if (e.t === 'strike') this.jab = 1;
    else if (e.t === 'swap') this.lower = 1;
    else if (e.t === 'reload') { if (e.gun === 'coach' && this.spent) this.eject('case-coach', Math.min(4, this.spent)); this.spent = 0; }
    else if (e.t === 'wall') this.struck(e);
    else if (e.t === 'broke') this.broke(e);
    else if (e.t === 'hit') { this.spark(e.wax ? E.clink : e.head ? E.snuffed : E.chips, e.x, e.y, e.z); this.figures[e.foe].jolt(this.world.s.player); }
    else if (e.t === 'sore') { this.spark(E.chips, foe!.x, tall * 0.7, foe!.z); if (this.mate) this.figures[e.foe].jolt(this.mate); }
    else if (e.t === 'crack') this.spark(E.crack, foe!.x, tall * 0.65, foe!.z);
    else if (e.t === 'dead') this.spark(E.rest, foe!.x, tall * 0.7, foe!.z);
    else if (e.t === 'burst') this.spark(E.burst, e.x, 1.2, e.z);
    else if (e.t === 'splash') this.spark(E.splash, e.x, 0.15, e.z);
    else if (e.t === 'take' || e.t === 'candle' || e.t === 'flag') {
      const it = e.item >= 0 ? this.world.area.items[e.item] : null;
      if (it) this.spark(e.t === 'take' ? E.taken : /^(candle|seal|great)/.test(it.what) ? E.kindled : E.taken, mid(it.x), e.t === 'take' ? 0.6 : 1.2, mid(it.z));
    }
  }

  /** What the walls hide, or the fog, is not drawn. */
  private hide(x: number, z: number): void {
    if (!this.sight.look(x, z)) return;
    const { sight } = this;
    // A picture on a wall is also hidden from everybody behind that wall.
    for (const q of this.place.still) q.thing.visible = sight.cells(q.x, q.z, q.size) && (!q.face || (x - q.face.x) * q.face.nx + (z - q.face.z) * q.face.nz > -0.5);
    for (const t of this.place.hung.values()) t.visible = sight.at(t.x, t.z);
    for (const it of this.items) if (!it.lies) it.thing.visible = sight.at(it.thing.x, it.thing.z);
    this.doors.forEach((d) => { if (!d.wax) d.hinge.visible = sight.at(d.hinge.x, d.hinge.z); });
  }

  update(dt: number, bob: boolean, firing: boolean): void {
    const { s } = this.world, p = s.player, time = s.time;
    const [dx, dy, dz] = this.world.aim();
    const step = Math.hypot(p.x - this.lastX, p.z - this.lastZ);
    this.lastX = p.x; this.lastZ = p.z; this.walked += step;
    const moving = Math.min(1, step / Math.max(dt, 0.001) / 5), eye = EYE * (1 - 0.55 * this.low * this.low * (3 - 2 * this.low)) + (bob ? Math.sin(this.walked * 2.4) * 0.03 * moving : 0);
    if (this.mate) this.low = Math.max(0, Math.min(1, this.low + (p.hp <= 0 ? dt : -dt) * 1.4));
    this.stage.view.look({ x: p.x, y: eye, z: p.z }, { x: p.x + dx, y: eye + dy, z: p.z + dz });

    this.hide(p.x, p.z);
    this.doors.forEach((d, i) => {
      const k = s.swing[i], e = k * k * (3 - 2 * k);
      if (d.wax) { d.leaf.scale(1 + 0.1 * e, Math.max(0.02, 1 - e), 1); d.leaf.visible = k < 0.99 && this.sight.at(d.hinge.x, d.hinge.z); } else d.hinge.ry = d.turn - d.side * 86 * e;
    });
    this.items.forEach((it, i) => {
      const taken = s.taken.includes(i) || (it.lies && this.world.inside(this.world.area.items[i]));
      if (it.lies) { it.thing.visible = !taken && this.sight.at(it.thing.x, it.thing.z); it.thing.ry = (time * 34 + i * 50) % 360; it.thing.y = 0.06 + 0.03 * Math.sin(time * 1.4 + i); }
      if (it.halo) { it.halo.visible = !taken && this.sight.at(it.thing.x, it.thing.z); }
      if (it.what.startsWith('valve') && taken) it.thing.ry = Math.min(180, it.thing.ry + dt * 160);
      for (const f of it.flames) f.visible = taken && it.thing.visible;
    });
    for (const f of this.figures) f.update(dt, this.sight.at(f.foe.x, f.foe.z) ? Math.hypot(f.foe.x - p.x, f.foe.z - p.z) : 99);
    if (this.friend && this.mate) {
      const m = this.mate;
      if (m.shots > this.shots) { this.friend.fired(); const a = m.yaw * RAD; this.spark(E.fire, m.x + Math.sin(a) * 0.9 + Math.cos(a) * 0.2, 1.3, m.z + Math.cos(a) * 0.9 - Math.sin(a) * 0.2); }
      this.shots = m.shots;
      this.friend.update(dt, gunOf(m));
    }
    for (const [i, o] of this.place.loose) { const gone = this.world.broken(i), on = this.sight.at(o.whole.x, o.whole.z); o.whole.visible = !gone && on; o.rest.visible = gone && on; }
    for (const [i, w] of this.swings) {
      // A slow pendulum that comes to rest.
      w.t += dt;
      const left = Math.exp(-w.t * 0.7);
      this.place.hung.get(i)!.rx = left < 0.02 ? 0 : w.dir * w.most * left * Math.sin(w.t * 2.6);
      if (left < 0.02) this.swings.delete(i);
    }
    for (const b of this.bits) {
      if (!b.thing.visible) continue;
      b.t -= dt;
      if (b.t <= 0) { b.thing.visible = false; continue; }
      if (b.t < 0.5) b.thing.scale(b.t * 2);
      if (b.thing.y <= b.low && Math.abs(b.vy) < 0.4) continue;
      b.vy -= 9.8 * dt; b.thing.x += b.vx * dt; b.thing.y += b.vy * dt; b.thing.z += b.vz * dt; b.thing.ry += b.turn * dt;
      if (b.thing.y < b.low) { b.thing.y = b.low; b.vy = b.vy < -1 ? -b.vy * 0.35 : 0; b.vx *= 0.5; b.vz *= 0.5; b.turn *= 0.4; }
    }
    this.balls.forEach((b, i) => {
      const at = s.balls[i];
      b.ball.visible = b.ring.visible = !!at;
      if (!at) return;
      b.ball.x = at.x; b.ball.y = at.y; b.ball.z = at.z;
      b.ring.x = at.to[0]; b.ring.z = at.to[1]; b.ring.scale(1.5, 1, 1.5);
    });

    // The gun: down while it is loaded or changed, back a little with every shot.
    const has = p.guns.length > 0, g = p.gun;
    if (has && this.shown !== g && this.lower > 0.85) { for (const k of ORDER) this.guns[k].root.visible = k === g; this.shown = g; }
    if (has && this.shown !== g) this.lower = Math.min(1, this.lower + dt * 8);
    else {
      const load = p.reload > 0 ? Math.sin(Math.PI * Math.min(1, Math.max(0, 1 - p.reload / GUNS[g].reload))) * 0.75 : 0;
      this.lower += Math.max(-dt * 4, Math.min(dt * 5, load - this.lower));
    }
    this.kick = Math.max(0, this.kick - dt * (g === 'coach' ? 3 : 6));
    this.jab = Math.max(0, this.jab - dt * 3);
    this.flash = Math.max(0, this.flash - dt * 9);
    const far = Math.sin(this.jab * Math.PI) * 0.22, power = g === 'coach' ? 0.11 : 0.05;
    this.hand.x = HAND.x + (bob ? Math.sin(this.walked * 1.2) * 0.008 * moving : 0);
    this.hand.y = HAND.y - Math.max(this.lower, this.low * 1.6) * 0.3 + this.kick * this.kick * power * 0.2;
    this.hand.z = HAND.z - this.kick * this.kick * power + far;
    this.hand.rx = this.lower * 28 - this.kick * this.kick * (g === 'coach' ? 9 : 5);
    this.hand.ry = this.jab ? -Math.sin(this.jab * Math.PI) * 30 : 0;
    const arc = has && g === 'arc' && this.shown === 'arc' && firing && p.ammo.arc > 0 && p.wait <= 0;
    for (const k of ORDER) { const m = this.guns[k].muzzle; m.visible = k === g && (k === 'arc' ? arc : this.flash > 0); m.scale(k === 'arc' ? 0.55 : (k === 'coach' ? 1.1 : 0.65) * Math.max(0.05, Math.sqrt(this.flash))); }
    this.beam.visible = this.glow.visible = arc;
    if (arc) {
      const hit = this.world.meet([dx, dy, dz], GUNS.arc.range), [mx, my, mz] = [this.hand.x, this.hand.y + 0.06, this.hand.z + 0.5], z = Math.max(0.3, hit.d - mz);
      this.beam.x = mx; this.beam.y = my; this.beam.z = mz;
      this.beam.ry = -Math.atan2(mx, z) / RAD; this.beam.rx = Math.atan2(my, Math.hypot(mx, z)) / RAD;
      this.beam.scale(1, 1, Math.hypot(mx, my, z));
      this.glow.x = hit.x - dx * 0.1; this.glow.y = hit.y - dy * 0.1; this.glow.z = hit.z - dz * 0.1; this.glow.scale(1.3);
      this.melting -= dt;
      if (hit.foe && this.melting <= 0) { this.melting = 0.07; this.spark(E.melt, hit.x, hit.y, hit.z); }
    }
  }
}
