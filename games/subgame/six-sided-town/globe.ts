// The town on the screen: builds it once, turns it, and moves the postman and the parcels over it.
import type { Ctx } from '../../../engine/api/core';
import type { Effect, Fx } from '../../../engine/api/fx';
import { stage3d, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { BACK, BUMP, DONE, EDGE, LAND, OPEN, PRESS, RIPPLE, SINK, SLIDE, STEP, home, leaves } from './effects';
import { KINDS, LIGHT, MAN, MOODS, RISE, TREES, coreModel, makeModels, sideModel } from './look';
import { NORMALS, Town, add, minus, type Move, type Trip, type V } from './rules';
import { about, angles, back, between, cross, dot, frame, mix, moved, times, turnOf, type Frame, type Q } from './space';

const FLAT = 0.2;
const OVER = 0.38;
const smooth = (t: number): number => t * t * (3 - 2 * t);
const cap = (t: number): number => Math.max(0, Math.min(1, t));

interface Pose { at: V; turn: Q }
/** A thing that leans away for a moment because someone walked or pushed into it. */
interface Lean { t: number; axis: V }
const LEAN = 0.55;

/** Directions after a walk over an edge: "up" becomes the way that was ahead, ahead becomes the old "down". */
export function carry(v: V, up: V, ahead: V): V { const k = dot(v, ahead), m = dot(v, up); return k ? add([0, 0, 0], up, -k) : m ? add([0, 0, 0], ahead, m) : v; }

export class Globe {
  readonly stage: Stage3D;
  /** What is right, up and ahead for the one who looks. Swipes go by this. */
  face: Frame;
  private root: Thing;
  private man: Thing;
  private things: Thing[];
  private plates: { place: number; thing: Thing; on: boolean }[] = [];
  private gates: Thing[] = [];
  private gateAt: number[] = [];
  /** Trees, cactuses, houses: what grows on the sides, with the way it stands. */
  private trees: { place: number; thing: Thing; turn: Q; up: V; stiff: boolean }[] = [];
  /** By place: what was walked into. */
  private leans = new Map<number, Lean>();
  /** For each parcel and crate the seconds since it came to rest, was nudged, and which way. */
  private rests: { land: number; nudge: number; way: V }[];
  private manTurn: Q | null = null;
  /** Where he should be facing. */
  private aim: Q = [0, 0, 0, 1];
  private undone: { t: number; man: V; things: V[] } | null = null;
  private icy = 0;
  private idles = 0;
  /** Which parcels have come up at the start. */
  private began: boolean[] = [];
  private act: { clip: 'bump' | 'wave' | 'look'; t: number } | null = null;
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
      if (g === 't') {
        const { n: up, side } = surface.at[i], stiff = !!TREES[side].stiff, k = 0.92 + (i % 3) * 0.08;
        const turn = times(turnOf(frame(up, up[1] ? [0, 0, 1] : [0, 1, 0])), about([0, 1, 0], stiff ? 0 : i * 1.35)), thing = s.add('+tree' + side, { parent: this.root, scale: k });
        this.pose(thing, { at: this.spot(i), turn });
        this.trees.push({ place: i, thing, turn, up, stiff });
      }
      if (g !== 'p' && g !== 'g') return;
      const n = surface.at[i].n, t = s.add(g === 'p' ? '+button' : '+gate', { parent: this.root });
      this.pose(t, { at: this.spot(i), turn: turnOf(frame(n, n[1] ? [0, 0, 1] : [0, 1, 0])) });
      if (g === 'p') this.plates.push({ place: i, thing: t, on: false }); else { this.gates.push(t); this.gateAt.push(i); }
    });
    this.things = town.things.map((t) => { const q = s.add('+' + (t.kind === 'o' ? 'crate' : 'parcel-' + t.kind), { parent: this.root }); s.add('shadow', { parent: q, scale: 1.35 }); return q; });
    this.rests = town.things.map((_, i) => ({ land: -0.12 * i, nudge: 9, way: [0, 0, 0] as V }));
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
    this.refresh(true);
    this.update(0);
  }

  get busy(): boolean { return this.move !== null; }

  private pose(t: Thing, p: Pose): void { if (t === this.man) this.aim = p.turn; const e = angles(p.turn); [t.x, t.y, t.z] = p.at; t.rx = e.rx; t.ry = e.ry; t.rz = e.rz; }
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
  private refresh(quiet = false): void {
    const { town, ctx } = this;
    town.things.forEach((t, i) => this.things[i].model('+' + (t.kind === 'o' ? (t.sunk ? 'bridge' : 'crate') : (town.home(t) ? 'home-' : 'parcel-') + t.kind)));
    for (const p of this.plates) {
      const on = town.man === p.place || town.thingAt(p.place) >= 0;
      if (on !== p.on) { p.on = on; if (on && !quiet) this.show(PRESS, p.place); }
      p.thing.model(on ? '+buttonOn' : '+button');
    }
    if (town.open !== this.open) { this.open = town.open; ctx.audio.play(this.open ? 'open' : 'shut', { volume: 0.6 }); this.gateAt.forEach((i) => this.show(this.open ? OPEN : LAND, i)); }
    for (const g of this.gates) g.model(this.open ? '+gateOpen' : '+gate');
  }

  private look(to: Q, seconds: number): void { this.from = this.seen; this.to = to; this.turning = 0; this.turnTime = seconds; }
  /** Look at the postman again. */
  home(seconds = 0.45): void { this.loose = false; this.look(back(turnOf(this.face)), seconds); }
  /** Turn the town with the finger: x to the right, y up, in radians. */
  drag(x: number, y: number): void { this.turning = 1; this.seen = times(times(about([0, 1, 0], -x), about([1, 0, 0], y)), this.seen); }

  /** Show a step the rules have already made. */
  walk(m: Move): void {
    this.act = null; this.undone = null;
    const { surface } = this.town, from = surface.at[m.from], d = NORMALS[m.way], over = surface.at[m.to].side !== from.side;
    const long = (trip: Trip): number => trip.ways.reduce((a, _, i) => a + this.span(trip.path[i], trip.path[i + 1], trip.ways.length > 1), 0);
    const manTime = over ? OVER : FLAT;
    this.move = { m, t: 0, length: Math.max(manTime, m.pushed ? long(m.pushed) : 0), manTime, sounds: 0 };
    this.manAhead = d;
    if (over) { this.face = this.face.map((v) => carry(v, from.n, d)) as Frame; this.look(back(turnOf(this.face)), 0.55); }
    this.show(over ? EDGE : STEP, m.from);
    this.ctx.audio.play(m.pushed ? (m.pushed.path.length > 2 ? 'slide' : 'push') : over ? 'over' : 'step' + (1 + (this.town.steps % 2)), { volume: m.pushed ? 0.55 : 0.4 });
  }
  /** The way is blocked: what stands in it shows that it was hit, and so does what holds a parcel from behind. */
  bump(way: number): void {
    const { town } = this, { to, way: turn } = town.surface, next = to[town.man * 6 + way];
    this.manAhead = NORMALS[way]; this.undone = null; this.settle();
    this.act = { clip: 'bump', t: 0 };
    this.ctx.audio.play('bump', { volume: 0.5 });
    const k = town.thingAt(next), w = turn[town.man * 6 + way];
    if (k < 0) { this.hit(next, w); return; }
    this.nudge(k, w);
    const on = to[next * 6 + w], other = town.thingAt(on);
    if (other >= 0) this.nudge(other, turn[next * 6 + w]); else this.hit(on, turn[next * 6 + w]);
    this.show(BUMP, next);
  }
  private nudge(thing: number, way: number): void { const r = this.rests[thing]; r.nudge = 0; r.way = NORMALS[way]; }
  private hit(place: number, way: number): void {
    const { n, side } = this.town.surface.at[place], g = this.town.ground[place];
    if (g === 'w') { this.show(RIPPLE, place); return; }
    this.leans.set(place, { t: 0, axis: cross(n, NORMALS[way]) });
    this.show(BUMP, place);
    if (g === 't') this.show(leaves(TREES[side].leaves), place, 0.55);
  }
  /** The rules have gone back; `face` is how it was looked at then. */
  rewind(face: Frame): void {
    this.move = null; this.act = null;
    const now = this.face, spot = (t: Thing): V => [t.x, t.y, t.z];
    this.undone = { t: 0, man: spot(this.man), things: this.things.map(spot) };
    this.face = face;
    this.manAhead = minus(face[2]);
    this.settle(); this.refresh(true);
    this.show(BACK, this.town.man);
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
          if (left < span || i === ways.length - 1) {
            if (ways.length > 1 && left < span && (this.icy -= dt) < 0) { this.icy = 0.07; this.show(SLIDE, path[i]); }
            this.pose(this.things[thing], this.along(path[i], path[i + 1], ways[i], cap(left / span), ahead)); break; }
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
          this.rests[m.pushed.thing].land = 0;
          if (m.pushed.sank) { this.ctx.audio.play('splash', { volume: 0.7 }); this.show(SINK, q.at); }
          else if (!town.home(q)) this.show(LAND, q.at);
          else { this.ctx.audio.play('home', { volume: 0.8 }); this.show(home(KINDS[q.kind as 'a']), q.at); }
        }
        this.settle(); this.refresh();
      }
    }
    const up = town.surface.at[town.man].n;
    if (this.cheer >= 0) {
      this.cheer += dt;
      // It comes to rest while the result is read.
      const calm = 1 - smooth(cap((this.cheer - 1.4) / 1.8)), hop = Math.sin(this.cheer * 6) ** 2 * 0.35 * calm;
      this.pose(this.man, { at: add(this.spot(town.man), up, hop), turn: turnOf(frame(up, minus(this.face[2]))) });
      if (this.cheer > 1) this.seen = times(about([0, 1, 0], dt * 0.5 * calm), this.seen);
    } else if (this.act?.clip === 'wave') this.pose(this.man, { at: this.spot(town.man), turn: turnOf(frame(up, minus(this.face[2]))) });
    this.alive(dt);
    // He turns round quickly, but not in one frame.
    const now = this.aim;
    this.manTurn = this.manTurn && dt ? between(this.manTurn, now, 1 - Math.exp(-dt * 16)) : now;
    const q = angles(this.manTurn);
    this.man.rx = q.rx; this.man.ry = q.ry; this.man.rz = q.rz;
    if (this.turning < 1) { this.turning = Math.min(1, this.turning + dt / this.turnTime); this.seen = between(this.from, this.to, smooth(this.turning)); }
    // Between two steps he keeps walking for a moment, so that a held key gives one even walk.
    this.rest = this.move && this.move.t < this.move.manTime ? 0 : this.rest + dt;
    if (this.move) this.pushing = !!this.move.m.pushed;
    this.animate(dt);
    const e = angles(this.seen);
    this.root.rx = e.rx; this.root.ry = e.ry; this.root.rz = e.rz;
    // While cheering the town sinks a little, below the result.
    this.root.y = Math.sin(this.time * 1.1) * 0.05 - smooth(cap(this.cheer / 1.2)) * this.far * 0.28;
    this.clouds.forEach((c, i) => { c.x += dt * (0.12 + i * 0.03); const edge = 9; if (c.x > edge) c.x = -edge; });
  }

  /** The clip that fits. With nothing to do he looks round after a while, or waves to the one who plays. */
  private animate(dt: number): void {
    const long = { bump: 1.05, wave: 2.1, look: 2.75 }, a = this.act;
    if (a && (a.t += dt) > long[a.clip]) { this.act = null; this.rest = 0.1; if (a.clip === 'wave') this.manAhead = minus(this.face[2]); }
    if (!this.act && this.cheer < 0 && !this.move && this.rest > 5) { this.idles++; this.act = { clip: this.idles % 2 ? 'look' : 'wave', t: 0 }; this.rest = 0.1; }
    const over = this.move && this.move.manTime === OVER && this.move.t < OVER && !this.pushing;
    const clip = this.cheer >= 0 ? 'cheer' : over ? 'over' : this.act ? this.act.clip : this.rest < 0.09 ? (this.pushing ? 'push' : 'walk') : 'stand', once = over || !!this.act;
    this.man.play(clip, { loop: !(once && this.cheer < 0), fade: 0.12 });
  }

  /** Everything that lives a little: trees in the wind, balloons, what was hit, what has just been put down or taken back. */
  private alive(dt: number): void {
    const { town, time } = this, party = this.cheer >= 0 ? 1 - smooth(cap((this.cheer - 1.4) / 1.8)) : 0;
    for (const [place, l] of this.leans) if ((l.t += dt) > LEAN) this.leans.delete(place);
    const lean = (place: number, most: number): Q | null => { const l = this.leans.get(place); if (!l) return null; const k = l.t / LEAN; return about(l.axis, Math.sin(Math.PI * Math.sqrt(k)) * most); };
    this.trees.forEach((t, i) => {
      const wind = t.stiff ? 0 : Math.sin(time * 1.1 + i * 1.7) * (0.025 + party * 0.06), hit = lean(t.place, t.stiff ? 0.08 : 0.36);
      if (!wind && !hit && t.stiff && !this.leans.size) return;
      const side: V = t.up[0] ? [0, 0, 1] : [1, 0, 0], turn = times(about(side, wind), t.turn);
      this.pose(t.thing, { at: this.spot(t.place), turn: hit ? times(hit, turn) : turn });
    });
    this.gateAt.forEach((place, i) => { const n = town.surface.at[place].n, turn = turnOf(frame(n, n[1] ? [0, 0, 1] : [0, 1, 0])), hit = lean(place, 0.2); this.pose(this.gates[i], { at: this.spot(place), turn: hit ? times(hit, turn) : turn }); });
    const u = this.undone;
    if (u && (u.t += dt) > 0.18) this.undone = null;
    const gone = u ? smooth(cap(u.t / 0.18)) : 1, moving = this.move?.m.pushed?.thing ?? -1;
    if (u && !this.move) [this.man.x, this.man.y, this.man.z] = mix(u.man, this.spot(town.man), gone);
    town.things.forEach((q, i) => {
      const r = this.rests[i], thing = this.things[i], n = town.surface.at[q.at].n;
      r.land += dt; r.nudge += dt;
      // It grows into place at the start and is pressed a little flat when it comes to rest.
      if (r.land < 0 || (this.time < 0.6 + i * 0.12 && !this.began[i])) { const k = smooth(cap(r.land / 0.35)); thing.scale(0.01 + k * 0.99); if (k === 1) this.began[i] = true; }
      else { const k = cap(r.land / 0.3), flat = Math.sin(Math.PI * k) * (1 - k) * 0.24; thing.scale(1 + flat * 0.6, 1 - flat, 1 + flat * 0.6); }
      if (i === moving) return;
      let at = this.spot(q.at);
      if (u) at = mix(u.things[i], at, gone);
      if (r.nudge < 0.3) at = add(at, r.way, Math.sin((r.nudge / 0.3) * Math.PI) * 0.07);
      if (!q.sunk && party) at = add(at, n, Math.sin(this.cheer * 6 + 1 + i) ** 2 * 0.15 * party);
      const turn = turnOf(frame(n, n[1] ? [0, 0, 1] : [0, 1, 0]));
      this.pose(thing, { at, turn: town.home(q) && !q.sunk ? times(turn, about([0, 0, 1], Math.sin(time * 1.3 + i * 2) * 0.05)) : turn });
    });
  }

  /** Play an effect at a place, if that side is seen, `up` above the ground. */
  private show(effect: Effect, place: number, up = 0): void { const p = this.screen(place, up); if (p) this.fire.burst(effect, p.x, p.y); }
  celebrate(): void { this.cheer = 0; if (this.loose) this.home(); this.fire.burst(DONE, 0, 0); }
  /** For the title: the town turns by itself. */
  spin(dt: number): void { this.seen = times(times(about([0, 1, 0], dt * 0.35), about([1, 0, 0], dt * 0.13)), this.seen); }
  /** Where a place is on the screen, null when it is on the far side. */
  screen(place: number, up = 0): { x: number; y: number } | null {
    const n = moved(this.seen, this.town.surface.at[place].n), p = moved(this.seen, add(this.spot(place), this.town.surface.at[place].n, up));
    return n[1] < 0.1 && n[2] > -0.5 ? null : this.stage.toScreen(p[0], p[1], p[2]);
  }
}
