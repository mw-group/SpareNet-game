// The picture of a match: the place, the players, the ball with its shadow, and the marks that say where it comes down
// and when to strike. It only looks at the match and changes nothing in it.

import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Part, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { LONG, spot, WIDE, type P3 } from './ball';
import { has, PLACE, TEAM, type Place, type PlaceId } from './look';
import type { Match, News } from './match';

const FILES = ['ball', 'net', 'mesh', 'palm', 'palm2', 'hut', 'canoe', 'canoe2', 'rock', 'rock2', 'rock3', 'isle', 'isle2', 'isle3', 'arch', 'wreck', 'post', 'pier', 'parasol', 'parasol2', 'bench', 'star', 'crab', 'dune', ...[0, 1, 2, 3, 4, 5].flatMap((n) => [`man${n}a`, `man${n}b`])];
export const MODELS: Record<string, string> = Object.fromEntries(FILES.map((n) => [n, `${n}.glb`]));
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));
const ease = (rate: number, dt: number): number => 1 - Math.exp(-rate * dt);
/** The ball is drawn a little larger than it is. */
const SHOWN = 0.25, TRAIL = 12;
/** The second in which the hands meet the ball in the clips of blender/people.py. */
const MEET: Record<string, number> = { pass: 0.2, set: 0.2, over: 0.2, dive: 0.2, spike: 0.31, tip: 0.31, serve: 0.62 };
const CLIP: Record<string, string> = { over: 'set', tip: 'spike' };

function things(s: Stage3D, p: Place): void {
  s.model('shade', [1, 0.82, 0.62].map((k, i): Part => ({ kind: 'cylinder', radius: k, height: 0.001, sides: 24, at: [0, i * 0.002, 0], color: p.shade + '4a', bright: true })), 'clear');
  s.model('thread', [{ kind: 'cylinder', radius: 0.018, height: 1, sides: 5, at: [0, 0.5, 0], color: '#ffffff80', bright: true }], 'clear');
  s.model('trail', [{ kind: 'sphere', radius: SHOWN * 0.86, detail: 6, color: '#fff3a060', bright: true }], 'clear');
  s.model('trailHot', [{ kind: 'sphere', radius: SHOWN * 0.95, detail: 6, color: '#ff7a3c74', bright: true }], 'clear');
  TEAM.forEach((color, t) => {
    s.model('land' + t, [{ kind: 'ring', radius: 0.5, thick: 0.055, sides: 36, color, bright: true }, { kind: 'ring', radius: 0.41, thick: 0.02, sides: 36, color: '#ffffff', bright: true }, ...[0, 90].map((a): Part => ({ kind: 'box', size: [0.44, 0.012, 0.07], turn: [0, a + 45, 0], color, bright: true }))]);
    s.model('close' + t, [{ kind: 'ring', radius: 1, thick: 0.035, sides: 40, color, bright: true }]);
    s.model('feet' + t, [{ kind: 'ring', radius: 0.46, thick: 0.045, sides: 30, color, bright: true }, { kind: 'ring', radius: 0.55, thick: 0.02, sides: 30, color: '#ffffff', bright: true }]);
    s.model('over' + t, [{ kind: 'plate', points: [[-0.2, 0.2], [0.2, 0.2], [0, -0.12]], depth: 0.05, color, bright: true }, { kind: 'plate', points: [[-0.29, 0.26], [0.29, 0.26], [0, -0.22]], depth: 0.03, at: [0, 0, 0.03], color: '#ffffff', bright: true }]);
  });
  s.model('due', [{ kind: 'ring', radius: 1, thick: 0.05, sides: 36, turn: [90, 0, 0], color: '#ffffffe0', bright: true }], 'clear');
  s.model('now', [{ kind: 'ring', radius: 1, thick: 0.1, sides: 36, turn: [90, 0, 0], color: '#ffe04a', bright: true }]);
  if (!p.glow) return;
  s.model('pool', [1, 0.8, 0.6, 0.4, 0.22].map((k, i): Part => ({ kind: 'cylinder', radius: 2.6 * k, height: 0.001, sides: 26, at: [0, i * 0.002, 0], color: p.glow + '24', bright: true })), 'clear');
}

/** Sand, water, sky and what stands round the court. Also behind the menus. */
/** `flip`: turned round, so that who looks from the other side sees the same place. */
export function scenery(ctx: Ctx, id: PlaceId, flip = false): Stage3D {
  const k = flip ? -1 : 1, p = { ...PLACE[id], set: PLACE[id].set.map(([name, x, z, ry = 0, size, y]): Place['set'][number] => [name, x * k, z * k, ry + (flip ? 180 : 0), size, y]) }, s = stage3d(ctx, { ...p.mood, light: { dir: [0.45 * k, -1, 0.5 * k], sun: p.light[0], ambient: p.light[1] } });
  things(s, p);
  // The sea in rows of pieces, so that the haze lies right on it; it goes round behind the viewer too.
  const sea: Part[] = [];
  for (let x = -4; x <= 4; x++) for (let z = -3; z <= 6; z++) sea.push({ kind: 'box', size: [30, 0.02, 20], at: [x * 30, -0.01, z * 20 * k], color: p.sea, bright: true });
  s.model('sea', sea);
  // The bank falls gently to the shore: when the sea rises a little, its edge comes nearer (see Tide).
  s.model('sand', [{ kind: 'glb', name: 'dune', color: p.sand, bright: true }], has('sand') ? { image: 'sand', tile: 5 } : undefined); s.add('sand', { z: MID * k, ry: flip ? 180 : 0 });
  const round = (color: string): Part => ({ kind: 'cylinder', radius: 1, height: 0.001, sides: 56, at: [0, 0, 0], color, bright: true });
  s.model('foam', [round(p.foam)], 'clear'); s.model('shoal', [round(p.edge + '90')], 'clear');
  s.model('swell', [{ kind: 'box', size: [1, 0.004, 0.16], at: [0, 0, 0], color: p.foam, bright: true }], 'clear');
  if (p.cloud && has('cloud1')) {
    s.card('cloudA', { image: 'cloud1', height: 9, origin: 'middle', paint: 'clear', color: p.cloud }); s.card('cloudB', { image: 'cloud2', height: 6.5, origin: 'middle', paint: 'clear', color: p.cloud });
    for (const [name, x, y] of [['cloudA', -30, 17], ['cloudB', 6, 22], ['cloudA', 38, 14], ['cloudB', -58, 11]] as const) s.add(name, { x: x * k, y, z: 96 * k, face: 'upright' });
  }
  const l: Part[] = [], line = (w: number, d: number, x: number, z: number): void => { l.push({ kind: 'box', size: [w, 0.012, d], at: [x, 0.0, z], color: p.lines, bright: true }); };
  for (const e of [-1, 1]) { line(LONG * 2 + 0.1, 0.1, 0, WIDE * e); line(0.1, WIDE * 2 + 0.1, LONG * e, 0); }
  s.model('lines', l); s.add('lines');
  // Everything that stands still is one model for each picture-half, so that it costs two draws.
  const half = (left: boolean): Part[] => p.set.filter((q) => q[1] < 0 === left && Math.abs(q[2]) < 30 && !ALIVE.test(q[0])).map(([name, x, z, ry = 0, size = 1, y = 0]) => ({ kind: 'glb', name, at: [x, y + ground(x * k, z * k), z], turn: [0, ry, 0], scale: size }));
  s.model('setL', half(true)); s.add('setL'); s.model('setR', half(false)); s.add('setR');
  for (const [name, x, z, ry = 0, size = 1, y = 0] of p.set) if (Math.abs(z) >= 30) s.add(name, { x, y, z, ry, scale: size });
  if (p.glow) for (const [name, x, z, ry = 0] of p.set) if (name === 'post') s.add('pool', { x: x + (ry % 360 ? -0.7 : 0.7), z, y: 0.02 });
  return s;
}

/** Things of the scenery that move by themselves; they are not baked into one model with the rest. */
const ALIVE = /^(palm2?|canoe2?)$/;
/** The bank as blender/props.py makes it: half its size along x and z, the middle, and how high the sand lies at a place. */
const WIDTH = 19.6, DEPTH = 10, MID = 1.6;
const ground = (x: number, z: number): number => -0.06 - Math.max(0, Math.hypot(x / WIDTH, (z - MID) / DEPTH) - 0.62) * 0.7;

/** The slow life of the place: the sea that breathes and climbs the bank as the match goes on, palms, boats, birds, flags. */
export class Tide {
  private sea: Thing; private foam: Thing; private shoal: Thing; private swells: Thing[]; private palms: { a: Thing; n: number }[] = []; private boats: { a: Thing; g: number; n: number }[] = [];
  private gulls: { body: Thing; left: Thing; right: Thing; n: number }[] = []; private flags: Thing[] = []; private t = 0; private level = 0; private k: number;
  /** 0 = low water, 1 = the sea is right beside the court. */
  high = 0;
  get now(): number { return this.level; }
  constructor(s: Stage3D, id: PlaceId, flip = false, netFlags = false) {
    const k = (this.k = flip ? -1 : 1), p = PLACE[id];
    this.sea = s.add('sea'); this.shoal = s.add('shoal', { z: MID * k }); this.foam = s.add('foam', { z: MID * k });
    this.swells = Array.from({ length: 7 }, () => s.add('swell'));
    p.set.filter((q) => ALIVE.test(q[0])).forEach(([name, x, z, ry = 0, size = 1, y = 0], n) => {
      const g = ground(x, z) + y, a = s.add(name, { x: x * k, y: g, z: z * k, ry: ry + (flip ? 180 : 0), scale: size });
      if (name.startsWith('palm')) this.palms.push({ a, n }); else this.boats.push({ a, g, n });
    });
    if (!p.glow) {
      s.model('gull', [{ kind: 'sphere', radius: 0.16, scale: [0.8, 0.8, 2.3], detail: 6, color: '#ffffff', bright: true }, { kind: 'cylinder', radius: 0.05, top: 0, height: 0.2, sides: 5, at: [0, 0, 0.44], turn: [90, 0, 0], color: '#f0a23c', bright: true }]);
      for (const [name, e] of [['wingL', -1], ['wingR', 1]] as const) s.model(name, [{ kind: 'plate', points: [[0, 0.16], [0.62 * e, 0.12], [1.2 * e, -0.12], [0.55 * e, -0.1], [0, -0.14]], depth: 0.02, turn: [90, 0, 0], color: '#f2f5f8', bright: true }]);
      this.gulls = [0, 1, 2].map((n) => ({ body: s.add('gull'), left: s.add('wingL'), right: s.add('wingR'), n }));
    }
    if (netFlags) [['flagA', '#e8543a', 1], ['flagB', '#ffc53d', -1]].forEach(([name, color, e]) => { s.model(name as string, [{ kind: 'plate', points: [[0, -0.2], [0.42, 0.02], [0, 0.2]], depth: 0.02, color: color as string, bright: true }]); this.flags.push(s.add(name as string, { y: 2.68, z: (e as number) * k * 4.15 })); });
    this.update(0);
  }
  update(dt: number): void {
    this.t += dt; const t = this.t, k = this.k;
    this.level += (this.high - this.level) * (1 - Math.exp(-0.35 * dt));
    // Water height, and from it how far out the edge lies.
    const y = -0.676 + 0.588 * this.level + 0.012 * Math.sin(t * 0.8), edge = 0.62 + (-0.06 - y) / 0.7;
    this.sea.y = y; const f = edge * (1.018 + 0.012 * Math.sin(t * 0.8 + 0.9)), w = edge * 1.1;
    this.foam.y = y + 0.008; this.foam.scale(WIDTH * f, 1, DEPTH * f); this.shoal.y = y + 0.004; this.shoal.scale(WIDTH * w, 1, DEPTH * w);
    // Long low waves that come in, grow and fade before the shore.
    this.swells.forEach((q, n) => { const u = (t * 0.045 + n / 7) % 1, z = MID + DEPTH * edge * 1.12 + 3 + (1 - u) * 30; q.x = k * (((n * 37) % 50) - 25); q.y = y + 0.012; q.z = k * z; q.scale(Math.max(0.01, Math.sin(u * Math.PI)) * (7 + (n % 3) * 3), 1, 1 + (1 - u) * 1.5); });
    for (const { a, n } of this.palms) a.rz = 1.5 * Math.sin(t * 0.75 + n * 2.1) + 0.5 * Math.sin(t * 1.7 + n);
    for (const { a, g, n } of this.boats) { const up = Math.max(0, y + 0.02 - g); a.y = g + up; a.rz = Math.min(1, up * 12) * 1.8 * Math.sin(t * 0.9 + n); }
    for (const { body, left, right, n } of this.gulls) {
      const u = ((t * 0.02 + n * 0.29) % 1) * 2 - 1, e = n === 1 ? -1 : 1, x = u * 44 * e * k, h = 5.2 + n * 0.8 + 0.5 * Math.sin(t * 0.4 + n), z = (30 + n * 5) * k, ry = 90 * e * k;
      const flap = 26 * Math.sin(t * 5.2 + n * 2) * Math.max(0.15, Math.sin(t * 0.5 + n * 2));
      for (const a of [body, left, right]) { a.x = x; a.y = h; a.z = z; a.ry = ry; }
      left.rz = -8 - flap; right.rz = 8 + flap;
    }
    this.flags.forEach((a, n) => { a.ry = 14 * Math.sin(t * 2.1 + n * 2) + 5 * Math.sin(t * 3.7 + n); });
  }
}

export class Figure {
  readonly body: Thing; private shadow: Thing; private busy = 0; private base = ''; private turn: number; private face: number; private meets = 0;
  constructor(s: Stage3D, who: number, readonly team: number) {
    this.body = s.add(`man${who}${team ? 'b' : 'a'}`); this.shadow = s.add('shade', { y: 0.012 }); this.turn = this.face = team ? -90 : 90; this.body.ry = this.turn; this.rest('idle');
  }
  remove(): void { this.body.remove(); this.shadow.remove(); }
  at(x: number, y: number, z: number): void { this.body.x = this.shadow.x = x; this.body.y = y; this.body.z = this.shadow.z = z; const k = 0.42 - Math.min(0.14, y * 0.12); this.shadow.scale(k, 1, k); }
  look(ry: number, now = false): void { this.face = ry; if (now) this.turn = this.body.ry = ry; }
  rest(clip: string, speed = 1): void { if (this.busy > 0) return; if (this.base !== clip) { this.base = clip; this.body.play(clip, { fade: 0.14, speed }); } else if (clip === 'run') this.body.speed = speed; }
  /** A movement whose best moment comes in `left` seconds. */
  act(kind: string, left: number, long = 0.4): void {
    const clip = CLIP[kind] ?? kind, meet = MEET[kind] ?? 0, from = Math.max(0, meet - left);
    this.body.play(clip, { loop: false, restart: true, fade: 0.07 }); this.body.time = from;
    if (left > meet && meet) { this.body.speed = meet / left; this.meets = left; }
    this.busy = left + long; this.base = '';
  }
  update(dt: number): void {
    if (this.meets > 0 && (this.meets -= dt) <= 0) this.body.speed = 1;
    if (this.busy > 0) this.busy -= dt;
    let d = (this.face - this.turn) % 360; if (d > 180) d -= 360; if (d < -180) d += 360;
    this.turn += d * ease(11, dt); this.body.ry = this.turn;
  }
}

export class View {
  readonly stage: Stage3D; readonly men: Figure[]; private tide: Tide; private ball: Thing; private shade: Thing; private thread: Thing; private trail: Thing[] = [];
  private marks: Thing[]; private closes: Thing[]; private due: Thing; private now: Thing; private feet: { i: number; ring: Thing; over: Thing }[]; private spin = 0; private cam = 0; private hot = false; private crab: Thing; private t = 0; private lead = 0;
  /** `flip`: seen from the other side, so that the own team is always on the left. */
  constructor(ctx: Ctx, private match: Match, place: PlaceId, who: number[], private mine: number[], private flip: boolean) {
    const s = (this.stage = scenery(ctx, place, flip));
    this.tide = new Tide(s, place, flip, true);
    s.add('net');
    this.men = who.map((w, i) => new Figure(s, w, i > 1 ? 1 : 0));
    this.feet = mine.map((i) => ({ i, ring: s.add('feet' + (i > 1 ? 1 : 0), { y: 0.02 }), over: s.add('over' + (i > 1 ? 1 : 0), { face: 'upright' }) }));
    this.marks = [0, 1].map((t) => s.add('land' + t, { y: 0.03, visible: false })); this.closes = [0, 1].map((t) => s.add('close' + t, { y: 0.03, visible: false }));
    this.shade = s.add('shade', { y: 0.05 }); this.thread = s.add('thread', { visible: false });
    this.ball = s.add('ball', { scale: SHOWN });
    s.model('strings', [{ kind: 'glb', name: 'mesh', bright: true, color: '#ffffffb0' }], 'clear'); s.add('strings');
    for (let i = 0; i < TRAIL; i++) { const t = s.add('trail', { visible: false }); t.scale(1 - (i / TRAIL) * 0.8); this.trail.push(t); }
    this.due = s.add('due', { visible: false, face: 'viewer' }); this.now = s.add('now', { visible: false, face: 'viewer' });
    this.crab = s.add('crab', { x: 11, z: -4.8, scale: 1.3 });
    this.look(0);
  }

  tell(e: News): void {
    const m = this.men;
    switch (e.kind) {
      case 'toss': m[e.by].act('serve', 0.62, 0.5); break;
      case 'swing': m[e.by].act(e.what, e.in, e.what === 'spike' ? 0.5 : 0.34); break;
      case 'jump': if (this.match.men[e.by].act === 'block') m[e.by].act('block', 0, 0.62); break;
      case 'touch':
        if (e.what === 'dive') m[e.by].act('dive', 0.05, 0.85);
        this.hot = e.what === 'spike' && e.fast > 11;
        for (const t of this.trail) t.model(this.hot ? 'trailHot' : 'trail');
        break;
      case 'point': m.forEach((f, i) => { const won = this.match.men[i].team === e.team; if (e.over) { f.act(won ? 'cheer' : 'sad', 0, won ? 99 : 1.5); if (won) { f.body.play('cheer'); } } else f.act(won ? 'glad' : 'sad', 0, won ? 1.25 : 1.4); }); break;
    }
  }

  draw(dt: number, running: boolean): void {
    const g = this.match, b = g.ball()!, s = this.stage;
    this.t += dt; this.tide.high = g.phase === 'over' ? 1 : Math.min(1, Math.max(...g.score) / (g.goal - 1)); this.tide.update(dt);
    const over = g.phase === 'over';
    g.men.forEach((m, i) => {
      const f = this.men[i], v = Math.hypot(m.vx, m.vz), home = m.team ? -90 : 90, way = (Math.atan2(m.vx, m.vz) * 180) / Math.PI;
      f.at(m.x, m.high, m.z);
      // They watch the ball and run forwards when the way is long.
      const see = clamp((Math.atan2(b.x - m.x, b.z - m.z) * 180) / Math.PI, -180, 180), near = Math.hypot(b.x - m.x, b.z - m.z) < 0.7;
      let d = see - home; if (d > 180) d -= 360; if (d < -180) d += 360;
      if (over || g.phase === 'dead') f.look(over ? (this.flip ? 0 : 180) : home); else if (v > 2.4 && f.body.clip === 'run') f.look(way); else f.look(home + (near ? 0 : clamp(d, -65, 65)));
      if (!over) f.rest(v > 0.7 ? 'run' : g.phase === 'play' ? 'ready' : 'idle', clamp(v / 3.4, 0.7, 1.4));
      f.update(dt);
    });
    for (const q of this.feet) { const m = g.men[q.i]; q.ring.x = m.x; q.ring.z = m.z; q.over.x = m.x; q.over.z = m.z; q.over.y = 2.25 + m.high + 0.05 * Math.sin(this.t * 4); q.over.visible = q.ring.visible = !over; }
    // The ball, its shadow and the thread between them.
    this.ball.visible = this.shade.visible = !over;
    this.ball.x = b.x; this.ball.y = b.y; this.ball.z = b.z;
    const p = g.path;
    if (running && p && g.phase === 'play') { this.spin += dt * (this.hot ? 900 : 260); this.ball.rz = p.v.x > 0 ? -this.spin : this.spin; this.ball.rx = 24; }
    this.shade.x = b.x; this.shade.z = b.z; const w = 0.24 + Math.min(0.2, b.y * 0.045); this.shade.scale(w, 1, w);
    this.thread.visible = g.phase === 'play' && b.y > 0.8; this.thread.x = b.x; this.thread.z = b.z; this.thread.scale(1, Math.max(0.01, b.y - SHOWN), 1);
    this.trail.forEach((t, i) => { const back = g.t - (i + 1) * (this.hot ? 0.014 : 0.02); t.visible = !!p && g.phase === 'play' && back > 0; if (t.visible) { const q = spot(p!, back); t.x = q.x; t.y = q.y; t.z = q.z; } });
    this.cues(b);
    const c = this.flip ? -1 : 1; this.crab.x = (9.6 + 0.9 * Math.sin(this.t * 0.5)) * c; this.crab.z = 5.6 * c;
    this.look(dt); void s;
  }
  /** Where the ball comes down, in the colour of whose it is, with a ring that closes until then; and when to strike. */
  private cues(b: P3): void {
    const g = this.match, p = g.path, on = g.phase === 'play' && !!p;
    this.due.visible = this.now.visible = false;
    let shown = -1;
    if (on) {
      const plan = g.plan, own = this.mine.includes(g.to), t = own && plan ? plan.t : p!.end, at = own && plan ? plan : spot(p!, p!.end), left = Math.max(0, t - g.t);
      shown = g.to >= 0 ? g.men[g.to].team : at.x > 0 ? 1 : 0;
      const m = this.marks[shown], c = this.closes[shown]; m.x = c.x = at.x; m.z = c.z = at.z; const k = 0.55 + left * 1.1; c.scale(k, 1, k);
      if (own && plan && !g.men[g.to].help || own && plan) {
        const lead = plan.press - g.t, hot = Math.abs(lead) < 0.09, r = hot ? this.now : this.due;
        if (lead > -0.12 && lead < 0.75) { r.visible = true; r.x = b.x; r.y = b.y; r.z = b.z; r.scale(SHOWN * 1.35 + Math.max(0, lead) * 1.5); }
      }
    }
    [0, 1].forEach((t) => { this.marks[t].visible = this.closes[t].visible = t === shown; });
  }
  /** For fingers: the whole picture a little higher, so that the thumbs do not cover the court. */
  low = false; private drop = 0;
  private look(dt: number): void {
    this.drop += ((this.low ? 0.85 : 0) - this.drop) * (dt ? ease(3, dt) : 1);
    const b = this.match.ball(), k = this.flip ? -1 : 1, v = this.stage.view, two = this.mine.length > 1, far = two ? 17.4 : 15.3;
    // A little from the own side, so that the net is seen as a net and not only as a line.
    const place = (c: number): void => { v.look({ x: c - 2.4 * k, y: two ? 6.3 : 5.7, z: -far * k }, { x: c + 0.2 * k, y: (two ? 1.9 : 2.0) - this.drop, z: 0.4 * k }); };
    v.fov = 28.6;
    let want = b && this.match.phase !== 'over' ? clamp(b.x, -7, 7) * 0.2 : 0;
    // The own player is never lost: so far the picture may go to the side, and no farther.
    let lo = -9, hi = 9;
    for (const i of this.mine) { const m = this.match.men[i], d = far + m.z * k, half = d * 0.453, x = m.x * k, yaw = 0.165 * d - 2.4; lo = Math.max(lo, x - yaw - half * 0.84); hi = Math.min(hi, x - yaw + half * 0.8); }
    want = lo > hi ? ((lo + hi) / 2) * k : clamp(want * k, lo, hi) * k;
    // Eased twice and only a little: the picture stays calm.
    if (!dt) this.lead = this.cam = want;
    this.lead += (want - this.lead) * ease(3, dt); this.cam += (this.lead - this.cam) * ease(3.4, dt); place(this.cam);
  }
  /** How high the sea stands, 0 to 1. */
  get sea(): number { return this.tide.now; }
  on(x: number, y: number, z: number): { x: number; y: number } | null { return this.stage.toScreen(x, y, z); }
}
