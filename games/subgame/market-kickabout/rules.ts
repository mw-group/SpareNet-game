// Market Kickabout, the match itself: eight figures, a ball, a yard with boards all round. No drawing, no clock of
// its own: step() moves everything by one tick. The whole state is numbers and can be packed into a list and put
// back, so a guest of an online match can take over how it stands at the host and run on from there.

export const TICK = 1 / 60;
/** Half the length and half the width of the yard, in metres. Goals stand at x = -LONG and x = LONG. */
export const LONG = 11, WIDE = 6.4;
export const GOAL = 1.65, BAR = 1.7, DEEP = 0.9;
export const BALL = 0.16, MAN = 0.34;
export const LASTS = 180, GOLDEN = 60;

export type Team = 0 | 1;
export const foe = (t: Team): Team => (t ? 0 : 1);
/** The way a team plays: 1 is towards x = LONG. */
export const way = (t: Team): 1 | -1 => (t ? -1 : 1);

/** What one person wants right now. Buttons are held or not; a press is seen when it changes. */
export interface Pad { x: number; z: number; run: boolean; pass: boolean; shoot: boolean }
export const REST: Pad = { x: 0, z: 0, run: false, pass: false, shoot: false };

export const FREE = 0, KICK = 1, SLIDE = 2, DOWN = 3, DIVE = 4, HOLD = 5, CHEER = 6;
export interface Man {
  /** 0 to 7. Team and post follow from it: post 0 is the keeper. */
  readonly i: number; readonly team: Team; readonly post: number;
  x: number; z: number; vx: number; vz: number;
  /** Where he looks, in radians: 0 is x, a quarter turn is z. */
  face: number;
  act: number; t: number;
  /** Until he may touch the ball again after a kick, or go down for it again. */
  cool: number;
  /** Seconds the shot has been drawn back, 0 when it is not. */
  charge: number;
  breath: number;
  /** Where he means to go and until when he keeps to it. */
  gx: number; gz: number; think: number;
  /** Way of a dive or of a slide. */
  dz: number;
}
export interface Ball { x: number; y: number; z: number; vx: number; vy: number; vz: number; /** Bend of a shot. */ curl: number }

export const PLAY = 0, KICKOFF = 1, GOALED = 2, OVER = 3;
export type Kind = 'kick' | 'pass' | 'lob' | 'wall' | 'post' | 'bounce' | 'take' | 'win' | 'slide' | 'fall' | 'catch' | 'parry' | 'goal' | 'whistle' | 'end' | 'net' | 'golden';
export interface News { k: Kind; x: number; y: number; z: number; v: number; who: number; tick: number }

/** How well the computer plays: 0 easy, 1 usual, 2 hard. Every match is played with the last (`STRENGTH`). */
export interface Skill { pace: number; wait: number; miss: number; press: number; keeper: number; eye: number; /** How fast he picks the ball off a foe he stands next to. */ grab: number; /** How near he stands to a foe with the ball while he only watches. */ room: number }
export const SKILLS: Skill[] = [
  { pace: 0.77, wait: 0.85, miss: 0.26, press: 0.2, keeper: 0.22, eye: 0.3, grab: 0.006, room: 2.6 },
  { pace: 0.83, wait: 0.64, miss: 0.27, press: 0.55, keeper: 0.52, eye: 0.57, grab: 0.012, room: 1.6 },
  { pace: 0.84, wait: 0.54, miss: 0.27, press: 0.62, keeper: 0.64, eye: 0.6, grab: 0.013, room: 1.3 },
];
export const STRENGTH = 2;
export interface Setup {
  seed: number;
  /** Which team each person plays for, by person. */
  people: Team[];
  /** Strength of the computer's figures in each team. */
  skill: [number, number];
}

const clamp = (v: number, a: number, b: number): number => (v < a ? a : v > b ? b : v);
const near = (a: number, b: number): number => { let d = (b - a) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; return d; };
const SPEED = 4.3, SPRINT = 6.1, DRAG = 0.72, PULL = 9.8;
/** Where the posts stand when nothing happens, as parts of the half length and width, seen towards the foe's goal. */
const SHAPE: [number, number][] = [[-0.93, 0], [-0.42, 0], [0.12, -0.52], [0.12, 0.52]];

export class Match {
  readonly setup: Setup;
  men: Man[] = [];
  ball: Ball = { x: 0, y: BALL, z: 0, vx: 0, vy: 0, vz: 0, curl: 0 };
  /** Who has the ball at his feet or in his hands, -1 nobody. */
  owner = -1;
  /** Who touched it last, and whom a pass is meant for. */
  last = -1; aimed = -1;
  score: [number, number] = [0, 0];
  phase = KICKOFF; clock = 0; wait = 1.2; tick = 0; golden = 0;
  /** Team that kicks off, and the winner at the end (-1 level). */
  starts: Team = 0; winner = -1;
  /** Which figure each person moves, and which buttons were held in the tick before (bits). */
  at: number[] = []; held: number[] = [];
  /** People whose line is gone: the computer plays their figures until they are back. */
  away: number[] = [];
  private roll: number;
  news: News[] = [];
  /** Which way a shot is going to cross the goal line; worked out once per kick for the keepers. */
  private danger = 0;
  shots: [number, number] = [0, 0];

  constructor(setup: Setup) {
    this.setup = setup;
    this.roll = (setup.seed % 2147483646) + 1;
    this.starts = (setup.seed % 2) as Team;
    for (let i = 0; i < 8; i++) this.men.push({ i: i, team: (i >> 2) as Team, post: i & 3, x: 0, z: 0, vx: 0, vz: 0, face: 0, act: FREE, t: 0, cool: 0, charge: 0, breath: 1, gx: 0, gz: 0, think: 0, dz: 0 });
    setup.people.forEach((t, p) => { this.at[p] = this.pick(t, p, true); this.held[p] = 0; this.away[p] = 0; });
    this.line();
  }

  // ───────── Small things ─────────
  private rnd(): number { this.roll = (this.roll * 48271) % 2147483647; return this.roll / 2147483647; }
  private say(k: Kind, v = 0, who = -1): void { const b = this.ball; this.news.push({ k: k, x: b.x, y: b.y, z: b.z, v: v, who: who, tick: this.tick }); }
  /** The person who moves figure i, or -1. */
  person(i: number): number { return this.at.indexOf(i); }
  private skill(t: Team): Skill { return SKILLS[this.setup.skill[t]]; }
  private far(m: Man, x: number, z: number): number { return Math.hypot(m.x - x, m.z - z); }
  private home(m: Man): [number, number] { const s = SHAPE[m.post]; return [s[0] * LONG * way(m.team), s[1] * WIDE * way(m.team)]; }

  /** Everyone to his place, the ball in the middle. */
  private line(): void {
    const b = this.ball;
    Object.assign(b, { x: 0, y: BALL, z: 0, vx: 0, vy: 0, vz: 0, curl: 0 });
    this.owner = -1; this.aimed = -1; this.danger = 0;
    for (const m of this.men) {
      const [x, z] = this.home(m), s = way(m.team);
      m.x = m.post > 1 ? -s * (m.team === this.starts ? 1.6 : 4.2) : x; m.z = z * (m.post > 1 && m.team === this.starts ? 0.95 : 1);
      if (m.team === this.starts && m.post === 2) { m.x = -s * 0.5; m.z = 0; }
      m.vx = m.vz = 0; m.face = s > 0 ? 0 : Math.PI; m.act = FREE; m.t = m.cool = m.charge = m.think = 0;
    }
    this.setup.people.forEach((t, p) => { this.at[p] = -1; });
    this.setup.people.forEach((t, p) => { if (!this.away[p]) this.at[p] = this.pick(t, p, true); });
  }
  /** The figure a person should move now: the nearest to the ball that nobody else moves. Keepers mind themselves. */
  private pick(t: Team, p: number, fresh = false): number {
    let best = -1, d = 1e9;
    const b = this.ball, now = this.at[p] ?? -1;
    for (const m of this.men) {
      if (m.team !== t || !m.post || (this.at.includes(m.i) && this.at[p] !== m.i)) continue;
      if (!fresh && m.i === now) continue;
      // Someone between the ball and the own goal is more use than one who has to run after it.
      const e = Math.hypot(m.x - b.x - b.vx * 0.25, m.z - b.z - b.vz * 0.25) + ((m.x - b.x) * way(t) > 0.4 ? 1.6 : 0) + (m.act === DOWN ? 3 : 0);
      if (e < d) { d = e; best = m.i; }
    }
    return best < 0 ? now : best;
  }

  // ───────── One tick ─────────
  step(pads: Pad[]): void {
    this.tick++;
    if (this.phase === OVER) { this.free(); for (const m of this.men) this.drift(m); return; }
    if (this.phase === KICKOFF) { this.wait -= TICK; if (this.wait <= 0) { this.phase = PLAY; this.say('whistle'); } }
    else if (this.phase === GOALED) { this.wait -= TICK; if (this.wait <= 0) this.again(); }
    else this.time();
    this.people(pads);
    if (this.phase !== KICKOFF) for (const m of this.men) this.live(m, pads);
    this.apart();
    if (this.owner >= 0) this.carry(); else this.free();
    if (this.phase === PLAY) { this.touch(); this.goal(); }
  }
  private time(): void {
    this.clock += TICK;
    const level = this.score[0] === this.score[1];
    if (!this.golden && this.clock >= LASTS) { if (level) { this.golden = 1; this.say('golden'); } else this.end(); }
    else if (this.golden && this.clock >= LASTS + GOLDEN) this.end();
  }
  private end(): void {
    const [a, b] = this.score;
    this.phase = OVER; this.winner = a > b ? 0 : b > a ? 1 : -1; this.owner = -1;
    for (const m of this.men) { m.act = m.team === this.winner ? CHEER : FREE; m.t = 0; m.charge = 0; }
    this.say('end');
  }
  private again(): void { this.phase = KICKOFF; this.wait = 1.1; this.line(); }

  /** Presses that change who moves whom, and what the buttons mean for the one who has the ball. */
  private people(pads: Pad[]): void {
    this.setup.people.forEach((team, p) => {
      const pad = pads[p] ?? REST, bits = (pad.pass ? 1 : 0) | (pad.shoot ? 2 : 0), down = bits & ~this.held[p], up = this.held[p] & ~bits;
      this.held[p] = bits;
      if (this.away[p]) { this.at[p] = -1; return; }
      if (this.at[p] < 0) this.at[p] = this.pick(team, p, true);
      if (this.phase !== PLAY) return;
      const own = this.owner >= 0 ? this.men[this.owner] : null;
      // The ball chooses: whoever of the team gets it is moved by a person, if one is free to.
      if (own && own.team === team && own.post && this.person(own.i) < 0 && this.nearest(team) === p) this.at[p] = own.i;
      const m = this.men[this.at[p]];
      if (!m) return;
      if (own && own.team === team && own.act === HOLD) { if (down && own.t > 0.35 && this.first(team) === p) this.throw(own, pad); return; }
      if (own === m) {
        if (m.act !== FREE) return;
        if (down & 1) { this.pass(m, pad.x, pad.z, false); return; }
        if (bits & 2) m.charge = Math.min(0.8, m.charge + TICK);
        else if (up & 2 && m.charge > 0) this.shoot(m, pad.x, pad.z, m.charge);
      } else {
        m.charge = 0;
        if (down & 1 && !(own && own.team === team)) { this.at[p] = this.pick(team, p); }
        else if (down & 1 && own && this.person(own.i) < 0) this.pass(own, m.x - own.x, m.z - own.z, false, m);
        if (down & 2 && m.act === FREE && m.cool <= 0 && !(own && own.team === team)) this.slide(m, pad.x, pad.z);
      }
    });
  }
  private first(t: Team): number { return this.setup.people.findIndex((u, p) => u === t && !this.away[p]); }
  /** The person of this team whose figure is nearest to the ball: he gets the one who has it. */
  private nearest(t: Team): number {
    let best = -1, d = 1e9;
    this.setup.people.forEach((u, p) => { const m = this.men[this.at[p]]; if (u !== t || !m || m.i === this.owner) return; const e = this.far(m, this.ball.x, this.ball.z); if (e < d) { d = e; best = p; } });
    return best;
  }

  // ───────── Figures ─────────
  private live(m: Man, pads: Pad[]): void {
    m.t += TICK; m.cool = Math.max(0, m.cool - TICK);
    if (this.phase === GOALED) { this.drift(m); return; }
    if (m.act === KICK) { if (m.t > 0.26) m.act = FREE; this.drift(m, 3); return; }
    if (m.act === SLIDE) { const k = m.t < 0.42 ? 1 : 0.9; m.vx *= k; m.vz *= k; m.x += m.vx * TICK; m.z += m.vz * TICK; if (m.t > 0.75) { m.act = FREE; m.cool = 0.5; } return; }
    if (m.act === DOWN) { this.drift(m, 4); if (m.t > 0.85) { m.act = FREE; m.cool = 0.15; } return; }
    if (!m.post) { this.keep(m); return; }
    const p = this.person(m.i);
    if (p >= 0) {
      const pad = pads[p] ?? REST, l = Math.hypot(pad.x, pad.z), k = l > 1 ? 1 / l : 1, run = pad.run && m.breath > 0.03 && l > 0.3;
      m.breath = clamp(m.breath + (run ? -TICK / 3.6 : TICK / 5), 0, 1);
      // The one a pass is meant for runs to meet it while the stick is let go.
      if (l < 0.15 && this.aimed === m.i && this.owner < 0) { this.meet(m, 1); return; }
      this.go(m, pad.x * k, pad.z * k, (run ? SPRINT : SPEED) * (this.owner === m.i ? 0.9 : 1) * (m.charge > 0 ? 0.6 : 1));
    } else this.think(m);
  }
  /** Run: the wish is a direction with a length up to 1. Turning costs a little speed. */
  private go(m: Man, x: number, z: number, speed: number): void {
    const l = Math.hypot(x, z), grip = 1 - Math.exp(-(l > 0.05 ? 9 : 11) * TICK);
    m.vx += (x * speed - m.vx) * grip; m.vz += (z * speed - m.vz) * grip;
    if (l > 0.1) m.face += near(m.face, Math.atan2(z, x)) * (1 - Math.exp(-13 * TICK));
    else if (this.owner !== m.i) m.face += near(m.face, Math.atan2(this.ball.z - m.z, this.ball.x - m.x)) * (1 - Math.exp(-6 * TICK));
    m.x += m.vx * TICK; m.z += m.vz * TICK;
  }
  private drift(m: Man, rate = 3): void { const k = Math.exp(-rate * TICK); m.vx *= k; m.vz *= k; m.x += m.vx * TICK; m.z += m.vz * TICK; }
  private to(m: Man, x: number, z: number, speed: number): void { const dx = x - m.x, dz = z - m.z, l = Math.hypot(dx, dz), k = l > 1e-3 ? Math.min(1, l / 0.7) / l : 0; this.go(m, dx * k, dz * k, speed); }
  /** Bodies push each other aside and stay inside the boards. */
  private apart(): void {
    const men = this.men;
    for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) {
      const a = men[i], b = men[j], dx = b.x - a.x, dz = b.z - a.z, d = Math.hypot(dx, dz), over = 2 * MAN - d;
      if (over <= 0 || a.act === SLIDE || b.act === SLIDE) continue;
      const nx = d > 1e-4 ? dx / d : 1, nz = d > 1e-4 ? dz / d : 0, wa = a.act === HOLD ? 0 : 0.5, wb = b.act === HOLD ? 0 : 0.5;
      a.x -= nx * over * wa; a.z -= nz * over * wa; b.x += nx * over * wb; b.z += nz * over * wb;
    }
    for (const m of men) { m.x = clamp(m.x, -LONG + MAN, LONG - MAN); m.z = clamp(m.z, -WIDE + MAN, WIDE - MAN); }
  }

  // ───────── The computer's figures ─────────
  /** Time until the ball or a runner is at a place decides who is free. */
  private open(m: Man, x: number, z: number): number { let d = 9; for (const o of this.men) if (o.team !== m.team) d = Math.min(d, Math.hypot(o.x - x, o.z - z)); return d; }
  /** How clear the way from a to b is: distance of the nearest foe to that line, without keepers when asked. */
  clear(t: Team, x0: number, z0: number, x1: number, z1: number, keepers = true): number {
    let d = 9; const dx = x1 - x0, dz = z1 - z0, l2 = dx * dx + dz * dz || 1;
    for (const o of this.men) if (o.team !== t && (keepers || o.post)) { const k = ((o.x - x0) * dx + (o.z - z0) * dz) / l2; if (k < 0.06 || k > 1.05) continue; d = Math.min(d, Math.hypot(o.x - x0 - dx * k, o.z - z0 - dz * k)); }
    return d;
  }
  private meet(m: Man, pace: number): void {
    // Where can he be before the ball is there?
    const b = this.ball; let x = b.x, z = b.z, vx = b.vx, vz = b.vz;
    for (let t = 0; t < 1.6; t += 0.08) {
      if (this.far(m, x, z) < SPRINT * pace * t + 0.25) break;
      x += vx * 0.08; z += vz * 0.08; const k = Math.exp(-DRAG * 0.08); vx *= k; vz *= k;
      if (Math.abs(x) > LONG) { x = clamp(x, -LONG, LONG); vx *= -0.6; } if (Math.abs(z) > WIDE) { z = clamp(z, -WIDE, WIDE); vz *= -0.6; }
    }
    this.to(m, x, z, SPRINT * pace);
  }
  /** Someone who is not going for the ball leaves room around it, so that the yard stays open. */
  private wide(m: Man, x: number, z: number, room: number, speed: number): void {
    const b = this.ball, dx = x - b.x, dz = z - b.z, l = Math.hypot(dx, dz);
    if (l < room) { const k = l > 0.05 ? room / l : 0; x = k ? b.x + dx * k : b.x - way(m.team) * room; z = k ? b.z + dz * k : b.z; }
    this.to(m, clamp(x, -LONG + 1, LONG - 1), clamp(z, -WIDE + 0.7, WIDE - 0.7), speed);
  }
  private think(m: Man): void {
    const s = this.skill(m.team), own = this.owner >= 0 ? this.men[this.owner] : null, w = way(m.team), b = this.ball;
    m.think -= TICK;
    if (own === m) { this.attack(m, s, w); return; }
    const mates = this.men.filter((o) => o.team === m.team && o.post && o.act !== DOWN);
    if (!own) {
      // A loose ball: the nearest goes, or the one it is meant for.
      let first = m, d = 1e9;
      for (const o of mates) { const e = this.far(o, b.x + b.vx * 0.3, b.z + b.vz * 0.3) - (this.aimed === o.i ? 3 : 0); if (e < d) { d = e; first = o; } }
      if (first === m) { this.meet(m, s.pace); return; }
    }
    const ours = own ? own.team === m.team : this.last >= 0 && this.men[this.last].team === m.team;
    if (ours) { this.support(m, s, w); return; }
    // Defend: one goes to the ball, one stays between it and the goal, one minds the most dangerous foe.
    const rank = mates.map((o) => ({ o: o, d: this.far(o, b.x, b.z) + ((o.x - b.x) * w > 0.3 ? 2 : 0) + (this.person(o.i) >= 0 ? -0.6 : 0) })).sort((a, c) => a.d - c.d).findIndex((q) => q.o === m);
    if (rank === 0) {
      if (m.think <= 0) { m.think = 0.2 + this.rnd() * 0.25; m.dz = this.rnd() < s.press ? 1 : 0; }
      const gx = -w * LONG, k = Math.hypot(gx - b.x, b.z) || 1, off = m.dz ? 0.35 : s.room;
      this.to(m, b.x + ((gx - b.x) / k) * off, b.z - (b.z / k) * off, SPRINT * s.pace * (m.dz ? 1 : 0.86));
      if (own && own.act === FREE && m.cool <= 0 && m.act === FREE && this.far(m, b.x, b.z) < 1.15 && this.rnd() < s.press * 0.012) this.slide(m, b.x - m.x, b.z - m.z);
    } else if (rank === 1) this.wide(m, b.x + (-w * (LONG - 1.2) - b.x) * 0.5, b.z * 0.4, 3.4, SPEED * 1.15 * s.pace);
    else {
      let who: Man | null = null, v = -1e9;
      for (const o of this.men) if (o.team !== m.team && o.post && o.i !== this.owner) { const e = -o.x * w - this.far(m, o.x, o.z) * 0.4; if (e > v) { v = e; who = o; } }
      if (who) this.wide(m, who.x - w * 1.2, who.z * 0.95 + (b.z - who.z) * 0.08, 3.4, SPEED * 1.15 * s.pace);
    }
  }
  /** Without the ball but in possession: find a place where a pass can arrive and something can come of it. */
  private support(m: Man, s: Skill, w: number): void {
    const b = this.ball;
    if (m.think <= 0) {
      m.think = 0.45 + this.rnd() * 0.35;
      const lead = clamp(b.x * w, -LONG, LONG), side = m.post === 1 ? 0 : m.post === 2 ? -w : w;
      let v = -1e9;
      for (let k = 0; k < 9; k++) {
        const x = k ? clamp(lead + (m.post === 1 ? -4.2 : 1.8) + (this.rnd() - 0.5) * 6, -LONG + 2, LONG - 1.8) * w : m.gx, z = k ? clamp(side * WIDE * 0.5 + (this.rnd() - 0.5) * WIDE * 1.1, -WIDE + 0.8, WIDE - 0.8) : m.gz;
        let e = Math.min(3, this.open(m, x, z)) + Math.min(1.4, this.clear(m.team, b.x, b.z, x, z)) * 1.6 - this.far(m, x, z) * 0.16 - Math.abs(Math.hypot(x - b.x, z - b.z) - 5.6) * 0.36 + (m.post === 1 ? 0 : x * w * 0.12);
        for (const o of this.men) if (o.team === m.team && o !== m && o.post) e -= Math.max(0, 4.5 - Math.hypot(o.gx - x, o.gz - z)) * 0.8;
        if (e > v) { v = e; m.gx = x; m.gz = z; }
      }
    }
    this.wide(m, m.gx, m.gz, 3.6, SPEED * 1.12 * s.pace);
  }
  /** The worth of having the ball at a place. */
  private worth(m: Man, x: number, z: number): number { const w = way(m.team), d = Math.hypot(w * LONG - x, z); return 6 - d * 0.42 + Math.min(2.2, this.open(m, x, z)) * 0.9 + (d < 7 ? Math.min(1, this.clear(m.team, x, z, w * LONG, 0, false)) * 1.5 : 0); }
  private attack(m: Man, s: Skill, w: number): void {
    const gx = w * LONG, d = Math.hypot(gx - m.x, m.z), tight = this.open(m, m.x, m.z);
    if (m.charge > 0) { m.charge += TICK; this.go(m, Math.cos(m.face) * 0.6, Math.sin(m.face) * 0.6, SPEED * 0.6); if (m.charge > 0.16 + d * 0.028) this.shoot(m, 0, m.dz, m.charge); return; }
    if (m.think <= 0) {
      m.think = s.wait * (0.6 + this.rnd() * 0.7);
      // Shoot past the keeper, at the emptier side.
      const k = this.men[foe(m.team) * 4], side = k.z > 0.12 ? -1 : k.z < -0.12 ? 1 : this.rnd() < 0.5 ? -1 : 1, lane = this.clear(m.team, m.x, m.z, gx, side * GOAL * 0.7, false), steep = Math.abs(gx - m.x) / (d || 1);
      if (d < 4.4 + 3.6 * s.eye && lane > 0.45 && steep > 0.4 && this.rnd() < (d < 4.5 ? 0.95 : 0.5)) { m.charge = TICK; m.dz = this.rnd() < s.eye ? side : -side; return; }
      let best: Man | null = null, v = this.worth(m, m.x + Math.cos(m.face), m.z + Math.sin(m.face)) + (tight > 1.3 ? 1.1 : tight > 0.8 ? 0.1 : -0.9);
      for (const o of this.men) if (o.team === m.team && o !== m && o.post && o.act === FREE) {
        const l = this.clear(m.team, m.x, m.z, o.x, o.z), g = this.far(m, o.x, o.z);
        if (g < 1.8 || g > 13) continue;
        const e = this.worth(m, o.x, o.z) + (l < 0.55 ? -3.2 : l < 0.9 ? -0.8 : 0) - (this.person(o.i) >= 0 ? -0.8 : 0) + (this.rnd() - 0.5) * (1.6 - s.eye);
        if (e > v) { v = e; best = o; }
      }
      if (best) { const lane2 = this.clear(m.team, m.x, m.z, best.x, best.z); this.pass(m, best.x - m.x, best.z - m.z, lane2 < 0.7 && this.far(m, best.x, best.z) > 4, best); return; }
      // Keep it: look for the freest way that still leads on.
      let a = Math.atan2(-m.z * 0.7, gx - m.x), e = -1e9;
      for (let q = -4; q <= 4; q++) { const t = Math.atan2(-m.z * 0.55, gx - m.x) + q * 0.38, x = m.x + Math.cos(t) * 2, z = m.z + Math.sin(t) * 2, out = Math.max(0, Math.abs(z) - WIDE + 0.6) + Math.max(0, Math.abs(x) - LONG + 0.6), g = Math.min(2.4, this.open(m, x, z)) * 1.2 + Math.min(1.2, this.clear(m.team, m.x, m.z, x, z)) - Math.abs(q) * 0.24 - out * 4; if (g > e) { e = g; a = t; } }
      m.gx = Math.cos(a); m.gz = Math.sin(a);
    }
    this.go(m, m.gx, m.gz, (tight < 1.6 || d > 6 ? SPRINT * 0.93 : SPEED) * s.pace * 0.92);
  }

  // ───────── Keepers ─────────
  private keep(m: Man): void {
    const s = this.skill(m.team), b = this.ball, w = way(m.team), gx = -w * LONG, people = this.first(m.team) >= 0, able = people ? Math.max(0.9, s.keeper) : s.keeper;
    if (m.act === HOLD) {
      this.go(m, 0, 0, 0); m.face = Math.atan2(-m.z * 0.3, w);
      const mine = people ? 2.6 : 1 + s.wait * 0.6;
      if (m.t > mine) this.throw(m, REST);
      return;
    }
    if (m.act === DIVE) { const k = Math.exp(-(m.t < 0.34 ? 0.6 : 7) * TICK); m.vx *= k; m.vz *= k; m.x += m.vx * TICK; m.z += m.vz * TICK; if (m.t > 0.95) { m.act = FREE; m.cool = 0.1; } return; }
    // A shot on the way in: where and when does it cross his line?
    if (this.owner < 0 && b.vx * -w > 3.2) {
      const t = (gx + w * 0.55 - b.x) / b.vx, z = b.z + b.vz * t * 0.97 + b.curl * t * t * 0.5, y = b.y + b.vy * t - PULL * 0.5 * t * t;
      if (t > 0 && t < 1.3 && Math.abs(z) < GOAL + 0.45 && y < BAR + 0.4) {
        this.danger += TICK;
        const gap = z - m.z;
        if (this.danger > 0.3 - able * 0.17) {
          if (Math.abs(gap) > 0.5 && t < 0.42 + Math.abs(gap) * 0.1) { m.act = DIVE; m.t = 0; m.dz = Math.sign(gap); m.vz = clamp(gap / Math.max(0.16, t), -4.6 - 2.2 * able, 4.6 + 2.2 * able); m.vx = 0; m.face = w > 0 ? 0 : Math.PI; return; }
          this.to(m, gx + w * 0.55, z, SPRINT * able); m.face = Math.atan2(b.z - m.z, b.x - m.x); return;
        }
      }
    } else this.danger = 0;
    const near2 = Math.hypot(b.x - gx, b.z), loose = this.owner < 0 && near2 < 3.6 && Math.hypot(b.vx, b.vz) < 5;
    let quick = true; for (const o of this.men) if (o.team !== m.team && this.far(o, b.x, b.z) < this.far(m, b.x, b.z) - 0.3) quick = false;
    if (loose && quick) { this.meet(m, 0.95); return; }
    // Stand on the line from the ball to the goal, further out the nearer the ball is.
    const out = clamp(3.4 - near2 * 0.16, 0.5, near2 < 4.5 ? 1.5 : 1.1), k = out / (near2 || 1);
    this.to(m, gx + (b.x - gx) * k, clamp(b.z * k * 1.25, -GOAL * 0.8, GOAL * 0.8), SPEED * (0.75 + 0.35 * able));
    m.face = Math.atan2(b.z - m.z, b.x - m.x);
  }
  private throw(m: Man, pad: Pad): void {
    let to: Man | null = null, v = -1e9; const steer = Math.hypot(pad.x, pad.z) > 0.3, a = Math.atan2(pad.z, pad.x);
    for (const o of this.men) if (o.team === m.team && o.post && o.act !== DOWN) {
      const l = this.clear(m.team, m.x, m.z, o.x, o.z), e = Math.min(2.5, this.open(m, o.x, o.z)) + (l > 0.8 ? 1.5 : 0) + (steer ? -Math.abs(near(a, Math.atan2(o.z - m.z, o.x - m.x))) * 3 : 0);
      if (e > v) { v = e; to = o; }
    }
    m.act = FREE;
    if (to) this.pass(m, to.x - m.x, to.z - m.z, this.clear(m.team, m.x, m.z, to.x, to.z) < 0.9, to);
  }

  // ───────── Kicks ─────────
  private leave(m: Man, vx: number, vy: number, vz: number, curl = 0): void {
    const b = this.ball;
    b.vx = vx; b.vy = vy; b.vz = vz; b.curl = curl;
    this.owner = -1; this.last = m.i; this.danger = 0;
    m.act = KICK; m.t = 0; m.cool = 0.34; m.charge = 0; m.think = 0.3; m.face = Math.atan2(vz, vx);
  }
  /** The team mate who would get a pass in this direction. */
  mate(m: Man, a: number): Man | null {
    let to: Man | null = null, v = -1e9;
    for (const o of this.men) if (o.team === m.team && o !== m && o.post) {
      const g = this.far(m, o.x, o.z), e = -Math.abs(near(a, Math.atan2(o.z - m.z, o.x - m.x))) * 3.4 - g * 0.12 + Math.min(1, this.clear(m.team, m.x, m.z, o.x, o.z));
      if (e > v) { v = e; to = o; }
    }
    return to;
  }
  /** The corner a shot goes for, from -1 to 1: the one the stick chooses, else the one less blocked by keeper and defenders. */
  corner(m: Man, z: number): number {
    if (Math.abs(z) > 0.25) return clamp(z * 1.2, -1, 1);
    const w = way(m.team), k0 = this.men[foe(m.team) * 4], gap = (q: number): number => Math.min(1, this.clear(m.team, m.x, m.z, w * LONG, q * GOAL * 0.75, false)) + Math.min(1.6, Math.abs(k0.z - q * GOAL * 0.75)) * 0.7;
    return gap(1) > gap(-1) ? 0.72 : -0.72;
  }
  /** To the team mate the stick points at, a little ahead of where he runs. */
  pass(m: Man, x: number, z: number, high: boolean, whom?: Man): void {
    const s = this.skill(m.team), mine = this.person(m.i) >= 0, a = Math.hypot(x, z) > 0.25 ? Math.atan2(z, x) : m.face;
    const to = whom ?? this.mate(m, a);
    if (!to) return;
    let tx = to.x, tz = to.z, t = 0.4, speed = 9;
    for (let k = 0; k < 3; k++) { const g = Math.hypot(tx - m.x, tz - m.z); speed = clamp(5.2 + g * 0.95, 6, 15); t = high ? 0.35 + g * 0.075 : -Math.log(Math.max(0.2, 1 - (g * DRAG) / speed)) / DRAG; tx = clamp(to.x + to.vx * t * 0.75, -LONG + 0.5, LONG - 0.5); tz = clamp(to.z + to.vz * t * 0.75, -WIDE + 0.5, WIDE - 0.5); }
    // A person who aims through a foe gets it lifted over him.
    if (!high && mine && Math.hypot(tx - m.x, tz - m.z) > 4 && this.clear(m.team, m.x, m.z, tx, tz) < 0.45) { high = true; t = 0.35 + Math.hypot(tx - m.x, tz - m.z) * 0.075; }
    const miss = (mine ? 0.02 : s.miss * 0.55) * (this.rnd() + this.rnd() - 1), g = Math.hypot(tx - m.x, tz - m.z), d = Math.atan2(tz - m.z, tx - m.x) + miss;
    if (high) this.leave(m, (Math.cos(d) * g) / t, PULL * 0.5 * t, (Math.sin(d) * g) / t); else this.leave(m, Math.cos(d) * speed, 0, Math.sin(d) * speed);
    this.aimed = to.i;
    this.say(high ? 'lob' : 'pass', speed, m.i);
    // The person goes along with the ball.
    const p = this.person(m.i); if (p >= 0 && this.person(to.i) < 0) this.at[p] = to.i;
  }
  /** Drawn back longer: harder and higher. The stick chooses the corner. */
  shoot(m: Man, _x: number, z: number, charge: number): void {
    const s = this.skill(m.team), w = way(m.team), mine = this.person(m.i) >= 0, k = clamp(charge / 0.62, mine ? 0.34 : 0.12, 1.25), d = Math.hypot(w * LONG - m.x, m.z);
    const side = this.corner(m, z), tight = this.open(m, m.x, m.z) < 0.8 ? 1.5 : 1;
    const speed = 9.5 + 9.5 * Math.min(1, k), over = Math.max(0, k - 1.02), err = (mine ? 0.035 + over * 0.35 : s.miss) * tight;
    const tz = side * (GOAL - 0.34) + (this.rnd() + this.rnd() - 1) * err * d, high = clamp(0.12 + k * 0.95 + over * 3 + (this.rnd() - 0.5) * err * 3, 0.1, 3.4);
    const b = this.ball, curl = -Math.sign(tz - b.z || 1) * Math.min(3.2, d * 0.35) * (Math.abs(z) > 0.25 ? 1 : 0.4), dx = w * LONG - b.x, l = Math.hypot(dx, tz - b.z) || 1, t = l / speed;
    this.leave(m, (dx / l) * speed, (high - BALL + PULL * 0.5 * t * t) / t, (tz - b.z) / t - curl * t * 0.5, curl);
    this.aimed = -1; this.shots[m.team]++;
    this.say('kick', speed, m.i);
  }
  private slide(m: Man, x: number, z: number): void {
    const b = this.ball, dx = b.x + b.vx * 0.12 - m.x, dz = b.z + b.vz * 0.12 - m.z, close = Math.hypot(dx, dz) < 2.6, a = close ? Math.atan2(dz, dx) : Math.hypot(x, z) > 0.2 ? Math.atan2(z, x) : m.face;
    m.act = SLIDE; m.t = 0; m.face = a; m.vx = Math.cos(a) * 7.4; m.vz = Math.sin(a) * 7.4; m.charge = 0;
    this.say('slide', 0, m.i);
  }

  // ───────── The ball ─────────
  private carry(): void {
    const m = this.men[this.owner], b = this.ball;
    if (m.act === HOLD) { b.x = m.x + Math.cos(m.face) * 0.28; b.z = m.z + Math.sin(m.face) * 0.28; b.y = 0.95; b.vx = b.vy = b.vz = 0; return; }
    if (m.act === DOWN || m.act === KICK) { this.owner = -1; return; }
    // Pushed ahead in small touches: further away the faster he runs.
    const v = Math.hypot(m.vx, m.vz), far = 0.42 + v * 0.045 + Math.max(0, Math.sin(this.tick * 0.2)) * v * 0.02, k = 1 - Math.exp(-16 * TICK), ox = b.x, oz = b.z;
    b.x += (m.x + Math.cos(m.face) * far - b.x) * k; b.z += (m.z + Math.sin(m.face) * far - b.z) * k; b.y = BALL;
    b.x = clamp(b.x, -LONG + BALL, LONG - BALL); b.z = clamp(b.z, -WIDE + BALL, WIDE - BALL);
    b.vx = (b.x - ox) / TICK; b.vz = (b.z - oz) / TICK; b.vy = 0;
  }
  private free(): void {
    const b = this.ball, ground = b.y <= BALL + 0.01 && Math.abs(b.vy) < 0.5;
    if (ground) { b.y = BALL; b.vy = 0; const k = Math.exp(-DRAG * TICK); b.vx *= k; b.vz *= k; const v = Math.hypot(b.vx, b.vz); if (v < 0.35) { b.vx *= 0.94; b.vz *= 0.94; } b.curl *= 0.97; }
    else { b.vy -= PULL * TICK; b.vz += b.curl * TICK; }
    b.x += b.vx * TICK; b.y += b.vy * TICK; b.z += b.vz * TICK;
    if (b.y < BALL) { b.y = BALL; if (b.vy < -1) this.say('bounce', -b.vy); b.vy = b.vy < -0.9 ? -b.vy * 0.56 : 0; b.vx *= 0.93; b.vz *= 0.93; b.curl *= 0.5; }
    const r = BALL, inGoal = Math.abs(b.z) < GOAL && b.y < BAR;
    if (Math.abs(b.z) > WIDE - r) { b.z = Math.sign(b.z) * (WIDE - r); this.say('wall', Math.abs(b.vz)); b.vz *= -0.66; b.vx *= 0.9; b.curl = 0; this.danger = 0; }
    const e = LONG - r;
    if (Math.abs(b.x) > e) {
      const side = Math.sign(b.x);
      if (inGoal || Math.abs(b.x) > LONG + r) {
        // Behind the line: the net takes the speed out of it.
        const back = LONG + DEEP - r;
        if (Math.abs(b.x) > back) { b.x = side * back; if (Math.abs(b.vx) > 1) this.say('net', Math.abs(b.vx)); b.vx *= -0.12; b.vz *= 0.4; b.curl = 0; }
        if (Math.abs(b.x) > LONG && Math.abs(b.z) > GOAL - r) { b.z = Math.sign(b.z) * (GOAL - r); b.vz *= -0.2; }
        if (Math.abs(b.x) > LONG && b.y > BAR - r) { b.y = BAR - r; b.vy = Math.min(0, b.vy); }
      } else {
        const frame = Math.abs(Math.abs(b.z) - GOAL) < 0.17 && b.y < BAR + 0.1 || (Math.abs(b.z) < GOAL && b.y < BAR + 0.17);
        b.x = side * e; this.say(frame ? 'post' : 'wall', Math.abs(b.vx)); b.vx *= frame ? -0.75 : -0.62; b.vz *= 0.92; b.curl = 0; this.danger = 0;
        if (frame) b.vz += (this.rnd() - 0.5) * 3;
      }
    }
  }
  /** Who gets to the ball: free, by a tackle, or by standing in its way. */
  private touch(): void {
    const b = this.ball, own = this.owner >= 0 ? this.men[this.owner] : null, v = Math.hypot(b.vx, b.vz);
    if (own && own.act === HOLD) return;
    let best: Man | null = null, d = 1e9;
    for (const m of this.men) {
      if (m === own || m.cool > 0 && m.act !== SLIDE || m.act === DOWN || m.act === KICK || m.act === CHEER) continue;
      const g = this.far(m, b.x, b.z);
      if (!m.post) { if (this.hands(m, g, v)) return; continue; }
      if (b.y > 1.25) continue;
      const reach = m.act === SLIDE ? (m.t < 0.5 ? 0.72 : 0) : own ? 0.5 : v > 12 && this.aimed !== m.i ? 0.34 : 0.5 + (this.aimed === m.i ? 0.12 : 0);
      if (g < reach && g < d) { d = g; best = m; }
    }
    if (!best) return;
    if (own) {
      if (own.team === best.team) return;
      const slid = best.act === SLIDE;
      // Shoulder to shoulder: the one who came for it has to stay on it for a moment.
      if (!slid) { if (this.rnd() > (this.person(best.i) >= 0 ? 0.06 : this.skill(best.team).grab) * (this.person(own.i) >= 0 ? 0.8 : 1)) return; }
      if (slid) { own.act = DOWN; own.t = 0; own.charge = 0; this.say('fall', 0, own.i); }
      else { own.cool = 0.45; own.charge = 0; }
      this.get(best, true);
      return;
    }
    // A hard ball springs off a man who is not looking for it.
    if (v > 12.5 && this.aimed !== best.i && this.last !== best.i) { const a = Math.atan2(b.z - best.z, b.x - best.x) + (this.rnd() - 0.5); b.vx = Math.cos(a) * v * 0.35; b.vz = Math.sin(a) * v * 0.35; b.vy = 1 + this.rnd() * 1.5; b.curl = 0; best.cool = 0.12; this.last = best.i; this.say('take', v, best.i); return; }
    this.get(best, false);
  }
  private get(m: Man, won: boolean): void {
    this.owner = m.i; this.last = m.i; this.aimed = -1; m.charge = 0; m.think = Math.min(m.think, this.person(m.i) >= 0 ? 0 : this.skill(m.team).wait * 0.5); this.ball.curl = 0; this.danger = 0;
    if (m.act === SLIDE) { m.t = Math.max(m.t, 0.45); }
    this.say(won ? 'win' : 'take', Math.hypot(this.ball.vx, this.ball.vz), m.i);
  }
  private hands(m: Man, g: number, v: number): boolean {
    const b = this.ball, dive = m.act === DIVE, own = this.owner >= 0 ? this.men[this.owner] : null;
    if (Math.abs(m.x) < LONG - 4.2 || Math.abs(b.x) > LONG || (this.last === m.i && v > 4 && b.vx * way(m.team) > 0)) return false;
    if (own) { if (own.team === m.team || g > 0.62 || this.rnd() > 0.06) return false; }
    else {
      // Stretched out he is long to the side and low.
      const dz = Math.abs(b.z - m.z), dx = Math.abs(b.x - m.x), top = dive ? 1.35 : 1.95;
      if (dx > 0.42 + v * TICK || dz > (dive ? 0.82 : 0.5) || b.y > top) return false;
      if (b.vx * -way(m.team) > 0 && v > 8.5) {
        const s = this.first(m.team) >= 0 ? Math.max(0.9, this.skill(m.team).keeper) : this.skill(m.team).keeper;
        // Hard ones slip through now and then, or are only pushed away.
        const hard = (v - 8.5) / 10.5, edge = dive ? dz / 0.82 : dz / 0.9;
        if (this.rnd() < hard * 0.3 + edge * 0.35 + 0.34 - s * 0.55) { m.cool = 0.6; this.say('parry', v, m.i); b.vx *= 0.72; b.vz *= 0.9; return true; }
        if (this.rnd() < hard * 0.75 + (dive ? 0.25 : 0)) { b.vx = way(m.team) * (2.5 + this.rnd() * 2.5); b.vz = (Math.sign(b.z - m.z) || 1) * (2.5 + this.rnd() * 3.5); b.vy = 1.5 + this.rnd() * 2; b.curl = 0; m.cool = 0.5; this.last = m.i; this.danger = 0; this.say('parry', v, m.i); return true; }
      }
    }
    if (own) { own.cool = 0.5; own.charge = 0; }
    this.owner = m.i; this.last = m.i; this.aimed = -1; m.act = HOLD; m.t = 0; m.vx = m.vz = 0; this.danger = 0;
    this.say('catch', v, m.i);
    return true;
  }
  private goal(): void {
    const b = this.ball;
    if (Math.abs(b.x) < LONG + BALL * 0.6 || Math.abs(b.z) > GOAL || b.y > BAR) return;
    const t: Team = b.x > 0 ? 0 : 1;
    this.score[t]++; this.owner = -1; this.starts = foe(t);
    for (const m of this.men) { m.charge = 0; if (m.team === t) { m.act = CHEER; m.t = 0; } else if (m.act !== DIVE) { m.act = FREE; m.t = 0; } }
    this.say('goal', Math.hypot(b.vx, b.vz), this.last);
    if (this.golden || this.clock >= LASTS) { this.end(); return; }
    this.phase = GOALED; this.wait = 3.2;
  }

  // ───────── Over the net ─────────
  pack(): number[] {
    const r = (v: number): number => Math.round(v * 1000) / 1000, b = this.ball, out: number[] = [this.tick, this.phase, r(this.wait), r(this.clock), this.golden, this.score[0], this.score[1], this.starts, this.winner, this.owner, this.last, this.aimed, this.roll, r(this.danger), this.shots[0], this.shots[1], r(b.x), r(b.y), r(b.z), r(b.vx), r(b.vy), r(b.vz), r(b.curl)];
    this.setup.people.forEach((_, p) => out.push(this.at[p], this.held[p], this.away[p]));
    for (const m of this.men) out.push(r(m.x), r(m.z), r(m.vx), r(m.vz), r(m.face % (2 * Math.PI)), m.act, r(m.t), r(m.cool), r(m.charge), r(m.breath), r(m.gx), r(m.gz), r(m.think), m.dz);
    return out;
  }
  unpack(q: number[]): void {
    let i = 0; const n = (): number => q[i++], b = this.ball;
    this.tick = n(); this.phase = n(); this.wait = n(); this.clock = n(); this.golden = n(); this.score = [n(), n()]; this.starts = n() as Team; this.winner = n(); this.owner = n(); this.last = n(); this.aimed = n(); this.roll = n(); this.danger = n(); this.shots = [n(), n()];
    b.x = n(); b.y = n(); b.z = n(); b.vx = n(); b.vy = n(); b.vz = n(); b.curl = n();
    this.setup.people.forEach((_, p) => { this.at[p] = n(); this.held[p] = n(); this.away[p] = n(); });
    for (const m of this.men) { m.x = n(); m.z = n(); m.vx = n(); m.vz = n(); m.face = n(); m.act = n(); m.t = n(); m.cool = n(); m.charge = n(); m.breath = n(); m.gx = n(); m.gz = n(); m.think = n(); m.dz = n(); }
  }
}
