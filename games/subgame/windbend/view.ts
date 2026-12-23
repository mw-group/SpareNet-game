// The picture of a race: land, scenery, weather, riders and what their wheels throw up, and the viewers.
// It only looks at the race and changes nothing in it.

import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Part, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { CAST, type RiderId } from './cast';
import { AIR, type Air } from './look';
import { STUNT, type Race, type Rider } from './rules';
import { apart, gap, groundAt, markAt, place, type Track } from './track';
import type { TrackId } from './tracks';

const DEG = 180 / Math.PI, WHEEL = 0.33;
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
const mix = (a: number, b: number, t: number): number => a + (b - a) * t;
/** How far something eases towards its goal in dt seconds. */
const ease = (rate: number, dt: number): number => 1 - Math.exp(-rate * dt);

export const RIDER_FILES = Object.fromEntries([...CAST.map((c) => [`rider-${c.id}`, `rider-${c.id}.glb`]), ['wheel', 'wheel.glb'], ['spin', 'spin.glb']]);
const KINDS = ['arrow-l', 'arrow-r', 'bamboo', 'boat', 'bollard', 'boulder', 'boulder2', 'box-blue', 'box-blue2', 'box-green', 'box-green2', 'box-red', 'box-red2', 'box-sand', 'box-sand2', 'bush', 'bush2', 'cabin', 'cactus', 'cedar', 'cedar2', 'crag', 'crane', 'drums', 'dry', 'farm', 'fern', 'fir', 'fir2', 'gate', 'house', 'hut', 'lamp', 'lantern', 'lighthouse', 'logs', 'maple', 'moss', 'paperlamp', 'pillar', 'pillar2', 'pine', 'pump', 'pylon', 'rock', 'shed', 'ship', 'shrine', 'tea'];
const IDS: TrackId[] = ['cape', 'cedar', 'mesa', 'harbour', 'pass', 'terraces'];
export const LAND_FILES = Object.fromEntries([...IDS.map((t) => [`land-${t}`, `land-${t}.glb`]), ...KINDS.map((k) => [k, `${k}.glb`])]);
export const SET_FILES = Object.fromEntries(IDS.map((t) => [`set-${t}`, `set-${t}.json`]));
/** What belongs to one road only is fetched when that road is chosen; the cape comes with the title. */
const HERE = new Set<TrackId>(['cape']);
export const LATER = IDS.filter((t) => !HERE.has(t)).flatMap((t) => [`land-${t}`, `set-${t}`]);
export const landHere = (id: TrackId): boolean => HERE.has(id);
export async function fetchLand(ctx: Ctx, id: TrackId): Promise<void> { if (!HERE.has(id)) { await ctx.load([`land-${id}`, `set-${id}`]); HERE.add(id); } }
type Spot = { x: number; y: number; z: number };
/** Low things that nobody makes out from far away. */
const SMALL = /^(bush2?|rock|fern|logs|moss|boulder2|dry|bollard|drums|cactus)$/, SMALL_FAR = 105;
/** From this far on the wheels of a rider are plain discs. */
const PLAIN = 32;
/** And from here on the whole bike with its rider is one piece that only leans. */
const WHOLE = 48;
const DISC: Part[] = [{ kind: 'cylinder', radius: 0.33, height: 0.11, sides: 12, color: '#2b2d34', bright: true, turn: [0, 0, 90] }, { kind: 'cylinder', radius: 0.2, height: 0.12, sides: 8, color: '#565b66', bright: true, turn: [0, 0, 90] }];
const HUBS: [number, number, number][] = [[0, 0.33, -0.7], [0, 0.33, 0.74]];
interface SetOf { kinds: string[]; parts: [number, number, number, number, number, number][][] }

/** Where a rider is drawn; the race goes in whole steps, the picture between them. */
export interface Pose { s: number; d: number; up: number; yaw: number; out: number; lean: number }
const pose = (r: Rider): Pose => ({ s: r.s, d: r.d, up: r.up, yaw: r.yaw, out: r.out, lean: r.lean });
function between(a: Pose, b: Pose, t: number, length: number): Pose {
  const far = gap(length, a.s, b.s);
  // Put somewhere else (after a fall, or by the network): no gliding over there.
  if (Math.abs(far) > 12) return b;
  return { s: a.s + far * t, d: mix(a.d, b.d, t), up: mix(a.up, b.up, t), yaw: mix(a.yaw, b.yaw, t), out: mix(a.out, b.out, t), lean: mix(a.lean, b.lean, t) };
}

/** One rider on a bike: the model with its wheels, its shadow, the light of a slide and the jet of a burst. */
export class Figure {
  readonly root: Thing; private body: Thing; private shadow: Thing; private wheels: { slow: Thing; fast: Thing; plain: Thing }[] = [];
  private whole: Thing; private glow: Thing; private jet: Thing; private jetSize = 0; private glowSize = 0; private turn = 0; private wasDown = false; private nod = 0;
  constructor(stage: Stage3D, id: RiderId) {
    makeThings(stage);
    this.root = stage.add(null);
    this.body = stage.add(`rider-${id}`, { parent: this.root });
    for (const hub of ['hubR', 'hubF']) { const at = this.body.joint(hub); this.wheels.push({ slow: stage.add('wheel', { parent: at }), fast: stage.add('spin', { parent: at, visible: false }), plain: stage.add('disc', { parent: at, visible: false }) }); }
    stage.model(`whole-${id}`, [{ kind: 'glb', name: `rider-${id}`, bright: true }, ...HUBS.flatMap((at) => DISC.map((q): Part => ({ ...q, at })))]);
    this.whole = stage.add(`whole-${id}`, { parent: this.root, visible: false });
    this.shadow = stage.add('shadow');
    this.glow = stage.add('ember-0', { visible: false, face: 'viewer' });
    this.jet = stage.add('jet', { parent: this.body.joint('frame'), visible: false, x: 0.16, y: -0.02, z: -0.62 });
    this.body.play('lean', { speed: 0 }); this.body.time = 0.5;
  }
  /** Stand still in a room and wait. */
  idle(x: number, z: number, ry: number): void { this.root.x = x; this.root.z = z; this.root.ry = ry; this.shadow.x = x; this.shadow.z = z; this.shadow.ry = ry; this.shadow.y = 0.02; this.shadow.rx = 90; this.body.play('wait'); }
  cheer(): void { this.body.play('cheer'); }
  remove(): void { this.root.remove(); this.shadow.remove(); this.glow.remove(); }

  /** `far`: metres to the nearest viewer who has it in the picture; Infinity if there is none. */
  draw(track: Track, r: Rider, p: Pose, dt: number, race: Race, far: number): void {
    const seen = far < Infinity;
    this.root.visible = seen; this.shadow.visible = far < 130;
    if (!seen) this.glow.visible = false;
    const m = markAt(track, p.s), at = place(m, p.d, p.up), low = place(m, p.d, 0.05), slope = Math.atan(m.rise);
    const root = this.root, b = this.body;
    root.x = at.x; root.y = at.y; root.z = at.z;
    root.ry = (m.turn + p.yaw + p.out) * DEG;
    this.nod += ((r.air ? clamp(-r.vy / Math.max(r.v, 12), -0.35, 0.35) : -slope) * DEG - this.nod) * ease(r.air ? 5 : 14, dt);
    root.rx = this.nod;
    root.rz = r.down ? 0 : -p.lean * DEG;
    this.shadow.x = low.x; this.shadow.y = low.y; this.shadow.z = low.z; this.shadow.ry = root.ry; this.shadow.rx = 90 - slope * DEG;
    this.shadow.scale(clamp(1 - p.up * 0.12, 0.4, 1));

    const whole = far > WHOLE && !r.down && !r.air && !r.time;
    if (seen && this.whole.visible !== whole) { this.whole.visible = whole; b.visible = !whole; }
    if (r.down) { if (!this.wasDown) b.play('fall', { loop: false, fade: 0.08, restart: true }); }
    else if (r.air && r.stunt && r.stunt < STUNT) b.play('stunt', { loop: false, fade: 0.05 });
    else if (r.air > 0.08) b.play('air', { loop: false, fade: 0.12 });
    else if (r.v < 2 && race.time < 0.3) b.play('wait', { fade: 0.25 });
    else if (r.time && race.time - r.time < 5) b.play('cheer', { fade: 0.25 });
    else { b.play('lean', { speed: 0, fade: 0.14 }); b.time = clamp(0.5 + p.lean / 1.9, 0.001, 0.999); }
    this.wasDown = r.down > 0;
    if (!seen) return;

    const fast = r.v > 11;
    // A real wheel turns so fast that it seems to jump; the blurred one turns slowly.
    this.turn = (this.turn + (fast ? 90 + r.v * 4 : (r.v / WHEEL) * DEG) * dt) % 360;
    const plain = far > PLAIN;
    if (!whole) for (const w of this.wheels) { w.slow.visible = !fast && !plain; w.fast.visible = fast && !plain; w.plain.visible = plain; if (!plain) (fast ? w.fast : w.slow).rx = this.turn; }

    this.glowSize += ((r.slide && r.charge > 0.12 ? 0.35 + r.charge * 0.5 : 0) - this.glowSize) * ease(10, dt);
    this.glow.visible = this.glowSize > 0.04;
    if (this.glow.visible) {
      const back = m.turn + p.yaw + p.out;
      this.glow.model(r.charge > 0.92 ? 'ember-2' : r.charge > 0.3 ? 'ember-1' : 'ember-0');
      this.glow.x = at.x - Math.sin(back) * 0.95; this.glow.y = at.y + 0.4; this.glow.z = at.z - Math.cos(back) * 0.95; this.glow.scale(this.glowSize);
    }
    this.jetSize += ((r.burst > 0 ? 1 : 0) - this.jetSize) * ease(r.burst > 0 ? 14 : 5, dt);
    this.jet.visible = this.jetSize > 0.05;
    if (this.jet.visible) this.jet.scale(0.6 + 0.4 * this.jetSize, 0.6 + 0.4 * this.jetSize, this.jetSize);
  }
}

const made = new WeakSet<Stage3D>();
function makeThings(s: Stage3D): void {
  if (made.has(s)) return;
  made.add(s);
  s.card('shadow', { image: 'soft', height: 3.3, width: 1.5, origin: 'middle', paint: 'clear', color: '#0c1a24d0' });
  ['#a8d4ff', '#ffb648', '#ff6a1c'].forEach((c, i) => s.card(`ember-${i}`, { image: 'soft', height: 2.3, origin: 'middle', paint: 'glow', color: c }));
  s.model('disc', DISC);
  s.model('jet', [
    { kind: 'cylinder', radius: 0.13, top: 0.01, height: 1.5, sides: 9, color: '#ff8a3080', bright: true, turn: [-90, 0, 0], at: [0, 0, -0.75] },
    { kind: 'cylinder', radius: 0.07, top: 0.01, height: 0.95, sides: 8, color: '#fff0b0c0', bright: true, turn: [-90, 0, 0], at: [0, 0, -0.48] }], 'glow');
}

// ───────── dust, spray, smoke ─────────

const PUFFS = 64;
class Puffs {
  private all: { t: Thing; age: number; life: number; vx: number; vy: number; vz: number; size: number; kind: string; ground: number }[] = [];
  private next = 0; private due: number[] = [];
  constructor(private s: Stage3D, colors: Record<string, string>) {
    for (const [k, c] of Object.entries(colors)) ['c0', '78', '34'].forEach((a, i) => s.card(`${k}-${i}`, { image: k === 'spray' ? 'spray' : 'dust', height: 1.5, origin: 'middle', paint: 'clear', color: c + a }));
    const first = Object.keys(colors)[0];
    for (let i = 0; i < PUFFS; i++) this.all.push({ t: s.add(`${first}-0`, { visible: false, face: 'viewer' }), age: 1, life: 0, vx: 0, vy: 0, vz: 0, size: 1, kind: first, ground: 0 });
  }
  puff(kind: string, x: number, y: number, z: number, vx: number, vy: number, vz: number, size: number, life: number): void {
    const p = this.all[this.next]; this.next = (this.next + 1) % PUFFS;
    Object.assign(p, { kind, vx, vy, vz, size, life, age: 0, ground: y }); p.t.x = x; p.t.y = y + size * 0.22; p.t.z = z; p.t.visible = true; p.t.model(`${kind}-0`); p.t.scale(size * 0.4);
  }
  /** `rate` puffs a second from wheel number `i`: true when one is due. */
  time(i: number, rate: number, dt: number): boolean { const v = (this.due[i] ?? 0) + rate * dt; this.due[i] = v >= 1 ? v - 1 : v; return v >= 1; }
  update(dt: number): void {
    for (const p of this.all) {
      if (p.age >= p.life) continue;
      p.age += dt;
      if (p.age >= p.life) { p.t.visible = false; continue; }
      const k = p.age / p.life, slow = Math.exp(-2.2 * dt);
      p.vx *= slow; p.vz *= slow; p.vy = p.vy * slow - 0.4 * dt;
      const wide = p.size * (0.4 + 0.9 * Math.sqrt(k));
      // It grows out of the ground and not into it.
      p.ground += p.vy * dt; p.t.x += p.vx * dt; p.t.y = p.ground + wide * 0.55; p.t.z += p.vz * dt;
      p.t.scale(wide); p.t.model(`${p.kind}-${k < 0.35 ? 0 : k < 0.7 ? 1 : 2}`);
    }
  }
}

// ───────── rain, snow, wind ─────────

/**
 * Drops around a viewer, in cubes that repeat. They stand still beside the road (only falling), so riding fast lets them fly past.
 * The eight cubes around an eye always touch each other, so each group of drops is one model of all eight.
 */
class Weather {
  private groups: { t: Thing; shown: string }[] = []; private fall = 0; private spots: [number, number, number][][] = []; private sizes: number[][] = [];
  constructor(private s: Stage3D, private kind: 'rain' | 'snow', viewers: number) {
    const B = Weather.BLOCK;
    let seed = 7; const next = (): number => { seed = (Math.imul(seed, 1103515245) + 12345) >>> 0; return seed / 4294967296; };
    for (let g = 0; g < Weather.GROUPS; g++) {
      this.spots.push([]); this.sizes.push([]);
      for (let i = 0; i < Weather.DROPS; i++) { this.spots[g].push([(next() - 0.5) * B, (next() - 0.5) * B, (next() - 0.5) * B]); this.sizes[g].push(0.6 + next() * 0.7); }
      this.build(g, -1);
    }
    for (let v = 0; v < viewers; v++) for (let g = 0; g < Weather.GROUPS; g++) this.groups.push({ t: s.add(`drops-${g}`), shown: `drops-${g}` });
  }
  static readonly BLOCK = 15; static readonly GROUPS = 3; static readonly DROPS = 21; static readonly SETS = 7;
  /** One group of drops, complete or (made when first asked for) with every SETS-th one missing. */
  private build(g: number, without: number): string {
    const name = without < 0 ? `drops-${g}` : `drops-${g}-${without}`, B = Weather.BLOCK, parts: Part[] = [];
    if (this.built.has(name)) return name;
    this.built.add(name);
    this.spots[g].forEach(([x, y, z], i) => {
      if (i % Weather.SETS === without) return;
      const k = this.sizes[g][i];
      for (let n = 0; n < 8; n++) {
        const at: [number, number, number] = [x + (n & 1) * B, y + ((n >> 1) & 1) * B, z + (n >> 2) * B];
        parts.push(this.kind === 'rain' ? { kind: 'box', size: [0.018, 0.75 * k, 0.018], color: '#cfe0f280', bright: true, at } : { kind: 'box', size: [0.05 * k, 0.05 * k, 0.05 * k], turn: [45, 30, 0], color: '#ffffffd8', bright: true, at });
      }
    });
    this.s.model(name, parts, 'clear');
    return name;
  }
  private built = new Set<string>();
  update(eyes: { x: number; y: number; z: number }[], dt: number): void {
    const B = Weather.BLOCK, G = Weather.GROUPS, tall = this.kind === 'rain' ? 0.5 : 0, close = this.kind === 'rain' ? 0.7 : 0.9;
    this.fall = (this.fall + dt * (this.kind === 'rain' ? 17 : 2.2)) % B;
    const cell = (p: number): number => Math.floor(p / B - 0.5) * B + B / 2, off = (d: number): number => Math.abs(d - Math.round(d / B) * B);
    eyes.forEach((e, v) => {
      const x = cell(e.x), y = cell(e.y + this.fall) - this.fall, z = cell(e.z);
      for (let g = 0; g < G; g++) {
        const q = this.groups[v * G + g], t = q.t;
        t.x = x; t.y = y; t.z = z;
        // A drop right before an eye would flash up as a bar over half the picture: it is left out just then.
        const near = this.spots[g].findIndex((p) => eyes.some((o) => Math.hypot(off(x + p[0] - o.x), Math.max(0, off(y + p[1] - o.y) - tall), off(z + p[2] - o.z)) < close));
        const name = this.build(g, near < 0 ? -1 : near % Weather.SETS);
        if (name !== q.shown) { q.shown = name; t.model(name); }
      }
    });
  }
}

/** Thin bright lines beside the road that one rushes past: they show only at high speed. */
class Streaks {
  private all: { t: Thing; s: number }[] = [];
  constructor(s: Stage3D, private track: Track, private n = 9) {
    s.model('streak', [{ kind: 'box', size: [0.02, 0.02, 5], color: '#ffffff4c', bright: true }], 'clear');
    for (let i = 0; i < n; i++) this.all.push({ t: s.add('streak', { visible: false }), s: -1 });
  }
  update(at: number, v: number, extra: number): void {
    const want = clamp((v - 46) / 14 + extra * 0.6, 0, 1) * this.n;
    this.all.forEach((q, i) => {
      if (q.s < 0 || gap(this.track.length, at, q.s) < -4) {
        if (i >= want) { q.t.visible = false; q.s = -1; return; }
        q.s = at + 26 + Math.random() * 46;
        const m = markAt(this.track, q.s), side = Math.random() < 0.5 ? -1 : 1, p = place(m, side * (3 + Math.random() * (m.half + 1)), 0.7 + Math.random() * 3.6);
        Object.assign(q.t, { x: p.x, y: p.y, z: p.z, ry: m.turn * DEG, rx: -Math.atan(m.rise) * DEG, visible: true });
      }
    });
  }
}

// ───────── the viewer of one player ─────────

class Chaser {
  private x = 0; private y = 0; private z = 0; private turn = 0; private high = 0; private lean = 0; private fov = 64; private first = true; private round = 0; private slope = 0;
  eye: Spot = { x: 0, y: 0, z: 0 };
  /** Metres to a place in the picture, Infinity if it lies behind the viewer. */
  far(x: number, z: number): number { const dx = x - this.eye.x, dz = z - this.eye.z; return dx * this.wayX + dz * this.wayZ < -3 ? Infinity : Math.hypot(dx, dz); }
  private wayX = 0; private wayZ = 1;
  close = false;
  constructor(private wide: number) {}
  jump(): void { this.first = true; }
  update(view: { look(e: Spot, t: Spot): void; fov: number; roll: number }, track: Track, r: Rider, p: Pose, dt: number, race: Race): void {
    const m = markAt(track, p.s), at = place(m, p.d, 0), v = r.v, aim = m.turn + p.yaw * 0.8 + p.out * 0.25;
    if (this.first) { this.turn = aim; this.high = at.y; this.slope = m.rise; }
    this.turn += apart(aim, this.turn) * ease(8.5, dt);
    // Heights follow softly: a bump of the road is felt by the bike, not by the eye.
    this.high += (at.y + p.up * 0.45 - this.high) * ease(12, dt);
    this.slope += (m.rise - this.slope) * ease(5, dt);
    this.lean += (p.lean - this.lean) * ease(5, dt);
    this.fov += ((this.wide + clamp(v / 60, 0, 1.2) * 15 + (r.burst > 0 ? 5 : 0)) - this.fov) * ease(3.2, dt);
    this.x = at.x; this.y = this.high; this.z = at.z;
    let back = this.close ? 3.1 : 4.7, up = this.close ? 1.5 : 2.15, side = 0, turn = this.turn;
    if (race.time < 0) { const k = clamp((-race.time - 0.4) / 3, 0, 1), q = k * k * (3 - 2 * k); turn += q * 0.75; back += q * 1.6; up += q * 0.5; }
    // Over the line: the picture walks once around the rider.
    if (r.time) { this.round = Math.min(this.round + dt, 60); const q = clamp(this.round / 2.5, 0, 1); turn += q * q * (3 - 2 * q) * 2.5 + this.round * 0.08; back += q * 0.6; } else this.round = 0;
    side = this.lean * 0.35;
    const fx = Math.sin(turn), fz = Math.cos(turn), rise = r.time ? 0 : clamp(this.slope, -0.22, 0.22);
    this.eye = { x: this.x - fx * back + fz * side, y: this.y + up - rise * back * 0.8, z: this.z - fz * back - fx * side };
    this.wayX = fx; this.wayZ = fz;
    view.look(this.eye, { x: this.x + fx * 5, y: this.y + 1.05 + rise * 5, z: this.z + fz * 5 });
    view.fov = this.fov; view.roll = r.time ? 0 : clamp(this.lean * DEG * 0.13, -7, 7);
    this.first = false;
  }
}

// ───────── the whole ─────────

export class View {
  readonly stage: Stage3D; readonly air: Air;
  readonly figures: Figure[] = [];
  private was: Pose[]; private now: Pose[]; private drawn: Pose[];
  private chasers: Chaser[]; private puffs: Puffs; private drops: Weather | null = null; private streaks: Streaks[];
  private pieces: { t: Thing; x0: number; x1: number; z0: number; z1: number; far: number }[] = []; private due = 0;
  /** `eyes`: the riders whom the viewers follow, one or two. */
  constructor(ctx: Ctx, readonly race: Race, id: TrackId, cast: RiderId[], private eyes: number[]) {
    const air = (this.air = AIR[id]), s = (this.stage = stage3d(ctx, { ...air.mood, light: { dir: [0.5, -0.7, 0.4], sun: 0.36, ambient: 0.74 } })), two = eyes.length > 1;
    if (two) s.split('columns');
    s.add(`land-${id}`);
    this.scenery(ctx, id);
    if (air.sea) {
      s.model('bed', [{ kind: 'box', size: [1600, 0.02, 1600], color: air.sea.color, bright: true }], { cut: 80 });
      s.model('waves', [{ kind: 'box', size: [1600, 0.004, 1600], color: air.sea.waves, bright: true }], { paint: 'clear', image: 'waves', tile: 26, cut: 80 });
      s.add('bed', { x: 260, y: air.sea.y - 0.35, z: 130 }); s.add('waves', { x: 260, y: air.sea.y, z: 130 });
    }
    this.sky(id);
    cast.forEach((c) => this.figures.push(new Figure(s, c)));
    this.puffs = new Puffs(s, { soil: air.soil, spray: '#dbe7f2', smoke: '#efece6', snow: '#ffffff' });
    if (air.rain || air.snow) this.drops = new Weather(s, air.rain ? 'rain' : 'snow', eyes.length);
    this.chasers = eyes.map(() => new Chaser(two ? 66 : 60));
    this.streaks = eyes.map(() => new Streaks(s, race.track, two ? 6 : 9));
    this.was = race.riders.map(pose); this.now = this.was.map((p) => ({ ...p })); this.drawn = this.now;
  }

  /** Everything beside the road, put together in pieces of one draw each. */
  private scenery(ctx: Ctx, id: TrackId): void {
    const set = ctx.data<SetOf>(`set-${id}`), s = this.stage, fog = this.air.mood.fog?.far ?? 440, low = set.kinds.map((k) => SMALL.test(k));
    [false, true].forEach((small) => set.parts.forEach((all, i) => {
      const part = all.filter((p) => low[p[0]] === small), name = `set-${i}${small ? 's' : ''}`;
      if (!part.length) return;
      // Each piece has its own middle, so that what lies outside the picture is not drawn.
      const x0 = part.reduce((a, p) => a + p[1], 0) / part.length, z0 = part.reduce((a, p) => a + p[3], 0) / part.length;
      s.model(name, part.map(([k, x, y, z, ry, size]): Part => ({ kind: 'glb', name: set.kinds[k], at: [x - x0, y, z - z0], turn: [0, ry, 0], scale: size, bright: true })));
      const xs = part.map((p) => p[1]), zs = part.map((p) => p[3]);
      this.pieces.push({ t: s.add(name, { x: x0, z: z0 }), x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs), far: small ? SMALL_FAR : fog + 20 });
    }));
  }
  /** What haze or distance hides is not drawn. */
  private thin(): void {
    for (const p of this.pieces) { const on = this.chasers.some(({ eye }) => Math.hypot(Math.max(p.x0 - eye.x, 0, eye.x - p.x1), Math.max(p.z0 - eye.z, 0, eye.z - p.z1)) < p.far); if (p.t.visible !== on) p.t.visible = on; }
  }

  private sky(id: TrackId): void {
    const color = this.air.clouds; if (!color) return;
    const s = this.stage;
    // One lot for each quarter of the sky, turned towards the middle of the road.
    const lots: Part[][] = [[], [], [], []];
    const cloud = (parts: Part[], n: number, x: number, y: number, z: number, size: number): void => {
      const w = [30, 42, 24][n], a = Math.atan2(x, z), c = Math.cos(a), q = Math.sin(a);
      for (let i = 0; i < 7; i++) { const k = i / 6 - 0.5, r = (1 - Math.abs(k) * 1.3) * w * 0.2 + 2; const u = k * w * 1.5 * size, v = (((i * 5) % 3) - 1) * size; parts.push({ kind: 'sphere', radius: r * size, detail: 6, smooth: true, scale: [1.5, 0.8, 0.5], color, bright: true, turn: [0, a * DEG, 0], at: [x + u * c + v * q, y + (r * 0.5 + ((i * 7) % 3)) * size, z - u * q + v * c] }); }
    };
    const m = this.race.track.marks, cx = (Math.min(...m.map((q) => q.x)) + Math.max(...m.map((q) => q.x))) / 2, cz = (Math.min(...m.map((q) => q.z)) + Math.max(...m.map((q) => q.z))) / 2;
    for (let i = 0; i < 13; i++) { const a = (i * 2.4 + id.length) % 6.28, r = 360 + ((i * 53) % 5) * 26; cloud(lots[Math.floor((a / 6.29) * 4)], i % 3, Math.sin(a) * r, 95 + ((i * 37) % 7) * 11, Math.cos(a) * r, 1 + ((i * 29) % 5) * 0.16); }
    lots.forEach((parts, i) => { if (parts.length) { s.model(`clouds-${i}`, parts, 'shine'); s.add(`clouds-${i}`, { x: cx, z: cz }); } });
  }

  /** After every step of the race. */
  after(): void { this.was = this.now; this.now = this.race.riders.map(pose); }
  /** Riders put elsewhere at once. */
  jump(): void { this.due = 0; this.now = this.race.riders.map(pose); this.was = this.now; this.chasers.forEach((c) => c.jump()); }
  near(on: boolean): void { this.chasers.forEach((c) => { c.close = on; }); }
  at(i: number): Pose { return this.drawn[i]; }

  draw(part: number, dt: number): void {
    const { race, stage } = this, t = race.track;
    this.drawn = this.now.map((p, i) => between(this.was[i], p, part, t.length));
    this.eyes.forEach((who, n) => { this.chasers[n].update(stage.views[n], t, race.riders[who], this.drawn[who], dt, race); this.streaks[n].update(this.drawn[who].s, race.riders[who].v, race.riders[who].burst > 0 ? 1 : 0); });
    if (this.due-- <= 0) { this.due = 12; this.thin(); }
    const haze = this.air.mood.fog?.far ?? 440;
    race.riders.forEach((r, i) => {
      const p = this.drawn[i], at = place(markAt(t, p.s), p.d), far = Math.min(...this.chasers.map((c) => c.far(at.x, at.z)));
      this.figures[i].draw(t, r, p, dt, race, far < haze ? far : Infinity);
      if (dt) this.throwUp(r, i, dt);
    });
    this.puffs.update(dt);
    this.drops?.update(this.chasers.map((c) => c.eye), dt);
  }

  /** What the rear wheel leaves behind: dust, snow, spray or the smoke of rubber. */
  private throwUp(r: Rider, i: number, dt: number): void {
    if (r.air || r.v < 9 || r.down < 0) return;
    const t = this.race.track, p = this.drawn[i];
    // Nobody looks at the dust of someone far away.
    if (!this.eyes.some((e) => Math.abs(gap(t.length, this.drawn[e].s, p.s)) < 45)) return;
    const ground = r.off ? 'dirt' : groundAt(t, r.s), hard = (r.slide ? 1 : 0) + r.hands.brake * 0.6 + (r.down ? 1 : 0);
    const rate = ground === 'road' ? hard * 15 : 5 + hard * 13 + (r.off ? 6 : 0);
    if (!rate || !this.puffs.time(i, rate * (this.eyes.includes(i) ? 1 : 0.4), dt)) return;
    const m = markAt(t, p.s), at = place(m, p.d), a = m.turn + p.yaw + p.out, side = (Math.random() - 0.5) * 1.6 - r.slide * 1.8;
    const kind = r.off || ground === 'dirt' ? 'soil' : ground === 'snow' ? 'snow' : ground === 'wet' ? 'spray' : 'smoke';
    this.puffs.puff(kind, at.x - Math.sin(a) * 0.95, at.y - 0.05, at.z - Math.cos(a) * 0.95, Math.sin(a) * r.v * 0.3 + Math.cos(a) * side, 0.7 + Math.random() * 0.9, Math.cos(a) * r.v * 0.3 - Math.sin(a) * side, kind === 'smoke' ? 0.42 + hard * 0.16 : 0.65 + hard * 0.4, kind === 'spray' ? 0.42 : kind === 'smoke' ? 0.45 : 0.6 + Math.random() * 0.4);
  }
  /** A ring of puffs: landing, wall, crash. */
  burst(i: number, n: number, size: number): void {
    const t = this.race.track, p = this.now[i], m = markAt(t, p.s), at = place(m, p.d), ground = groundAt(t, p.s), kind = Math.abs(p.d) > m.half || ground === 'dirt' ? 'soil' : ground === 'snow' ? 'snow' : ground === 'wet' ? 'spray' : 'smoke', v = this.race.riders[i].v * 0.6;
    for (let k = 0; k < n; k++) { const a = (k / n) * 6.28; this.puffs.puff(kind, at.x + Math.sin(a) * 0.4, at.y - 0.05, at.z + Math.cos(a) * 0.4, Math.sin(a) * 3 + Math.sin(m.turn) * v, 0.8 + Math.random(), Math.cos(a) * 3 + Math.cos(m.turn) * v, size, 0.6 + Math.random() * 0.3); }
  }
}
