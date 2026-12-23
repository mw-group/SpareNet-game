// The picture of a race: the desk, what stands on it, the karts, what flies about, and the viewers.
// It only looks at the race and changes nothing in it.

import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Part, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { CAST, type RiderId } from './cast';
import { AIR, type Air } from './look';
import { BOXES, type Drop, type Race, type Rider } from './rules';
import { apart, gap, markAt, place, type Track } from './track';
import type { TrackId } from './tracks';

const DEG = 180 / Math.PI;
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
const mix = (a: number, b: number, t: number): number => a + (b - a) * t;
/** How far something eases towards its goal in dt seconds. */
const ease = (rate: number, dt: number): number => 1 - Math.exp(-rate * dt);

export const RIDER_FILES = Object.fromEntries([...CAST.map((c) => [`kart-${c.id}`, `kart-${c.id}.glb`]), ...['axle', 'star', 'parcel', 'flyer', 'sticky', 'windup'].map((n) => [n, `${n}.glb`])]);
const KINDS = 'arch arrow-l arrow-r bookpile bookrow brushes button calc clip clock coins cookie crane die die2 envelope eraser gate globe inkwell jar keyboard lamp lens marble marble2 mug notes notes2 pan pan2 pan3 pencil pencil2 phone pin plant scissors sharpener stamp stapler tape tapeup tube'.split(' ');
const IDS: TrackId[] = ['mat', 'books', 'ink', 'paint', 'atlas', 'lamp'];
export const LAND_FILES = Object.fromEntries([...IDS.map((t) => [`land-${t}`, `land-${t}.glb`]), ...KINDS.map((k) => [k, `${k}.glb`])]);
export const SET_FILES = Object.fromEntries(IDS.map((t) => [`set-${t}`, `set-${t}.json`]));
/** What belongs to one track only is fetched when that track is chosen; the cutting mat comes with the title. */
const HERE = new Set<TrackId>(['mat']);
export const LATER = IDS.filter((t) => !HERE.has(t)).flatMap((t) => [`land-${t}`, `set-${t}`]);
export const landHere = (id: TrackId): boolean => HERE.has(id);
export async function fetchLand(ctx: Ctx, id: TrackId): Promise<void> { if (!HERE.has(id)) { await ctx.load([`land-${id}`, `set-${id}`]); HERE.add(id); } }
type Spot = { x: number; y: number; z: number };
/** Low things that nobody makes out from far away. */
const SMALL = /^(clip|die2?|pin|sharpener|button|stamp|marble2?|coins|eraser)$/, SMALL_FAR = 105;
interface SetOf { kinds: string[]; parts: [number, number, number, number, number, number][][] }

/** Where a kart is drawn; the race goes in whole steps, the picture between them. */
export interface Pose { s: number; d: number; up: number; yaw: number; out: number }
const pose = (r: Rider): Pose => ({ s: r.s, d: r.d, up: r.up, yaw: r.yaw, out: r.out });
function between(a: Pose, b: Pose, t: number, length: number): Pose {
  const far = gap(length, a.s, b.s);
  // Put somewhere else by the network: no gliding over there.
  if (Math.abs(far) > 8) return b;
  return { s: a.s + far * t, d: mix(a.d, b.d, t), up: mix(a.up, b.up, t), yaw: mix(a.yaw, b.yaw, t), out: mix(a.out, b.out, t) };
}

/** One driver in a kart, with everything that can happen to them: sparks, push, bubble, key, note, stars. */
export class Figure {
  readonly root: Thing; private body: Thing; private shadow: Thing; private axles: Thing[]; private sparks: Thing[]; private jet: Thing; private extra: Partial<Record<'bubble' | 'rim' | 'windup' | 'sticky' | 'stars' | 'pair', Thing>> = {}; private whole: Thing | null = null; private wrapped = 0;
  private jetSize = 0; private glow = 0; private turn = 0; private lean = 0; private nod = 0; private spun = 0; private squash = 0; private wasAir = false; private clip = ''; private t = 0;
  /** `own`: a viewer follows it, so it always has all its parts. */
  constructor(private stage: Stage3D, private id: RiderId, private own = true) {
    makeThings(stage);
    this.root = stage.add(null);
    this.body = stage.add(`kart-${id}`, { parent: this.root });
    this.axles = [0.52, -0.52].map((z) => stage.add('axle', { parent: this.root, y: 0.32, z }));
    this.shadow = stage.add('shadow');
    this.sparks = [-0.5, 0.5].map((x) => stage.add('spark-0', { parent: this.root, visible: false, face: 'viewer', x, y: 0.5, z: -0.95 }));
    this.jet = stage.add('jet', { parent: this.root, visible: false, y: 0.42, z: -0.85 });
    this.show('lean');
  }
  private show(clip: string): void {
    if (clip === this.clip) return;
    this.clip = clip;
    if (clip === 'lean') this.body.play('lean', { speed: 0, fade: 0.14 }); else this.body.play(clip, { loop: clip === 'idle' || clip === 'cheer', fade: 0.14, restart: true });
  }
  /** Stand still in a room and wait. */
  idle(x: number, z: number, ry: number): void { this.root.x = x; this.root.z = z; this.root.ry = ry; this.shadow.x = x; this.shadow.z = z; this.shadow.ry = ry; this.shadow.y = 0.02; this.shadow.rx = 90; if (this.clip !== 'cheer') this.show('idle'); }
  cheer(): void { this.show('cheer'); }
  remove(): void { this.root.remove(); this.shadow.remove(); }
  /** Something that is there only now and then is made when it is first needed. */
  private wear(name: 'bubble' | 'rim' | 'windup' | 'sticky' | 'stars' | 'pair', on: boolean): Thing | null {
    let t = this.extra[name];
    if (!t) { if (!on) return null; const at = { pair: { y: 0.32 }, bubble: { y: 0.75 }, rim: { y: 0.8, face: 'viewer' as const }, windup: { y: 0.95, z: -0.95 }, sticky: { y: 1.28, z: 0.12, rx: -12 }, stars: { y: 1.95, z: -0.2 } }[name]; t = this.extra[name] = this.stage.add(name, { parent: this.root, ...at }); }
    if (t.visible !== on) t.visible = on;
    return on ? t : null;
  }

  /** `far`: metres to the nearest viewer who has it in the picture; Infinity if there is none. */
  draw(track: Track, r: Rider, p: Pose, dt: number, race: Race, far: number): void {
    const seen = far < Infinity;
    this.root.visible = seen; this.shadow.visible = far < 110;
    this.t += dt;
    if (r.spin) this.spun += dt * 640 * clamp(r.spin * 1.6, 0.25, 1); else { const to = Math.round(this.spun / 360) * 360; this.spun += (to - this.spun) * ease(9, dt); if (Math.abs(to - this.spun) < 0.5) this.spun = 0; }
    if (this.wasAir && !r.air) this.squash = 1;
    this.wasAir = r.air > 0.12;
    this.squash = Math.max(0, this.squash - dt * 4.5);
    if (!seen) return;
    const m = markAt(track, p.s), at = place(m, p.d, p.up), low = place(m, p.d, 0.09), slope = Math.atan(m.rise), root = this.root;
    root.x = at.x; root.y = at.y; root.z = at.z;
    root.ry = (m.turn + p.yaw + p.out) * DEG + this.spun;
    this.nod += ((r.air ? clamp(-r.vy / 26, -0.3, 0.3) : -slope) * DEG - (r.burst > 0 && !r.air ? 2.5 : 0) - this.nod) * ease(r.air ? 6 : 14, dt);
    root.rx = this.nod;
    const bank = r.slide ? r.slide * 0.75 + r.hands.steer * 0.25 : clamp(r.hands.steer, -1, 1) * clamp(r.v / 16, 0, 1) * 0.7;
    this.lean += (bank - this.lean) * ease(9, dt);
    root.rz = -m.bank * DEG * Math.cos(p.yaw + p.out) + this.lean * 4;
    const q = this.squash * this.squash * 0.16; root.scale(1 + q * 0.5, 1 - q, 1 + q * 0.5);
    this.shadow.x = low.x; this.shadow.y = low.y; this.shadow.z = low.z; this.shadow.ry = root.ry; this.shadow.rx = 90 - slope * DEG;
    this.shadow.scale(clamp(1 - p.up * 0.12, 0.45, 1));

    if (r.spin) this.show('hit');
    else if (r.time && race.time - r.time < 6) this.show('cheer');
    else if (r.air > 0.2) this.show('air');
    else if (r.v < 1 && race.time < 0.3) this.show('idle');
    else { this.show('lean'); this.body.time = clamp(0.5 + this.lean * 0.5, 0.001, 0.999); }

    // Wheels turning at their true speed seem to jump: from some speed on they only roll calmly.
    this.turn = (this.turn + Math.min((r.v / 0.32) * DEG, 520) * dt) % 360;
    // Of the others one sees the wheels roll only from near by, and from far away not even the driver move.
    const near = this.own || far < WHEELS, whole = !this.own && far > WHOLE;
    this.axles.forEach((a, i) => { a.visible = near; if (!near) return; a.rx = this.turn; if (i === 0) a.ry = clamp(this.lean * 28, -26, 26); });
    this.wear('pair', !near && !whole);
    if (whole && !this.whole) { wholeKart(this.stage, this.id); this.whole = this.stage.add(`whole-${this.id}`, { parent: this.root }); }
    if (this.whole) this.whole.visible = whole;
    this.body.visible = !whole;

    this.glow += ((r.slide && !r.air ? 0.5 + r.level * 0.28 : 0) - this.glow) * ease(12, dt);
    this.sparks.forEach((s, i) => { s.visible = this.glow > 0.06; if (s.visible) { s.model(`spark-${r.level}`); s.scale(this.glow * (1 + 0.12 * Math.sin(this.t * 9 + i * 2))); } });
    this.jetSize += ((r.burst > 0 || r.key > 0 ? 1 : 0) - this.jetSize) * ease(r.burst > 0 ? 14 : 6, dt);
    this.jet.visible = this.jetSize > 0.05;
    if (this.jet.visible) this.jet.scale(0.6 + 0.4 * this.jetSize, 0.6 + 0.4 * this.jetSize, this.jetSize);

    // The wrap shows for a moment when it is put on; then a thin rim is left, so that kart and road stay in sight.
    this.wrapped = r.bubble ? this.wrapped + dt : 0;
    const wrap = this.wear('bubble', r.bubble && this.wrapped < 0.9); if (wrap) { const k = this.wrapped / 0.9; wrap.scale(0.7 + 0.45 * Math.sin(k * Math.PI) + 0.3 * k); }
    this.wear('rim', r.bubble && this.wrapped >= 0.9);
    const key = this.wear('windup', r.key > 0); if (key) key.rz = this.t * 300;
    this.wear('sticky', r.note > 0);
    const stars = this.wear('stars', r.spin > 0); if (stars) stars.ry = this.t * 200 - this.spun;
  }
}

/** Metres from which the wheels of others stand still, and from which a kart and its driver are one piece. */
const WHEELS = 15, WHOLE = 34;
function wholeKart(s: Stage3D, id: RiderId): void {
  s.model(`whole-${id}`, [{ kind: 'glb', name: `kart-${id}`, bright: true }, ...[0.52, -0.52].map((z): Part => ({ kind: 'glb', name: 'axle', at: [0, 0.32, z], bright: true }))]);
}
const made = new WeakSet<Stage3D>();
function makeThings(s: Stage3D): void {
  if (made.has(s)) return;
  made.add(s);
  s.card('shadow', { image: 'soft', height: 2.7, width: 1.9, origin: 'middle', paint: 'clear', color: '#24180fc8' });
  ['#fff6dc', '#59c8ff', '#ffb52e', '#ff5a78'].forEach((c, i) => s.card(`spark-${i}`, { image: 'soft', height: 1.15, origin: 'middle', paint: 'glow', color: c }));
  s.model('jet', [
    { kind: 'cylinder', radius: 0.27, top: 0.05, height: 1.05, sides: 10, color: '#ff9a3c80', bright: true, turn: [-90, 0, 0], at: [0, 0, -0.52] },
    { kind: 'cylinder', radius: 0.15, top: 0.03, height: 0.62, sides: 8, color: '#fff2bcc8', bright: true, turn: [-90, 0, 0], at: [0, 0, -0.3] }], 'glow');
  s.model('bubble', [{ kind: 'sphere', radius: 1.35, detail: 10, smooth: true, scale: [0.95, 0.9, 1.05], color: '#bfe8ff48', bright: true }], 'clear');
  s.model('rim', [{ kind: 'ring', radius: 1.2, thick: 0.03, sides: 32, color: '#d6f1ffb0', bright: true, turn: [90, 0, 0] }], 'clear');
  s.model('pair', [0.52, -0.52].map((z): Part => ({ kind: 'glb', name: 'axle', at: [0, 0, z], bright: true })));
  s.model('stars', [0, 1, 2].map((i): Part => ({ kind: 'box', size: [0.24, 0.24, 0.07], color: i % 2 ? '#fff2b0' : '#ffd23c', bright: true, turn: [0, i * 120, 45], at: [Math.sin(i * 2.094) * 0.5, 0, Math.cos(i * 2.094) * 0.5] })), 'shine');
  s.model('string', [{ kind: 'box', size: [0.09, 0.09, 1], color: '#43c0c8', bright: true, at: [0, 0, 0.5] }], 'shine');
  s.model('puddle', [{ kind: 'cylinder', radius: 1.9, height: 0.03, sides: 20, color: '#22327a', bright: true }, { kind: 'cylinder', radius: 1.6, height: 0.05, sides: 20, color: '#2a3f94', bright: true }, { kind: 'cylinder', radius: 0.34, height: 0.07, sides: 12, color: '#7f95e0', bright: true, at: [-0.6, 0, 0.6] }]);
}

// ───────── dust, spray, smoke ─────────

const PUFFS = 18; // of each kind: a thing that changes its model costs more than one that only moves
class Puffs {
  private all: { t: Thing; age: number; life: number; vx: number; vy: number; vz: number; size: number; kind: string; ground: number; step: number }[] = [];
  private next: Record<string, number> = {}; private due: number[] = [];
  constructor(private s: Stage3D, colors: Record<string, string>) {
    for (const [k, c] of Object.entries(colors)) ['e0', '90', '40'].forEach((a, i) => s.card(`${k}-${i}`, { image: k === 'spray' ? 'soft' : 'dust', height: 1.5, origin: 'middle', paint: 'clear', color: c + a }));
    for (const kind of Object.keys(colors)) { this.next[kind] = this.all.length; for (let i = 0; i < PUFFS; i++) this.all.push({ t: s.add(`${kind}-0`, { visible: false, face: 'viewer' }), age: 1, life: 0, vx: 0, vy: 0, vz: 0, size: 1, kind, ground: 0, step: 0 }); }
  }
  puff(kind: string, x: number, y: number, z: number, vx: number, vy: number, vz: number, size: number, life: number): void {
    const n = this.next[kind], p = this.all[n]; this.next[kind] = (n + 1) % PUFFS ? n + 1 : n + 1 - PUFFS;
    Object.assign(p, { step: 0, vx, vy, vz, size, life, age: 0, ground: y }); p.t.x = x; p.t.y = y + size * 0.22; p.t.z = z; p.t.visible = true; p.t.model(`${kind}-0`); p.t.scale(size * 0.4);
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
      const step = k < 0.35 ? 0 : k < 0.7 ? 1 : 2;
      p.t.scale(wide); if (step !== p.step) p.t.model(`${p.kind}-${(p.step = step)}`);
    }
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
    const want = clamp((v - 29) / 5 + extra * 0.4, 0, 1) * this.n;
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
  private x = 0; private y = 0; private z = 0; private turn = 0; private high = 0; private fov = 64; private first = true; private round = 0; private slope = 0; private side = 0;
  eye: Spot = { x: 0, y: 0, z: 0 };
  /** Metres to a place in the picture, Infinity if it lies behind the viewer. */
  far(x: number, z: number): number { const dx = x - this.eye.x, dz = z - this.eye.z; return dx * this.wayX + dz * this.wayZ < -3 ? Infinity : Math.hypot(dx, dz); }
  private wayX = 0; private wayZ = 1;
  constructor(private wide: number) {}
  jump(): void { this.first = true; }
  update(view: { look(e: Spot, t: Spot): void; fov: number; roll: number }, track: Track, r: Rider, p: Pose, dt: number, race: Race): void {
    const m = markAt(track, p.s), at = place(m, p.d, 0), ahead = markAt(track, p.s + 7), aim = m.turn + apart(ahead.turn, m.turn) * 0.35 + p.yaw * 0.55 + p.out * 0.2;
    if (this.first) { this.turn = aim; this.high = at.y; this.slope = m.rise; }
    this.turn += apart(aim, this.turn) * ease(6.5, dt);
    // Heights follow softly: a hop is made by the kart, not by the eye.
    this.high += (at.y + Math.max(0, p.up - 0.5) * 0.5 - this.high) * ease(9, dt);
    this.slope += (m.rise - this.slope) * ease(4.5, dt);
    this.side += (r.slide * 0.55 - this.side) * ease(3, dt);
    this.fov += (this.wide + clamp(r.v / 27, 0, 1.4) * 6 + (r.burst > 0 || r.key > 0 ? 5 : 0) - this.fov) * ease(3.2, dt);
    this.x = at.x; this.y = this.high; this.z = at.z;
    let back = 5.1, up = 2.75, turn = this.turn;
    if (race.time < 0) { const k = clamp((-race.time - 0.4) / 3, 0, 1), q = k * k * (3 - 2 * k); turn += q * 0.8; back += q * 2; up += q * 0.4; }
    // Over the line: the picture walks once around the kart.
    if (r.time) { this.round = Math.min(this.round + dt, 60); const q = clamp(this.round / 2.5, 0, 1); turn += q * q * (3 - 2 * q) * 2.6 + this.round * 0.08; back += q * 0.4; up -= q * 0.7; } else this.round = 0;
    const fx = Math.sin(turn), fz = Math.cos(turn), rise = r.time ? 0 : clamp(this.slope, -0.3, 0.3);
    this.eye = { x: this.x - fx * back + fz * this.side, y: this.y + up - rise * back * 0.8, z: this.z - fz * back - fx * this.side };
    this.wayX = fx; this.wayZ = fz;
    view.look(this.eye, { x: this.x + fx * 5, y: this.y + 0.9 + rise * 5, z: this.z + fz * 5 });
    view.fov = this.fov;
    this.first = false;
  }
}

// ───────── the whole ─────────

export class View {
  readonly stage: Stage3D; readonly air: Air;
  readonly figures: Figure[] = [];
  private was: Pose[]; private now: Pose[]; private drawn: Pose[];
  private chasers: Chaser[]; private puffs: Puffs; private streaks: Streaks[];
  private pieces: { t: Thing; x0: number; x1: number; z0: number; z1: number; far: number }[] = []; private due = 0;
  private stars: { t: Thing; x: number; y: number; z: number; size: number }[] = [];
  private boxes: { t: Thing; row: number; box: number; x: number; y: number; z: number; size: number }[] = []; private flying = new Map<number, { t: Thing; s: number; d: number; up: number }>(); private hooks: (Thing | null)[] = []; private t = 0;
  /** `eyes`: the drivers whom the viewers follow, one or two. */
  constructor(ctx: Ctx, readonly race: Race, id: TrackId, cast: RiderId[], private eyes: number[]) {
    const air = (this.air = AIR[id]), s = (this.stage = stage3d(ctx, { ...air.mood, light: { dir: [0.55, -0.62, -0.5], sun: 0.5, ambient: 0.66 } })), two = eyes.length > 1, t = race.track;
    if (two) s.split('columns');
    s.add(`land-${id}`);
    this.scenery(ctx, id);
    cast.forEach((c, i) => this.figures.push(new Figure(s, c, eyes.includes(i))));
    this.puffs = new Puffs(s, { fluff: air.fluff, spray: '#3a50a8', smoke: '#fffaf0', paper: '#e0b47c' });
    t.plan.parcels.forEach((at, row) => { const m = markAt(t, at); BOXES.forEach((q, box) => { const p = place(m, q * m.half); this.boxes.push({ t: s.add('parcel', { x: p.x, y: p.y, z: p.z, visible: false }), row, box, ...p, size: 1 }); }); });
    this.stars = (t.plan.stars ?? []).map((q) => { const p = place(markAt(t, q.s), q.d); return { t: s.add('star', { x: p.x, y: p.y + 0.75, z: p.z, visible: false }), ...p, size: 1 }; });
    this.chasers = eyes.map(() => new Chaser(two ? 66 : 58));
    this.streaks = eyes.map(() => new Streaks(s, t, two ? 6 : 9));
    this.was = race.riders.map(pose); this.now = this.was.map((p) => ({ ...p })); this.drawn = this.now;
  }

  /** Everything beside the road, put together in pieces of one draw each. */
  private scenery(ctx: Ctx, id: TrackId): void {
    const set = ctx.data<SetOf>(`set-${id}`), s = this.stage, fog = this.air.mood.fog?.far ?? 340, low = set.kinds.map((k) => SMALL.test(k));
    [false, true].forEach((small) => set.parts.forEach((all, i) => {
      const part = all.filter((p) => low[p[0]] === small), name = `set-${i}${small ? 's' : ''}`;
      if (!part.length) return;
      const x0 = part.reduce((a, p) => a + p[1], 0) / part.length, z0 = part.reduce((a, p) => a + p[3], 0) / part.length;
      s.model(name, part.map(([k, x, y, z, ry, size]): Part => ({ kind: 'glb', name: set.kinds[k], at: [x - x0, y, z - z0], turn: [0, ry, 0], scale: size, bright: true })));
      const xs = part.map((p) => p[1]), zs = part.map((p) => p[3]);
      this.pieces.push({ t: s.add(name, { x: x0, z: z0 }), x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs), far: small ? SMALL_FAR : fog + 30 });
    }));
  }
  /** What haze or distance hides is not drawn. */
  private thin(): void {
    for (const p of this.pieces) { const on = this.chasers.some(({ eye }) => Math.hypot(Math.max(p.x0 - eye.x, 0, eye.x - p.x1), Math.max(p.z0 - eye.z, 0, eye.z - p.z1)) < p.far); if (p.t.visible !== on) p.t.visible = on; }
  }

  /** After every step of the race. */
  after(): void { this.was = this.now; this.now = this.race.riders.map(pose); }
  /** Karts put elsewhere at once. */
  jump(): void { this.due = 0; this.now = this.race.riders.map(pose); this.was = this.now; this.chasers.forEach((c) => c.jump()); }
  at(i: number): Pose { return this.drawn[i]; }

  draw(part: number, dt: number): void {
    const { race, stage } = this, t = race.track;
    this.t += dt;
    this.drawn = this.now.map((p, i) => between(this.was[i], p, part, t.length));
    this.eyes.forEach((who, n) => { const r = race.riders[who]; this.chasers[n].update(stage.views[n], t, r, this.drawn[who], dt, race); this.streaks[n].update(this.drawn[who].s, r.v, r.burst > 0 || r.key > 0 ? 1 : 0); });
    if (this.due-- <= 0) { this.due = 12; this.thin(); }
    const haze = 200, near = (x: number, z: number): number => Math.min(...this.chasers.map((c) => c.far(x, z)));
    race.riders.forEach((r, i) => {
      const p = this.drawn[i], at = place(markAt(t, p.s), p.d), far = near(at.x, at.z);
      this.figures[i].draw(t, r, p, dt, race, far < haze ? far : Infinity);
      if (dt) this.throwUp(r, i, dt);
      this.hook(r, i);
    });
    // Parcels turn slowly on their spot and grow back after a while.
    for (const b of this.boxes) {
      const gone = race.away[b.row][b.box] > race.time, on = !gone && near(b.x, b.z) < 95;
      b.size = gone ? 0 : Math.min(1, b.size + dt * 3);
      if (b.t.visible !== on) b.t.visible = on;
      if (on) { b.t.ry = this.t * 50 + b.box * 40; b.t.y = b.y + 0.14 + 0.1 * Math.sin(this.t * 2 + b.box); b.t.scale(Math.max(0.01, b.size)); }
    }
    this.stars.forEach((b, i) => {
      const gone = race.picked[i] > race.time, on = !gone && near(b.x, b.z) < 62;
      b.size = gone ? 0 : Math.min(1, b.size + dt * 3);
      if (b.t.visible !== on) b.t.visible = on;
      if (on) { b.t.ry = this.t * 110 + i * 40; b.t.scale(Math.max(0.01, b.size)); }
    });
    this.things(dt);
    this.puffs.update(dt);
  }

  /** Erasers, planes, notes and puddles. */
  private things(dt: number): void {
    const { race, stage } = this, t = race.track, live = new Set<number>();
    for (const d of race.drops) {
      live.add(d.id);
      let f = this.flying.get(d.id);
      if (!f) { f = { t: stage.add({ eraser: 'eraser', plane: 'flyer', note: 'sticky', ink: 'puddle' }[d.kind]), s: d.s, d: d.d, up: d.up }; this.flying.set(d.id, f); }
      this.put(f.t, d, t, dt);
    }
    for (const [id, f] of this.flying) if (!live.has(id)) { f.t.remove(); this.flying.delete(id); }
  }
  private put(x: Thing, d: Drop, t: Track, dt: number): void {
    const m = markAt(t, d.s), p = place(m, d.d, d.up);
    x.x = p.x; x.z = p.z; x.y = p.y + (d.kind === 'ink' ? 0.13 : d.kind === 'note' ? 0.2 : 0); x.rx = -Math.atan(m.rise) * DEG;
    if (d.kind === 'eraser') { x.ry += dt * 420; x.scale(0.36); }
    else if (d.kind === 'plane') { x.ry = (m.turn + Math.sin(d.age * 5) * 0.1) * DEG; x.rz = Math.sin(d.age * 5) * 10; }
    else if (d.kind === 'note') { x.rx -= 90; x.ry = m.turn * DEG; x.scale(2.6 * Math.min(1, 0.3 + d.age * 4)); }
    else x.scale(Math.min(1, 0.25 + d.age * 2.5));
  }
  /** The wire between a kart and the one its paper clip has caught. */
  private hook(r: Rider, i: number): void {
    const on = r.hook > 0 && r.aim >= 0 && !!this.drawn[r.aim];
    if (!on) { if (this.hooks[i]) this.hooks[i]!.visible = false; return; }
    const w = (this.hooks[i] ??= this.stage.add('string')), t = this.race.track, a = this.drawn[i], b = this.drawn[r.aim], p = place(markAt(t, a.s), a.d, a.up + 0.6), q = place(markAt(t, b.s), b.d, b.up + 0.5);
    const dx = q.x - p.x, dy = q.y - p.y, dz = q.z - p.z, flat = Math.hypot(dx, dz);
    w.visible = true; w.x = p.x; w.y = p.y; w.z = p.z; w.ry = Math.atan2(dx, dz) * DEG; w.rx = -Math.atan2(dy, flat) * DEG; w.scale(1, 1, Math.hypot(flat, dy));
  }

  /** What the wheels leave behind: smoke on paper, fluff on felt, drops of ink. */
  private throwUp(r: Rider, i: number, dt: number): void {
    if (r.air || r.v < 6) return;
    const t = this.race.track, p = this.drawn[i];
    if (!this.eyes.some((e) => Math.abs(gap(t.length, this.drawn[e].s, p.s)) < 50)) return;
    const wet = r.ground === 'ink', hard = (r.slide ? 0.8 : 0) + r.hands.brake * 0.5 + (r.spin ? 1 : 0), rate = wet ? 16 : r.off ? 11 : hard * 13 + (r.burst > 0 ? 9 : r.v > 12 && this.eyes.includes(i) ? 3.5 : 0);
    if (!rate || !this.puffs.time(i, rate * (this.eyes.includes(i) ? 1 : 0.55), dt)) return;
    const m = markAt(t, p.s), at = place(m, p.d), a = m.turn + p.yaw + p.out, c = Math.random() < 0.5 ? -0.5 : 0.5, side = (Math.random() - 0.5) * 1.6 - r.slide * 1.5;
    this.puffs.puff(wet ? 'spray' : r.off ? 'fluff' : 'smoke', at.x - Math.sin(a) * 0.8 + Math.cos(a) * c, at.y + 0.02, at.z - Math.cos(a) * 0.8 - Math.sin(a) * c, Math.sin(a) * r.v * 0.25 + Math.cos(a) * side, 0.7 + Math.random() * 0.8, Math.cos(a) * r.v * 0.25 - Math.sin(a) * side, wet ? 0.5 : 0.45 + hard * 0.2, wet ? 0.4 : 0.45 + Math.random() * 0.2);
  }
  /** A ring of puffs round a kart: landing, wall, hit, a torn parcel. */
  burst(i: number, n: number, size: number, kind = 'smoke'): void {
    const t = this.race.track, p = this.now[i], m = markAt(t, p.s), at = place(m, p.d, p.up), v = this.race.riders[i].v * 0.7;
    for (let k = 0; k < n; k++) { const a = (k / n) * 6.28; this.puffs.puff(kind, at.x + Math.sin(a) * 0.5, at.y + 0.1, at.z + Math.cos(a) * 0.5, Math.sin(a) * 3.4 + Math.sin(m.turn) * v, 1 + Math.random() * 1.6, Math.cos(a) * 3.4 + Math.cos(m.turn) * v, size, 0.4 + Math.random() * 0.25); }
  }
}
