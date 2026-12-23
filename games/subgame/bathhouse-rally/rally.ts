// A match without any picture: who serves, where the ball is, who runs where, what a stroke does, who gets the point.
// play.ts gives it the wishes of the players and shows what it tells in `news`.
//
// Over the network every machine is the judge of its own bat only: it sends the ball as it leaves the bat, or that it
// has missed. Where that ball goes and whether it is good, both machines work out alike. While the ball flies to the
// far player it runs a little slower here, so that his answer is back in time and nothing jumps.
import { TABLE, WIDE, fly, shoot, spot, type Ball, type Mark, type Path, type Spot, type Stroke } from './ball';
import { Score } from './score';

export interface Man { x: number; z: number; vx: number; /** Where he runs. */ toX: number; toZ: number; /** 1: the ball comes to the right of his body, as he sees it. */ fore: boolean; wait: number }
/** Everything that goes over the network: the ball as it left the bat, or a miss. `u`: seconds of the last flight. */
export interface Shot { n: number; u: number; ball?: Ball; grade?: number; pace?: number }
export type News =
  | { kind: 'mark'; mark: Mark }
  | { kind: 'toss'; side: number }
  | { kind: 'swing'; side: number; stroke: Stroke; /** Seconds until the bat meets the ball. */ in: number; miss: boolean }
  | { kind: 'hit'; side: number; at: Spot; grade: number; pace: number; ball: Ball; serve: boolean; count: number }
  | { kind: 'point'; side: number; end: 'point' | 'game' | 'match'; count: number; why: 'out' | 'net' | 'miss' }
  | { kind: 'ready'; side: number };

/** How long the serving hand throws the ball up, how long a swing takes until it meets the ball. */
export const TOSS = 0.55, SWING = 0.1;
export const BASE_Z = 2.2;
const REACH = 0.38, RUN = 2.7;
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Rally {
  phase: 'ready' | 'toss' | 'fly' | 'dead' | 'over' = 'ready';
  /** Seconds in this phase; while the ball flies its own clock. */
  t = 0;
  path: Path | null = null;
  /** Who struck last. */
  from = 0;
  serve = false;
  /** Strokes in this rally. */
  count = 0;
  n = 0;
  readonly men: [Man, Man];
  news: News[] = [];
  /** The side that plays on another machine, or -1. `lag`: seconds a message takes there and back. */
  far = -1;
  lag = 0;
  /** How generous the timing is, for each side: 1 is normal. */
  ease: [number, number] = [1, 1];
  private real = 0;
  send: (s: Shot) => void = () => {};
  private queue: Shot[] = [];
  private wish: ({ stroke: Stroke; at: number; told: boolean } | null)[] = [null, null];
  private told = 0;
  private flown = 0;
  private lost: 'out' | 'net' | 'miss' | null = null;
  constructor(readonly score: Score, private next: () => number) {
    this.men = [this.man(0), this.man(1)];
    this.line();
  }
  private man(side: number): Man { const k = side ? 1 : -1; return { x: 0, z: k * BASE_Z, vx: 0, toX: 0, toZ: k * BASE_Z, fore: true, wait: 0 }; }
  /** Both to their places before a serve. */
  private line(): void {
    this.phase = 'ready'; this.t = 0; this.path = null; this.count = 0; this.wish = [null, null]; this.lost = null;
    const s = this.score.server;
    this.go(s, s ? 0.35 : -0.35, BASE_Z - 0.28, true); this.go(1 - s, 0, BASE_Z, true);
    this.news.push({ kind: 'ready', side: s });
  }
  private go(side: number, x: number, z: number, fore = this.men[side].fore, wait = 0): void { const m = this.men[side]; m.toX = x; m.toZ = side ? z : -z; m.fore = fore; m.wait = wait; }

  /** Where the ball is held or thrown before a serve. */
  held(): Spot { const s = this.score.server, m = this.men[s], k = s ? -1 : 1, t = this.phase === 'toss' ? this.t / TOSS : 0; return { t: 0, x: m.x + k * 0.32, y: 1.0 + 4 * 0.42 * t * (1 - t), z: m.z + k * 0.36 }; }
  ball(): Spot | null { return this.path ? spot(this.path, this.t) : this.phase === 'ready' || this.phase === 'toss' ? this.held() : null; }
  /** Whose stroke is next, or -1. */
  get turn(): number { return this.phase === 'ready' ? this.score.server : this.phase === 'fly' && this.path?.land && !this.lost ? 1 - this.from : -1; }
  /** Seconds until the best moment for the next stroke. */
  get due(): number { return this.phase === 'fly' && this.path?.land ? this.path.best - this.t : 9; }

  /** A player strikes. A stroke that comes early waits for the ball. */
  strike(side: number, stroke: Stroke): boolean {
    if (this.turn !== side || this.wish[side] || side === this.far) return false;
    if (this.phase === 'ready') {
      if (this.t < 0.5) return false;
      this.wish[side] = { stroke, at: 0, told: false };
      this.phase = 'toss'; this.t = 0; this.news.push({ kind: 'toss', side });
      return true;
    }
    this.wish[side] = { stroke, at: this.t, told: false };
    return true;
  }
  /** Something came over the network. */
  heard(s: Shot): void {
    // How much later than struck it came: that is the time the line takes there and back.
    if (this.phase === 'fly' && s.n === this.n && 1 - this.from === this.far) { const late = clamp(this.real - s.u, 0, 0.8); this.lag = late > this.lag ? late : this.lag * 0.7 + late * 0.3; }
    this.queue.push(s);
  }

  private launch(side: number, ball: Ball, grade: number, pace: number, serve: boolean): void {
    this.from = side; this.serve = serve; this.path = fly(ball, side, serve); this.phase = 'fly'; this.t = 0; this.told = 0; this.flown = 0; this.real = 0; this.lost = null; this.wish = [null, null];
    this.count++; this.n++;
    this.news.push({ kind: 'hit', side, at: { t: 0, x: ball.x, y: ball.y, z: ball.z }, grade, pace, ball, serve, count: this.count });
    // Back to the middle; the other one runs to where he can reach it.
    this.go(side, 0, BASE_Z, true, 0.15);
    const land = this.path.land;
    if (land) {
      const p = spot(this.path, this.path.best), r = 1 - side, k = r ? -1 : 1, m = this.men[r], right = (p.x - m.x) * k > -0.12;
      this.go(r, p.x - k * (right ? REACH : -REACH * 0.82), Math.abs(p.z) + 0.22, right, 0.12);
    }
  }
  /** Meets the ball now. `late`: how far from the best moment, in seconds. */
  private meet(side: number, w: Stroke, late: number, serve: boolean): void {
    const at = serve ? this.held() : spot(this.path!, this.t), m = this.men[side], came = this.path;
    const far = serve ? 0 : Math.max(0, Math.abs(p2(at.x - m.x, at.z - m.z)) - 0.62), grade = serve ? 1 : Math.abs(late) < 0.065 * this.ease[side] ? 0 : Math.abs(late) < 0.17 * this.ease[side] ? 1 : 2, hard = came ? came.top : 0;
    if (!serve && far > 0.62) { this.miss(side); return; }
    // The longer a rally lasts, the faster it gets. How hard a ball can be struck depends on how high it is: a high one can be smashed, a low one has to be lifted.
    const high = at.y - TABLE, top = clamp(w.top, -1, 1), heat = Math.min(0.4, Math.max(0, this.count - 4) * 0.014), pace = serve ? w.pace : Math.min(w.pace + heat, 0.42 + high * 1.35 + Math.max(0, top) * 0.15) * [1, 0.92, 0.68][grade] * (1 - Math.min(0.5, far));
    const wide = ([0.03, 0.075, 0.15][grade] + 0.22 * far + 0.07 * pace * pace + 0.085 * Math.abs(hard)) * (serve ? 0.5 : 1), off = (): number => (this.next() + this.next() + this.next() - 1.5) * 1.6;
    const s: Stroke = { aim: clamp(w.aim, -1, 1) + (off() * wide) / (WIDE - 0.09), deep: Math.max(0, w.deep + (off() * wide * 1.35) / 0.84 + (serve ? 0 : hard * 0.05)), pace, top, side: clamp(w.side, -1, 1) };
    const drop = serve ? 0 : -Math.max(0, off() - 0.9) * wide * (1 + pace) * 1.6;
    const ball = shoot(at, side, s, [0, 0, drop], serve);
    this.send({ n: this.n, u: this.t, ball, grade, pace });
    this.launch(side, ball, grade, pace, serve);
  }
  private miss(side: number): void { if (this.lost) return; this.send({ n: this.n, u: this.t }); this.n++; this.lost = 'miss'; }

  update(dt: number): void {
    this.run(dt);
    if (this.phase === 'ready' || this.phase === 'toss') {
      this.t += dt;
      const s = this.score.server;
      if (s === this.far) {
        if (this.phase === 'ready' && this.queue.length && this.t > 0.25) { this.phase = 'toss'; this.t = 0; this.news.push({ kind: 'toss', side: s }); }
        else if (this.phase === 'toss') { this.swing(s, TOSS - this.t, NORMAL); if (this.t >= TOSS && this.queue.length) this.take(); }
      } else if (this.phase === 'toss') { const w = this.wish[s]!; this.swing(s, TOSS - this.t, w.stroke); if (this.t >= TOSS) this.meet(s, w.stroke, 0, true); }
    } else if (this.phase === 'fly') this.flying(dt);
    else if (this.phase === 'dead') { this.t += dt; if (this.path) this.marks(this.flown + dt); if (this.t > (this.score.points[0] + this.score.points[1] ? 1.25 : 2.4)) { if (this.score.winner >= 0) this.phase = 'over'; else this.line(); } }
  }
  /** The marks of the flight up to `t` of its own clock. */
  private marks(t: number): void {
    this.flown = t;
    const list = this.path!.marks;
    while (this.told < list.length && list[this.told].t <= t) this.news.push({ kind: 'mark', mark: list[this.told++] });
  }
  /** Where the flight is while nobody plays any more. */
  after(): Spot | null { return this.path ? spot(this.path, this.flown) : null; }
  private swing(side: number, left: number, stroke: Stroke, miss = false): void {
    const w = this.wish[side] ?? (this.wish[side] = { stroke, at: this.t, told: false });
    if (!w.told && left < 0.24) { w.told = true; this.news.push({ kind: 'swing', side, stroke, in: Math.max(0.02, left), miss }); }
  }
  private flying(dt: number): void {
    const p = this.path!, r = 1 - this.from, far = r === this.far;
    let rate = 1;
    if (far && p.land) {
      const shot = this.queue[0];
      // The answer comes one way back and forth later than it was struck: spread that over the whole flight.
      if (shot) rate = this.t < shot.u ? 1.25 : 1;
      else { rate = p.best / (p.best + this.lag + 0.05); if (this.t > p.best) rate *= Math.max(0.04, 1 - (this.t - p.best) * 9); }
    }
    this.t += dt * rate; this.real += dt;
    this.marks(this.t);
    if (this.lost) { if (this.t > p.last) this.point(this.from, 'miss'); return; }
    if (!p.land) {
      const bad = p.marks.find((m) => m.kind === 'net') ?? p.marks.find((m) => m.kind === 'floor' || m.kind === 'table' || m.kind === 'edge');
      if (!bad || this.t > bad.t + 0.1) this.point(r, bad?.kind === 'net' ? 'net' : 'out');
      return;
    }
    if (far) {
      const shot = this.queue[0];
      if (shot) { if (shot.ball) this.swing(r, shot.u - this.t, NORMAL); if (this.t >= shot.u) this.take(); }
      return;
    }
    const w = this.wish[r];
    if (w) {
      const at = Math.max(w.at + SWING, p.best);
      this.swing(r, at - this.t, w.stroke);
      if (this.t >= at && this.t < p.last) { this.meet(r, w.stroke, w.at + SWING - p.best, false); return; }
    }
    if (this.t >= p.last) this.miss(r);
  }
  /** Plays the next message of the other machine. */
  private take(): void {
    const s = this.queue.shift()!;
    if (s.n !== this.n) return;
    if (s.ball) this.launch(this.far, s.ball, s.grade ?? 1, s.pace ?? 0.4, this.phase !== 'fly');
    else { this.n++; this.lost = 'miss'; }
  }
  private point(side: number, why: 'out' | 'net' | 'miss'): void {
    const count = this.count, end = this.score.point(side);
    this.phase = 'dead'; this.t = 0; this.wish = [null, null];
    this.news.push({ kind: 'point', side, end, count, why });
  }
  /** After a reload: everything that was played, without showing it. `mine`: did this side send it? */
  replay(all: { shot: Shot; side: number }[]): void {
    for (const { shot, side } of all) {
      if (shot.n !== this.n || this.score.winner >= 0) continue;
      this.n++;
      if (!shot.ball) { this.score.point(1 - side); this.path = null; this.count = 0; continue; }
      this.from = side; this.serve = !this.path; this.path = fly(shot.ball, side, this.serve); this.count++;
      if (!this.path.land) { this.score.point(1 - side); this.path = null; this.count = 0; }
    }
    this.news = [];
    if (this.score.winner >= 0) { this.phase = 'over'; return; }
    if (this.path) { const last = all[all.length - 1], count = this.count; this.n--; this.launch(last.side, last.shot.ball!, 1, 0.4, this.serve); this.count = count; } else this.line();
  }
  private run(dt: number): void {
    for (const m of this.men) {
      if ((m.wait -= dt) > 0) { m.vx *= 1 - Math.min(1, dt * 8); continue; }
      const dx = m.toX - m.x, dz = m.toZ - m.z, want = clamp(dx * 9, -RUN, RUN);
      m.vx += clamp(want - m.vx, -dt * 22, dt * 22);
      const step = m.vx * dt;
      m.x += Math.abs(step) > Math.abs(dx) ? dx : step;
      m.z += clamp(dz, -dt * 2.2, dt * 2.2);
    }
  }
}
export const NORMAL: Stroke = { aim: 0, deep: 0.75, pace: 0.35, top: 0.35, side: 0 };
const p2 = (a: number, b: number): number => Math.sqrt(a * a + b * b);

