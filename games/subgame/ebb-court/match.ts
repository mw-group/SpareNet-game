// A match without any picture: who serves, who has the ball, what a touch does, who gets the point.
// play.ts gives it the wishes of the players and shows what it tells in `news`.
//
// Every ball belongs to one player from the moment it is struck: over the net to the one who can reach it best, on the own
// side to the partner. So nobody runs into anybody, and over the network the machine of that player alone judges the touch:
// it sends the ball as it leaves the hands, or that it fell. Its message carries the whole state, so whoever has lost the
// line can go on from the next one. A flight towards a player far away runs a little slower here, so that the answer is back
// in time and nothing jumps.
import { drive, falls, fly, lob, LONG, NET, R, speed, spot, top, WIDE, type P3, type Path } from './ball';

export type Kind = 'serve' | 'pass' | 'set' | 'spike' | 'tip' | 'over' | 'block' | 'dive';
/** Where a player wants to go (-1 to 1), and where the ball should go: x towards the net positive. */
export interface Wish { x: number; z: number; hit: boolean; soft: boolean; /** The button is held: power of a serve. */ hold: boolean }
export const REST: Wish = { x: 0, z: 0, hit: false, soft: false, hold: false };
export interface Man {
  team: 0 | 1; x: number; z: number; vx: number; vz: number;
  /** Seconds since the jump, or -1 on the ground. */
  air: number; high: number;
  act: Kind | 'jump' | null; actT: number; /** Cannot move for so long. */ stuck: number;
  /** The helping hand: runs to the ball and touches it by itself, only not so well. */
  help: boolean;
  /** How fast this one runs, how hard this one hits, 1 is normal. */
  run: number; force: number;
}
/** The moment and the place at which a ball can be played. */
export interface Plan { kind: Kind; t: number; x: number; y: number; z: number; /** The best moment to press. */ press: number }
export interface Shot {
  n: number; by: number; kind: Kind; grade: number; /** Clock of the flight before, when it was struck. */ u: number;
  o: P3; v: P3; g: number; to: number; touches: number; score: [number, number]; server: number; x: number; z: number;
  /** Who served last in each team. */
  turn: [number, number];
  /** The ball only gets as far as the hands of `to`, who blocks it. */
  stop?: boolean;
  /** Nothing was struck: this ball, last played by `last`, fell. */
  fell?: boolean; last?: number;
}
/** Told ahead of a touch, so that the others see the figure move in time. */
export interface Ahead { n: number; by: number; kind: Kind; at: number }
export type News =
  | { kind: 'ready'; server: number }
  | { kind: 'toss'; by: number }
  | { kind: 'swing'; by: number; what: Kind; in: number }
  | { kind: 'jump'; by: number }
  | { kind: 'touch'; by: number; what: Kind; grade: number; at: P3; fast: number; to: number }
  | { kind: 'net'; at: P3 }
  | { kind: 'sand'; at: P3; hard: number }
  | { kind: 'point'; team: 0 | 1; why: 'in' | 'out' | 'net' | 'four'; touches: number; over: boolean };

export const TICK = 1 / 60, TOSS = 0.62, JUMP = 0.62, HOP = 1.0;
const LEAD: Partial<Record<Kind, number>> = { pass: 0.09, over: 0.09, dive: 0.09, set: 0.1, spike: 0.3, tip: 0.3 };
const PASS_Y = 0.85, SET_Y = 1.85, HIT_Y = 2.72, RUN = 4.35, REACH = 0.8, DIVE = 1.75;
const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Match {
  phase: 'serve' | 'toss' | 'play' | 'dead' | 'over' = 'serve';
  /** Seconds in this phase; in play the clock of the flight. */
  t = 0;
  readonly men: Man[]; readonly score: [number, number] = [0, 0];
  server: number; private lastServer: [number, number];
  path: Path | null = null; to = -1; by = -1; touches = 0; n = 0; rally = 0; power = 0; plan: Plan | null = null;
  news: News[] = [];
  /** Players moved by other machines; `lag`: seconds a message takes there and back. */
  far = new Set<number>(); lag = 0.1;
  send: (s: Shot) => void = () => {};
  ahead: (a: Ahead) => void = () => {};
  private coming: (Ahead & { told: boolean }) | null = null; private stopping = false;
  private queue: Shot[] = []; private wish: { plan: Plan; soft: boolean; err: number; at: number; told: boolean } | null = null;
  private aim: Wish[]; private real = 0; private told = 0; private charge = 0; private rising = true; private servedSoft = false;

  readonly goal: number; private next: () => number;
  constructor(goal: number, first: 0 | 1, next: () => number) {
    this.goal = goal; this.next = next;
    this.men = [0, 1, 2, 3].map((i) => ({ team: (i > 1 ? 1 : 0) as 0 | 1, x: 0, z: 0, vx: 0, vz: 0, air: -1, high: 0, act: null, actT: 0, stuck: 0, help: false, run: 1, force: 1 }));
    this.aim = this.men.map(() => REST);
    this.server = first * 2; this.lastServer = [first ? 1 : 0, first ? 2 : 3];
    this.line(true);
  }
  side(i: number): 1 | -1 { return i > 1 ? 1 : -1; }
  partner(i: number): number { return i ^ 1; }
  get winner(): number { const [a, b] = this.score; return Math.max(a, b) >= this.goal && Math.abs(a - b) >= 2 ? (a > b ? 0 : 1) : -1; }
  /** Where a player waits while the others have the ball. */
  home(i: number): { x: number; z: number } { return { x: this.side(i) * 3.6, z: i % 2 ? 1.6 : -1.6 }; }
  ball(): P3 | null {
    if (this.path) return spot(this.path, this.t);
    const m = this.men[this.server], s = this.side(this.server), k = this.phase === 'toss' ? clamp(this.t / TOSS, 0, 1) : 0;
    return { x: m.x - s * 0.34, y: this.phase === 'toss' ? 1.1 + 1.25 * k + 1.7 * k * (1 - k) : 1.0, z: m.z - 0.05 };
  }

  /** Everybody to their places before a serve. */
  private line(now = false): void {
    this.phase = 'serve'; this.t = 0; this.path = null; this.plan = null; this.wish = null; this.touches = 0; this.rally = 0; this.power = 0; this.charge = 0; this.rising = true; this.to = -1; this.told = 0;
    if (now) this.men.forEach((m, i) => { Object.assign(m, this.post(i)); });
    this.news.push({ kind: 'ready', server: this.server });
  }
  private post(i: number): { x: number; z: number } { return i === this.server ? { x: this.side(i) * (LONG + 0.25), z: i % 2 ? 1.2 : -1.2 } : this.home(i); }

  // ───── touching ─────

  /** How this flight can be played by its owner. `attack`: he wants to hit it over although the partner could. */
  private look(attack: boolean): Plan | null {
    const p = this.path!, at = (kind: Kind, y: number): Plan | null => { const t = falls(p, y); if (t < 0) return null; const s = spot(p, t); return { kind, t, x: s.x, y: s.y, z: s.z, press: t - LEAD[kind]! }; };
    if (this.touches > 0 && (attack || this.touches === 2) && top(p) > HIT_Y + 0.1) { const a = at('spike', HIT_Y); if (a && Math.abs(a.x) < 3.4) return a; }
    if (this.touches === 0) return at('pass', PASS_Y);
    const kind = this.touches === 2 ? 'over' : 'set';
    return (top(p) > SET_Y + 0.15 ? at(kind, SET_Y) : null) ?? at(kind === 'set' ? 'pass' : 'over', PASS_Y) ?? { kind: 'pass', t: p.end - 0.03, ...spot(p, p.end - 0.03), press: p.end - 0.1 };
  }
  private press(i: number, w: Wish): void {
    if (this.phase !== 'play' || this.to !== i || this.wish || this.stopping || this.far.has(i)) return;
    const plan = this.look(w.x > 0.5) ?? this.plan;
    if (!plan) return;
    const err = this.t - plan.press;
    if (err < -0.42 || this.t > this.path!.end - 0.03) return;
    this.wish = { plan, soft: w.soft, err, at: Math.max(plan.t, this.t + (plan.kind === 'spike' ? 0.17 : 0.05)), told: false };
    this.ahead({ n: this.n, by: i, kind: plan.kind, at: this.wish.at });
  }
  /** At the net without the ball: jump and put the hands over it. */
  private block(i: number): boolean {
    const m = this.men[i];
    if (this.to === i || m.air >= 0 || m.stuck > 0 || Math.abs(m.x) > 1.7 || this.phase !== 'play') return false;
    this.leap(i, 0); this.ahead({ n: -1, by: i, kind: 'block', at: 0 });
    return true;
  }
  private leap(i: number, late: number): void { const m = this.men[i]; m.air = late; m.act = 'block'; m.actT = late; m.high = 0; this.news.push({ kind: 'jump', by: i }); }
  /** 0 to 1: in a long rally arms and legs get heavy, so that it comes to an end by itself. */
  private get tired(): number { return clamp((this.rally - 8) / 9, 0, 1); }
  private rnd(k: number): number { return (this.next() + this.next() + this.next() - 1.5) * 1.33 * k; }

  /** The ball leaves the hands of player i. */
  private touch(i: number, kind: Kind, grade: number, o: P3, aim: Wish): void {
    const m = this.men[i], s = this.side(i), mate = this.men[this.partner(i)], tired = this.tired, e = [0.12, 0.38, 0.85, 1.15][grade] * (1 + tired * 1.3), came = this.path ? speed(this.path) : 0;
    let p: Path;
    if (kind === 'pass' || kind === 'dive') {
      const hard = Math.max(0, came - 8), wild = e * (0.75 + came * 0.06 + hard * 0.12), lift = [3.7, 3.55, 3.25, 3.5][grade];
      // A hard ball taken badly flies off the arms: flat and far, now and then right over the net.
      const slip = Math.max(0, grade - 0.6) * Math.min(6, hard) * 0.055 + tired * (0.27 + grade * 0.14);
      if (this.next() < slip) p = lob(o, s * (2.4 + this.rnd(4.2)), m.z + this.rnd(4.6), 1.9 + this.next() * 0.9);
      else p = lob(o, s * clamp(1.35 + this.rnd(wild * 1.2) + grade * 0.25, 0.7, 5.6), clamp(mate.z * 0.55 + m.z * 0.15 + this.rnd(wild * 1.3), -4, 4), lift);
    } else if (kind === 'set') {
      const z = clamp(mate.z * 0.75 + aim.z * 1.1, -2.6, 2.6);
      p = lob(o, s * clamp(0.95 + Math.abs(this.rnd(e * 0.5)), 0.6, 2.6), clamp(z + this.rnd(e * 0.8), -3.4, 3.4), aim.soft ? 3.5 : 4.15);
    } else if (kind === 'spike') {
      const deep = aim.x > 0.4 ? LONG - 0.75 : aim.x < -0.4 ? 3 : 4.8, z = clamp(aim.z, -1, 1) * (WIDE - 0.55);
      const x = deep + this.rnd(0.22 + e * 1.15), slow = 0.37 + grade * 0.08 + Math.max(0, Math.abs(o.x) - 1) * 0.05;
      p = drive(o, -s * Math.max(1.2, x), z + this.rnd(0.18 + e * 1.0), slow / (m.force * (1 + tired * 0.35)), 15, R + (grade < 2 || this.next() > 0.12 ? 0.1 : -0.35));
    } else if (kind === 'tip') p = lob(o, -s * clamp(2.0 + (aim.x > 0.4 ? 2.4 : 0) + this.rnd(e * 0.6), 0.8, 6), clamp(aim.z, -1, 1) * 2.6 + this.rnd(e * 0.6), Math.max(NET + 0.75, o.y + 0.4));
    else { const deep = aim.soft ? 2.8 : aim.x < -0.4 ? 3.2 : 5.1; p = lob(o, -s * (deep + this.rnd(e * 0.9)), clamp(aim.z, -1, 1) * 2.4 + this.rnd(e * 0.8), aim.soft ? 3.5 : 4.3); }
    if (kind === 'spike') { const b = this.stopped(i, p); if (b) { this.away(i, kind, grade, o, p, b); return; } }
    this.launch(i, kind, grade, p, m.team);
  }
  private blocked: { by: number; path: Path } | null = null;
  /** Who of the others has the hands in the way of this spike? */
  private stopped(i: number, p: Path): { by: number; at: P3; t: number } | null {
    const s = this.side(i), t = -p.o.x / p.v.x, at = spot(p, t);
    if (p.net || at.y > NET + 1.05) return null;
    for (const k of [0, 1, 2, 3]) {
      const m = this.men[k];
      if (this.side(k) === s || m.act !== 'block' || m.air < 0 || Math.abs(m.x) > 1.5) continue;
      if (m.air + t > 0.12 && m.air + t < JUMP - 0.06 && Math.abs(at.z - m.z) < 0.62) return { by: k, at, t };
    }
    return null;
  }
  /** A blocked ball: it comes back steeply, or it is only slowed and rises on the blocker's side. */
  private away(i: number, kind: Kind, grade: number, o: P3, p: Path, b: { by: number; at: P3; t: number }): void {
    const s = this.side(i), hard = this.next() < 0.55, q = { x: -s * 0.22, y: b.at.y, z: b.at.z };
    const back = hard ? drive({ ...q, x: s * 0.24 }, s * (1.6 + this.next() * 1.9), clamp(b.at.z + this.rnd(1.3), -3.2, 3.2), 0.72 + this.next() * 0.25, 9, -9) : lob(q, -s * (2 + this.next() * 2.4), clamp(b.at.z + this.rnd(1.6), -3.2, 3.2), 3.6);
    this.blocked = { by: b.by, path: back };
    this.launch(i, kind, grade, p, this.men[i].team, b.by);
  }

  /** A new flight. `at` >= 0: it only goes as far as the hands of that blocker. */
  private launch(by: number, kind: Kind, grade: number, path: Path, team: 0 | 1, at = -1): void {
    const s = team ? 1 : -1, low = falls(path, PASS_Y), end = spot(path, low > 0 ? low : path.end), over = Math.sign(end.x) !== s && !path.net;
    let to = -1, touches = kind === 'block' ? 0 : over ? 0 : this.touches + 1;
    if (kind === 'serve') touches = 0;
    if (at >= 0) to = at;
    else if (kind === 'block' || over) to = this.nearest(over ? (team ? 0 : 1) : team, end, kind === 'block' && !over ? -1 : by);
    else if (!path.net && touches < 3) to = this.partner(by);
    if (kind === 'serve' && !over) to = -1;
    const m = this.men[by], shot: Shot = { n: this.n, by, kind, grade, u: this.t, o: path.o, v: path.v, g: path.g, to, touches, score: [...this.score], server: this.server, turn: [...this.lastServer], x: m.x, z: m.z };
    if (at >= 0) shot.stop = true;
    this.send(shot); this.begin(shot, path);
  }
  private begin(s: Shot, path: Path): void {
    const m = this.men[s.by];
    this.path = path; this.by = s.by; this.to = s.to; this.touches = s.touches; this.phase = 'play'; this.t = 0; this.real = 0; this.told = 0; this.wish = null; this.coming = null; this.stopping = !!s.stop; this.n = s.n + 1; this.rally++;
    m.act = s.kind; m.actT = 0;
    if (s.kind === 'dive') m.stuck = 0.75; else if (s.kind === 'pass' || s.kind === 'over') m.stuck = 0.12;
    this.plan = this.to >= 0 && !s.stop ? this.look(false) : null;
    this.news.push({ kind: 'touch', by: s.by, what: s.kind, grade: s.grade, at: s.o, fast: speed(path), to: s.to });
  }
  private nearest(team: 0 | 1, at: P3, not: number): number {
    const c = [team * 2, team * 2 + 1].filter((i) => i !== not), d = (i: number): number => Math.hypot(this.men[i].x - at.x, this.men[i].z - at.z) + (this.men[i].stuck > 0.1 ? 2 : 0);
    return c.length < 2 || d(c[0]) <= d(c[1]) ? c[0] : c[1];
  }

  // ───── over the network ─────

  heard(s: Shot): void {
    if (this.phase === 'play' && s.n === this.n && this.far.has(this.to)) { const late = clamp(this.real - s.u, 0, 0.5); this.lag += (late - this.lag) * (late > this.lag ? 0.5 : 0.25); }
    this.queue.push(s);
  }
  heardAhead(a: Ahead): void {
    if (a.kind === 'block') { if (this.phase === 'play' && this.men[a.by].air < 0) this.leap(a.by, Math.min(0.2, this.lag / 2)); } else this.coming = { ...a, told: false };
  }
  private take(): void {
    const s = this.queue.shift()!;
    if (s.n < this.n) return;
    if (s.n > this.n || s.server !== this.server) {
      this.lastServer = [...s.turn]; this.score[0] = s.score[0]; this.score[1] = s.score[1]; this.server = s.server; this.blocked = null; }
    if (s.fell) { this.n = s.n + 1; this.path = fly(s.o, s.v, s.g); this.by = s.last!; this.ground(); return; }
    this.begin(s, fly(s.o, s.v, s.g));
  }

  // ───── time ─────

  update(dt: number, wishes: Wish[]): void {
    this.aim = wishes;
    // After a reload the whole match so far comes at once, after a gap in the line a good part of it: only the newest counts.
    if (this.queue.length > 3) this.queue = this.queue.slice(-1);
    if (this.queue.length && this.queue[0].n > this.n) this.take();
    this.men.forEach((m, i) => { m.actT += dt; if (!this.far.has(i)) this.move(m, i, wishes[i], dt); else this.air(m, dt); });
    if (this.phase === 'serve' || this.phase === 'toss') this.serving(dt, wishes[this.server]);
    else if (this.phase === 'play') this.playing(dt, wishes);
    else if (this.phase === 'dead') { this.t += dt; if (this.t - this.deadAt > 2.1) { if (this.winner >= 0) this.phase = 'over'; else { this.path = null; this.line(); } } }
  }
  private deadAt = 0;

  private serving(dt: number, w: Wish): void {
    this.t += dt;
    const i = this.server, far = this.far.has(i);
    if (far) {
      const s = this.queue[0];
      if (this.phase === 'serve') { if (s && this.t > 0.3) { this.phase = 'toss'; this.t = 0; this.news.push({ kind: 'toss', by: i }); } } else if (this.t >= TOSS) { if (s) this.take(); else this.t = TOSS; }
      return;
    }
    if (this.phase === 'serve') {
      if (this.t < 0.7) return;
      if (w.hit || w.soft) { this.charge = 1e-6; this.servedSoft = w.soft; }
      if (this.charge > 0) {
        if (w.hold) { this.charge += dt * 0.85 * (this.rising ? 1 : -1); if (this.charge >= 1) { this.charge = 1; this.rising = false; } else if (this.charge < 0.05 && !this.rising) this.rising = true; this.power = this.charge; }
        else { this.power = this.charge; this.phase = 'toss'; this.t = 0; this.news.push({ kind: 'toss', by: i }); }
      }
      return;
    }
    if (this.t < TOSS) return;
    const s = this.side(i), m = this.men[i], b = this.ball()!, k = m.help ? Math.min(this.power, 0.8) : this.power, o = { x: b.x, y: 2.35, z: b.z };
    // Weak power falls short of the far lines, full power flies over them.
    const x = 2.2 + k * 4.9 + this.rnd(0.22), z = clamp(w.z, -1, 1) * 2.7 + this.rnd(0.3);
    this.launch(i, 'serve', 1, this.servedSoft ? lob(o, -s * Math.min(x, 6), z, 4.6) : drive(o, -s * x, z, 1.32 - k * 0.42, 8.4, R + 0.12), m.team);
  }

  private playing(dt: number, wishes: Wish[]): void {
    const p = this.path!, far = this.far.has(this.to), i = this.to;
    let rate = 1;
    if (far && this.plan) {
      const s = this.queue[0], due = this.coming?.n === this.n ? this.coming.at : this.plan.t;
      if (s) rate = this.t < s.u ? 1.25 : 1;
      else { rate = due / (due + this.lag + 0.05); if (this.t > due) rate *= Math.max(0.04, 1 - (this.t - due) * 6); }
    }
    const was = this.t; this.t += dt * rate; this.real += dt;
    if (this.stopping && !this.blocked) this.t = Math.min(this.t, p.end - 0.05);
    if (p.net && was < p.net.t && this.t >= p.net.t) this.news.push({ kind: 'net', at: spot(p, p.net.t) });
    // The hands of a blocker are in the way.
    if (this.blocked) { const t = Math.abs(p.o.x / p.v.x); if (this.t >= t) { const b = this.blocked; this.blocked = null; this.launch(b.by, 'block', 1, b.path, this.men[b.by].team); } return; }
    const s = this.queue[0];
    if (s && (s.n !== this.n || this.t >= Math.min(s.u, p.end))) { this.take(); return; }
    const c = this.coming;
    if (far && c && c.n === this.n) this.warm(c.by, c.kind, c.at - this.t, c);
    if (far || this.stopping) return;
    for (let k = 0; k < 4; k++) if (!this.far.has(k) && (wishes[k].hit || wishes[k].soft)) { if (k === i) this.press(k, wishes[k]); else this.block(k); }
    if (i >= 0) {
      const w = this.wish, m = this.men[i];
      if (w) {
        const left = w.at - this.t;
        this.warm(i, w.plan.kind, left, w);
        if (left <= 0) this.meet(i, w.plan.kind, w.soft, w.err);
      } else if (m.help && this.plan && this.t >= this.plan.t) this.meet(i, this.plan.kind === 'spike' ? 'over' : this.plan.kind, false, 0.3);
    }
    if (this.phase === 'play' && this.path === p && this.t >= p.end) { if (i >= 0) this.send({ n: this.n, by: i, kind: 'pass', grade: 3, u: p.end, o: p.o, v: p.v, g: p.g, to: -1, touches: this.touches, score: [...this.score], server: this.server, turn: [...this.lastServer], x: this.men[i].x, z: this.men[i].z, fell: true, last: this.by }); this.n++; this.ground(); }
  }
  /** The movement that leads up to a touch. */
  private warm(i: number, kind: Kind, left: number, told: { told: boolean }): void {
    const m = this.men[i];
    if (kind === 'spike' && m.air < 0 && left < 0.31 && left > 0) { m.air = 0; m.act = 'jump'; m.actT = 0; this.news.push({ kind: 'jump', by: i }); }
    if (!told.told && left < (kind === 'spike' ? 0.31 : 0.2)) { told.told = true; this.news.push({ kind: 'swing', by: i, what: kind, in: Math.max(0.02, left) }); }
  }
  private meet(i: number, kind: Kind, soft: boolean, err: number): void {
    const m = this.men[i], at = spot(this.path!, this.t), far = Math.hypot(at.x - m.x, at.z - m.z), a = this.aim[i];
    // A hard ball asks for a better moment, and one at arm's length for more than one close to the body.
    const pace = Math.max(0, speed(this.path!) - 7) / 7, off = Math.abs(err) * (kind === 'pass' ? 1 + pace * 0.9 : 1) + (kind === 'pass' ? pace * 0.055 + far * 0.03 : kind === 'spike' ? Math.max(0, far - 0.4) * 0.12 : 0);
    let grade = off < 0.075 ? 0 : off < 0.17 ? 1 : 2;
    this.wish = null;
    if (kind === 'spike') { if (far > REACH + 0.25) return; }
    else if (far > REACH) { if (far > DIVE || at.y > 1.4 && far > REACH + 0.5) return; grade = 3; if (kind === 'pass' || kind === 'set') kind = 'dive'; m.vx = (at.x - m.x) * 7; m.vz = (at.z - m.z) * 7; }
    if (kind === 'spike' && soft) kind = 'tip';
    this.touch(i, kind, grade, at, { ...a, soft });
  }
  /** The ball is on the sand. */
  private ground(): void {
    const p = this.path!, at = spot(p, p.end), last = this.men[this.by].team, inside = Math.abs(at.x) < LONG + R * 0.6 && Math.abs(at.z) < WIDE + R * 0.6, side = at.x > 0 ? 1 : 0;
    const team = (p.net ? 1 - last : inside ? 1 - side : 1 - last) as 0 | 1;
    this.phase = 'dead'; this.t = p.end; this.deadAt = p.end; this.plan = null; this.wish = null; this.to = -1;
    this.score[team]++;
    this.news.push({ kind: 'sand', at, hard: p.net ? 0.2 : clamp(Math.hypot(p.v.x, p.v.y - p.g * p.end) / 14, 0.2, 1) }, { kind: 'point', team, why: p.net ? 'net' : !inside ? 'out' : side === last && this.touches > 2 ? 'four' : 'in', touches: this.rally, over: this.winner >= 0 });
    // Who wins the ball serves; when the serve changes sides, the partners take turns.
    if (this.men[this.server].team !== team) { this.lastServer[1 - team] = this.server; this.server = this.partner(this.lastServer[team]); }
  }

  private air(m: Man, dt: number): void {
    if (m.air >= 0) { m.air += dt; const k = m.air / JUMP; m.high = Math.max(0, 4 * HOP * k * (1 - k)); if (k >= 1) { m.air = -1; m.high = 0; m.stuck = Math.max(m.stuck, 0.08); } }
    if (m.stuck > 0) m.stuck -= dt;
  }
  private move(m: Man, i: number, w: Wish, dt: number): void {
    this.air(m, dt);
    const s = this.side(i), own = this.to === i && this.phase === 'play', plan = own ? this.wish?.plan ?? this.plan : null;
    let x = w.x * -s, z = w.z;
    const goTo = (gx: number, gz: number, k: number): void => { const dx = gx - m.x, dz = gz - m.z, d = Math.hypot(dx, dz); if (d < 0.03) { x = z = 0; return; } const v = Math.min(k, d * 5); x = (dx / d) * v; z = (dz / d) * v; };
    if (this.phase === 'serve' || this.phase === 'toss' || (this.phase === 'dead' && this.t - this.deadAt > 1.0 && this.winner < 0)) {
      const h = this.post(i);
      if (i === this.server && this.phase !== 'dead') { goTo(h.x, h.z, 1.15); if (this.phase === 'serve' && Math.abs(h.x - m.x) < 0.3 && w.z) { z = 0; } } else if (this.phase === 'dead' || !(w.x || w.z)) goTo(h.x, h.z, 0.8);
    } else if (plan && this.wish) {
      // The button is pressed: the last step is done for the player.
      const back = plan.kind === 'spike' ? 0.3 : plan.kind === 'pass' ? 0.42 : 0.14; goTo(plan.x + s * back, plan.z, 1.25);
    } else if (plan && m.help && !(w.x || w.z)) goTo(plan.x + s * (plan.kind === 'spike' ? 0.6 : 0.2), plan.z, 0.86);
    const q = Math.hypot(x, z), top_ = RUN * m.run * (1 - this.tired * 0.16) * (m.air >= 0 ? 0.45 : 1), k = m.stuck > 0 ? 0 : (q > 1.25 ? 1.25 / q : 1) * top_;
    const pull = 1 - Math.exp(-dt * (m.air >= 0 ? 5 : 13));
    m.vx += (x * k - m.vx) * pull; m.vz += (z * k - m.vz) * pull;
    m.x += m.vx * dt; m.z += m.vz * dt;
    m.x = s * clamp(m.x * s, 0.42, LONG + 2.2); m.z = clamp(m.z, -WIDE - 1.6, WIDE + 1.6);
    // Partners do not stand inside each other.
    const o = this.men[this.partner(i)], dx = m.x - o.x, dz = m.z - o.z, d = Math.hypot(dx, dz);
    if (d < 0.7 && d > 1e-3 && !own) { m.x += (dx / d) * (0.7 - d) * 0.3; m.z += (dz / d) * (0.7 - d) * 0.3; }
  }
}
