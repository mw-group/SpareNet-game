// Star Catcher, the rules without any drawing: the bear, what falls, the twelve nights.
// check-nights.mjs plays them with stand-ins for people of three skills.

export const W = 720;
/** Height of the ground, and where things start to fall. */
export const GROUND = -420;
export const SKY = 720;
export const STEP = 1 / 60;
/** The basket: half its width, and the height of its rim above the ground. */
export const BASKET = 66;
export const RIM = 150;
export const HEARTS = 3;
const SPEED = 520;
const DASH_SPEED = 1250;
const DASH_TIME = 0.19;
export const DASH_REST = 0.85;
/** A chain lives this long without another star. */
export const CHAIN = 3.2;

export type Kind = 'star' | 'comet' | 'plum' | 'heart' | 'gift' | 'rock' | 'big' | 'fire' | 'ice' | 'pebble';
export type Gift = 'umbrella' | 'lodestone' | 'clock';
export const isStone = (k: Kind): boolean => k === 'rock' || k === 'big' || k === 'fire' || k === 'ice' || k === 'pebble';
export const RADIUS: Record<Kind, number> = { star: 30, comet: 30, plum: 32, heart: 28, gift: 46, rock: 38, big: 68, fire: 40, ice: 40, pebble: 19 };
/** Stars a catch puts back into the sky. */
export const LIGHTS: Partial<Record<Kind, number>> = { star: 1, comet: 2, plum: 3 };

export interface Thing {
  id: number; kind: Kind; x: number; y: number; vx: number; vy: number; t: number;
  /** Where it will land, for the mark on the ground. */
  land: number;
  gift?: Gift;
  sway: number;
  /** Ice slides on after landing. */
  slide: number;
  passed: boolean;
}
export interface Flame { x: number; t: number; id: number }

export interface Night {
  place: number;
  goal: number;
  /** Seconds between stones, at the start and at the end of the night. */
  every: [number, number];
  /** Speed of the stones, at the start and at the end. */
  speed: [number, number];
  /** How often each kind of stone comes, by weight. */
  mix: Partial<Record<Kind, number>>;
  wind: number;
  /** A shower begins when this share of the stars is caught. */
  showers: number[];
  /** Third star of the night: a chain this long. */
  chain: number;
  /** The new thing that the first panel explains. */
  fresh?: string;
}

const night = (place: number, goal: number, every: [number, number], speed: [number, number], mix: Night['mix'], more: Partial<Night> = {}): Night =>
  ({ place, goal, every, speed, mix, wind: 0, showers: [], chain: 8, ...more });

export const NIGHTS: Night[] = [
  night(0, 18, [2.4, 1.8], [270, 320], { rock: 1 }, { chain: 5, fresh: 'dash' }),
  night(0, 22, [2, 1.5], [300, 360], { rock: 1 }, { chain: 6, fresh: 'comet' }),
  night(0, 24, [1.9, 1.45], [310, 380], { rock: 4, big: 1 }, { showers: [0.6], chain: 7, fresh: 'big' }),
  night(1, 26, [1.8, 1.35], [320, 400], { rock: 5, big: 1 }, { chain: 8, fresh: 'gift' }),
  night(1, 28, [1.75, 1.3], [330, 410], { rock: 4, big: 1 }, { wind: 60, chain: 9, fresh: 'wind' }),
  night(1, 30, [1.65, 1.25], [340, 430], { rock: 4, big: 1.4 }, { wind: -50, showers: [0.35, 0.75], chain: 10 }),
  night(2, 30, [1.75, 1.3], [340, 430], { rock: 3, ice: 1.2 }, { chain: 10, fresh: 'ice' }),
  night(2, 32, [1.65, 1.2], [350, 450], { rock: 3, ice: 1.2, big: 1 }, { wind: 50, chain: 11, fresh: 'plum' }),
  night(2, 34, [1.55, 1.12], [360, 470], { rock: 3, ice: 2, big: 1 }, { showers: [0.3, 0.7], chain: 12 }),
  night(3, 34, [1.6, 1.15], [360, 470], { rock: 3, fire: 1.8 }, { chain: 12, fresh: 'fire' }),
  night(3, 36, [1.5, 1.08], [370, 490], { rock: 3, fire: 1.5, ice: 1, big: 1 }, { wind: 60, showers: [0.5], chain: 13 }),
  night(3, 40, [1.4, 1.0], [380, 510], { rock: 3, fire: 1.5, ice: 1.3, big: 1.2 }, { showers: [0.25, 0.5, 0.8], chain: 15 }),
];

/** The endless night: every finished picture leads to the next place, and more falls. */
export function endless(round: number): Night {
  const k = Math.min(1, round / 9), base = NIGHTS[Math.min(11, 2 + round)];
  const every = 1.75 - 0.8 * k, speed = 310 + 190 * k + 8 * Math.max(0, round - 9);
  return { ...base, place: round % 4, goal: Math.min(32, 18 + round * 2), every: [every, every * 0.75], speed: [speed, speed * 1.18], wind: round % 3 === 2 ? (round % 2 ? 55 : -55) : 0, showers: round ? [0.6] : [] };
}

export type Happening =
  | { e: 'catch'; kind: Kind; x: number; y: number; points: number; chain: number; lights: number }
  | { e: 'heart' | 'through' | 'block' | 'hurt'; x: number; y: number }
  | { e: 'gift'; gift: Gift; x: number; y: number }
  | { e: 'giftEnd'; gift: Gift }
  | { e: 'land'; kind: Kind; x: number }
  | { e: 'lost'; kind: Kind; x: number }
  | { e: 'dash'; way: number }
  | { e: 'shower' | 'showerEnd' | 'chainEnd' | 'won' | 'over' };

export interface Wish { /** -1 to 1. */ move: number; /** A place to run to, for a finger. */ to: number | null; dash: number }

export class Sky {
  x = 0;
  vx = 0;
  face = 1;
  hearts = HEARTS;
  score = 0;
  lights = 0;
  chain = 0;
  bestChain = 0;
  chainLeft = 0;
  hits = 0;
  safe = 0;
  dash = 0;
  rest = 0;
  umbrella = false;
  lodestone = 0;
  clock = 0;
  time = 0;
  things: Thing[] = [];
  flames: Flame[] = [];
  done: 'won' | 'over' | null = null;
  /** Seconds a shower still lasts; it starts with a pause for looking up. */
  shower = 0;
  news: Happening[] = [];
  night: Night;
  private rnd: () => number;
  private ids = 0;
  private nextStone = 2.2;
  private nextStar = 0.5;
  private nextGift = 9;
  private nextRow = 0;
  private gap = 2;
  private showersLeft: number[];

  constructor(night: Night, rnd: () => number) {
    this.night = night;
    this.rnd = rnd;
    this.showersLeft = [...night.showers];
  }

  /** The endless night goes on with the next picture; hearts, score and chain stay. */
  carryOn(night: Night): void {
    this.night = night;
    this.lights = 0;
    this.done = null;
    this.showersLeft = [...night.showers];
    this.nextStone = 2.5;
    this.nextStar = 0.8;
    this.shower = 0;
    if (this.hearts < HEARTS) this.hearts++;
  }

  private range(a: number, b: number): number { return a + (b - a) * this.rnd(); }
  private pick<T extends string>(mix: Partial<Record<T, number>>): T {
    const all = Object.entries(mix) as [T, number][];
    let k = this.rnd() * all.reduce((sum, [, v]) => sum + v, 0);
    for (const [name, v] of all) { k -= v; if (k <= 0) return name; }
    return all[0][0];
  }

  /** How far the night has come, 0 to 1. */
  get part(): number { return Math.min(1, this.lights / this.night.goal); }

  private add(kind: Kind, x: number, y: number, vx: number, vy: number): Thing {
    const r = RADIUS[kind];
    const time = (y - GROUND - r) / Math.max(1, -vy);
    const thing: Thing = { id: ++this.ids, kind, x, y, vx, vy, t: 0, land: x + vx * time, sway: this.range(0, 6.28), slide: 0, passed: false };
    this.things.push(thing);
    return thing;
  }

  private stone(): void {
    const n = this.night, p = this.part, kind = this.pick(n.mix);
    const r = RADIUS[kind], speed = (n.speed[0] + (n.speed[1] - n.speed[0]) * p) * this.range(0.88, 1.12) * (kind === 'big' ? 0.72 : 1);
    // Some stones aim at the bear, so standing still is never safe.
    const half = W / 2 - r;
    const land = Math.max(-half, Math.min(half, this.rnd() < 0.34 ? this.x + this.range(-50, 50) : this.range(-half, half)));
    const lean = kind === 'big' ? 0 : this.range(-1, 1) * (40 + 90 * p);
    const time = (SKY + r - GROUND - r) / speed;
    this.add(kind, land - lean * time, SKY + r, lean, -speed);
  }

  private star(): void {
    const n = this.night, roll = this.rnd(), late = NIGHTS.indexOf(n) !== 0;
    if (late && roll < 0.13) {
      const side = this.rnd() < 0.5 ? -1 : 1;
      this.add('comet', side * (W / 2 + 40), this.range(330, 620), -side * this.range(230, 330), -this.range(300, 380));
      return;
    }
    const kind: Kind = n.goal >= 32 && roll > 0.92 ? 'plum' : 'star';
    const thing = this.add(kind, this.range(-W / 2 + 80, W / 2 - 80), SKY + 40, 0, -(kind === 'plum' ? 250 : this.range(185, 215) + 55 * this.part));
    thing.vx = n.wind * this.range(0.6, 1.2);
    if (Math.abs(thing.x + thing.vx * 5) > W / 2 - 60) thing.x = -Math.sign(thing.vx) * this.range(60, W / 2 - 80);
    thing.land = thing.x + thing.vx * 5;
  }

  private rain(dt: number): void {
    this.shower -= dt;
    if (this.shower <= 0) { this.shower = 0; this.nextStone = 1.2; this.news.push({ e: 'showerEnd' }); return; }
    this.nextRow -= dt;
    if (this.nextRow > 0 || this.shower < 1.6) return;
    // A row with one wide gap; the gap never jumps further than one can run, and a star falls in it.
    this.nextRow = 1.75;
    const lanes = 6, wide = W / lanes;
    this.gap = Math.max(0, Math.min(lanes - 2, this.gap + (this.rnd() < 0.5 ? -1 : 1) * (this.rnd() < 0.4 ? 2 : 1)));
    for (let i = 0; i < lanes; i++) if (i !== this.gap && i !== this.gap + 1) this.add('rock', -W / 2 + wide * (i + 0.5), SKY + 40 + this.range(0, 24), 0, -this.night.speed[1]);
    this.add('star', -W / 2 + wide * (this.gap + 1), SKY + 90, 0, -this.night.speed[1] * 0.92);
  }

  step(wish: Wish): void {
    if (this.done) return;
    const dt = STEP, slow = this.clock > 0 ? 0.45 : 1;
    this.time += dt;
    this.move(wish, dt);
    for (const k of ['lodestone', 'clock'] as const) if (this[k] > 0) { this[k] -= dt; if (this[k] <= 0) { this[k] = 0; this.news.push({ e: 'giftEnd', gift: k }); } }
    this.safe = Math.max(0, this.safe - dt);
    if (this.chain && (this.chainLeft -= dt) <= 0) this.endChain();

    // ── what comes next ──
    if (this.showersLeft.length && this.part >= this.showersLeft[0]) { this.showersLeft.shift(); this.shower = 10.5; this.nextRow = 1.8; this.gap = Math.floor((this.x + W / 2) / 120) - 1; this.news.push({ e: 'shower' }); }
    if (this.shower > 0) this.rain(dt * slow);
    else if ((this.nextStone -= dt * slow) <= 0) {
      this.stone();
      const [a, b] = this.night.every;
      this.nextStone = (a + (b - a) * this.part) * this.range(0.75, 1.25);
    }
    if ((this.nextStar -= dt) <= 0) { if (this.shower <= 0) this.star(); this.nextStar = this.range(0.85, 1.35); }
    if ((this.nextGift -= dt) <= 0) {
      this.nextGift = this.range(13, 19);
      const x = this.range(-W / 2 + 90, W / 2 - 90);
      if (this.hearts < HEARTS && this.rnd() < 0.45) this.add('heart', x, SKY + 40, 0, -190);
      else if (this.night !== NIGHTS[0] && this.night !== NIGHTS[1] && this.night !== NIGHTS[2]) {
        const g = this.add('gift', x, SKY + 50, 0, -170);
        g.gift = (['umbrella', 'lodestone', 'clock'] as const)[Math.floor(this.rnd() * 3)];
        if (g.gift === 'umbrella' && this.umbrella) g.gift = 'clock';
      }
    }
    for (const f of this.flames) f.t -= dt * slow;
    this.flames = this.flames.filter((f) => f.t > 0);
    for (const t of [...this.things]) this.fall(t, isStone(t.kind) ? dt * slow : dt);
    if (this.dash <= 0) for (const f of this.flames) if (Math.abs(f.x - this.x) < 62) this.bump();
    this.things = this.things.filter((t) => t.t >= 0);
  }

  private move(wish: Wish, dt: number): void {
    this.rest = Math.max(0, this.rest - dt);
    let want = Math.max(-1, Math.min(1, wish.move)) * SPEED;
    if (wish.to !== null) want = Math.max(-SPEED, Math.min(SPEED, (wish.to - this.x) * 14));
    if (Math.abs(want) > 30) this.face = Math.sign(want);
    if (wish.dash && this.rest <= 0) {
      this.face = Math.abs(wish.dash) > 1 ? this.face : Math.sign(wish.dash);
      this.dash = DASH_TIME;
      this.rest = DASH_REST;
      this.news.push({ e: 'dash', way: this.face });
    }
    if (this.dash > 0) { this.dash -= dt; this.vx = this.face * DASH_SPEED; if (this.dash <= 0) { this.dash = 0; this.vx = want; } }
    else this.vx += (want - this.vx) * Math.min(1, dt * 15);
    const half = W / 2 - 58;
    this.x += this.vx * dt;
    if (Math.abs(this.x) > half) { this.x = Math.sign(this.x) * half; this.vx = 0; }
  }

  private endChain(): void {
    if (this.chain > 1) this.news.push({ e: 'chainEnd' });
    this.chain = 0;
  }

  private bump(): void {
    if (this.safe > 0) return;
    const x = this.x, y = GROUND + 90;
    if (this.umbrella) { this.umbrella = false; this.safe = 1.2; this.news.push({ e: 'block', x, y }); return; }
    this.hearts--;
    this.hits++;
    this.safe = 1.9;
    this.endChain();
    this.news.push({ e: 'hurt', x, y });
    if (this.hearts <= 0) { this.done = 'over'; this.news.push({ e: 'over' }); }
  }

  /** `t.t` turns negative when a thing is gone. */
  private fall(t: Thing, dt: number): void {
    const r = RADIUS[t.kind], dx = t.x - this.x;
    t.t += dt;
    if (isStone(t.kind)) {
      if (t.kind === 'pebble') t.vy -= 900 * dt;
      if (t.slide > 0) { t.slide -= dt; t.vx *= 1 - 0.5 * dt; if (t.slide <= 0) { t.t = -1; return; } }
      t.x += t.vx * dt;
      t.y += t.vy * dt;
      if (t.y - r <= GROUND && t.vy < 0) {
        this.news.push({ e: 'land', kind: t.kind, x: t.x });
        if (t.kind === 'ice') { t.y = GROUND + r; t.vy = 0; t.slide = 1.1; t.vx = Math.sign(this.x - t.x || 1) * 190; }
        else {
          if (t.kind === 'fire') this.flames.push({ id: ++this.ids, x: t.x, t: 2.4 });
          if (t.kind === 'big') for (const way of [-1, 1]) this.add('pebble', t.x + way * 30, GROUND + 40, way * 190, 430);
          t.t = -1;
          return;
        }
      }
      // The stone is a little smaller than it looks, so near misses feel fair.
      if (Math.abs(dx) < r * 0.75 + 34 && t.y - r * 0.75 < GROUND + 132) {
        if (this.dash > 0) { if (!t.passed) { t.passed = true; this.score += 20; this.news.push({ e: 'through', x: t.x, y: t.y }); } }
        else if (!t.passed && this.safe <= 0) { t.t = -1; this.news.push({ e: 'land', kind: 'pebble', x: t.x }); this.bump(); }
      }
      return;
    }
    if (this.lodestone > 0 && t.y < GROUND + 620) {
      const k = Math.min(1, dt * 3.2);
      t.x += (this.x - t.x) * k;
    }
    t.x += (t.vx + (t.kind === 'comet' ? 0 : 38 * Math.cos(t.t * 2.1 + t.sway))) * dt;
    t.y += t.vy * dt;
    if (Math.abs(t.x - this.x) < BASKET + r * 0.45 && t.y < GROUND + RIM + 22 && t.y > GROUND + 8) { this.take(t); return; }
    if (t.y < GROUND + r * 0.7 || (t.kind === 'comet' && Math.abs(t.x) > W / 2 + 60 && t.t > 1)) {
      t.t = -1;
      this.news.push({ e: 'lost', kind: t.kind, x: t.x });
    }
  }

  private take(t: Thing): void {
    const { x, y } = t;
    t.t = -1;
    if (t.kind === 'heart') { this.hearts = Math.min(HEARTS, this.hearts + 1); this.news.push({ e: 'heart', x, y }); return; }
    if (t.kind === 'gift') {
      if (t.gift === 'umbrella') this.umbrella = true; else this[t.gift!] = t.gift === 'clock' ? 5 : 7;
      this.news.push({ e: 'gift', gift: t.gift!, x, y });
      return;
    }
    this.chain++;
    this.bestChain = Math.max(this.bestChain, this.chain);
    this.chainLeft = CHAIN;
    const lights = Math.min(LIGHTS[t.kind]!, this.night.goal - this.lights), points = 10 * LIGHTS[t.kind]! * Math.min(5, this.chain);
    this.score += points;
    this.lights += lights;
    this.news.push({ e: 'catch', kind: t.kind, x, y, points, chain: this.chain, lights });
    if (this.lights >= this.night.goal) { this.done = 'won'; this.news.push({ e: 'won' }); }
  }

  /** The three stars of a night: finished, bumped at most once, a long chain. */
  medals(): [boolean, boolean, boolean] { return [this.done === 'won', this.done === 'won' && this.hits <= 1, this.done === 'won' && this.bestChain >= this.night.chain]; }
}
