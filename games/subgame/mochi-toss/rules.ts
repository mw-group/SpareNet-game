// The rules of Mochi Toss, without any drawing: the pieces of a level, the flight of a mochi, how it sticks,
// and when the rice ball is home. Until the player lets the rice ball go nothing moves: throws are planned in a
// world that stands still, so they land the same on every device. The rules stand on the physics layer only,
// so check-levels.mjs can play the same code thousands of times without a screen.
import type { Actor, Vec2 } from '../../../engine/api/core';
import type { Body, Physics } from '../../../engine/api/physics';

export const GRAVITY = 1000;
/** Speed of every throw. The player chooses where it goes, never how hard. */
export const SPEED = 1150;
export const MOCHI_R = 14;
export const BALL_R = 15;
/** Everything this near to the middle of a landed mochi is glued together. */
export const REACH = 25;
/** Top of the grass. A rice ball that comes down here is lost. */
export const GRASS = -236;

export type PieceLook = 'road' | 'post' | 'peg' | 'plank' | 'box' | 'stone' | 'lantern' | 'basket' | 'grass';

export interface Piece {
  look: PieceLook;
  x: number;
  y: number;
  /** Size of a rectangle, or `r` for a round piece. */
  w?: number;
  h?: number;
  r?: number;
  angle?: number;
  fixed?: boolean;
  density?: number;
  friction?: number;
  /** How much gravity pulls it; lanterns rise. */
  gravity?: number;
  /** Turns around this point of the world. */
  pin?: Vec2;
  /** Hangs on a rope this long from an earlier piece. The rope pulls at the middle of both. */
  rope?: number;
  /** Fixed to an earlier piece from the start. */
  tied?: boolean;
  /** Which earlier piece `rope` and `tied` mean, counted backwards. Default 1, the one before. */
  back?: number;
}

export interface Level {
  /** Mochi in the bowl. */
  mochi: number;
  ball: Vec2;
  /** Middle of the bottom of the lunch box. */
  goal: Vec2;
  pieces: Piece[];
  /** One plan that works, proved by the check; the hint of the game shows it step by step. */
  aims: Aim[];
}

/** A throw: the point the arc goes through, and whether it takes the high or the low one of the two arcs. */
export interface Aim { x: number; y: number; high: boolean }

/** Where every mochi leaves the catapult. */
export const HAND: Vec2 = { x: -418, y: 20 };

/** A piece, a mochi or the rice ball in the running level. */
export interface Thing {
  look: PieceLook | 'ball' | 'mochi';
  piece: Piece | null;
  actor: Actor;
  /** Only while the rice ball rolls. */
  body: Body | null;
  w: number;
  h: number;
  r: number;
  fixed: boolean;
  /** What this mochi holds together; the first one is what it landed on. */
  holds: Thing[];
  flat: boolean;
}

export type Phase = 'plan' | 'roll' | 'won' | 'lost';

export interface Host {
  physics: Physics;
  /** Make the actor of a thing; the rules give it its body. */
  spawn(look: Thing['look'], piece: Piece | null, x: number, y: number, angle: number): Actor;
  /** Something to hear or see. */
  on?(what: 'throw' | 'stick' | 'glue' | 'gone' | 'go' | 'bump' | 'won' | 'lost', x: number, y: number, power: number): void;
}

const RAD = Math.PI / 180;

/** Starting speed for an arc from the hand through a point, or null when it is out of reach. */
export function launch(aim: Aim): Vec2 | null {
  const dx = aim.x - HAND.x, dy = aim.y - HAND.y, v2 = SPEED * SPEED;
  if (dx < 12) return null;
  const root = v2 * v2 - GRAVITY * (GRAVITY * dx * dx + 2 * dy * v2);
  if (root < 0) return null;
  const t = Math.atan((v2 + (aim.high ? 1 : -1) * Math.sqrt(root)) / (GRAVITY * dx));
  return { x: Math.cos(t) * SPEED, y: Math.sin(t) * SPEED };
}

/** Where a throw is after some time. */
export function flight(v: Vec2, t: number): Vec2 {
  return { x: HAND.x + v.x * t, y: HAND.y + v.y * t - (GRAVITY * t * t) / 2 };
}

/** Distance from a point to the surface of a thing (negative inside) and the direction away from it. */
export function surface(th: Thing, p: Vec2): { d: number; nx: number; ny: number } {
  const dx = p.x - th.actor.x, dy = p.y - th.actor.y;
  if (th.r > 0) {
    const l = Math.hypot(dx, dy) || 1;
    return { d: l - th.r, nx: dx / l, ny: dy / l };
  }
  const a = th.actor.angle * RAD, c = Math.cos(a), s = Math.sin(a);
  const lx = dx * c + dy * s, ly = -dx * s + dy * c, hw = th.w / 2, hh = th.h / 2;
  const ox = Math.abs(lx) - hw, oy = Math.abs(ly) - hh;
  let nx = 0, ny = 0, d: number;
  if (ox <= 0 && oy <= 0) {
    if (ox > oy) { nx = Math.sign(lx) || 1; d = ox; } else { ny = Math.sign(ly) || 1; d = oy; }
  } else {
    const ex = Math.max(ox, 0), ey = Math.max(oy, 0);
    d = Math.hypot(ex, ey);
    nx = (ex / d) * (Math.sign(lx) || 1); ny = (ey / d) * (Math.sign(ly) || 1);
  }
  return { d, nx: nx * c - ny * s, ny: nx * s + ny * c };
}

/** Where a mochi comes to rest. */
export interface Landing { x: number; y: number; angle: number; flat: boolean; on: Thing; near: Thing[]; t: number }

export class Field {
  readonly level: Level;
  readonly host: Host;
  readonly things: Thing[] = [];
  readonly ball: Thing;
  /** The throws that have landed, in order. */
  readonly aims: Aim[] = [];
  phase: Phase = 'plan';
  /** Seconds since the rice ball was let go. */
  rolling = 0;
  /** The mochi in the air. */
  flying: { v: Vec2; t: number; actor: Actor; land: Landing | null; aim: Aim } | null = null;
  /** Only for the check: mochi that do not stick, to prove that sticking is what solves a level. */
  dry = false;
  private still = 0;
  private glued = new Set<string>();

  constructor(level: Level, host: Host) {
    this.level = level;
    this.host = host;
    this.add({ look: 'grass', x: 0, y: GRASS - 40, w: 1400, h: 80, fixed: true });
    const { x, y } = level.goal;
    this.add({ look: 'basket', x, y: y + 4, w: 76, h: 8, fixed: true });
    this.add({ look: 'basket', x: x - 38, y: y + 13, w: 6, h: 26, fixed: true });
    this.add({ look: 'basket', x: x + 38, y: y + 26, w: 6, h: 52, fixed: true });
    for (const p of level.pieces) this.add(p);
    this.ball = { look: 'ball', piece: null, actor: host.spawn('ball', null, level.ball.x, level.ball.y, 0), body: null, w: 0, h: 0, r: BALL_R, fixed: false, holds: [], flat: false };
  }

  private add(p: Piece) {
    const r = p.r ?? 0;
    this.things.push({
      look: p.look, piece: p, actor: this.host.spawn(p.look, p, p.x, p.y, p.angle ?? 0), body: null,
      w: p.w ?? r * 2, h: p.h ?? r * 2, r, fixed: !!p.fixed, holds: [], flat: false,
    });
  }

  get left(): number { return this.level.mochi - this.aims.length - (this.flying ? 1 : 0); }

  // ───────── Planning ─────────

  /** What a mochi at this point would touch. */
  private hitAt(p: Vec2): Thing | null {
    let best: Thing | null = null, near = MOCHI_R - 4;
    for (const th of this.things) {
      const { d } = surface(th, p);
      if (d < near) { near = d; best = th; }
    }
    return best;
  }

  /** Where a throw comes to rest, or null when it flies away. */
  landing(v: Vec2): Landing | null {
    for (let t = 0; t < 4; t += 1 / 240) {
      const p = flight(v, t);
      if (p.y < -400 || p.x > 560) return null;
      const on = this.hitAt(p);
      if (!on) continue;
      const s = surface(on, p);
      // On top of something a mochi settles flat, so the rice ball can still roll over it; on a side it stays round.
      const flat = s.ny > 0.7, sit = this.dry ? MOCHI_R + 1 : flat ? -5 : 7;
      const x = p.x + s.nx * (sit - s.d), y = p.y + s.ny * (sit - s.d);
      const near = this.things.filter((o) => o !== on && o.look !== 'basket' && o.look !== 'grass' && surface(o, { x, y }).d <= REACH);
      return { x, y, angle: (Math.atan2(s.ny, s.nx) * 180) / Math.PI - 90, flat, on, near, t };
    }
    return null;
  }

  toss(aim: Aim): boolean {
    const v = launch(aim);
    if (!v || this.flying || this.left <= 0 || this.phase !== 'plan') return false;
    this.flying = { v, t: 0, aim, land: this.landing(v), actor: this.host.spawn('mochi', null, HAND.x, HAND.y, 0) };
    this.host.on?.('throw', HAND.x, HAND.y, 1);
    return true;
  }

  /** Put a mochi where a throw ends, without the flight: for going back to a plan. */
  place(aim: Aim): boolean {
    const v = launch(aim);
    if (!v || this.flying || this.left <= 0 || this.phase !== 'plan') return false;
    this.flying = { v, t: 0, aim, land: this.landing(v), actor: this.host.spawn('mochi', null, HAND.x, HAND.y, 0) };
    this.settle(true);
    return true;
  }

  private settle(quiet: boolean) {
    const f = this.flying!, l = f.land;
    this.flying = null;
    // A mochi that flew out of the picture was not used up.
    if (!l) { f.actor.kill(); if (!quiet) this.host.on?.('gone', 0, 0, 1); return; }
    this.aims.push(f.aim);
    f.actor.x = l.x; f.actor.y = l.y; f.actor.angle = l.angle;
    this.things.push({ look: 'mochi', piece: null, actor: f.actor, body: null, w: 0, h: 0, r: MOCHI_R, fixed: false, holds: [l.on, ...l.near], flat: l.flat });
    if (!quiet) this.host.on?.(l.near.length ? 'glue' : 'stick', l.x, l.y, 1);
  }

  /** Take the last mochi back. */
  undo(): Thing | null {
    if (this.phase !== 'plan' || this.flying || !this.aims.length) return null;
    this.aims.pop();
    const m = this.things.pop()!;
    m.actor.kill();
    return m;
  }

  // ───────── Rolling ─────────

  /** Let the rice ball go: from here on everything has weight. */
  go(): boolean {
    if (this.phase !== 'plan' || this.flying) return false;
    this.phase = 'roll';
    const ph = this.host.physics;
    for (const th of this.things) {
      const p = th.piece;
      th.body = ph.body(th.actor, {
        kind: th.fixed ? 'fixed' : 'moving',
        shape: th.r ? { kind: 'circle', radius: th.r } : { kind: 'rect', width: th.w, height: th.h },
        density: p?.density ?? 1, friction: p?.friction ?? 0.6, gravity: p?.gravity ?? 1,
        drag: th.look === 'lantern' ? 0.8 : 0, spinDrag: p?.pin ? 0.6 : 0.1,
      });
    }
    this.things.forEach((th, i) => {
      const p = th.piece, before = this.things[i - (p?.back ?? 1)];
      if (p?.pin) ph.pin(th.body!, null, p.pin);
      if (p?.rope) ph.rope(before.body!, th.body!, { length: p.rope });
      if (p?.tied) this.glue(th, before, { x: (th.actor.x + before.actor.x) / 2, y: (th.actor.y + before.actor.y) / 2 });
    });
    this.ball.body = ph.body(this.ball.actor, { shape: { kind: 'circle', radius: BALL_R }, density: 1, friction: 0.7 });
    if (!this.dry) for (const m of this.things) if (m.look === 'mochi') this.hold(m);
    this.ball.body.onTouch((other) => {
      const o = this.things.find((t) => t.body === other), b = this.ball.body!;
      if (o?.look === 'grass') this.end('lost');
      else this.host.on?.('bump', this.ball.actor.x, this.ball.actor.y, Math.min(1, Math.hypot(b.vx, b.vy) / 400));
    });
    this.host.on?.('go', this.ball.actor.x, this.ball.actor.y, 1);
    return true;
  }

  /** Two pins a little apart hold two bodies together completely. */
  private glue(a: Thing, b: Thing, at: Vec2) {
    if (a === b || (a.fixed && b.fixed)) return;
    const ia = this.things.indexOf(a), ib = this.things.indexOf(b), key = Math.min(ia, ib) + '-' + Math.max(ia, ib);
    if (this.glued.has(key)) return;
    this.glued.add(key);
    this.host.physics.pin(a.body!, b.body!, { x: at.x - 10, y: at.y });
    this.host.physics.pin(a.body!, b.body!, { x: at.x + 10, y: at.y });
  }

  private hold(m: Thing) {
    const on = m.holds[0];
    for (const o of m.holds) { this.glue(m, o, m.actor); this.glue(o, on, m.actor); }
    // It stays sticky: what comes to rest against it on the way is held too.
    m.body!.onTouch((other, touch) => {
      const o = this.things.find((t) => t.body === other);
      if (!o || o === m || m.holds.includes(o) || o.look === 'basket' || o.look === 'grass') return;
      m.holds.push(o);
      this.glue(m, o, touch);
      this.glue(o, on, touch);
      this.host.on?.('glue', touch.x, touch.y, 1);
    });
  }

  private end(phase: 'won' | 'lost') {
    if (this.phase !== 'roll') return;
    this.phase = phase;
    this.host.on?.(phase, this.ball.actor.x, this.ball.actor.y, 1);
  }

  update(dt: number) {
    const f = this.flying;
    if (f) {
      // Shown half again as fast as it is reckoned, so high throws do not keep the player waiting.
      f.t += dt * 1.5;
      if (f.land ? f.t >= f.land.t : f.t > 1.6) this.settle(false);
      else { const p = flight(f.v, f.t); f.actor.x = p.x; f.actor.y = p.y; f.actor.angle -= 400 * dt; }
    }
    if (this.phase !== 'roll') return;
    this.rolling += dt;
    const a = this.ball.actor, b = this.ball.body!, g = this.level.goal;
    if (Math.abs(a.x - g.x) < 34 && a.y > g.y && a.y < g.y + 34) { this.end('won'); return; }
    this.still = Math.hypot(b.vx, b.vy) < 7 ? this.still + dt : 0;
    if (a.y < GRASS - 20 || Math.abs(a.x) > 520 || this.still > 1.6 || this.rolling > 25) this.end('lost');
  }
}
