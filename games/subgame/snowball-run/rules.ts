// Snowball, the rules: no pictures, no sound, so check-levels.mjs can play every slope by itself.
// x is right, z is down the slope, r is the radius of the ball. One unit is about one metre.

export const SMALLEST = 0.5;
export const BIGGEST = 2;
/** A narrow gate lets a ball through up to this radius. */
export const SLIM = 1.15;
/** Warm stones melt the ball down to this, so one bump is always survived; a bump at SMALLEST is the end. */
const MELTED = 0.62;
/** Radius needed to break a wooden fence and an ice wall. */
export const NEED = { crate: 1.05, fence: 1.35, ice: 1.7 };
/** Points for each thing. */
export const WORTH = { bell: 10, goldBell: 40, crate: 15, fence: 50, ice: 100, body: 150 };
const GROW = 0.047;
const MELT = 0.052;
const DENT = 0.34;

export type Solid = 'rock' | 'crate' | 'fence' | 'ice' | 'wall';
/** Something in the way: a box around x, z. */
export interface Block { kind: Solid; x: number; z: number; hw: number; hl: number; gone?: boolean }
/** Ground that makes the ball grow (powder) or shrink (warm stones). */
export interface Patch { warm: boolean; x: number; z0: number; z1: number; hw: number }
export interface Bell { x: number; z: number; gold: boolean; got?: boolean }
export interface Slope {
  /** Half the width. */
  half: number;
  length: number;
  speed: number;
  /** Radius of the ball at the start. */
  start: number;
  /** Radius that the snowman at the finish asks for. */
  body: [number, number];
  blocks: Block[];
  patches: Patch[];
  bells: Bell[];
}

export type Sign =
  | { what: 'bell'; bell: Bell; points: number }
  | { what: 'break'; block: Block; points: number }
  | { what: 'dent' | 'burst'; block: Block }
  | { what: 'finish'; fits: boolean };

const clamp = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Roll {
  x = 0;
  z = 0;
  /** Sideways speed. */
  vx = 0;
  r: number;
  points = 0;
  bells = 0;
  broken = 0;
  dents = 0;
  /** 'roll' until the finish is reached or the ball has burst. */
  state: 'roll' | 'done' | 'burst' = 'roll';
  fits = false;
  /** What the ball rolls on. */
  on: 'snow' | 'powder' | 'warm' = 'snow';
  /** Seconds after a bump: nothing can dent the ball again, but it is dazed and rings no bells either. */
  safe = 0;
  private slow = 0;

  readonly slope: Slope;

  constructor(slope: Slope) { this.slope = slope; this.r = slope.start; }

  /** 0 for the smallest ball, 1 for the biggest. */
  get bulk(): number { return (this.r - SMALLEST) / (BIGGEST - SMALLEST); }
  /** Fastest sideways speed: a big ball is slow to turn. */
  get reach(): number { return 13.5 - 6.5 * this.bulk; }
  get speed(): number { return this.slope.speed * (1 - 0.55 * Math.max(0, this.slow)); }

  /** Go on after a burst, once, with a small ball. */
  revive(): void { this.state = 'roll'; this.r = 0.8; this.safe = 2; this.slow = 0; this.vx = 0; }

  /** `want` is the place across the slope the player steers to. */
  step(dt: number, want: number): Sign[] {
    const signs: Sign[] = [];
    if (this.state !== 'roll') return signs;
    this.slow -= dt * 1.4;
    this.safe -= dt;
    const push = 95 - 62 * this.bulk, gap = clamp(want, -this.slope.half, this.slope.half) - this.x;
    // Brake in time, so that a heavy ball does not swing past the place.
    const aim = clamp(Math.sign(gap) * Math.sqrt(2 * push * 0.8 * Math.abs(gap)), -this.reach, this.reach);
    const goal = Math.abs(gap) < 0.04 ? 0 : aim;
    this.vx += clamp(goal - this.vx, -push * dt, push * dt);
    this.x += this.vx * dt;
    const edge = this.slope.half - this.r;
    if (Math.abs(this.x) > edge) { this.x = Math.sign(this.x) * edge; this.vx = 0; }
    const way = this.speed * dt;
    this.z += way;

    this.on = 'snow';
    for (const p of this.slope.patches) if (this.z > p.z0 && this.z < p.z1 && Math.abs(this.x - p.x) < p.hw) {
      this.on = p.warm ? 'warm' : 'powder';
      this.r = p.warm ? Math.max(Math.min(this.r, MELTED), this.r - MELT * way) : Math.min(BIGGEST, this.r + GROW * way);
    }
    for (const b of this.slope.bells) {
      if (b.got || this.safe > 0 || Math.abs(b.z - this.z) > this.r + 0.35 || Math.abs(b.x - this.x) > this.r + 0.35) continue;
      b.got = true;
      this.bells++;
      const points = b.gold ? WORTH.goldBell : WORTH.bell;
      this.points += points;
      signs.push({ what: 'bell', bell: b, points });
    }
    for (const b of this.slope.blocks) {
      // A little forgiving: the ball counts as 85 % of what is seen.
      const wide = b.kind === 'wall' && this.r > SLIM, near = this.r * (wide ? 1.1 : 0.85);
      if (b.gone || Math.abs(b.z - this.z) > b.hl + near || Math.abs(b.x - this.x) > b.hw + near) continue;
      const deep = b.hw + near - Math.abs(b.x - this.x);
      const need = b.kind === 'crate' || b.kind === 'fence' || b.kind === 'ice' ? NEED[b.kind] : Infinity;
      if (this.r >= need) {
        b.gone = true;
        this.broken++;
        const points = WORTH[b.kind as 'crate' | 'fence' | 'ice'];
        this.points += points;
        signs.push({ what: 'break', block: b, points });
        continue;
      }
      // A light touch at the side only pushes the ball away.
      if (!wide && deep < (b.kind === 'wall' ? 0.6 : 0.28)) { this.x += (this.x >= b.x ? 1 : -1) * deep; this.vx = 0; continue; }
      if (b.kind !== 'wall') b.gone = true;
      if (this.safe > 0) continue;
      this.dents++;
      this.safe = 1.1;
      this.slow = 1;
      if (this.r <= SMALLEST) { this.state = 'burst'; signs.push({ what: 'burst', block: b }); return signs; }
      // A gate shaves off whatever does not fit.
      this.r = Math.max(SMALLEST, wide ? Math.min(SLIM, this.r - DENT) : this.r - DENT);
      signs.push({ what: 'dent', block: b });
    }
    if (this.z >= this.slope.length) {
      this.state = 'done';
      this.fits = this.r >= this.slope.body[0] && this.r <= this.slope.body[1];
      if (this.fits) this.points += WORTH.body;
      signs.push({ what: 'finish', fits: this.fits });
    }
    return signs;
  }
}
