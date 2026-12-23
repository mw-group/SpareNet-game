// Seven Keys Till Dawn, what is seen of the rules: the rooms and what stands in them, doors, flames, pictures, the
// guests, the lamp in the hand and the darkness around it. It only looks at the state and never changes it.

import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Mood, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { EYE, GUESTS, HIGH, ROOMS, STOREY, WAYS } from './plan';
import { lampsOf, seen, Shell, SETS } from './place';
import { PARTS, POINTS } from './house';
import { LIMIT, LOST, type World } from './rules';
import { LAIR, SPOTS, type Spot } from './spots';

const RAD = Math.PI / 180;
export const FIGURES = ['g-haas', 'g-adela', 'g-lund', 'g-timo', 'g-osk', 'g-ines', 'g-weil'];
/** Which picture hangs where. */
const ART: Record<string, string> = { S: 'art3', L: 'art0' };
const HAND = { x: 0.42, y: -0.15, z: 0.88 };
const lit = (s: string): boolean => s === 'on';
const SKY = { top: '#05060c', horizon: '#0a0c16', bottom: '#05060a' };

export class View {
  readonly stage: Stage3D;
  private world: World;
  private shell: Shell;
  private house: Thing;
  private shown = new Map<string, boolean>();
  private rooms = new Set<string>();
  private doors: { id: string; thing: Thing; from: number; to: number; rooms: string[] }[] = [];
  private gates: { id: string; thing: Thing; rooms: string[] }[] = [];
  private leaves: Thing[];
  private arts: { spot: Spot; root: Thing; face: Thing; back: Thing }[] = [];
  private flames: { spot: Spot; things: Thing[]; size: number }[] = [];
  private panes: { spot: Spot; view: Thing }[] = [];
  private small = new Map<string, Thing>();
  private hands: Thing[];
  private lantern: Thing;
  private lamp: Thing;
  private slab: Thing;
  private figures = new Map<number, Thing>();
  private walked = 0;
  private lastX: number;
  private lastZ: number;
  private mood = '';
  private time = 0;
  /** The storey where the lift set out. */
  private from: number | null = null;
  /** The lamp is lowered while a guest passes, 0 to 1. */
  private low = 0;
  /** The guests of the last hour: where each one stands or goes. */
  party: { figure: Thing; x: number; z: number; tx: number; tz: number; ry: number; walks: boolean; gone: boolean }[] = [];

  constructor(ctx: Ctx, world: World) {
    this.world = world;
    const stage = (this.stage = stage3d(ctx, { sky: SKY, tint: '#c8c0b8', fog: { color: '#0b0d18', near: 1, far: 10 }, light: { dir: [-0.35, -0.85, 0.4], sun: 0.2, ambient: 0.62 } }));
    stage.view.fov = 66;
    this.shell = new Shell(stage);
    this.house = stage.add('house');
    for (const p of PARTS) { this.house.show(p, false); this.shown.set(p, false); }

    stage.card('flame', { image: 'flame', height: 0.075, paint: 'clear' });
    stage.card('embers', { image: 'embers', height: 0.36, width: 0.62, paint: 'clear' });
    stage.card('halo', { image: 'glow', height: 1, width: 1, origin: 'middle', paint: 'glow', color: '#ff9f4a' });
    stage.card('view', { image: 'view', height: 1.62, width: 1.06, paint: 'cut' });
    for (const r of GUESTS) stage.card('plate' + r, { image: 'n' + r, height: 0.17, origin: 'middle', paint: 'cut' });
    const wood = '#4c3322', bar = (at: [number, number, number], size: [number, number, number], color = wood) => ({ kind: 'box' as const, at: at, size: size, color: color, bevel: 0.008 });
    stage.model('frame', [bar([0, 0.43, 0], [0.76, 0.08, 0.05]), bar([0, -0.43, 0], [0.76, 0.08, 0.05]), bar([-0.34, 0, 0], [0.08, 0.8, 0.05]), bar([0.34, 0, 0], [0.08, 0.8, 0.05]), bar([0, 0, 0.012], [0.62, 0.8, 0.01], '#2b2018')]);
    for (let i = 0; i < 10; i++) stage.card('art' + i, { image: i === 8 ? 'art9' : 'art' + i, height: 0.79, width: 0.62, origin: 'middle', paint: 'cut' });
    stage.model('hand-h', [bar([0, 0.03, 0], [0.012, 0.075, 0.004], '#1c1714')]); stage.model('hand-m', [bar([0, 0.045, 0], [0.008, 0.11, 0.004], '#1c1714')]);
    stage.model('slab', [{ kind: 'box', size: [2.2, 0.55, 0.1], color: '#3a332e' }, { kind: 'box', at: [0, 0.3, -0.01], size: [2.2, 0.06, 0.12], color: '#7a5b34' }]);

    for (const w of WAYS) {
      if (w.kind === 'door') {
        // Hinged at the west end; the leaf reaches to the east and swings into the room.
        const thing = this.piece('doors', 'door', { x: w.x + 0.02, z: w.z }), into = w.a === 'K' || w.a === 'O' ? -92 : 92;
        this.doors.push({ id: w.id, thing: thing, from: 180, to: 180 + into, rooms: [w.a, w.b] });
        if (GUESTS.includes(w.a)) for (const side of [1, -1]) stage.add('plate' + w.a, { parent: thing, x: -0.48, y: 1.68, z: side * 0.034, ry: side > 0 ? 180 : 0 });
      } else if (w.kind === 'gate') this.gates.push({ id: w.id, thing: this.piece('doors', 'gate', { x: w.x + 0.25, z: w.z }), rooms: [w.a, w.b] });
    }
    this.leaves = [this.piece('doors', 'leaf', { x: 18.16, z: 3.06, ry: 272 }), this.piece('doors', 'leaf', { x: 18.16, z: 4.94, ry: 88 })];
    for (const s of SPOTS) {
      if (s.kind === 'art') {
        const root = stage.add(null, { x: s.x, y: s.y, z: s.z, ry: s.ry });
        stage.add('frame', { parent: root });
        this.arts.push({ spot: s, root: root, face: stage.add(ART[s.room] ?? 'art' + s.room, { parent: root, z: 0.02, ry: 180 }), back: stage.add('art8', { parent: root, z: 0.02, ry: 180 }) });
      } else if (s.kind === 'candle') this.flames.push({ spot: s, size: 1, things: [stage.add('flame', { face: 'upright', x: s.x, y: 1.125, z: s.z }), stage.add('halo', { face: 'viewer', x: s.x, y: 1.17, z: s.z, scale: 0.9 })] });
      else if (s.kind === 'fire') this.flames.push({ spot: s, size: 1, things: [stage.add('embers', { x: s.x - 0.12, y: 0.2, z: s.z, ry: -90 }), stage.add('halo', { face: 'viewer', x: s.x, y: 0.42, z: s.z, scale: 2.2 })] });
      else if (lampsOf(s.room).includes(s)) this.flames.push({ spot: s, size: 1, things: [stage.add('halo', { face: 'viewer', x: s.x, y: s.kind === 'lamp' ? 1.42 : s.kind === 'sconce' ? 1.9 : /^\d$/.test(s.room) ? 0.92 : 1.12, z: s.z - (s.kind === 'sconce' ? 0.16 : 0), scale: s.kind === 'lamp' ? 1.5 : 0.95 })] });
      else if (s.kind === 'window') this.panes.push({ spot: s, view: stage.add('view', { x: s.x, y: 0.72, z: s.z + 0.05, ry: 180 }) });
    }
    this.hands = ['hand-h', 'hand-m'].map((n) => stage.add(n));
    this.slab = stage.add('slab', { visible: false });
    this.lantern = stage.add(null, { held: true, ...HAND });
    this.piece('things', 'hand', { parent: this.lantern }); this.piece('things', 'lantern', { parent: this.lantern });
    this.lamp = stage.add('halo', { face: 'viewer', parent: this.lantern, y: -0.22, scale: 0.42 });
    this.lastX = world.s.x; this.lastZ = world.s.z;
  }

  /** One part of a file with many. */
  private piece(file: 'doors' | 'things', part: string, def: Parameters<Stage3D['add']>[1]): Thing {
    const t = this.stage.add(file, def);
    for (const p of POINTS[file]) if (p === part || p.startsWith(part + '/')) continue; else t.show(p, false);
    return t;
  }
  /** Something small that is only there at times. */
  private little(key: string, part: string, on: boolean, x = 0, y = 0, z = 0, ry = 0): void {
    let t = this.small.get(key);
    if (!on) { if (t) t.visible = false; return; }
    if (!t) { t = this.piece('things', part, {}); this.small.set(key, t); }
    Object.assign(t, { x: x, y: y, z: z, ry: ry });
    t.visible = true;
  }
  private show(name: string, on: boolean): void { if (this.shown.has(name) && this.shown.get(name) !== on) { this.shown.set(name, on); this.house.show(name, on); } }
  private figure(i: number): Thing {
    let f = this.figures.get(i);
    if (!f) { f = this.stage.add(FIGURES[i]); f.play('stand'); this.figures.set(i, f); }
    return f;
  }

  /** The guests come down to the desk. */
  gather(): void {
    const { order, stood } = this.world.s;
    this.party = order.map((g, i) => {
      const x = i === stood ? 10.2 : 9.3 + ((i * 1.27) % 7), z = i === stood ? 4.35 : 1.5 + ((i * 0.83) % 1.7), figure = this.figure(g);
      figure.visible = i >= stood;
      return { figure: figure, x: x, z: z, tx: x, tz: z, ry: 0, walks: false, gone: i < stood };
    });
    // The old porter waits by the door until everybody has gone.
    const old = this.stage.add('g-matthias', { x: 14.75, z: 1, ry: -38 });
    old.play('stand');
    this.lantern.visible = false;
    this.next();
  }
  /** The one whose turn it is steps up to the desk. */
  next(): void { const g = this.party[this.world.s.stood]; if (g) { g.tx = 10.2; g.tz = 4.35; } }
  /** The one who has a key goes out into the morning, or back up the stairs. */
  dismiss(i: number, home: boolean): void { const g = this.party[i]; if (!g) return; g.tx = home ? 13 : 13.4; g.tz = home ? 0.7 : 9; g.gone = true; }

  /** Out of the light of the lamp everything sinks into the dark; the more unrest, the closer. */
  private air(): void {
    const { s, room, ride } = this.world, burn = lampsOf(room).filter((l) => lit(this.world.state(l))).length > 0 || ROOMS[room]?.name === 'lift', rest = Math.min(1, s.unrest / LIMIT[s.level]), step = Math.round(rest * 5) / 5, final = s.hour === 7;
    const key = `${burn}${step}${final}${!!ride}`;
    if (key === this.mood) return;
    const first = this.mood === '', far = (burn ? 14 : 8.5) * (1 - 0.38 * step);
    this.mood = key;
    const next: Mood = { sky: SKY, tint: final ? '#cfd0dc' : burn ? '#e0cfb8' : '#b2a8a8', fog: { color: final ? '#1c2236' : burn ? '#120f14' : '#080a13', near: burn ? 1.6 : 0.6, far: far } };
    this.stage.mood(next, first ? 0 : 1.1);
  }

  update(dt: number, bob: boolean, now: number): void {
    const { world, stage } = this, { s } = world;
    this.time += dt;
    const gone = Math.hypot(s.x - this.lastX, s.z - this.lastZ);
    if (gone < 1) this.walked += gone;
    this.lastX = s.x; this.lastZ = s.z;
    // The eye.
    const a = s.yaw * RAD, p = s.pitch * RAD, eye = { x: s.x, y: EYE + (bob ? Math.sin(this.walked * 4.2) * 0.022 : 0), z: s.z };
    stage.view.look(eye, { x: eye.x + Math.sin(a) * Math.cos(p), y: eye.y + Math.sin(p), z: eye.z + Math.cos(a) * Math.cos(p) });
    this.low += ((world.walker ? 1 : 0) - this.low) * Math.min(1, dt * 3);
    const sway = Math.sin(this.walked * 2.1);
    Object.assign(this.lantern, { x: HAND.x + sway * 0.006, y: HAND.y - this.low * 0.2 + Math.abs(sway) * 0.008 + Math.sin(this.time * 1.1) * 0.003, rz: sway * 1.5 });
    this.lamp.scale(0.42 * (1 - 0.35 * Math.min(1, s.unrest / LIMIT[s.level])));

    // The rooms one can see into.
    const shut = world.ride && world.open['gate' + world.storey] < 0.02, view = shut ? new Set([world.room]) : seen(world.room, world.open);
    for (const r of new Set([...this.rooms, ...view])) {
      const on = view.has(r);
      this.shell.show(r, on, (l) => lit(world.state(l)));
      for (const set of SETS) this.show(`${r}|${set}`, on);
    }
    this.rooms = view;
    for (const w of WAYS) if (w.kind === 'door') this.show(`${w.id}|np-room`, view.has(w.a) || view.has(w.b));
    for (const sp of SPOTS) {
      const state = world.state(sp), here = view.has(world.place(sp).room);
      if (sp.right) this.show(`${sp.id}|${sp.right}`, here && state === sp.right);
      for (const how of sp.wrong) this.show(`${sp.id}|${how}`, here && state === how);
      if (sp.kind === 'shoes' || sp.kind === 'ball' || sp.kind === 'hat') this.little(sp.id, sp.kind, here && state === 'here', sp.x, sp.kind === 'hat' ? 0.46 : 0, sp.z, sp.ry + (sp.kind === 'ball' ? this.time * 14 : 0));
    }
    for (const d of this.doors) { d.thing.visible = d.rooms.some((r) => view.has(r)); const k = world.open[d.id]; d.thing.ry = d.from + (d.to - d.from) * k * k * (3 - 2 * k); }
    for (const g of this.gates) { g.thing.visible = g.rooms.some((r) => view.has(r)); g.thing.scale(1 - 0.86 * world.open[g.id], 1, 1); }
    for (const l of this.leaves) l.visible = view.has('D') || view.has('L');
    for (const q of this.arts) { const how = world.state(q.spot); q.root.visible = view.has(q.spot.room); q.root.rz = how === 'tilt' ? 13 : 0; q.face.visible = how !== 'back'; q.back.visible = how === 'back'; }
    for (const q of this.panes) { q.view.visible = view.has(q.spot.room) && world.state(q.spot) === 'open'; }
    for (const f of this.flames) {
      const on = view.has(f.spot.room) && lit(world.state(f.spot));
      // Flames breathe slowly; nothing flickers.
      for (const t of f.things) t.visible = on;
      if (on && f.things.length > 1) f.things[0].scale(1, 1 + Math.sin(this.time * 2.1 + f.spot.x) * 0.045, 1);
    }
    // What the guests have lost, where it lies, and where it belongs.
    LOST.forEach((what, i) => {
      const l = s.lying.find((q) => q.what === i), at = l ? LAIR[l.at] : null, table = s.home.includes(i) ? SPOTS.find((q) => q.id === 'table' + (i + 1))! : null;
      const q = at ?? table;
      this.little(what, what, !!q && view.has(q.room), q?.x, at ? at.y - 0.01 : 0.6, q ? q.z + (table ? 0.02 : 0) : 0, q?.ry);
    });
    // The hands of the tall clock.
    const clock = SPOTS.find((q) => q.kind === 'clock')!, dial = POINTS.dial, runs = world.state(clock) === 'runs', hour = runs ? now : 5 + 52 / 60;
    this.hands.forEach((h, i) => { h.visible = view.has('L'); Object.assign(h, { x: clock.x + dial[0], y: dial[1], z: clock.z - dial[2] - 0.01 - i * 0.006, ry: 180, rz: i ? (hour % 1) * 360 : (hour % 12) * 30 }); });
    // The floor between two storeys goes by behind the gate.
    this.slab.visible = !!world.ride;
    if (world.ride) { this.from ??= world.storey; const k = (4.2 - world.ride.t) / 4.2, up = world.ride.to > this.from; Object.assign(this.slab, { x: world.storey * STOREY + 13, z: 9.85, y: up ? HIGH + 0.5 - k * 4.2 : -0.7 + k * 4.2 }); } else this.from = null;

    this.people(dt, view);
    this.air();
  }
  private people(dt: number, view: Set<string>): void {
    const { world } = this, { s } = world;
    if (this.party.length) {
      for (const g of this.party) {
        const dx = g.tx - g.x, dz = g.tz - g.z, d = Math.hypot(dx, dz), walks = d > 0.05;
        if (walks) { const v = Math.min(d, 1.05 * dt); g.x += (dx / d) * v; g.z += (dz / d) * v; }
        const want = walks ? Math.atan2(dx, dz) / RAD : Math.atan2(s.x - g.x, s.z - g.z) / RAD, turn = ((((want - g.ry) % 360) + 540) % 360) - 180;
        g.ry += turn * Math.min(1, dt * 3);
        if (walks !== g.walks) { g.walks = walks; g.figure.play(walks ? 'walk' : 'stand', { fade: 0.4 }); }
        Object.assign(g.figure, { x: g.x, z: g.z, ry: g.ry });
        if (g.gone && !walks) g.figure.visible = false;
      }
      return;
    }
    const standing = world.left.find((q) => q.kind === 'guest'), who = s.order[(s.who + 1) % 7], at = world.walker ?? standing;
    for (const [i, f] of this.figures) if (i !== who || !at) f.visible = false;
    if (!at) return;
    const f = this.figure(who), room = world.walker ? world.walker.spot.room : standing!.room;
    f.visible = view.has(room);
    Object.assign(f, { x: at.x, z: at.z, ry: at.ry });
    f.play(world.walker && world.walker.t > 1.6 ? 'walk' : 'stand', { fade: 0.5 });
  }
}
