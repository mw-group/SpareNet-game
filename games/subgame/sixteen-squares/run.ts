// Sixteen Squares of Me, the rules without pictures: a body of 2 to 16 squares that walks, jumps and steps on itself.
// Lengths are squares, y goes up, everything moves in fixed steps of 1/120 second: the same keys give the same walk anywhere.

export type Item = readonly ['gap' | 'wall' | 'shaft' | 'pick' | 'wind', number] | readonly ['cat'];
export const FULL = 16, STEP = 1 / 120, SPEED = 7, G = 60, KEEP = 2;
/** The feet hold on this far beyond the middle of the body. */
const FOOT = 0.9;
export const wide = (n: number): number => n > 4 ? Math.ceil(n / 4) : n > 2 ? 2 : 1;
export const tall = (n: number): number => n > 4 ? 4 : 2;
export const high = (n: number): number => 1.6 + 0.2 * (FULL - n);
const kick = (n: number): number => Math.sqrt(2 * G * high(n));

/** Solid from `lo` to `hi`; `floor` marks one that is walked on. */
export interface Block { x0: number; x1: number; lo: number; hi: number }
export interface Place { item: Item; x0: number; x1: number; y: number }
export interface Course { items: readonly Item[]; blocks: Block[]; places: Place[]; bits: { x: number; y: number }[]; winds: { x0: number; x1: number; y: number; need: number }[]; flags: { x: number; y: number; after: number }[]; start: number; goal: number; goalY: number; end: number }
const DEEP = -60, SKY = 200;
export const DROP = 7;

export function build(items: readonly Item[]): Course {
  const c: Course = { items: items, blocks: [], places: [], bits: [], winds: [], flags: [], start: 5, goal: 0, goalY: 0, end: 0 };
  let x = -30, y = 0, at = 15;
  const ground = (to: number): void => { c.blocks.push({ x0: x, x1: to, lo: DEEP, hi: y }); x = to; };
  items.forEach((t, i) => {
    const x0 = at, y0 = y;
    if (t[0] === 'gap') { ground(at); x = at + t[1] + 2 * FOOT; at = x; }
    else if (t[0] === 'wall') { ground(at); y += t[1]; }
    else if (t[0] === 'shaft') { ground(at); y -= DROP; const r = at + t[1] + 0.3; c.blocks.push({ x0: r, x1: r + 11, lo: y + 4.7, hi: SKY }); at = r + 11; }
    else if (t[0] === 'cat') { c.blocks.push({ x0: at, x1: at + 9, lo: y + 2.6, hi: SKY }); at += 9; }
    else if (t[0] === 'pick') { for (let k = 0; k < t[1]; k++) c.bits.push({ x: at + 1 + k * 1.7, y: y + 1.2 }); at += t[1] * 1.7 + 0.5; }
    else { c.winds.push({ x0: at, x1: at + 9, y: y, need: t[1] }); at += 9; }
    c.places.push({ item: t, x0: x0, x1: at, y: y0 });
    const last = i === items.length - 1;
    // A flag stands after every second thing, and in the middle of a pair.
    const flag = !last && (items.length === 2 ? i === 0 : i % 2 === 1);
    if (flag) c.flags.push({ x: at + 3.5, y: y, after: i + 1 });
    at += t[0] === 'pick' ? 7 : flag ? 11 : 9;
  });
  c.goal = at + 1; c.goalY = y; c.end = at + 30; ground(c.end);
  return c;
}

export interface Keys { x: number; jump: boolean; drop: boolean }
export type News = { what: 'jump' | 'land' | 'step' | 'drop' | 'pick' | 'blown' | 'fall' | 'flag' | 'goal' | 'walk'; x: number; y: number; n: number };
export interface Stone { x: number; y: number; t: number }

export class Walk {
  x: number; y = 0; vx = 0; vy = 0; n: number;
  ground = true; face = 1; brace = false; blown = 0; over = false; time = 0; steps = 0; dropped = 0;
  readonly course: Course;
  readonly news: News[] = [];
  readonly stones: Stone[] = [];
  readonly taken = new Set<number>();
  flag = -1; back: { x: number; y: number; n: number; taken: number[] };
  /** Squares lent by a friend: they are not counted at the end. */
  lent = 0;
  private late = 0; private early = 0; private from = 0; private rest = 0;

  constructor(course: Course, n = FULL) { this.course = course; this.n = n; this.x = course.start; this.back = { x: this.x, y: 0, n: n, taken: [] }; }
  private tell(what: News['what']): void { this.news.push({ what: what, x: this.x, y: this.y, n: this.n }); }

  /** One step of 1/120 second. `jump` and `drop` are true in the step in which they are pressed. */
  tick(k: Keys): void {
    if (this.over) return;
    this.time += STEP; const dt = STEP, c = this.course;
    for (let i = this.stones.length - 1; i >= 0; i--) if ((this.stones[i].t -= dt) <= 0) this.stones.splice(i, 1);
    this.late -= dt; this.early -= dt; this.blown -= dt;
    // Wind
    this.brace = false;
    let speed = k.x * SPEED;
    for (const w of c.winds) if (this.x + wide(this.n) / 2 > w.x0 && this.x - wide(this.n) / 2 < w.x1) { if (this.n < w.need) { if (this.blown <= 0) this.tell('blown'); this.blown = 0.45; } else { this.brace = true; speed *= k.x > 0 ? 0.62 : 1; } }
    if (this.blown > 0) speed = -15 * Math.min(1, this.blown / 0.3);
    else if (k.x) this.face = k.x > 0 ? 1 : -1;
    this.vx = speed;
    // Putting one down
    if (k.drop && this.n > KEEP) { this.resize(this.n - 1); this.dropped++; this.tell('drop'); }
    // Jump, or a step on oneself
    if (k.jump && this.blown <= 0) {
      if (this.ground || this.late > 0) this.leap('jump');
      else if (this.vy < 0 && this.near(this.vy * -0.12 + 0.12)) this.early = 0.14;
      else if (this.n > KEEP) { this.stones.push({ x: this.x, y: this.y, t: 2 }); this.resize(this.n - 1); this.steps++; this.leap('step'); }
    }
    // Sideways
    if (this.vx) {
      const to = this.x + this.vx * dt, h = wide(this.n) / 2;
      this.x = to;
      for (const b of c.blocks) if (this.y < b.hi - 0.02 && this.y + tall(this.n) > b.lo + 0.01 && to + h > b.x0 && to - h < b.x1) {
        // Sinking past an edge the body is only led away from it, not thrown.
        const deep = Math.min(to + h - b.x0, b.x1 - (to - h));
        if (deep < 0.25) this.x = to + h - b.x0 < b.x1 - (to - h) ? b.x0 - h : b.x1 + h;
      }
    }
    this.clear(dt);
    // Up and down
    if (this.ground) {
      const under = this.floor(this.y, this.y);
      if (under === null) { this.ground = false; this.vy = 0; this.late = 0.1; } else { this.from = this.y; if (k.x && (this.rest += dt) > 0.24) { this.rest = 0; this.tell('walk'); } if (!k.x) this.rest = 0.2; }
    }
    if (!this.ground) {
      this.vy = Math.max(-34, this.vy - G * dt);
      const to = this.y + this.vy * dt;
      if (this.vy > 0) { const h = wide(this.n) / 2 - 0.05; for (const b of c.blocks) if (this.x + h > b.x0 && this.x - h < b.x1 && this.y + tall(this.n) <= b.lo + 0.05 && to + tall(this.n) > b.lo) { this.vy = 0; } }
      const f = this.vy <= 0 ? this.floor(this.y, to) : null;
      if (f !== null) { this.y = f; this.vy = 0; this.ground = true; this.from = f; this.tell('land'); if (this.early > 0) this.leap('jump'); }
      else this.y += this.vy * dt;
    }
    // Loose squares
    c.bits.forEach((b, i) => { if (!this.taken.has(i) && this.n < FULL && Math.abs(b.x - this.x) < wide(this.n) / 2 + 0.5 && b.y > this.y - 0.5 && b.y < this.y + tall(this.n) + 0.5) { this.taken.add(i); this.resize(this.n + 1); this.tell('pick'); } });
    c.flags.forEach((f, i) => { if (i > this.flag && this.ground && this.x > f.x) { this.flag = i; this.back = { x: f.x, y: f.y, n: this.n, taken: [...this.taken] }; this.tell('flag'); } });
    if (this.y < this.low() - 11) { this.over = true; this.tell('fall'); }
    if (this.ground && this.x > c.goal) { this.over = true; this.tell('goal'); }
  }
  /** Back to the last flag, with the squares of that time. */
  again(): void { const b = this.back; this.x = b.x; this.y = b.y; this.n = b.n; this.vx = this.vy = 0; this.ground = true; this.over = false; this.blown = 0; this.from = b.y; this.stones.length = 0; this.taken.clear(); for (const i of b.taken) this.taken.add(i); this.news.length = 0; this.face = 1; }
  lend(): void { if (this.n < FULL) { this.resize(this.n + 1); this.lent++; this.back.n = this.n; } }

  private leap(what: 'jump' | 'step'): void { this.vy = kick(this.n); this.ground = false; this.late = this.early = 0; this.tell(what); }
  private resize(n: number): void { this.n = n; }
  private low(): number { let y = 0, d = Infinity; for (const b of this.course.blocks) if (b.lo === DEEP) { const e = Math.max(b.x0 - this.x, this.x - b.x1, 0); if (e < d) { d = e; y = b.hi; } } return y; }
  private near(d: number): boolean { return this.floor(this.y, this.y - d) !== null; }
  /** Leads the body out of a side it overlaps, quickly but not in one jump. */
  private clear(dt: number): void {
    const h = wide(this.n) / 2;
    for (const b of this.course.blocks) if (this.y < b.hi - 0.02 && this.y + tall(this.n) > b.lo + 0.01 && this.x + h > b.x0 && this.x - h < b.x1) {
      const l = this.x + h - b.x0, r = b.x1 - (this.x - h), d = Math.min(Math.min(l, r), 26 * dt);
      this.x += l < r ? -d : d;
    }
  }
  /** The height of the floor met between y and to, or null. */
  private floor(y: number, to: number): number | null {
    const h = wide(this.n) / 2, foot = Math.min(FOOT, h); let best: number | null = null;
    const put = (v: number): void => { if (v <= y + 0.03 && v >= to - 0.001 && (best === null || v > best)) best = v; };
    for (const b of this.course.blocks) {
      if (b.hi === SKY || b.hi > y + 0.03 || b.hi < to - 0.001 || this.x + h <= b.x0 || this.x - h >= b.x1) continue;
      if (this.x > b.x0 - foot && this.x < b.x1 + foot) {
        // Over a hole too narrow for the body one stands on its rims.
        put(b.hi); continue;
      }
      // On top of a wall that was climbed the front edge is enough.
      if (b.hi >= this.from + 1 && this.x < b.x0) { put(b.hi); continue; }
      if (this.narrow(b)) put(b.hi);
    }
    for (const s of this.stones) if (s.t < 1.85 && s.y < y + 0.03 && Math.abs(s.x - this.x) < 0.5 + foot * 0.6) put(s.y);
    return best;
  }
  /** The hole beside this block does not let the body through. */
  private narrow(b: Block): boolean {
    if (this.x < b.x1) return false;
    let r = Infinity;
    for (const o of this.course.blocks) if (o !== b && o.x0 >= b.x1 && o.hi > b.hi - 0.05 && o.x0 < r) r = o.x0;
    return r - b.x1 < wide(this.n);
  }
}
