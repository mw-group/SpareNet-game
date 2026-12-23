// The alley as one sees it: hall, lane, pins, ball, the machine that tidies up, the bowlers and the camera. It decides
// nothing; play.ts tells it what happens. The models come from Blender (blender/*.py), the lane is built here.
// One unit is one metre: x right, y up, z down the lane, the foul line is z = 0.
import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Mood, type Part, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { BALL_R, DECK_END, GUTTER, HALF, HEAD, SPOTS, matrix, type Pin, type Sim } from './pins';

export const MODELS: Record<string, string> = Object.fromEntries(['pin', 'bar', 'ball0', 'ball1', 'ball2', 'ball3', 'club0', 'club1', 'club2', 'club3', 'hall0', 'hall1', 'hall2', 'hall3'].map((n) => [n, n + '.glb']));
/** The big rooms are fetched when they are needed, or while somebody looks at the title. */
export const HALLS = ['hall0', 'hall1', 'hall2', 'hall3'];

/** Harbour at dusk, ice cave, desert night, morning glasshouse. */
interface Place { mood: Mood; lane: string[]; under: string; gutter: string; glow: string; light: [number, number] }
export const PLACES: Place[] = [
  { mood: { sky: { top: '#5b4a8c', horizon: '#ffb27a', bottom: '#6b4a4a' }, tint: '#ffe4cc' }, lane: ['#e2ac68', '#d99f59', '#eab877', '#dfa662'], under: '#5b3421', gutter: '#4a2c1e', glow: '#ffcf8a', light: [0.4, 0.68] },
  { mood: { sky: { top: '#0b2147', horizon: '#3f9fc4', bottom: '#1f4a74' }, tint: '#d6ecff' }, lane: ['#bfe6f5', '#aedcf0', '#cdeefa', '#b6e1f3'], under: '#2a5c86', gutter: '#2c6a96', glow: '#9ff7e8', light: [0.36, 0.7] },
  { mood: { sky: { top: '#0e1138', horizon: '#5a3a86', bottom: '#241c4a' }, tint: '#c9c4f2' }, lane: ['#e9b98a', '#dfab7a', '#f0c497', '#e4b283'], under: '#3a2450', gutter: '#232552', glow: '#ff9ab8', light: [0.36, 0.66] },
  { mood: { sky: { top: '#8fc8ec', horizon: '#eef6df', bottom: '#cfdcb8' }, tint: '#ffffff' }, lane: ['#efd3a2', '#e6c792', '#f5dcb0', '#eacd9a'], under: '#8a7148', gutter: '#7a6a4c', glow: '#fff3c4', light: [0.4, 0.68] },
];

const box = (size: [number, number, number], at: [number, number, number], color: string, more: object = {}): Part => ({ kind: 'box', size, at, color, bright: true, ...more });
function makeModels(s: Stage3D, place: Place): void {
  // The lane is a little transparent: below it stand the pins and the ball once more, upside down, as its shine.
  const boards: Part[] = [], n = 13, wide = (HALF * 2) / n;
  for (let i = 0; i < n; i++) for (let k = 0; k < 8; k++) {
    const long = DECK_END / 8, color = place.lane[(i * 5 + k * 3 + ((i * k) % 3)) % place.lane.length];
    boards.push(box([wide - 0.0025, 0.01, long - 0.004], [-HALF + wide * (i + 0.5), -0.005, long * (k + 0.5)], color + 'd6'));
  }
  s.model('lane', boards, 'clear');
  s.model('ground', [
    box([HALF * 2 + 0.04, 0.02, DECK_END + 6], [0, -2.2, DECK_END / 2 + 3], place.under),
    ...[-1, 1].flatMap((d) => [
      box([GUTTER, 0.02, DECK_END], [d * (HALF + GUTTER / 2), -0.1, DECK_END / 2], place.gutter),
      box([GUTTER * 0.4, 0.02, DECK_END], [d * (HALF + GUTTER / 2), -0.094, DECK_END / 2], place.gutter, { color: place.glow }),
      box([0.02, 0.11, DECK_END], [d * (HALF + 0.004), -0.06, DECK_END / 2], place.gutter),
    ]),
  ], 'solid');
  // Arrows to aim by and the spots where the pins stand.
  const marks: Part[] = [];
  for (let i = -3; i <= 3; i++) marks.push({ kind: 'plate', points: [[-0.022, 0], [0.022, 0], [0, 0.17]], depth: 0.002, at: [i * 0.135, 0.0035, 4.85 - Math.abs(i) * 0.27], turn: [90, 0, 0], color: '#5a2a20', bright: true });
  for (let i = -4; i <= 4; i++) if (i) marks.push({ kind: 'cylinder', radius: 0.014, height: 0.002, sides: 10, at: [i * 0.108, 0.0035, 2.1], color: '#5a2a20', bright: true });
  s.model('marks', marks);
  s.model('shadow', [1, 0.82, 0.62].map((k, i): Part => ({ kind: 'cylinder', radius: k, height: 0.002, sides: 20, at: [0, 0.004 + i * 0.003, 0], color: '#2a120a2c', bright: true })), 'clear');
  s.model('guide', Array.from({ length: 11 }, (_, i): Part => box([0.035 - i * 0.0015, 0.002, 0.26], [0, 0.008, 0.55 + i * 0.42], place.glow + ['d0', 'c4', 'b8', 'a8', '98', '88', '76', '62', '4e', '38', '22'][i])), 'clear');
  s.model('trail', [box([0.075, 0.002, 0.56], [0, 0.007, 0], place.glow + '2c'), box([0.03, 0.002, 0.56], [0, 0.009, 0], place.glow + '4c')], 'clear');
}

const soft = (t: number): number => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };
const mix = (a: number, b: number, k: number): number => a + (b - a) * k;

/** One member of the club, standing, bowling or watching. */
export class Bowler {
  readonly thing: Thing;
  readonly hand: Thing;
  private shadow: Thing;
  private ball: Thing;
  private turn = 0;
  private want = 0;
  constructor(stage: Stage3D, readonly animal: number) {
    this.thing = stage.add('club' + animal);
    this.hand = this.thing.joint('handL'); // the file's left is the stage's right
    this.ball = stage.add('ball' + animal, { parent: this.hand, y: -0.13, z: 0.03 });
    this.shadow = stage.add('shadow');
    this.shadow.scale(0.3);
    this.hold(false);
    this.thing.play('idle');
  }
  hold(on: boolean): void { this.ball.visible = on; }
  at(x: number, z: number): void { this.thing.x = x; this.thing.z = z; }
  show(on: boolean): void { this.thing.visible = this.shadow.visible = on; }
  /** Look down the lane (0) or back to the player (180). */
  face(degrees: number, now = false): void { this.want = degrees; if (now) this.turn = degrees; }
  play(clip: string, once = false, speed = 1): void { this.thing.play(clip, { loop: !once, speed, fade: 0.2, restart: once, then: once && clip !== 'throw' ? () => this.thing.play('idle', { fade: 0.25 }) : undefined }); }
  update(dt: number): void {
    this.turn += (this.want - this.turn) * Math.min(1, dt * 6);
    this.thing.ry = this.turn;
    this.shadow.x = this.thing.x; this.shadow.z = this.thing.z;
  }
}

export class Alley {
  readonly stage: Stage3D;
  readonly club: Bowler[];
  private pins: Thing[] = [];
  private twins: Thing[] = [];
  private balls: Thing[] = [];
  private shine: Thing[] = [];
  private ballShadow: Thing;
  private bar: Thing;
  private guide: Thing;
  private trail: Thing[] = [];
  private trailed = 0;
  private trailAt = -9;
  /** 0 beside the bowler, 1 in front of the pins. */
  private cam = 0;
  private camWant = 0;
  private camSoft = 0;
  private camX = 0;
  /** For the title: the camera drifts by itself. */
  drift = false;
  private time = 0;
  private tidying: { t: number; from: Sim; up: boolean[]; fresh: boolean; done: () => void; swept: boolean; placed: boolean } | null = null;

  constructor(private ctx: Ctx, readonly place: number, animals: number[], private tell: (what: 'sweep' | 'set') => void = () => {}) {
    const look = PLACES[place];
    this.stage = stage3d(ctx, { ...look.mood, light: { dir: [0.4, -1, 0.7], sun: look.light[0], ambient: look.light[1] } });
    const s = this.stage;
    makeModels(s, look);
    s.card('view', { image: 'alley' + place, height: 6.4, width: 11.5, origin: 'middle' });
    s.add('view', { x: 0, y: 3.1, z: 25 });
    s.card('sign', { image: 'sign', height: 0.6, width: 2.04, origin: 'middle' });
    s.add('sign', { x: 0, y: 1.34, z: 17.4 });
    s.add('hall' + place); s.add('ground'); s.add('marks');
    for (let i = 0; i < 10; i++) { this.pins.push(s.add('pin')); this.twins.push(s.add('pin')); }
    for (let i = 0; i < 4; i++) { this.balls.push(s.add('ball' + i, { visible: false })); this.shine.push(s.add('ball' + i, { visible: false })); }
    s.add('lane');
    this.ballShadow = s.add('shadow', { visible: false });
    this.guide = s.add('guide', { visible: false });
    for (let i = 0; i < 26; i++) this.trail.push(s.add('trail', { visible: false }));
    this.bar = s.add('bar', { z: HEAD - 0.55, y: 2, visible: false });
    this.club = animals.map((a) => new Bowler(s, a));
    this.rack();
    this.look(0);
  }

  /** Ten pins on their spots. */
  rack(): void { this.pins.forEach((t, i) => { t.visible = this.twins[i].visible = true; t.rx = t.rz = 0; t.x = SPOTS[i][0]; t.y = 0.147; t.z = SPOTS[i][1]; this.twin(i, 0, 1, 0); }); }

  private twin(i: number, ux: number, uy: number, uz: number): void {
    const t = this.twins[i], p = this.pins[i];
    t.x = p.x; t.y = -p.y; t.z = p.z; t.visible = p.visible && p.y < 0.6;
    t.rz = Math.asin(Math.max(-1, Math.min(1, -ux))) * 57.2958; t.rx = Math.atan2(uz, -uy) * 57.2958;
  }
  private pin(i: number, p: Pin, lift = 0): void {
    const t = this.pins[i];
    t.visible = !p.gone;
    t.x = p.x; t.y = p.y + lift; t.z = p.z;
    // A pin is round, so only the way it leans matters.
    t.rz = Math.asin(Math.max(-1, Math.min(1, -p.ux))) * 57.2958; t.rx = Math.atan2(p.uz, p.uy) * 57.2958;
    this.twin(i, p.ux, p.uy, p.uz);
  }

  /** Pins and ball as the solver has them. `soften` 0 to 1 leads the ball from the hand into its way. */
  show(sim: Sim, animal: number, soften = 1, from = { x: 0, y: 0, z: 0 }): void {
    sim.pins.forEach((p, i) => this.pin(i, p));
    const b = sim.ball, t = this.balls[animal], m = matrix(b), k = soft(soften);
    t.visible = !b.pit || b.y > -0.55;
    t.x = mix(from.x, b.x, k); t.y = mix(from.y, b.y, k); t.z = mix(from.z, b.z, k);
    t.rz = Math.asin(Math.max(-1, Math.min(1, m[3]))) * 57.2958; t.rx = Math.atan2(-m[5], m[4]) * 57.2958; t.ry = Math.atan2(-m[6], m[0]) * 57.2958;
    const s = this.shine[animal];
    s.visible = t.visible && !b.gutter && b.z < DECK_END; s.x = t.x; s.y = -t.y; s.z = t.z; s.rx = -t.rx; s.ry = t.ry; s.rz = -t.rz;
    const d = this.ballShadow;
    d.visible = t.visible && b.z < DECK_END; d.x = t.x + 0.02; d.z = t.z; d.y = b.gutter ? -0.08 : 0; d.scale(BALL_R * (1.15 + Math.max(0, t.y - BALL_R)), 1, BALL_R * 1.15);
    if (b.z - this.trailAt > 0.55 && b.z < HEAD - 0.5 && !b.gutter && b.z > 0.3) {
      this.trailAt = b.z;
      const p = this.trail[this.trailed++ % this.trail.length];
      p.visible = true; p.x = b.x - (b.vx / b.vz) * 0.28; p.z = b.z - 0.28; p.ry = Math.atan2(b.vx, b.vz) * 57.2958;
    }
  }
  /** Take the ball and its trail away. */
  clear(): void { for (const t of [...this.balls, ...this.shine, ...this.trail]) t.visible = false; this.ballShadow.visible = false; this.trailAt = -9; }

  /** The line the ball would take if it did not curve. */
  aim(on: boolean, x = 0, slope = 0): void { this.guide.visible = on; this.guide.x = x; this.guide.ry = Math.atan(slope) * 57.2958; }

  /** The machine: standing pins are lifted, the bar sweeps the rest away, then the pins come down again. */
  tidy(sim: Sim, up: boolean[], fresh: boolean, done: () => void): void { this.tidying = { t: 0, from: sim, up, fresh, done, swept: false, placed: false }; }
  private machine(dt: number): void {
    const m = this.tidying;
    if (!m) return;
    const t = (m.t += dt), down = soft(t / 0.35), along = soft((t - 0.4) / 0.55), away = soft((t - 1) / 0.3), z = mix(HEAD - 0.42, DECK_END + 0.12, along);
    this.bar.visible = t < 1.35; this.bar.z = z; this.bar.y = mix(1.25, 0.005, down) + away * 1.3;
    if (!m.swept && t > 0.3) { m.swept = true; this.tell('sweep'); }
    m.from.pins.forEach((p, i) => {
      if (m.up[i] && !p.gone) this.pin(i, p, soft(t / 0.35) * 1.0);
      else if (!p.gone && t < 1.0) {
        this.pin(i, p);
        const q = this.pins[i];
        if (q.z < z + 0.09) { q.z = z + 0.09; if (q.z > DECK_END) q.y -= (q.z - DECK_END) * 4; }
      } else this.pins[i].visible = this.twins[i].visible = false;
    });
    if (t > 1.05) {
      const k = soft((t - 1.05) / 0.5), lift = (1 - k) * 1.0;
      if (!m.placed && t > 1.45) { m.placed = true; this.tell('set'); }
      for (let i = 0; i < 10; i++) {
        const q = this.pins[i];
        if (!m.fresh && !m.up[i]) continue;
        q.visible = true; q.rx = q.rz = 0;
        q.x = m.fresh ? SPOTS[i][0] : m.from.pins[i].x; q.z = m.fresh ? SPOTS[i][1] : m.from.pins[i].z; q.y = 0.147 + lift;
        this.twin(i, 0, 1, 0);
      }
    }
    if (t > 1.6) { this.tidying = null; this.bar.visible = false; m.done(); }
  }

  /** Follow a ball at `z`, or go back to the bowler with -1. */
  follow(z: number, x = 0): void { this.camWant = z < 0 ? 0 : Math.max(this.camWant, Math.min(1, (z - 1.2) / (HEAD - 6.2))); this.camX = x; }
  private side = 0;
  private look(dt: number): void {
    // Eased twice, so that it neither starts nor stops with a jerk.
    const k = dt ? Math.min(1, dt * 3.4) : 1;
    this.camSoft += (this.camWant - this.camSoft) * k; this.cam += (this.camSoft - this.cam) * Math.min(1, k * 1.6);
    this.side += (this.camX - this.side) * k;
    const u = this.cam, wave = this.drift ? Math.sin(this.time * 0.22) : 0;
    const x = this.side * mix(0.55, 0.12, u) + mix(this.drift ? 0 : 0.14, 0, u) + wave * 0.5, y = mix(2.95, 1.78, u) + (this.drift ? 0.15 * Math.sin(this.time * 0.17) : 0), z = mix(-8.3, HEAD - 4.35, u);
    this.stage.view.fov = mix(31, 36, u);
    const pitch = mix(-0.225, -0.31, u), far = 10;
    this.stage.view.look({ x, y, z }, { x: x * (this.drift ? 0.2 : mix(0.75, 0.6, u)), y: y + pitch * far, z: z + far });
  }

  update(dt: number): void {
    this.time += dt;
    this.machine(dt);
    this.look(dt);
    for (const b of this.club) b.update(dt);
  }
  /** Where a point of the alley lies on the screen. */
  on(x: number, y: number, z: number): { x: number; y: number } | null { return this.stage.toScreen(x, y, z); }
}
