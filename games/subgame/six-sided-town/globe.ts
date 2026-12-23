// The town on the screen: builds it once, turns it, and moves the postman and the parcels over it.
import type { Ctx } from '../../../engine/api/core';
import type { Effect, Fx } from '../../../engine/api/fx';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { BUMP, DONE, EDGE, OPEN, SINK, STEP, home } from './effects';
import { KINDS, LIGHT, MAN, MOODS, RISE, coreModel, makeModels, sideModel } from './look';
import { NORMALS, Town, add, minus, type Move, type Trip, type V } from './rules';
import { about, angles, back, between, cross, dot, frame, mix, moved, times, turnOf, type Frame, type Q } from './space';

const FLAT = 0.2;
const OVER = 0.38;
const smooth = (t: number): number => t * t * (3 - 2 * t);
const cap = (t: number): number => Math.max(0, Math.min(1, t));

interface Pose { at: V; turn: Q }

/** Directions after a walk over an edge: "up" becomes the way that was ahead, ahead becomes the old "down". */
export function carry(v: V, up: V, ahead: V): V { const k = dot(v, ahead), m = dot(v, up); return k ? add([0, 0, 0], up, -k) : m ? add([0, 0, 0], ahead, m) : v; }

export class Globe {
  readonly stage: Stage3D;
  /** What is right, up and ahead for the one who looks. Swipes go by this. */
  face: Frame;
  private root: Thing;
  private man: Thing;
  private things: Thing[];
  private plates: { place: number; thing: Thing }[] = [];
  private gates: Thing[] = [];
  private gateAt: number[] = [];
  private middle: V;
  private from: Q;
  private seen: Q;
  private to: Q;
  private turning = 1;
  private turnTime = 0.5;
  private move: { m: Move; t: number; length: number; manTime: number; sounds: number } | null = null;
  private manAhead: V;
  private clouds: Thing[] = [];
  private time = 0;
  private lean = 0;
  private open = false;
  private cheer = -1;
  /** Seconds since the last step ended. */
  private rest = 1;
  private pushing = false;
  /** From the middle to the farthest corner, with what stands there. */
  private far: number;
  /** Free turning while the player looks around. */
  loose = false;

  constructor(private ctx: Ctx, readonly town: Town, size: V, mood: number, private fire: Fx, up = 0) {
    const s = (this.stage = stage3d(ctx, { ...MOODS[mood], light: LIGHT }));
    makeModels(s);
    coreModel(s, size);
    this.middle = [(size[0] - 1) / 2, (size[1] - 1) / 2, (size[2] - 1) / 2];
    this.root = s.add('core');
    const { surface, ground, doors } = town;
    NORMALS.forEach((n, side) => {
      const cells = surface.at.flatMap((a, i) => (a.side === side ? [{ c: add(a.p, this.middle, -1), dark: (a.p[0] + a.p[1] + a.p[2]) % 2 === 1, ground: ground[i], door: doors.find((d) => d.at === i)?.kind }] : []));
      sideModel(s, 'side' + side, side, cells);
      const half = (Math.abs(dot(n, size)) / 2);
      const t = s.add('side' + side, { parent: this.root });
      this.pose(t, { at: add([0, 0, 0], n, half), turn: turnOf(frame(n, n[1] ? [0, 0, 1] : [0, 1, 0])) });
    });
    ground.forEach((g, i) => {
      if (g !== 'p' && g !== 'g') return;
      const n = surface.at[i].n, t = s.add(g === 'p' ? '+button' : '+gate', { parent: this.root });
      this.pose(t, { at: this.spot(i), turn: turnOf(frame(n, n[1] ? [0, 0, 1] : [0, 1, 0])) });
      if (g === 'p') this.plates.push({ place: i, thing: t }); else { this.gates.push(t); this.gateAt.push(i); }
    });
    this.things = town.things.map((t) => { const q = s.add('+' + (t.kind === 'o' ? 'crate' : 'parcel-' + t.kind), { parent: this.root }); s.add('shadow', { parent: q, scale: 1.35 }); return q; });
    this.man = s.add('man', { parent: this.root, scale: MAN });
    s.add('shadow', { parent: this.man, scale: 1 / MAN });
    const n = surface.at[town.man].n, ahead: V = up ? NORMALS[up] : n[1] ? [0, 0, 1] : [0, 1, 0];
    this.face = frame(n, ahead);
    this.manAhead = minus(ahead);
    this.seen = this.from = this.to = back(turnOf(this.face));
    const far = (this.far = Math.hypot(...size) / 2 + 0.55), a = (57 * Math.PI) / 180, dist = far * 4.65;
    s.view.fov = 40;
    s.view.look({ x: 0, y: Math.sin(a) * dist, z: -Math.cos(a) * dist }, { x: 0, y: 0, z: 0 });
    for (let i = 0; i < 5; i++) this.clouds.push(s.add('cloud', { x: (i - 2) * far * 0.9, y: -far * (1.7 + (i % 3) * 0.5), z: ((i * 7) % 5 - 2) * far * 0.55, scale: far * (0.3 + (i % 2) * 0.12) }));
    this.settle();
    this.refresh();
    this.update(0);
  }

  get busy(): boolean { return this.move !== null; }

  private pose(t: Thing, p: Pose): void { const e = angles(p.turn); [t.x, t.y, t.z] = p.at; t.rx = e.rx; t.ry = e.ry; t.rz = e.rz; }
  /** Where something stands on a place, seen from the middle of the town. */
  private spot(place: number): V { const a = this.town.surface.at[place]; return add(add(a.p, this.middle, -1), a.n, 0.5 + RISE); }

  /** Everything at rest, as the rules say. */
  private settle(): void {
    const { town } = this;
    this.pose(this.man, { at: this.spot(town.man), turn: turnOf(frame(town.surface.at[town.man].n, this.manAhead)) });
    town.things.forEach((t, i) => {
      const n = town.surface.at[t.at].n;
      this.pose(this.things[i], { at: this.spot(t.at), turn: turnOf(frame(n, n[1] ? [0, 0, 1] : [0, 1, 0])) });
    });
  }
  /** Models that tell a state: parcels at home, bridges, buttons and gates. */
  private refresh(): void {
    const { town, ctx } = this;
    town.things.forEach((t, i) => this.things[i].model('+' + (t.kind === 'o' ? (t.sunk ? 'bridge' : 'crate') : (town.home(t) ? 'home-' : 'parcel-') + t.kind)));
    for (const p of this.plates) p.thing.model(town.man === p.place || town.thingAt(p.place) >= 0 ? '+buttonOn' : '+button');
    if (town.open !== this.open) { this.open = town.open; ctx.audio.play(this.open ? 'open' : 'shut', { volume: 0.6 }); if (this.open) this.gateAt.forEach((i) => this.show(OPEN, i)); }
    for (const g of this.gates) g.model(this.open ? '+gateOpen' : '+gate');
  }

  private look(to: Q, seconds: number): void { this.from = this.seen; this.to = to; this.turning = 0; this.turnTime = seconds; }
  /** Look at the postman again. */
  home(seconds = 0.45): void { this.loose = false; this.look(back(turnOf(this.face)), seconds); }
  /** Turn the town with the finger: x to the right, y up, in radians. */
  drag(x: number, y: number): void { this.turning = 1; this.seen = times(times(about([0, 1, 0], -x), about([1, 0, 0], y)), this.seen); }

  /** Show a step the rules have already made. */
  walk(m: Move): void {
    const { surface } = this.town, from = surface.at[m.from], d = NORMALS[m.way], over = surface.at[m.to].side !== from.side;
    const long = (trip: Trip): number => trip.ways.reduce((a, _, i) => a + this.span(trip.path[i], trip.path[i + 1], trip.ways.length > 1), 0);
    const manTime = over ? OVER : FLAT;
    this.move = { m, t: 0, length: Math.max(manTime, m.pushed ? long(m.pushed) : 0), manTime, sounds: 0 };
    this.manAhead = d;
    if (over) { this.face = this.face.map((v) => carry(v, from.n, d)) as Frame; this.look(back(turnOf(this.face)), 0.55); }
    this.show(over ? EDGE : STEP, m.from);
    this.ctx.audio.play(m.pushed ? (m.pushed.path.length > 2 ? 'slide' : 'push') : over ? 'over' : 'step' + (1 + (this.town.steps % 2)), { volume: m.pushed ? 0.55 : 0.4 });
  }
  /** The way is blocked. */
  bump(way: number): void { this.manAhead = NORMALS[way]; this.settle(); this.lean = 0.2; this.show(BUMP, this.town.man); this.ctx.audio.play('bump', { volume: 0.5 }); }
  /** The rules have gone back; `face` is how it was looked at then. */
  rewind(face: Frame): void {
    this.move = null;
    const now = this.face;
    this.face = face;
    this.manAhead = minus(face[2]);
    this.settle(); this.refresh();
    if (this.loose || now.some((v, i) => dot(v, face[i]) < 0.5)) this.home(0.4);
  }

  private span(a: number, b: number, ice: boolean): number { return (this.town.surface.at[a].side !== this.town.surface.at[b].side ? OVER : FLAT) * (ice ? 0.62 : 1); }
  /** Between two places, `t` from 0 to 1. `ahead` is where the thing points before; it is carried over the edge. */
  private along(a: number, b: number, way: number, t: number, ahead: V): Pose {
    const at = this.town.surface.at, n = at[a].n, d = NORMALS[way], p = this.spot(a), q = this.spot(b);
    if (at[a].side === at[b].side) return { at: mix(p, q, t), turn: turnOf(frame(n, ahead)) };
    const edge = add(add(p, d, 0.5 + RISE * 0.5), n, -RISE * 0.5), k = smooth(cap((t - 0.22) / 0.56));
    const way1: V = t < 0.5 ? mix(p, edge, t * 2) : mix(edge, q, t * 2 - 1), rise = Math.sin(Math.PI * t) * 0.16;
    return { at: add(add(way1, n, rise), d, rise), turn: times(about(cross(n, d), (k * Math.PI) / 2), turnOf(frame(n, ahead))) };
  }

  update(dt: number): void {
    this.time += dt;
    const { town } = this;
    if (this.move) {
      const v = this.move, { m } = v;
      v.t += dt;
      const t = cap(v.t / v.manTime);
      this.pose(this.man, this.along(m.from, m.to, m.way, t, NORMALS[m.way]));
      if (m.pushed) {
        const { path, ways, thing } = m.pushed;
        let left = v.t, i = 0, up = town.surface.at[path[0]].n, ahead: V = up[1] ? [0, 0, 1] : [0, 1, 0];
        for (;;) {
          const span = this.span(path[i], path[i + 1], ways.length > 1);
          if (left < span || i === ways.length - 1) { this.pose(this.things[thing], this.along(path[i], path[i + 1], ways[i], cap(left / span), ahead)); break; }
          left -= span;
          if (town.surface.at[path[i]].side !== town.surface.at[path[i + 1]].side) ahead = carry(ahead, up, NORMALS[ways[i]]);
          i++; up = town.surface.at[path[i]].n;
        }
      }
      if (v.t >= v.length) {
        this.move = null;
        this.manAhead = town.surface.at[m.from].side !== town.surface.at[m.to].side ? minus(town.surface.at[m.from].n) : NORMALS[m.way];
        if (m.pushed) {
          const q = town.things[m.pushed.thing];
          if (m.pushed.sank) { this.ctx.audio.play('splash', { volume: 0.7 }); this.show(SINK, q.at); }
          else if (town.home(q)) { this.ctx.audio.play('home', { volume: 0.8 }); this.show(home(KINDS[q.kind as 'a']), q.at); }
        }
        this.settle(); this.refresh();
      }
    }
    // A bump: the postman leans forward for a moment. A cheer: he hops.
    const up = town.surface.at[town.man].n;
    if (this.lean > 0 && !this.move) {
      this.lean = Math.max(0, this.lean - dt);
      const p = add(this.spot(town.man), this.manAhead, Math.sin((this.lean / 0.2) * Math.PI) * 0.12);
      [this.man.x, this.man.y, this.man.z] = p;
    } else if (this.cheer >= 0) {
      this.cheer += dt;
      // It comes to rest while the result is read.
      const calm = 1 - smooth(cap((this.cheer - 1.4) / 1.8)), hop = Math.abs(Math.sin(this.cheer * 6)) * 0.35 * calm;
      this.pose(this.man, { at: add(this.spot(town.man), up, hop), turn: turnOf(frame(up, minus(this.face[2]))) });
      town.things.forEach((q, i) => { if (!q.sunk) { const n = town.surface.at[q.at].n; [this.things[i].x, this.things[i].y, this.things[i].z] = add(this.spot(q.at), n, Math.abs(Math.sin(this.cheer * 6 + 1 + i)) * 0.15 * calm); } });
      if (this.cheer > 1) this.seen = times(about([0, 1, 0], dt * 0.5 * calm), this.seen);
    }
    if (this.turning < 1) { this.turning = Math.min(1, this.turning + dt / this.turnTime); this.seen = between(this.from, this.to, smooth(this.turning)); }
    // Between two steps he keeps walking for a moment, so that a held key gives one even walk.
    this.rest = this.move && this.move.t < this.move.manTime ? 0 : this.rest + dt;
    if (this.move) this.pushing = !!this.move.m.pushed;
    this.man.play(this.cheer >= 0 ? 'cheer' : this.lean > 0 ? 'push' : this.rest < 0.09 ? (this.pushing ? 'push' : 'walk') : 'stand', { fade: 0.12 });
    const e = angles(this.seen);
    this.root.rx = e.rx; this.root.ry = e.ry; this.root.rz = e.rz;
    // While cheering the town sinks a little, below the result.
    this.root.y = Math.sin(this.time * 1.1) * 0.05 - smooth(cap(this.cheer / 1.2)) * this.far * 0.28;
    this.clouds.forEach((c, i) => { c.x += dt * (0.12 + i * 0.03); const edge = 9; if (c.x > edge) c.x = -edge; });
  }

  /** Play an effect at a place, if that side is seen. */
  private show(effect: Effect, place: number): void { const p = this.screen(place); if (p) this.fire.burst(effect, p.x, p.y); }
  celebrate(): void { this.cheer = 0; if (this.loose) this.home(); this.fire.burst(DONE, 0, 0); }
  /** For the title: the town turns by itself. */
  spin(dt: number): void { this.seen = times(times(about([0, 1, 0], dt * 0.35), about([1, 0, 0], dt * 0.13)), this.seen); }
  /** Where a place is on the screen, null when it is on the far side. */
  screen(place: number): { x: number; y: number } | null {
    const n = moved(this.seen, this.town.surface.at[place].n), p = moved(this.seen, this.spot(place));
    return n[1] < 0.1 && n[2] > -0.5 ? null : this.stage.toScreen(p[0], p[1], p[2]);
  }
}
