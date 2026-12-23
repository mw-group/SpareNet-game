// The picture of the world: sea, islands, sky, the aeroplane and everything a job puts into the air.
// One unit of the stage is ten metres, so that the far islands and the near wing both lie well inside the depth of the
// picture and nothing flickers.

import type { Ctx, Vec2 } from '../../../engine/api/core';
import { stage3d, type Mood, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { Boom } from './boom';
import { solidAt } from './bump';
import { clamp, type PlaneId, type V3 } from './flight';
import { CLOUDS, HOURS } from './look';
import type { Sky, Trip } from './missions';
import { wayIn } from './pilot';
import { field, FIELDS, ground, ISLES, type Field } from './world';

const S = 0.1, RAD = Math.PI / 180;
/** One repeat of the waves, in units, and half the width of the sea that travels along with the viewer. */
const TILE = 14, SEA = 966;

/** Where the propellers sit, and where the pilot's eyes are (metres, from the middle of the aeroplane). */
const FIT: Record<PlaneId, { prop: string; props: V3[]; disc: number; eye: V3; back: number; up: number }> = {
  clover: { prop: 'prop2', props: [[0, -0.17, 2.52]], disc: 0.95, eye: [0, 0.4, 0.35], back: 15, up: 4.3 },
  walnut: { prop: 'prop3', props: [[-2.7, 1.24, 2.08], [2.7, 1.24, 2.08]], disc: 1.15, eye: [0, 0.95, 2.4], back: 25, up: 7 },
  pepper: { prop: 'prop4', props: [[0, -0.1, 2.95]], disc: 0.95, eye: [0, 0.6, 0.1], back: 13, up: 3.7 },
};
export const PLANE_FILES = { clover: 'clover.glb', walnut: 'walnut.glb', pepper: 'pepper.glb', prop2: 'prop2.glb', prop3: 'prop3.glb', prop4: 'prop4.glb', 'in-clover': 'in-clover.glb', 'in-walnut': 'in-walnut.glb', 'in-pepper': 'in-pepper.glb' };
export const ISLE_FILES = Object.fromEntries(ISLES.flatMap((i) => [[`isle-${i.id}`, `isle-${i.id}.glb`], ...(FIELDS.some((f) => f.id === i.id) ? [[`lamps-${i.id}`, `lamps-${i.id}.glb`]] : [])]));

/** Gold balloons of the free flight: near something worth seeing. */
export const BALLOONS: V3[] = [
  [1050, 85, -250], [-520, 190, 740], [640, 60, -560], [-900, 40, -300], [60, 160, 880], [3700, 45, 1080], [4300, 60, 600], [3300, 35, 1500], [-3220, 430, 3310], [-2330, 300, 3440], [-2040, 330, 2840], [-2600, 180, 2150],
  [1400, 130, 3700], [1000, 470, 4450], [1840, 400, 4170], [5480, 100, 4120], [5900, 60, 4750], [-4980, 850, -700], [-3700, 90, -2300], [-5900, 160, -300], [1500, 60, -3480], [1230, 200, -3300], [1900, 90, 2100], [-1900, 130, -1300],
];

const at = (t: Thing, p: V3): void => { t.x = p[0] * S; t.y = p[1] * S; t.z = p[2] * S; };
/** Turn a thing so that its own axes lie along these. */
function lay(t: Thing, r: V3, u: V3, f: V3): void {
  t.rz = Math.asin(clamp(r[1], -1, 1)) / RAD; t.ry = Math.atan2(-r[2], r[0]) / RAD; t.rx = Math.atan2(-f[1], u[1]) / RAD;
}
const mix = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const unit = (a: V3): V3 => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

interface Pose { p: V3; f: V3; r: V3; u: V3 }
export type Look = 'chase' | 'cockpit' | 'tour';

export class View {
  readonly stage: Stage3D;
  look: Look = 'chase';
  /** Lean of the outside view with the wings, 0 to 1. */
  lean = 0;
  sky: Sky;
  /** The middle of the picture, for the effects of the flat layer. */
  eye: V3 = [0, 0, 0];
  private sea: Thing[] = [];
  private clouds: { t: Thing; x: number; z: number }[] = [];
  private lamps: Thing[] = [];
  private body: Thing; private inside: Thing; private shadow: Thing;
  private props: { blades: Thing; disc: Thing }[] = [];
  private spin = 0;
  private rings: { t: Thing; halo: Thing }[] = [];
  private gates: Thing[] = [];
  private slope: Thing[] = [];
  private beam: Thing; private parcel: Thing; private chute: Thing;
  private balloons: Thing[] = [];
  private was: Pose; private now: Pose;
  private yaw = 0; private nod = 0; private first = true;
  /** Where the viewer looks, east and north. */
  private gaze: [number, number] = [0, 1];
  /** The point the outside view looks at. */
  private aim: V3 = [0, 0, 0];
  private step = -1; private way: { f: Field; heading: number } | null = null;
  private turnOf = 0; private hidden = false;
  /** After a crash: the explosion, and where the viewer stands and looks while it burns. */
  private boom: Boom | null = null; private seat: { eye: V3; mark: V3; toEye: V3; toMark: V3 } | null = null;

  constructor(private ctx: Ctx, readonly trip: Trip, private easy: boolean, taken: Set<number> | null = null) {
    this.sky = trip.weather.sky;
    const s = (this.stage = stage3d(ctx, { ...HOURS[this.sky].mood, light: { dir: [0.55, -0.62, 0.42], sun: 0.32, ambient: 0.76 } }));
    this.water();
    for (const i of ISLES) s.add(`isle-${i.id}`, { x: i.x * S, z: i.z * S });
    for (const f of FIELDS) { const i = ISLES.find((q) => q.id === f.id)!; this.lamps.push(s.add(`lamps-${f.id}`, { x: i.x * S, z: i.z * S })); }
    this.sheep();
    this.things();
    const id = trip.plane.type.id, fit = FIT[id];
    this.body = s.add(id, { scale: S });
    this.inside = s.add(`in-${id}`, { held: true, visible: false });
    this.shadow = s.add('shadow', { visible: false });
    s.model('disc', [{ kind: 'cylinder', radius: 1, height: 0.012, sides: 24, color: '#e9eef226', turn: [90, 0, 0] }], 'clear');
    for (const q of fit.props) {
      const hub = s.add(null, { parent: this.body, x: q[0], y: q[1], z: q[2] });
      this.props.push({ blades: s.add(fit.prop, { parent: hub }), disc: s.add('disc', { parent: hub, scale: fit.disc, z: 0.05 }) });
    }
    this.beam = s.add('beam', { visible: false }); this.parcel = s.add('parcel', { visible: false }); this.chute = s.add('chute', { parent: this.parcel });
    if (taken) BALLOONS.forEach((b, n) => { const t = s.add('balloon', { x: b[0] * S, y: b[1] * S, z: b[2] * S, visible: !taken.has(n) }); this.balloons.push(t); });
    this.was = this.now = this.pose();
    this.lights();
  }

  private pose(): Pose { const p = this.trip.plane; return { p: [...p.p], f: [...p.f], r: [...p.r], u: [...p.u] }; }

  private water(): void {
    const s = this.stage, side = SEA * 2;
    // The bed has the colour in which the shallows of the islands end; above it lies the surface, a little see-through.
    s.model('bed', [{ kind: 'box', size: [side, 0.02, side], color: '#2b8fb0', bright: true }], { cut: 90 });
    s.model('waves', [{ kind: 'box', size: [side, 0.004, side], color: '#4aa9c494', bright: true }], { paint: 'clear', image: 'waves', tile: TILE, cut: 90 });
    this.sea = [s.add('bed', { y: -0.72 }), s.add('waves', { y: -0.004 })];
  }

  private sheep(): void {
    const s = this.stage;
    CLOUDS.forEach((image, n) => s.card(`cloud-${n}`, { image, height: 22, origin: 'middle', paint: 'clear' }));
    let seed = 5;
    const next = (): number => { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; return seed / 4294967296; };
    for (let i = 0; i < 46; i++) {
      const x = (next() * 2 - 1) * 900, z = (next() * 2 - 1) * 900, big = 0.8 + next() * 2.1;
      this.clouds.push({ t: s.add(`cloud-${i % CLOUDS.length}`, { x, z, y: 66 + next() * 34 + big * 6, scale: big, face: 'upright' }), x, z });
    }
  }

  private things(): void {
    const s = this.stage;
    s.model('ring', [{ kind: 'ring', radius: 1, thick: 0.055, sides: 36, color: '#ffb52e', bright: true, turn: [90, 0, 0] }], 'shine');
    s.model('ring2', [{ kind: 'ring', radius: 1, thick: 0.04, sides: 36, color: '#ffffff88', bright: true, turn: [90, 0, 0] }], 'clear');
    s.model('halo', [{ kind: 'ring', radius: 1, thick: 0.16, sides: 36, color: '#ffd77a55', bright: true, turn: [90, 0, 0] }], 'clear');
    s.model('gate', [{ kind: 'ring', radius: 1, thick: 0.045, sides: 28, color: '#5fe08cbb', bright: true, turn: [90, 0, 0] }], 'clear');
    s.model('white', [{ kind: 'sphere', radius: 0.32, detail: 5, color: '#fffbe6', bright: true }], 'shine');
    s.model('red', [{ kind: 'sphere', radius: 0.32, detail: 5, color: '#ff4a36', bright: true }], 'shine');
    s.model('beam', [{ kind: 'cylinder', radius: 7, height: 36, sides: 28, color: '#ffcf5a30', bright: true, at: [0, 18, 0] }, { kind: 'ring', radius: 7, thick: 0.28, sides: 36, color: '#ffb52eee', bright: true, at: [0, 0.7, 0] }], 'clear');
    s.model('parcel', [{ kind: 'box', size: [0.24, 0.2, 0.24], color: '#c98f4e' }, { kind: 'box', size: [0.25, 0.21, 0.05], color: '#d8492f' }, { kind: 'box', size: [0.05, 0.21, 0.25], color: '#d8492f' }]);
    s.model('chute', [
      { kind: 'sphere', radius: 0.42, scale: [1, 0.55, 1], detail: 7, color: '#fff6e0', at: [0, 0.72, 0] }, { kind: 'ring', radius: 0.4, thick: 0.035, sides: 16, color: '#d8492f', at: [0, 0.7, 0] },
      ...[0, 90, 180, 270].map((a) => ({ kind: 'cylinder' as const, radius: 0.008, height: 0.68, sides: 4, color: '#e8dcc0', at: [Math.sin(a * RAD) * 0.2, 0.36, Math.cos(a * RAD) * 0.2] as [number, number, number], turn: [Math.cos(a * RAD) * 32, 0, -Math.sin(a * RAD) * 32] as [number, number, number] }))]);
    s.model('balloon', [{ kind: 'sphere', radius: 0.55, scale: [1, 1.15, 1], detail: 9, color: '#ffc83a' }, { kind: 'cylinder', radius: 0.1, top: 0.02, height: 0.14, sides: 6, color: '#d89a1c', at: [0, -0.68, 0] }, { kind: 'cylinder', radius: 0.012, height: 1.1, sides: 4, color: '#fff6e0', at: [0, -1.25, 0] }], 'shine');
    // A soft dark cross under the aeroplane tells how high it still is.
    const half = this.trip.plane.type.half * S, dark = '#0c2030';
    s.model('shadow', [
      { kind: 'box', size: [half * 2, 0.004, half * 0.34], color: `${dark}48`, bright: true }, { kind: 'box', size: [half * 0.26, 0.004, half * 0.62], color: `${dark}48`, bright: true, at: [0, 0, half * 0.48] },
      { kind: 'box', size: [half * 0.26, 0.004, half * 0.9], color: `${dark}48`, bright: true, at: [0, 0, -half * 0.62] }, { kind: 'box', size: [half * 0.62, 0.004, half * 0.2], color: `${dark}48`, bright: true, at: [0, 0, -half * 1.1] }], 'clear');
    for (let i = 0; i < 3; i++) this.rings.push({ t: s.add('ring', { visible: false }), halo: s.add('halo', { visible: false }) });
    for (let i = 0; i < 6; i++) this.gates.push(s.add('gate', { visible: false }));
    for (let i = 0; i < 4; i++) this.slope.push(s.add('white', { visible: false }));
  }

  private lights(): void { for (const l of this.lamps) l.visible = HOURS[this.sky].lamps; }
  weather(sky: Sky, seconds: number): void { this.sky = sky; this.stage.mood(HOURS[sky].mood as Mood, seconds); this.lights(); }
  /** Whether green rings show the way down. */
  help(on: boolean): void { this.easy = on; }
  /** Whether the rings of the job are shown. */
  showRings(on: boolean): void { this.hidden = !on; }
  take(n: number): void { if (this.balloons[n]) this.balloons[n].visible = false; }

  /** The aeroplane breaks up. The viewer draws back a little, calmly, and watches. */
  crash(): void {
    const p = this.trip.plane, at: V3 = [...(p.struck?.at ?? p.p)], w = this.trip.weather.wind, a = (w.from + 180) * RAD;
    this.boom = new Boom(this.stage, this.ctx.random, p.type.id, at, p.v, [Math.sin(a) * w.speed, 0, Math.cos(a) * w.speed], p.struck?.kind === 'sea');
    const fit = FIT[p.type.id], way = Math.hypot(p.v[0], p.v[2]) > 3 ? Math.atan2(p.v[0], p.v[2]) : p.heading * RAD, far = fit.back * 1.3 + 32;
    const eye: V3 = this.look === 'cockpit' ? [p.p[0] - Math.sin(way) * fit.back, p.p[1] + fit.up, p.p[2] - Math.cos(way) * fit.back] : [...this.eye];
    // A place with a free view: a little to the side, higher if the land, a house or a tree is in the way.
    const free = (e: V3): boolean => { for (let k = 0; k < 0.86; k += 0.04) { const q = mix(e, [at[0], at[1] + 5, at[2]], k); if (q[1] < ground(q[0], q[2]).y + 2 || solidAt(q[0], q[1], q[2])) return false; } return true; };
    let toEye: V3 = [0, 0, 0];
    search: for (let up = 11; up <= 95; up += 7) for (const side of [0.35, -0.35, 0.9, -0.9]) { toEye = [at[0] - Math.sin(way + side) * far, at[1] + up, at[2] - Math.cos(way + side) * far]; if (free(toEye)) break search; }
    this.seat = { eye, mark: this.look === 'cockpit' ? [...at] : [...this.aim], toEye, toMark: [at[0], at[1] + 6, at[2]] };
    this.look = 'chase';
  }

  /** Call after every step of the flight. */
  after(): void { this.was = this.now; this.now = this.pose(); }
  /** The aeroplane has been put somewhere else: no gliding over there. */
  jump(): void { this.was = this.now = this.pose(); this.first = true; this.step = -1; }

  /** Call once a frame; `part` is how far the time is between two steps. */
  draw(part: number, dt: number): void {
    const plane = this.trip.plane, a = this.was, b = this.now;
    const p = mix(a.p, b.p, part), f = unit(mix(a.f, b.f, part)), r = unit(mix(a.r, b.r, part)), u = unit(mix(a.u, b.u, part));
    const inside = this.look === 'cockpit';
    at(this.body, p); lay(this.body, r, u, f);
    this.body.visible = !inside && !this.boom; this.inside.visible = inside;
    this.boom?.step(Math.min(dt, 0.05));
    // Turning blades would flicker: above a slow turn only the disc they draw is seen.
    const go = plane.engine ? 0.25 + plane.power : clamp(plane.air / 90, 0, 0.12);
    this.spin = (this.spin + go * 700 * dt) % 360;
    for (const q of this.props) { q.blades.rz = this.spin; q.disc.visible = go > 0.2; q.blades.visible = go < 0.6; }

    this.camera(p, f, r, u, dt);
    // See-through things are painted from far to near by their middles: the sea lies ahead of the viewer, so that it
    // comes before the fire, the smoke and the rings over it.
    for (const s of this.sea) { s.x = Math.round((this.eye[0] * S + this.gaze[0] * 440) / TILE) * TILE; s.z = Math.round((this.eye[2] * S + this.gaze[1] * 440) / TILE) * TILE; }
    for (const c of this.clouds) {
      const ex = this.eye[0] * S, ez = this.eye[2] * S;
      c.t.x = c.x + Math.round((ex - c.x) / 1800) * 1800; c.t.z = c.z + Math.round((ez - c.z) / 1800) * 1800;
    }
    const g = ground(p[0], p[2]), high = p[1] - g.y;
    this.shadow.visible = !inside && !this.boom && high < 220;
    if (this.shadow.visible) {
      // On a slope it lies as the ground does.
      const e = 6, sx = (ground(p[0] + e, p[2]).y - ground(p[0] - e, p[2]).y) / (2 * e), sz = (ground(p[0], p[2] + e).y - ground(p[0], p[2] - e).y) / (2 * e), n = unit([-sx, 1, -sz]);
      const h = Math.atan2(f[0], f[2]), ff = unit([Math.sin(h), Math.sin(h) * sx + Math.cos(h) * sz, Math.cos(h)]), rr: V3 = [n[1] * ff[2] - n[2] * ff[1], n[2] * ff[0] - n[0] * ff[2], n[0] * ff[1] - n[1] * ff[0]];
      at(this.shadow, [p[0], g.y + 0.35, p[2]]); lay(this.shadow, rr, n, ff);
      this.shadow.scale(1 - high / 420);
    }
    this.job(p, dt);
  }

  /** Look from the eye at a point. */
  private see(m: V3): void {
    const e = this.eye, x = m[0] - e[0], z = m[2] - e[2], l = Math.hypot(x, z) || 1;
    this.gaze = [x / l, z / l];
    this.stage.view.look({ x: e[0] * S, y: e[1] * S, z: e[2] * S }, { x: m[0] * S, y: m[1] * S, z: m[2] * S });
  }
  private camera(p: V3, f: V3, r: V3, u: V3, dt: number): void {
    const v = this.stage.view, id = this.trip.plane.type.id, fit = FIT[id];
    if (this.seat) {
      const q = this.seat, k = 1 - Math.exp(-dt * 1.5);
      q.eye = mix(q.eye, q.toEye, k); q.mark = mix(q.mark, q.toMark, k);
      this.eye = [q.eye[0], Math.max(q.eye[1], ground(q.eye[0], q.eye[2]).y + 2.2), q.eye[2]];
      v.fov = 56; v.roll *= 1 - k;
      this.see(q.mark);
      return;
    }
    if (this.look === 'cockpit') {
      const e = fit.eye;
      this.eye = [p[0] + r[0] * e[0] + u[0] * e[1] + f[0] * e[2], p[1] + r[1] * e[0] + u[1] * e[1] + f[1] * e[2], p[2] + r[2] * e[0] + u[2] * e[1] + f[2] * e[2]];
      // Eyes rest a little below the line of the nose.
      const d = unit([f[0] - u[0] * 0.05, f[1] - u[1] * 0.05, f[2] - u[2] * 0.05]);
      v.fov = 58;
      this.see([this.eye[0] + d[0] * 50, this.eye[1] + d[1] * 50, this.eye[2] + d[2] * 50]);
      v.roll = -Math.atan2(-r[1], u[1]) / RAD;
      return;
    }
    if (this.look === 'tour') {
      this.turnOf += dt * 7;
      const a = this.turnOf * RAD, d = fit.back * 0.92;
      this.eye = [p[0] + Math.sin(a) * d, p[1] + d * (0.24 + 0.12 * Math.sin(a * 0.7)), p[2] + Math.cos(a) * d];
      v.fov = 46; v.roll = 0;
      const right: V3 = [-Math.cos(a), 0, Math.sin(a)];
      // The aeroplane keeps to the right half, beside the menu.
      this.see([p[0] - right[0] * d * 0.24, p[1] + d * 0.05, p[2] - right[2] * d * 0.24]);
      return;
    }
    // From behind: turns and climbs are followed softly, the wings' lean hardly or not at all.
    const yaw = Math.atan2(f[0], f[2]), nod = Math.asin(clamp(f[1], -1, 1));
    if (this.first) { this.yaw = yaw; this.nod = nod; this.first = false; }
    const d = Math.atan2(Math.sin(yaw - this.yaw), Math.cos(yaw - this.yaw));
    this.yaw += d * (1 - Math.exp(-dt * 3.4)); this.nod += (nod - this.nod) * (1 - Math.exp(-dt * 2.6));
    const n = this.nod * 0.8, back = fit.back, dir: V3 = [Math.sin(this.yaw) * Math.cos(n), Math.sin(n), Math.cos(this.yaw) * Math.cos(n)];
    const e: V3 = [p[0] - dir[0] * back, p[1] - dir[1] * back + fit.up, p[2] - dir[2] * back];
    e[1] = Math.max(e[1], ground(e[0], e[2]).y + 2.2);
    this.eye = e;
    v.fov = 56; v.roll = -clamp(Math.atan2(-r[1], u[1]) / RAD, -70, 70) * this.lean;
    const m = (this.aim = [p[0] + dir[0] * back * 1.2, p[1] + dir[1] * back * 1.2 + fit.up * 0.55, p[2] + dir[2] * back * 1.2]);
    this.see(m);
  }

  /** Rings, the way down, the circle for the parcel. */
  private job(p: V3, dt: number): void {
    const t = this.trip, s = t.step;
    if (this.step !== t.at) { this.step = t.at; this.way = null; }
    const rings = s?.kind === 'rings' && !this.hidden ? s : null;
    this.rings.forEach((q, i) => {
      const c = rings?.at[t.ring + i], show = Boolean(c);
      q.t.visible = show; q.halo.visible = show && i === 0;
      if (!c || !rings) return;
      const n = t.ring + i, from = rings.at[n - 1] ?? (n ? c : p), to = rings.at[n + 1] ?? c;
      const heading = Math.atan2(to[0] - from[0], to[2] - from[2]) / RAD;
      q.t.model(i ? 'ring2' : 'ring');
      for (const o of [q.t, q.halo]) { at(o, c); o.scale(rings.r * S); }
      // Face the next one, or whoever is still far away.
      const near = Math.hypot(c[0] - p[0], c[2] - p[2]);
      q.t.ry = i || near < 260 ? (n || near < 260 ? heading : q.t.ry) : heading;
      q.halo.ry = q.t.ry;
    });
    const land = s?.kind === 'land' ? field(s.field) : null;
    if (land) {
      const heading = wayIn(t.plane, land, t.weather.wind), far = Math.hypot(land.x - p[0], land.z - p[2]);
      if (!this.way || (far > 2600 && heading !== this.way.heading)) this.way = { f: land, heading };
    } else this.way = null;
    const w = this.way, a = (w?.heading ?? 0) * RAD, out = (m: number, side = 0): V3 => [w!.f.x - Math.sin(a) * (w!.f.length / 2 + m) + Math.cos(a) * side, 0, w!.f.z - Math.cos(a) * (w!.f.length / 2 + m) - Math.sin(a) * side];
    const ahead = w ? -((p[0] - w.f.x) * Math.sin(a) + (p[2] - w.f.z) * Math.cos(a)) - w.f.length / 2 : 0;
    this.gates.forEach((g, i) => {
      const m = 180 + i * 260;
      g.visible = Boolean(w) && this.easy && !t.plane.onGround && ahead > m;
      if (!g.visible || !w) return;
      const q = out(m); q[1] = w.f.y + 3 + (m + 30) * 0.066;
      at(g, q); g.ry = w.heading; g.scale((13 + i * 2.4) * S);
    });
    // Four lamps beside the strip: white is high, red is low, two and two is right.
    const up = w ? Math.atan2(p[1] - t.plane.type.stand - w.f.y, Math.max(1, ahead + 60)) / RAD : 0;
    this.slope.forEach((l, i) => {
      l.visible = Boolean(w);
      if (!w) return;
      const q = out(-60, -(w.f.width / 2 + 14 + i * 7)); q[1] = w.f.y + 2.2;
      at(l, q); l.model(up > [2.6, 3.3, 4.3, 5.2][i] ? 'white' : 'red'); l.scale(0.62);
    });
    this.beam.visible = s?.kind === 'drop';
    if (s?.kind === 'drop') { at(this.beam, [s.x, ground(s.x, s.z).y, s.z]); this.beam.scale(s.r / 70, 1, s.r / 70); this.beam.ry += dt * 6; }
    const c = t.parcels[t.parcels.length - 1];
    this.parcel.visible = Boolean(c);
    if (c) { at(this.parcel, [c.p[0], c.p[1] + 1, c.p[2]]); this.chute.visible = c.open > 0.25 && !c.down; const k = clamp((c.open - 0.25) / 0.5, 0.1, 1); this.chute.scale(k, 0.5 + k * 0.5, k); }
    this.balloons.forEach((o, i) => { o.y = (BALLOONS[i][1] + Math.sin(t.seconds * 0.8 + i) * 1.5) * S; });
  }

  /** The way to land that the green rings show. */
  get landing(): number | null { return this.way?.heading ?? null; }
  /** Where a place in the world is on the screen; null behind the viewer. */
  spot(p: V3): Vec2 | null { return this.stage.toScreen(p[0] * S, p[1] * S, p[2] * S); }
}
