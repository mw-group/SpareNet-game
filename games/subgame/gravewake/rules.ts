// Gravewake, the rules: who stands where, who strikes when, what a guard, a deflect, a shield parry and a roll do
// against a blow, how the ground carries and drops a body, and how the test subject wakes at a grave again.
// Nothing here knows about pictures: check-world.mjs and check-fight.mjs play it without a screen.
//
// Space: x to the right, y up, z ahead. A facing is in degrees, 0 looks along z, 90 along x.

export type Kind = string;
export type Stance = 'idle' | 'windup' | 'strike' | 'recover' | 'roll' | 'parry' | 'hurt' | 'broken' | 'down' | 'heal' | 'dead';
/** soldier: falls when its life is gone. The others kneel and wait for the last rite. */
export type Tier = 'hero' | 'soldier' | 'elite' | 'mid' | 'big' | 'stray' | 'king';

/** One blow. Times in seconds. */
export interface Move {
  name: string;
  windup: number; recover: number;
  /** How far and how wide (degrees to each side) it reaches. */
  reach: number; arc: number;
  damage: number;
  /** What it adds to the hero's strain when he guards it late. */
  weight: number;
  /** Steps forward while winding up. */
  lunge: number;
  /** A grab: neither guard nor parry helps, only stepping out of it. */
  grab?: boolean;
  /** Not a blow but something thrown: its speed in units per second. */
  shot?: number;
  /** Follows at once, without a new decision. */
  next?: string;
}

export interface Sort {
  tier: Tier;
  hp: number; radius: number; speed: number;
  /** Distance at which it notices the hero, and the one at which it starts a blow. */
  sight: number; near: number;
  /** Seconds between blows. */
  pause: [number, number];
  /** Chance to guard a blow of the hero while it stands idle. */
  guard: number;
  moves: Record<string, Move>;
  /** Which blows it begins with, by life. */
  opens: string[][];
  /** Grave soil it leaves. */
  soil: number;
  /** Times it must be laid to rest. */
  lives: number;
  /** Gets up once more by itself unless it is cut while it lies. */
  twice?: boolean;
  /** When it notices the hero, all of its kind nearby do. */
  calls?: boolean;
  /** Notices only somebody who makes noise near it: a roll, a blow. */
  sleeper?: boolean;
  /** Stands where it is. */
  rooted?: boolean;
}

/** What the hero is made of at the moment: levels, weapon, what he wears. */
export interface Build {
  hp: number; stamina: number;
  moves: Record<'cut1' | 'cut2' | 'cut3' | 'rite', Move>;
  speed: number;
  /** Seconds of a roll in which nothing touches him, and of a guard that still deflects. */
  rollSafe: number; deflect: number;
  /** Share of a blow that reaches him. */
  taken: number;
  flasks: number; heal: number;
  /** The heavy cut into an opening. */
  riposte: number;
  /** Chance that a deflect throws the other off balance. */
  offBalance: number;
  soilGain: number;
}

export interface Fighter {
  id: number; kind: Kind;
  /** Name under which a boss is remembered once it is laid to rest; '' for all others. */
  key: string;
  x: number; y: number; z: number; face: number;
  hp: number;
  stance: Stance;
  /** Seconds in this stance. */
  t: number;
  move: Move | null;
  /** Seconds until the next decision (foes). */
  wait: number;
  /** Which blow of its list comes next, and which life it is in. */
  turn: number; life: number;
  alert: boolean;
  home: { x: number; y: number; z: number; face: number };
  /** Roll direction. */
  dx: number; dz: number;
  /** Seconds it still holds its guard up (foes). */
  guarding: number;
  /** Off balance: open for one heavy cut, not for the last rite. */
  open: boolean;
  /** The yard it may not leave (bosses), or -1. */
  yard: number;
}

export interface Hero extends Fighter {
  stamina: number;
  /** Strain of guarding late: full, and the guard breaks. */
  strain: number; calm: number;
  /** Seconds since the guard went up; -1 while it is down. */
  guard: number;
  flasks: number;
  soil: number;
  combo: number;
  /** A press remembered for a moment. */
  queued: '' | 'cut' | 'roll' | 'parry';
  queuedFor: number;
  /** Seconds since stamina was last spent. */
  rest: number;
}

export interface Wish {
  /** Where to go, on the ground, already turned by the view; length at most 1. */
  x: number; z: number;
  cut: boolean; guard: boolean; parry: boolean; roll: boolean; heal: boolean;
  /** The foe the hero keeps in view, or null. */
  target: Fighter | null;
}

/** A slab to stand on. With `to` it is a ramp: `y` at its low-coordinate end, `to` at the other, along x or z. */
export interface Floor { x0: number; z0: number; x1: number; z1: number; y: number; to?: number; along?: 'x' | 'z' }
/** Something upright in the way between two heights. A door is one that can be opened for good. */
export interface Wall { x0: number; z0: number; x1: number; z1: number; y0: number; y1: number; door?: string }
export interface Spot { x: number; y: number; z: number }
export interface Grave extends Spot { face: number }
export interface Drop extends Spot { soil: number }
export interface Bolt extends Spot { dx: number; dz: number; speed: number; move: Move; by: Fighter; life: number }
/** A boss's yard: its mist closes when the hero is inside and the boss still stands. */
export interface Yard { x0: number; x1: number; z0: number; z1: number; y: number; gates: Wall[] }

export interface Happening {
  what: 'hit' | 'guarded' | 'deflected' | 'parried' | 'dodged' | 'broken' | 'laid' | 'woke' | 'grabbed' | 'died' | 'rested' | 'healed' | 'picked' | 'closed' | 'opened' | 'tired' | 'staggered' | 'shot' | 'rose' | 'fell';
  by: Fighter; on: Fighter; damage?: number;
}

export const PARRY_FROM = 0.1, PARRY_TO = 0.3, PARRY_LENGTH = 0.75;
export const ROLL_LENGTH = 0.55, ROLL_SPEED = 9;
export const COST = { cut: 16, roll: 20, parry: 14 };
export const HEAL_LENGTH = 0.95;
export const BROKEN = 2.6, OPEN = 1.8, DOWN = 3.2;
export const STRAIN = 100;
/** A step this high is walked up; a slab between STEP and HEAD above the feet is a ledge in the way. */
export const STEP = 0.6, HEAD = 2.5;
/** Falls: up to SOFT nothing happens, up to DEEP it hurts, beyond that nobody gets up. */
export const SOFT = 4, DEEP = 9.5;
/** Only what is this near to the hero moves at all. */
export const AWAKE = 70;
const SQUARE = 16;

export interface Land {
  floors: Floor[]; walls: Wall[]; graves: Grave[];
  foes: { kind: Kind; x: number; y: number; z: number; face: number; key?: string; yard?: number }[];
  yards: Yard[];
}

const blow = (name: string, windup: number, recover: number, reach: number, arc: number, damage: number, weight: number, lunge = 0, more: Partial<Move> = {}): Move =>
  ({ name, windup, recover, reach, arc, damage, weight, lunge, ...more });

/** The bare hero with the gravedigger's spade. Levels and gear change it: see gear.ts. */
export const BARE: Build = {
  hp: 100, stamina: 100, speed: 5.2, rollSafe: 0.36, deflect: 0.2, taken: 1, flasks: 3, heal: 45, riposte: 75, offBalance: 0.35, soilGain: 1,
  moves: {
    cut1: blow('cut1', 0.16, 0.24, 2.3, 60, 20, 0, 0.5), cut2: blow('cut2', 0.14, 0.26, 2.3, 60, 22, 0, 0.5),
    cut3: blow('cut3', 0.24, 0.42, 2.6, 75, 32, 0, 0.8), rite: blow('rite', 0.35, 0.5, 2.6, 180, 0, 0, 0),
  },
};
export const HERO: Sort = { tier: 'hero', hp: 100, radius: 0.45, speed: 5.2, sight: 0, near: 0, pause: [0, 0], guard: 0, moves: {}, opens: [[]], soil: 0, lives: 1 };

/** Height of a slab's top at a point inside it. */
export function top(f: Floor, x: number, z: number): number {
  if (f.to === undefined) return f.y;
  const k = f.along === 'x' ? (x - f.x0) / (f.x1 - f.x0) : (z - f.z0) / (f.z1 - f.z0);
  return f.y + (f.to - f.y) * Math.min(1, Math.max(0, k));
}

export class Fight {
  hero: Hero;
  foes: Fighter[] = [];
  bolts: Bolt[] = [];
  drop: Drop | null = null;
  deaths = 0;
  grave = 0;
  /** The yard whose mist is shut around the hero, or -1. */
  shut = -1;
  /** Nothing harms the hero and one cut of his fells anything: for trying things out. */
  immortal = false;
  now = 0;
  news: Happening[] = [];
  readonly land: Land;
  build: Build;
  /** Bosses that were laid to rest for good: they do not stand again. */
  readonly laid: Set<string>;
  /** Doors that were opened: they stay open. */
  readonly doors: Set<string>;
  private sorts: Record<Kind, Sort>;
  private rnd: () => number;
  private ids = 0;
  /** Floors and walls by the square of ground they touch, so that a step only asks about what is near it. */
  private near = new Map<number, { floors: Floor[]; walls: Wall[] }>();

  constructor(land: Land, sorts: Record<Kind, Sort>, build: Build, rnd: () => number, laid: Set<string> = new Set(), doors: Set<string> = new Set(), grave = 0) {
    this.land = land; this.sorts = sorts; this.build = build; this.rnd = rnd; this.laid = laid; this.doors = doors; this.grave = grave;
    const put = (x0: number, z0: number, x1: number, z1: number, into: (b: { floors: Floor[]; walls: Wall[] }) => void): void => {
      for (let i = Math.floor(x0 / SQUARE); i <= Math.floor(x1 / SQUARE); i++) for (let j = Math.floor(z0 / SQUARE); j <= Math.floor(z1 / SQUARE); j++) {
        const k = (i + 2048) * 4096 + j + 2048;
        let b = this.near.get(k);
        if (!b) { b = { floors: [], walls: [] }; this.near.set(k, b); }
        into(b);
      }
    };
    for (const f of land.floors) put(f.x0, f.z0, f.x1, f.z1, (b) => b.floors.push(f));
    for (const w of land.walls) put(w.x0 - 2.5, w.z0 - 2.5, w.x1 + 2.5, w.z1 + 2.5, (b) => b.walls.push(w));
    this.hero = { ...this.fighter('hero', 0, 0, 0, 0), hp: build.hp, stamina: build.stamina, strain: 0, calm: 9, guard: -1, flasks: build.flasks, soil: 0, combo: 0, queued: '', queuedFor: 0, rest: 9 };
    this.toGrave();
    this.raise();
  }

  sort(f: Fighter): Sort { return f.kind === 'hero' ? HERO : this.sorts[f.kind]; }

  private fighter(kind: Kind, x: number, y: number, z: number, face: number, key = '', yard = -1): Fighter {
    const hp = kind === 'hero' ? 0 : this.sorts[kind].hp;
    return { id: this.ids++, kind, key, x, y, z, face, hp, stance: 'idle', t: 0, move: null, wait: 1, turn: 0, life: 0, alert: false, home: { x, y, z, face }, dx: 0, dz: 0, guarding: 0, open: false, yard };
  }

  /** Everything that was struck down stands again: the cycle does not end. Only what was laid to rest stays away. */
  private raise(): void {
    this.bolts = [];
    this.foes = this.land.foes.filter((d) => !d.key || !this.laid.has(d.key)).map((d) => this.fighter(d.kind, d.x, d.y, d.z, d.face, d.key ?? '', d.yard ?? -1));
  }

  private toGrave(): void {
    const g = this.land.graves[this.grave];
    this.place(g.x + Math.sin(g.face / DEG) * 1.3, g.y, g.z + Math.cos(g.face / DEG) * 1.3, g.face);
  }

  /** Put the hero somewhere at once: a lift, a ladder, a gate. */
  place(x: number, y: number, z: number, face: number): void {
    const h = this.hero;
    h.x = x; h.y = y; h.z = z; h.face = face; h.move = null; h.guard = -1; h.queued = '';
    this.begin(h, 'idle');
  }

  /** Sit down at a grave: flasks filled, and the world fills again too. */
  rest(index: number): void {
    const h = this.hero;
    this.grave = index; h.hp = this.build.hp; h.flasks = this.build.flasks; h.strain = 0; h.stamina = this.build.stamina;
    this.raise(); this.shut = -1;
    this.news.push({ what: 'rested', by: h, on: h });
  }

  private wake(): void {
    const h = this.hero;
    if (h.soil > 0) this.drop = { x: h.x, y: h.y, z: h.z, soil: h.soil };
    h.soil = 0; this.deaths++;
    this.toGrave();
    h.hp = this.build.hp; h.strain = 0; h.stamina = this.build.stamina; h.flasks = this.build.flasks; h.combo = 0;
    this.raise(); this.shut = -1;
    this.news.push({ what: 'woke', by: h, on: h });
  }

  step(dt: number, wish: Wish): void {
    this.now += dt;
    this.heroStep(dt, wish);
    const h = this.hero;
    for (const f of this.foes) if (Math.abs(f.x - h.x) < AWAKE && Math.abs(f.z - h.z) < AWAKE) this.foeStep(f, dt);
    this.boltsStep(dt);
    this.apart();
    if (this.drop && h.stance !== 'dead' && near(h, this.drop, 1.4)) { h.soil += this.drop.soil; this.drop = null; this.news.push({ what: 'picked', by: h, on: h }); }
    // The mist of a yard closes behind the hero while its boss stands, and opens when it lies.
    const stands = (i: number): Fighter | undefined => this.foes.find((f) => f.yard === i && f.stance !== 'dead');
    if (this.shut < 0 && h.stance !== 'dead') {
      const i = this.land.yards.findIndex((y, k) => Math.abs(h.y - y.y) < 3 && h.z > y.z0 + 2.5 && h.z < y.z1 - 2.5 && h.x > y.x0 + 2.5 && h.x < y.x1 - 2.5 && !!stands(k));
      if (i >= 0) { this.shut = i; const boss = stands(i) as Fighter; boss.alert = true; this.news.push({ what: 'closed', by: h, on: boss }); }
    } else if (this.shut >= 0 && !stands(this.shut)) { this.shut = -1; this.news.push({ what: 'opened', by: h, on: h }); }
  }

  // ───────── The ground ─────────

  /** The slab under a body whose feet are at y: the highest top it can step onto, or null over nothing. */
  ground(x: number, z: number, y: number): number | null {
    let best: number | null = null;
    const here = this.near.get((Math.floor(x / SQUARE) + 2048) * 4096 + Math.floor(z / SQUARE) + 2048);
    if (!here) return null;
    for (const f of here.floors) {
      if (x < f.x0 || x > f.x1 || z < f.z0 || z > f.z1) continue;
      const h = top(f, x, z);
      if (h <= y + STEP && (best === null || h > best)) best = h;
    }
    return best;
  }

  /** Whether a ledge or a wall stands where a body with its feet at y would be. */
  solid(x: number, z: number, y: number, r: number): boolean {
    const here = this.near.get((Math.floor(x / SQUARE) + 2048) * 4096 + Math.floor(z / SQUARE) + 2048);
    for (const f of here?.floors ?? []) {
      if (x < f.x0 || x > f.x1 || z < f.z0 || z > f.z1) continue;
      const h = top(f, x, z);
      if (h > y + STEP && h < y + HEAD) return true;
    }
    for (const w of here?.walls ?? []) {
      if (w.y1 <= y + 0.1 || w.y0 >= y + 1.8 || (w.door && this.doors.has(w.door))) continue;
      if (x > w.x0 - r && x < w.x1 + r && z > w.z0 - r && z < w.z1 + r) return true;
    }
    if (this.shut >= 0) for (const w of this.land.yards[this.shut].gates) if (x > w.x0 - r && x < w.x1 + r && z > w.z0 - r && z < w.z1 + r) return true;
    return false;
  }

  private walk(f: Fighter, dx: number, dz: number): void {
    if (dx === 0 && dz === 0) return;
    // Whole step, or along one axis only: that is what slides a body along a wall.
    if (!this.go(f, f.x + dx, f.z + dz) && !(dx !== 0 && this.go(f, f.x + dx, f.z))) if (dz !== 0) this.go(f, f.x, f.z + dz);
  }

  private go(f: Fighter, x: number, z: number): boolean {
    const r = this.sort(f).radius * 0.8;
    if (f.yard >= 0) { const y = this.land.yards[f.yard]; if (x < y.x0 + 1.5 || x > y.x1 - 1.5 || z < y.z0 + 1.5 || z > y.z1 - 1.5) return false; }
    if (this.solid(x, z, f.y, r)) return false;
    const g = this.ground(x, z, f.y);
    if (f.kind !== 'hero') {
      // The others know their ground and never step off an edge.
      if (g === null || g < f.y - 0.9) return false;
      f.x = x; f.z = z; f.y = g; return true;
    }
    f.x = x; f.z = z;
    if (g === null) { this.fallen(DEEP + 1, f.y - 30); return true; }
    const deep = f.y - g;
    f.y = g;
    if (deep > SOFT) this.fallen(deep, g);
    return true;
  }

  private fallen(deep: number, y: number): void {
    const h = this.hero;
    h.y = y;
    if (this.immortal && deep <= DEEP) return;
    this.news.push({ what: 'fell', by: h, on: h });
    if (deep > DEEP) { h.hp = 0; h.move = null; h.guard = -1; this.begin(h, 'dead'); this.news.push({ what: 'died', by: h, on: h }); }
    else this.harm(h, Math.round((deep - SOFT) * 14), true, true);
  }

  // ───────── The hero ─────────

  private heroStep(dt: number, w: Wish): void {
    const h = this.hero, b = this.build, moves = b.moves;
    h.t += dt; h.calm += dt; h.rest += dt;
    if (h.queuedFor > 0) { h.queuedFor -= dt; if (h.queuedFor <= 0) h.queued = ''; }
    if (w.cut) { h.queued = 'cut'; h.queuedFor = 0.3; }
    if (w.roll) { h.queued = 'roll'; h.queuedFor = 0.3; }
    if (w.parry) { h.queued = 'parry'; h.queuedFor = 0.2; }

    if (h.stance === 'dead') { if (h.t > 3.2) this.wake(); return; }

    const guarding = w.guard && (h.stance === 'idle' || (h.stance === 'hurt' && h.t > 0.2));
    h.guard = guarding ? (h.guard < 0 ? 0 : h.guard + dt) : -1;
    // Stamina comes back after a short breath, slower behind the guard. Strain settles when nothing presses on it.
    if (h.rest > 0.55 && (h.stance === 'idle' || h.stance === 'hurt')) h.stamina = Math.min(b.stamina, h.stamina + (guarding ? 22 : 48) * dt);
    if (h.calm > 2.2) h.strain = Math.max(0, h.strain - (guarding ? 26 : 16) * dt);
    const going = Math.hypot(w.x, w.z) > 0.2;

    if (h.stance === 'idle') {
      if (h.queued === 'roll' && h.stamina > 0) {
        const a = going ? Math.atan2(w.x, w.z) : (h.face + 180) / DEG;
        h.dx = Math.sin(a); h.dz = Math.cos(a); if (going && !w.target) h.face = a * DEG;
        this.begin(h, 'roll'); this.spend(COST.roll); h.combo = 0; return;
      }
      if (h.queued === 'parry' && h.stamina > 0) { if (w.target) h.face = bearing(h, w.target); this.begin(h, 'parry'); this.spend(COST.parry); return; }
      if (h.queued === 'cut') {
        const prey = this.foes.find((f) => f.stance === 'broken' && near(h, f, 2.9 + this.sort(f).radius));
        if (prey) { h.face = bearing(h, prey); this.swing(h, moves.rite); h.queued = ''; return; }
        if (h.stamina > 0) {
          h.face = w.target ? bearing(h, w.target) : going ? Math.atan2(w.x, w.z) * DEG : h.face;
          this.swing(h, moves[(['cut1', 'cut2', 'cut3'] as const)[h.combo % 3]]); h.combo++; this.spend(COST.cut); return;
        }
      }
      if (w.heal && h.flasks > 0 && h.hp < b.hp) { this.begin(h, 'heal'); h.flasks--; return; }
      if (h.t > 0.9) h.combo = 0;
      const speed = b.speed * (guarding ? 0.45 : 1);
      this.walk(h, w.x * speed * dt, w.z * speed * dt);
      if (w.target) h.face = turn(h.face, bearing(h, w.target), 720 * dt);
      else if (going) h.face = turn(h.face, Math.atan2(w.x, w.z) * DEG, 720 * dt);
      return;
    }
    const m = h.move;
    if (h.stance === 'windup' && m) {
      this.walk(h, Math.sin(h.face / DEG) * m.lunge / m.windup * dt, Math.cos(h.face / DEG) * m.lunge / m.windup * dt);
      if (h.stance === 'windup' && h.t >= m.windup) { this.begin(h, 'strike'); this.heroLands(m); }
    } else if (h.stance === 'strike') this.begin(h, 'recover');
    else if (h.stance === 'recover' && m) {
      // The next cut may begin a little before the last one has fully ended.
      const early = h.queued === 'cut' && m.name !== 'cut3' && m.name !== 'rite';
      if (h.t >= m.recover * (early ? 0.55 : 1)) this.begin(h, 'idle');
    } else if (h.stance === 'roll') {
      const pace = ROLL_SPEED * dt * (h.t < b.rollSafe ? 1 : 0.35);
      this.walk(h, h.dx * pace, h.dz * pace);
      if (h.stance === 'roll' && h.t >= ROLL_LENGTH) this.begin(h, 'idle');
    } else if (h.stance === 'parry') { if (h.t >= PARRY_LENGTH) this.begin(h, 'idle'); }
    else if (h.stance === 'hurt') { if (h.t >= 0.4) this.begin(h, 'idle'); }
    else if (h.stance === 'broken') { if (h.t >= 1.3) { this.begin(h, 'idle'); h.strain = 0; } }
    else if (h.stance === 'heal') {
      this.walk(h, w.x * 1.2 * dt, w.z * 1.2 * dt);
      if (h.stance === 'heal' && h.t >= HEAL_LENGTH) { h.hp = Math.min(b.hp, h.hp + b.heal); this.news.push({ what: 'healed', by: h, on: h }); this.begin(h, 'idle'); }
    } else this.begin(h, 'idle');
  }

  private spend(cost: number): void {
    const h = this.hero;
    h.stamina -= cost; h.rest = 0; h.queued = '';
    if (h.stamina < 0) { h.stamina = -12; this.news.push({ what: 'tired', by: h, on: h }); }
  }

  private heroLands(m: Move): void {
    const h = this.hero;
    for (const f of this.foes) {
      if (f.stance === 'dead' || !this.reaches(h, f, m)) continue;
      const s = this.sort(f);
      this.notice(f);
      // Trying things out: whatever the cut touches lies down for good.
      if (this.immortal) { f.life = s.lives; this.fall(f); continue; }
      if (m.name === 'rite') {
        if (f.stance !== 'broken') continue;
        if (f.open) {
          // The cut into an opening: heavy, but it ends nothing by itself.
          f.open = false; f.hp -= this.build.riposte;
          this.news.push({ what: 'hit', by: h, on: f, damage: this.build.riposte });
          if (f.hp <= 0) this.breakFoe(f); else { f.move = { ...s.moves[s.opens[0][0]], recover: 0.9, next: undefined }; this.begin(f, 'recover'); }
          return;
        }
        f.life++;
        if (f.life >= s.lives) this.fall(f);
        // It gets up once more, angrier.
        else { this.news.push({ what: 'rose', by: h, on: f }); f.hp = s.hp; f.turn = 0; f.move = { ...s.moves[s.opens[0][0]], recover: 1.6, next: undefined }; this.begin(f, 'recover'); }
        return;
      }
      if (f.stance === 'down') { f.life = s.lives; this.fall(f); continue; }
      if (f.stance === 'broken') { f.hp = Math.max(1, f.hp - m.damage); this.news.push({ what: 'hit', by: h, on: f, damage: m.damage }); continue; }
      if (f.guarding > 0 || (f.stance === 'idle' && this.rnd() < s.guard)) {
        f.guarding = 0.5;
        this.news.push({ what: 'guarded', by: f, on: h });
      } else {
        f.hp -= m.damage;
        this.news.push({ what: 'hit', by: h, on: f, damage: m.damage });
        // Light bodies flinch out of what they were doing; heavy ones go on.
        if (s.tier === 'soldier' && s.radius < 0.6) { f.move = null; this.begin(f, 'hurt'); }
      }
      if (f.hp <= 0) this.breakFoe(f);
    }
  }

  private fall(f: Fighter): void {
    const h = this.hero, s = this.sort(f);
    f.hp = 0; f.move = null; f.open = false; this.begin(f, 'dead');
    h.soil += Math.round(s.soil * this.build.soilGain);
    if (f.key) this.laid.add(f.key);
    this.news.push({ what: 'laid', by: h, on: f });
  }

  private breakFoe(f: Fighter): void {
    const s = this.sort(f), h = this.hero;
    if (s.tier === 'soldier') {
      // Soldiers have nothing left to wait for: they simply lie down. Some of them not for long.
      if (s.twice && f.life === 0) { f.hp = 0; f.move = null; this.begin(f, 'down'); return; }
      this.fall(f); return;
    }
    f.hp = Math.max(1, f.hp); f.move = null; f.open = false; this.begin(f, 'broken');
    this.news.push({ what: 'broken', by: h, on: f });
  }

  // ───────── The others ─────────

  private notice(f: Fighter): void {
    if (f.alert) return;
    f.alert = true;
    if (this.sort(f).calls) for (const o of this.foes) if (o.kind === f.kind && o.stance !== 'dead' && near(o, f, 24)) o.alert = true;
  }

  private foeStep(f: Fighter, dt: number): void {
    const h = this.hero, s = this.sort(f);
    f.t += dt; f.guarding = Math.max(0, f.guarding - dt);
    if (f.stance === 'dead') return;
    if (f.stance === 'down') { if (f.t >= DOWN) { f.life = 1; f.hp = Math.round(s.hp * 0.5); this.begin(f, 'idle'); f.wait = 0.5; this.news.push({ what: 'rose', by: h, on: f }); } return; }
    const d = dist(f, h), level = Math.abs(f.y - h.y) < 4.5, alive = h.stance !== 'dead';
    const loud = h.stance === 'roll' || h.stance === 'windup' || h.stance === 'strike';
    const sight = s.sleeper ? (loud ? 9 : 2.2) : s.sight;
    if (!f.alert && alive && level && d < sight && (f.yard < 0 || this.shut === f.yard)) this.notice(f);
    if (f.alert && (!alive || (f.yard < 0 && (d > Math.max(s.sight, 9) * 2.2 || Math.abs(f.y - h.y) > 9)))) f.alert = false;
    const ahead = (pace: number): void => { if (!s.rooted) this.walk(f, Math.sin(f.face / DEG) * pace, Math.cos(f.face / DEG) * pace); };
    const m = f.move;

    if (f.stance === 'idle') {
      if (!f.alert) {
        if (dist(f, f.home) > 0.4 && !s.rooted) { f.face = turn(f.face, bearing(f, f.home), 300 * dt); ahead(s.speed * 0.6 * dt); }
        else f.face = turn(f.face, f.home.face, 200 * dt);
        return;
      }
      f.face = turn(f.face, bearing(f, h), 360 * dt);
      f.wait -= dt;
      const gap = d - s.radius - HERO.radius;
      if (gap > s.near * 0.75) ahead(s.speed * dt);
      if (f.wait <= 0 && Math.abs(angle(bearing(f, h) - f.face)) < 30) {
        const list = s.opens[Math.min(f.life, s.opens.length - 1)];
        // Take the next blow of the list that can reach from here: thrown things from afar, the others up close.
        for (let i = 0; i < list.length; i++) {
          const pick = s.moves[list[(f.turn + i) % list.length]];
          if (pick.shot ? gap > 3.5 && gap < 26 : gap < Math.max(s.near, pick.reach * 0.8) && Math.abs(f.y - h.y) < 2.2) { this.swing(f, pick); f.turn += i + 1 + Math.floor(this.rnd() * 2); break; }
        }
      }
    } else if (f.stance === 'windup' && m) {
      // It follows the hero for most of the windup and commits at the end: that is what a roll can read.
      if (f.t < m.windup - 0.18) f.face = turn(f.face, bearing(f, h), 260 * dt);
      if (d - s.radius - HERO.radius > 0.6) ahead(m.lunge / m.windup * dt);
      if (f.t >= m.windup) { this.begin(f, 'strike'); this.foeLands(f, m); }
    } else if (f.stance === 'strike') this.begin(f, 'recover');
    else if (f.stance === 'recover' && m) {
      if (f.t < m.recover) return;
      if (m.next && alive) this.swing(f, s.moves[m.next]);
      else { this.begin(f, 'idle'); f.wait = s.pause[0] + this.rnd() * (s.pause[1] - s.pause[0]); }
    } else if (f.stance === 'hurt') { if (f.t >= 0.45) { this.begin(f, 'idle'); f.wait = 0.3; } }
    else if (f.stance === 'broken') {
      if (f.t >= (f.open ? OPEN : BROKEN)) { if (!f.open) f.hp = Math.max(f.hp, Math.round(s.hp * 0.25)); f.open = false; this.begin(f, 'idle'); f.wait = 0.6; }
    } else this.begin(f, 'idle');
  }

  private foeLands(f: Fighter, m: Move): void {
    const h = this.hero;
    if (m.shot) {
      const a = f.face / DEG, r = this.sort(f).radius;
      this.bolts.push({ x: f.x + Math.sin(a) * r, y: f.y, z: f.z + Math.cos(a) * r, dx: Math.sin(a), dz: Math.cos(a), speed: m.shot, move: m, by: f, life: 3.5 });
      this.news.push({ what: 'shot', by: f, on: h });
      return;
    }
    if (h.stance === 'dead' || !this.reaches(f, h, m)) return;
    this.meets(f, m, true);
  }

  /** A blow or a thrown thing arrives at the hero. */
  private meets(f: Fighter, m: Move, close: boolean): void {
    const h = this.hero, b = this.build;
    if (h.stance === 'roll' && h.t < b.rollSafe) { this.news.push({ what: 'dodged', by: h, on: f }); return; }
    const facing = !close || Math.abs(angle(bearing(h, f) - h.face)) < 75;
    if (m.grab) { this.news.push({ what: 'grabbed', by: f, on: h }); this.harm(f, m.damage, true); return; }
    // The shield: slow to raise, and it has to meet the blow. Then the attacker is open at once.
    if (h.stance === 'parry' && facing && h.t >= PARRY_FROM && h.t <= PARRY_TO) {
      this.begin(h, 'idle');
      this.news.push({ what: 'parried', by: h, on: f });
      if (close && f.stance !== 'dead') { f.move = null; f.open = true; this.begin(f, 'broken'); }
      return;
    }
    if (h.guard >= 0 && facing) {
      h.calm = 0;
      if (h.guard <= b.deflect) {
        // The blade turned aside in the last moment: nothing lost, and now and then the other loses its balance.
        h.strain = Math.max(0, h.strain - 4);
        this.news.push({ what: 'deflected', by: h, on: f });
        if (close && f.stance !== 'dead' && this.rnd() < b.offBalance) { f.move = null; f.open = true; this.begin(f, 'broken'); this.news.push({ what: 'staggered', by: h, on: f }); }
        return;
      }
      if (!this.immortal) { h.strain += m.weight; h.stamina -= m.weight * 0.5; h.rest = 0; }
      this.news.push({ what: 'guarded', by: h, on: f });
      this.harm(f, Math.round(m.damage * 0.15), false);
      if (h.strain >= STRAIN && h.hp > 0) { h.strain = STRAIN; h.guard = -1; this.begin(h, 'broken'); this.news.push({ what: 'broken', by: f, on: h }); }
      return;
    }
    this.harm(f, m.damage, true);
  }

  private boltsStep(dt: number): void {
    const h = this.hero;
    for (const b of this.bolts) {
      b.life -= dt; b.x += b.dx * b.speed * dt; b.z += b.dz * b.speed * dt;
      if (this.solid(b.x, b.z, b.y + 0.7, 0)) b.life = 0;
      if (b.life > 0 && h.stance !== 'dead' && Math.abs(b.y - h.y) < 2 && dist(b, h) < 0.75) { b.life = 0; this.meets(b.by, b.move, false); }
    }
    this.bolts = this.bolts.filter((b) => b.life > 0);
  }

  private harm(by: Fighter, damage: number, flinch: boolean, raw = false): void {
    const h = this.hero;
    if (this.immortal) return;
    const taken = Math.max(1, Math.round(damage * (raw ? 1 : this.build.taken)));
    h.hp -= taken; h.calm = 0;
    if (flinch && by !== h) this.news.push({ what: 'hit', by, on: h, damage: taken });
    if (h.hp <= 0) { h.hp = 0; h.move = null; h.guard = -1; this.begin(h, 'dead'); this.news.push({ what: 'died', by, on: h }); }
    else if (flinch) { h.move = null; this.begin(h, 'hurt'); }
  }

  // ───────── Shared ─────────

  private begin(f: Fighter, stance: Stance): void { f.stance = stance; f.t = 0; if (stance === 'idle') f.move = null; }
  private swing(f: Fighter, m: Move): void { f.move = m; this.begin(f, 'windup'); }

  private reaches(a: Fighter, b: Fighter, m: Move): boolean {
    if (Math.abs(a.y - b.y) > 2.2) return false;
    const d = dist(a, b) - this.sort(b).radius;
    return d <= m.reach && (d < 0.4 || Math.abs(angle(bearing(a, b) - a.face)) <= m.arc);
  }

  /** Bodies do not stand inside each other. */
  private apart(): void {
    const h = this.hero;
    const all: Fighter[] = this.foes.filter((f) => f.stance !== 'dead' && f.stance !== 'down' && Math.abs(f.x - h.x) < 30 && Math.abs(f.z - h.z) < 30 && Math.abs(f.y - h.y) < 4);
    if (h.stance !== 'dead' && h.stance !== 'roll') all.unshift(h);
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
      const a = all[i], b = all[j], ra = this.sort(a).radius, rb = this.sort(b).radius, need = ra + rb, d = dist(a, b);
      if (d >= need || d < 0.0001) continue;
      const nx = (b.x - a.x) / d, nz = (b.z - a.z) / d, over = need - d;
      // The heavier one stands, the lighter one gives way. Nobody is pushed over an edge: a push never drops the hero.
      const share = rb > ra * 1.5 || this.sort(b).rooted ? 1 : ra > rb * 1.5 || this.sort(a).rooted ? 0 : 0.5;
      this.nudge(a, -nx * over * share, -nz * over * share); this.nudge(b, nx * over * (1 - share), nz * over * (1 - share));
    }
  }

  private nudge(f: Fighter, dx: number, dz: number): void {
    if (f.kind !== 'hero') { this.walk(f, dx, dz); return; }
    const g = this.ground(f.x + dx, f.z + dz, f.y);
    if (g !== null && g > f.y - 0.9 && !this.solid(f.x + dx, f.z + dz, f.y, HERO.radius * 0.8)) { f.x += dx; f.z += dz; f.y = g; }
  }
}

export const DEG = 180 / Math.PI;
export const dist = (a: { x: number; z: number }, b: { x: number; z: number }): number => Math.hypot(a.x - b.x, a.z - b.z);
/** Within reach of each other, on about the same height. */
export const near = (a: Spot, b: Spot, d: number): boolean => Math.abs(a.y - b.y) < 2.5 && dist(a, b) < d;
/** The facing that looks from a to b. */
export const bearing = (a: { x: number; z: number }, b: { x: number; z: number }): number => Math.atan2(b.x - a.x, b.z - a.z) * DEG;
/** An angle brought into -180..180. */
export const angle = (a: number): number => ((a % 360) + 540) % 360 - 180;
/** Turn from one facing towards another by at most `step` degrees. */
export function turn(from: number, to: number, step: number): number {
  const d = angle(to - from);
  return Math.abs(d) <= step ? to : from + Math.sign(d) * step;
}
