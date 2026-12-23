// The table as one sees it: the room, the table, the ball with its shadow and its trail, the people and the camera.
// It decides nothing; play.ts tells it what happens. The models come from Blender (blender/*.py).
// One unit is one metre: x right, y up, z along the table. Side 0 stands at z < 0, side 1 at z > 0.
import type { Ctx } from '../../../engine/api/core';
import { stage3d, type Mood, type Part, type Stage3D, type Thing, type View3D } from '../../../engine/api/stage3d';
import { LONG, NET, TABLE, WIDE, spot, type Path, type Spot } from './ball';
import type { Man } from './rally';

export const MODELS: Record<string, string> = Object.fromEntries(['table', 'bat0', 'bat1', 'man0', 'man1', 'man2', 'man3', 'room0', 'room1', 'room2', 'room3'].map((n) => [n, n + '.glb']));

/** The lounge in the evening, the bath in the snow, the boiler room, the drying roof at sunset. */
interface Place { mood: Mood; light: [number, number] }
const PLACES: Place[] = [
  { mood: { sky: { top: '#3a2438', horizon: '#e09a62', bottom: '#4a2c26' }, tint: '#ffe9d2' }, light: [0.38, 0.72] },
  { mood: { sky: { top: '#16264e', horizon: '#7fb4d8', bottom: '#3c5f86' }, tint: '#dcebff' }, light: [0.4, 0.7] },
  { mood: { sky: { top: '#2c1a22', horizon: '#c06a3c', bottom: '#3c211e' }, tint: '#ffdcc0' }, light: [0.4, 0.7] },
  { mood: { sky: { top: '#5a78b8', horizon: '#ffc48a', bottom: '#d08a70' }, tint: '#fff0de' }, light: [0.42, 0.68] },
];
/** Trail and mark show the spin: straight, topspin, backspin. */
const SPIN = ['#ffffff', '#ff9d3c', '#5cc4ff'];
export const spinOf = (top: number): number => (top > 0.5 ? 1 : top < -0.25 ? 2 : 0);
/** The second in which the bat meets the ball in the clips of blender/people.py. */
const MEET = 0.24, BACK = 0.12;
/** The ball is drawn larger than it is, so that it can be followed on a small screen. */
const SHOWN = 0.062, TRAIL = 16;

function makeModels(s: Stage3D): void {
  s.model('ball', [{ kind: 'sphere', radius: SHOWN, detail: 12, color: '#fffdf4' }]);
  s.model('shade', [1, 0.8, 0.58].map((k, i): Part => ({ kind: 'cylinder', radius: k, height: 0.001, sides: 22, at: [0, i * 0.0015, 0], color: '#0806145c', bright: true })), 'clear');
  SPIN.forEach((color, i) => {
    s.model('trail' + i, [{ kind: 'sphere', radius: SHOWN * 0.82, detail: 6, color: color + '60', bright: true }], 'clear');
    s.model('mark' + i, [{ kind: 'ring', radius: 0.085, thick: 0.016, sides: 28, color, bright: true }, { kind: 'cylinder', radius: 0.03, height: 0.002, sides: 16, color, bright: true }]);
  });
  // The ring that closes round the point where the ball should be met.
  s.model('due', [{ kind: 'ring', radius: 0.1, thick: 0.011, sides: 32, turn: [90, 0, 0], color: '#ffffffd8', bright: true }], 'clear');
  s.model('now', [{ kind: 'ring', radius: 0.1, thick: 0.017, sides: 32, turn: [90, 0, 0], color: '#ffd257', bright: true }]);
  const w = WIDE + 0.055, net: Part[] = [{ kind: 'box', size: [w * 2, NET - 0.016, 0.004], at: [0, TABLE + NET / 2 - 0.008, 0], color: '#e8f2f452', bright: true }];
  for (let i = 0; i <= 26; i++) net.push({ kind: 'box', size: [0.004, NET - 0.01, 0.006], at: [-w + (w * 2 * i) / 26, TABLE + NET / 2, 0], color: '#ffffff70', bright: true });
  for (let i = 1; i < 4; i++) net.push({ kind: 'box', size: [w * 2, 0.004, 0.006], at: [0, TABLE + (NET * i) / 4, 0], color: '#ffffff70', bright: true });
  s.model('net', net, 'clear');
  s.model('tape', [{ kind: 'box', size: [w * 2, 0.017, 0.012], at: [0, TABLE + NET - 0.008, 0], color: '#ffffff', bright: true }]);
}
const soft = (t: number): number => { const k = Math.max(0, Math.min(1, t)); return k * k * (3 - 2 * k); };

/** Somebody at the table, or watching beside it. */
export class Person {
  readonly thing: Thing;
  private shadow: Thing;
  private busy = 0;
  private turn = 0;
  private base = 'idle';
  face = 0;
  constructor(s: Stage3D, readonly who: number, bat: string | null) {
    this.thing = s.add('man' + who);
    // The file's left hand is the stage's right one.
    if (bat) s.add(bat, { parent: this.thing.joint('handL'), y: 0.05, ry: 38, scale: 1.95 });
    this.shadow = s.add('shade', { y: 0.028 }); this.shadow.scale(0.3);
    this.thing.scale(0.9);
    this.thing.play('idle');
  }
  at(x: number, z: number): void { this.thing.x = this.shadow.x = x; this.thing.z = this.shadow.z = z; }
  look(face: number): void { this.face = this.turn = face; }
  /** What he does while nothing else happens. */
  rest(clip: string, speed = 1): void { if (this.base !== clip) { this.base = clip; if (this.busy <= 0) this.thing.play(clip, { fade: 0.16, speed }); } }
  /** One movement, begun `from` seconds into the clip, for `seconds`. */
  act(clip: string, seconds: number, from = 0): void { this.thing.play(clip, { loop: false, restart: true, fade: from > 0.05 ? 0.07 : 0.1 }); this.thing.time = from; this.busy = seconds; }
  /** Takes the arm back for a stroke that is about to come and holds it there. */
  wind(clip: string): void { if (this.wound === clip || this.busy > 0) return; this.act(clip, 0.9); this.wound = clip; this.held = true; }
  /** The bat meets the ball in `left` seconds, however far the arm is by now. */
  strike(clip: string, left: number): void {
    const t = this.thing;
    if (this.wound !== clip) { this.act(clip, 0.62, Math.max(0, MEET - left)); this.wound = ''; this.held = false; return; }
    this.held = false; this.wound = '';
    t.speed = Math.max(0.3, (MEET - t.time) / left); this.meets = left; this.busy = left + 0.44;
  }
  private wound = '';
  private held = false;
  private meets = 0;
  update(dt: number): void {
    if (this.held && this.thing.time >= BACK) this.thing.speed = 0;
    if (this.meets > 0 && (this.meets -= dt) <= 0) this.thing.speed = 1;
    if (this.busy > 0 && this.busy <= dt) { this.wound = ''; this.held = false; }
    if (this.busy > 0 && (this.busy -= dt) <= 0) this.thing.play(this.base, { fade: 0.16 });
    this.turn += (this.face - this.turn) * Math.min(1, dt * 7);
    this.thing.ry = this.turn;
  }
}

export type Look = 'one' | 'face' | 'same';
export class Court {
  readonly stage: Stage3D;
  readonly men: Person[];
  private crowd: Person[] = [];
  private ball: Thing;
  private shade: Thing;
  private trail: Thing[] = [];
  private mark: Thing;
  private due: Thing;
  private now: Thing;
  private spin = 0;
  private marked = 9;
  private time = 0;
  private cam: { x: number; z: number }[] = [{ x: 0, z: 0 }, { x: 0, z: 0 }];
  drift = false;

  /** `me`: the side one looks from while the picture is not split. */
  constructor(ctx: Ctx, readonly place: number, who: number[], readonly how: Look = 'one', readonly me = 0) {
    const look = PLACES[place];
    const s = (this.stage = stage3d(ctx, { ...look.mood, light: { dir: [0.35, -1, 0.45], sun: look.light[0], ambient: look.light[1] } }));
    makeModels(s);
    s.card('view', { image: 'hall' + place, height: 8.2, width: 14.8, origin: 'middle' });
    s.add('view', { y: 1.7, z: 13 }); s.add('view', { y: 1.7, z: -13, ry: 180 });
    s.add('room' + place); s.add('table');
    this.men = who.slice(0, 2).map((w, i) => new Person(s, w, 'bat' + i));
    this.men.forEach((m, i) => { m.look(i ? 180 : 0); m.at(0, i ? 2.2 : -2.2); });
    // Who does not play watches from the side; not while everything is drawn twice.
    if (how === 'one') this.crowd = who.slice(2).map((w, i) => { const p = new Person(s, w, null), k = i ? -1 : 1; p.at(1.3 * k, (me ? -1 : 1) * (3.3 + 0.3 * i)); p.look((me ? 0 : 180) + 18 * k * (me ? -1 : 1)); return p; });
    this.mark = s.add('mark0', { visible: false });
    this.shade = s.add('shade', { visible: false });
    s.add('tape');
    for (let i = 0; i < TRAIL; i++) { const t = s.add('trail0', { visible: false }); t.scale(1 - (i / TRAIL) * 0.75); this.trail.push(t); }
    this.ball = s.add('ball', { visible: false });
    s.add('net');
    this.due = s.add('due', { visible: false, face: 'viewer' });
    this.now = s.add('now', { visible: false, face: 'viewer' });
    if (how !== 'one') s.split('rows');
    this.look(0);
  }

  /** Runs, stands ready or waits, as the rules have him. */
  stand(side: number, m: Man, playing: boolean): void {
    const p = this.men[side];
    p.at(m.x, m.z);
    p.rest(!playing ? 'idle' : Math.abs(m.vx) > 0.55 ? 'run' : 'ready');
  }
  /** Begins the stroke so that the bat is there in `left` seconds. */
  swing(side: number, clip: string, left: number): void { this.men[side].strike(clip, left); }
  wind(side: number, clip: string): void { this.men[side].wind(clip); }
  serve(side: number): void { this.men[side].act('serve', 0.95); }

  /** The ball at `at`; `path` and `t` give the trail behind it. */
  show(at: Spot | null, path: Path | null, t: number): void {
    this.ball.visible = this.shade.visible = !!at;
    if (!at) { for (const p of this.trail) p.visible = false; return; }
    this.ball.x = at.x; this.ball.y = at.y; this.ball.z = at.z;
    const over = Math.abs(at.x) < WIDE + 0.02 && Math.abs(at.z) < LONG + 0.02 && at.y > TABLE - 0.02, high = at.y - (over ? TABLE : 0);
    this.shade.x = at.x; this.shade.z = at.z; this.shade.y = over ? TABLE + 0.006 : 0.03;
    const wide = SHOWN * 1.1 + Math.min(0.05, high * 0.035); this.shade.scale(wide, 1, wide);
    for (let i = 0; i < TRAIL; i++) {
      const p = this.trail[i], back = t - (i + 1) * 0.013;
      p.visible = !!path && back > 0;
      if (!p.visible) continue;
      const q = spot(path!, back);
      p.x = q.x; p.y = q.y; p.z = q.z;
    }
  }
  /** A new stroke: the colour of its trail. */
  struck(top: number): void { const n = spinOf(top); if (n !== this.spin) { this.spin = n; for (const t of this.trail) t.model('trail' + n); } }
  land(x: number, z: number): void { this.mark.model('mark' + this.spin); this.mark.visible = true; this.mark.x = x; this.mark.z = z; this.mark.y = TABLE + 0.004; this.marked = 0; }
  /** The closing ring at the point where the ball should be met, `left` seconds before; null takes it away. */
  cue(at: Spot | null, left = 0): void {
    const on = !!at && left > -0.1 && left < 0.62, hot = on && Math.abs(left) < 0.065;
    this.due.visible = on && !hot; this.now.visible = hot;
    if (!at || !on) return;
    const t = hot ? this.now : this.due;
    t.x = at.x; t.y = at.y; t.z = at.z; t.scale(0.75 + Math.max(0, left) * 3.4);
  }
  cheer(side: number, big: boolean): void {
    if (big) { this.men[side].rest('cheer'); this.men[1 - side].rest('clap'); } else { this.men[side].act('glad', 1.15); this.men[1 - side].act('sad', 1.25); }
    for (const p of this.crowd) p.act('clap', big ? 6 : 1.5);
  }
  /** Turns the winner towards the viewer. */
  bow(side: number): void { this.men[side].at(0, this.me ? 2.0 : -2.0); this.men[side].face = this.me ? 0 : 180; this.men[1 - side].at(1.9, side ? -2.3 : 2.3); }

  private look(dt: number): void {
    if (this.drift) {
      // Behind the menus: from the corner, going slowly to and fro.
      const w = Math.sin(this.time * 0.16);
      this.stage.view.fov = 42;
      this.stage.view.look({ x: 2.1 + 0.3 * w, y: 4.1, z: -8.4 }, { x: 0.1, y: -0.35, z: 0 });
      return;
    }
    const s = this.stage, one = this.how === 'one';
    for (let i = 0; i < (one ? 1 : 2); i++) {
      // The upper half belongs to side 1.
      const side = one ? this.me : i ? 0 : 1, k = side ? -1 : 1, v: View3D = s.views[i] ?? s.view, c = this.cam[side];
      // Eased twice and only a little, so that the table hardly moves.
      const want = this.men[side].thing.x * 0.42, e = dt ? Math.min(1, dt * 2.2) : 1;
      c.z += (want - c.z) * e; c.x += (c.z - c.x) * Math.min(1, e * 1.5);
      v.fov = one ? 45 : 46;
      const x = c.x, y = one ? 4.9 : 4.3, z = one ? -5.5 : -4.4, down = one ? 0.7 : 0.5;
      v.look({ x, y, z: z * k }, { x: x * 0.55, y: down, z: (one ? 0.25 : -0.05) * k });
      v.roll = this.how === 'face' && side === 1 ? 180 : 0;
    }
  }
  update(dt: number): void {
    this.time += dt; this.marked += dt;
    if (this.mark.visible) { this.mark.scale(1 + 0.5 * (1 - soft(this.marked / 0.18))); if (this.marked > 1.1) this.mark.visible = false; }
    for (const p of [...this.men, ...this.crowd]) p.update(dt);
    this.look(dt);
  }
  /** Where a point lies on the screen, seen from `side`. */
  on(x: number, y: number, z: number, side = this.me): { x: number; y: number } | null { return this.stage.toScreen(x, y, z, this.how === 'one' ? 0 : side ? 0 : 1); }
}
