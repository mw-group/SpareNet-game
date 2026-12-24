// Gravewake (prototype), the rules: who stands where, who strikes when, what a guard, a deflect, a shield parry and
// a roll do against a blow, how resolve ("posture") breaks and how the test subject wakes at a grave again.
// Nothing here knows about pictures: check-fight.mjs plays it without a screen.
//
// Ground: x to the right, z ahead. A facing is in degrees, 0 looks along z, 90 along x.

export type Kind = 'hero' | 'husk' | 'collector' | 'scale';
export type Stance = 'idle' | 'windup' | 'strike' | 'recover' | 'roll' | 'parry' | 'hurt' | 'broken' | 'heal' | 'dead';

/** One blow. Times in seconds. */
export interface Move {
  name: string;
  windup: number; recover: number;
  /** How far and how wide (degrees to each side) it reaches. */
  reach: number; arc: number;
  damage: number;
  /** What it adds to the resolve of somebody who guards it late. */
  weight: number;
  /** Steps forward while winding up. */
  lunge: number;
  /** A grab: neither guard nor parry helps, only stepping out of it. */
  grab?: boolean;
  /** Follows at once, without a new decision. */
  next?: string;
}

export interface Sort {
  hp: number; resolve: number; radius: number; speed: number;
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
}

const blow = (name: string, windup: number, recover: number, reach: number, arc: number, damage: number, weight: number, lunge = 0, more: Partial<Move> = {}): Move =>
  ({ name, windup, recover, reach, arc, damage, weight, lunge, ...more });

export const SORTS: Record<Kind, Sort> = {
  hero: {
    hp: 100, resolve: 100, radius: 0.45, speed: 5.2, sight: 0, near: 0, pause: [0, 0], guard: 0, soil: 0, lives: 1, opens: [[]],
    moves: {
      cut1: blow('cut1', 0.16, 0.24, 2.3, 60, 20, 16, 0.5),
      cut2: blow('cut2', 0.14, 0.26, 2.3, 60, 22, 18, 0.5),
      cut3: blow('cut3', 0.24, 0.42, 2.6, 75, 32, 28, 0.8),
      rite: blow('rite', 0.35, 0.5, 2.6, 180, 0, 0, 0),
    },
  },
  // What is left of somebody whose years were pawned: light, brittle, comes in numbers.
  husk: {
    hp: 44, resolve: 40, radius: 0.42, speed: 3.1, sight: 11, near: 1.9, pause: [0.7, 1.5], guard: 0, soil: 20, lives: 1,
    opens: [['claw', 'claw', 'lurch']],
    moves: {
      claw: blow('claw', 0.55, 0.6, 2.0, 55, 13, 16, 0.4),
      lurch: blow('lurch', 0.8, 0.9, 2.6, 40, 20, 24, 1.6),
    },
  },
  // The collector with the scales on his back: long reach, takes hold of debtors.
  collector: {
    hp: 160, resolve: 110, radius: 0.55, speed: 2.7, sight: 13, near: 3.0, pause: [0.5, 1.1], guard: 0.45, soil: 120, lives: 1,
    opens: [['sweep', 'thrust', 'double', 'seize']],
    moves: {
      sweep: blow('sweep', 0.7, 0.7, 3.4, 95, 24, 30, 0.6),
      thrust: blow('thrust', 0.6, 0.75, 4.0, 22, 28, 30, 1.4),
      double: blow('double', 0.6, 0.2, 3.2, 70, 18, 22, 0.5, { next: 'double2' }),
      double2: blow('double2', 0.42, 0.8, 3.2, 70, 22, 26, 0.7),
      seize: blow('seize', 0.95, 1.1, 2.4, 45, 34, 0, 1.2, { grab: true }),
    },
  },
  // The small boss of this road: a debtor cast into a great pair of scales. Two times it has to be laid down.
  scale: {
    hp: 340, resolve: 190, radius: 1.0, speed: 2.4, sight: 40, near: 4.2, pause: [0.5, 1.0], guard: 0.25, soil: 600, lives: 2,
    opens: [['beam', 'beam', 'slam', 'pans'], ['beam', 'slam', 'pans', 'triple', 'pull']],
    moves: {
      beam: blow('beam', 0.8, 0.8, 5.0, 100, 26, 34, 0.8),
      slam: blow('slam', 1.05, 1.0, 4.6, 35, 38, 44, 1.2),
      pans: blow('pans', 0.75, 0.25, 4.6, 80, 20, 26, 0.6, { next: 'pans2' }),
      pans2: blow('pans2', 0.5, 0.9, 4.6, 80, 24, 30, 0.8),
      triple: blow('triple', 0.7, 0.15, 4.8, 85, 18, 24, 0.7, { next: 'triple2' }),
      triple2: blow('triple2', 0.4, 0.15, 4.8, 85, 18, 24, 0.7, { next: 'triple3' }),
      triple3: blow('triple3', 0.55, 1.1, 5.0, 85, 30, 36, 1.0),
      pull: blow('pull', 1.1, 1.2, 3.6, 50, 40, 0, 1.6, { grab: true }),
    },
  },
};

export interface Fighter {
  id: number; kind: Kind;
  x: number; z: number; face: number;
  hp: number; resolve: number;
  stance: Stance;
  /** Seconds in this stance. */
  t: number;
  move: Move | null;
  /** Seconds until the next decision (foes), and since the last blow taken or guarded. */
  wait: number; calm: number;
  /** Which blow of its list comes next, and which life it is in. */
  turn: number; life: number;
  alert: boolean;
  home: { x: number; z: number; face: number };
  /** Roll direction. */
  dx: number; dz: number;
  /** Seconds it still holds its guard up (foes). */
  guarding: number;
  /** Broken by the shield only: open for one heavy cut, not yet for the last rite. */
  open: boolean;
}

export interface Hero extends Fighter {
  stamina: number;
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

export interface Wall { x0: number; z0: number; x1: number; z1: number }
export interface Grave { x: number; z: number; face: number }
export interface Drop { x: number; z: number; soil: number }

export interface Happening {
  what: 'hit' | 'guarded' | 'deflected' | 'parried' | 'dodged' | 'broken' | 'laid' | 'woke' | 'grabbed' | 'died' | 'rested' | 'healed' | 'picked' | 'closed' | 'won' | 'tired' | 'staggered';
  by: Fighter; on: Fighter; damage?: number;
}

export const GUARD_PERFECT = 0.2;
export const PARRY_FROM = 0.1, PARRY_TO = 0.3, PARRY_LENGTH = 0.75;
export const ROLL_LENGTH = 0.55, ROLL_SAFE = 0.36, ROLL_SPEED = 9;
export const COST = { cut: 16, roll: 20, parry: 14 };
export const HEAL = 45, HEAL_LENGTH = 0.95, FLASKS = 3;
export const BROKEN = 2.6, OPEN = 1.8, RIPOSTE = 75;
/** The others have no resolve to wear down: a deflect throws them off balance only now and then. */
export const OFF_BALANCE = 0.35;

export interface Land {
  walls: Wall[]; graves: Grave[];
  foes: { kind: Kind; x: number; z: number; face: number }[];
  /** z of the mist before the boss; it closes behind the hero. */
  mist: number;
}

/** The road from the graveyard to the market that never sleeps, as far as its gate. */
export const ROAD: Land = {
  walls: [
    { x0: -15, z0: -9, x1: 15, z1: -8 }, { x0: -16, z0: -9, x1: -15, z1: 112 }, { x0: 15, z0: -9, x1: 16, z1: 112 },
    { x0: -15, z0: 40, x1: -3, z1: 41 }, { x0: 3, z0: 40, x1: 15, z1: 41 },
    { x0: -15, z0: 76, x1: -3.5, z1: 77 }, { x0: 3.5, z0: 76, x1: 15, z1: 77 },
    { x0: -15, z0: 111, x1: 15, z1: 112 },
    // Stones and tombs in the way.
    { x0: -8, z0: 9, x1: -6.6, z1: 11.4 }, { x0: 6, z0: 14, x1: 8.4, z1: 15.2 }, { x0: -2, z0: 25, x1: 0.4, z1: 26.2 },
    { x0: 8, z0: 30, x1: 9.4, z1: 33 }, { x0: -11, z0: 52, x1: -8.6, z1: 53.4 }, { x0: 5, z0: 62, x1: 7.4, z1: 63.2 },
  ],
  graves: [{ x: 0, z: 0, face: 0 }, { x: 9, z: 70, face: -40 }],
  foes: [
    { kind: 'husk', x: -4, z: 17, face: 180 }, { kind: 'husk', x: 5, z: 24, face: 200 },
    { kind: 'husk', x: -2, z: 33, face: 170 }, { kind: 'husk', x: 3, z: 35, face: 190 },
    { kind: 'husk', x: -7, z: 49, face: 120 }, { kind: 'collector', x: 0, z: 58, face: 180 }, { kind: 'husk', x: 8, z: 55, face: 220 },
    { kind: 'scale', x: 0, z: 100, face: 180 },
  ],
  mist: 76,
};

export class Fight {
  hero: Hero;
  foes: Fighter[] = [];
  walls: Wall[];
  drop: Drop | null = null;
  deaths = 0;
  grave = 0;
  /** The hero stands behind the mist and the way back is shut. */
  shut = false;
  won = false;
  /** Nothing harms the hero and one cut of his fells anything: for trying things out. */
  immortal = false;
  now = 0;
  news: Happening[] = [];
  private ids = 0;

  readonly land: Land;
  private rnd: () => number;

  constructor(land: Land, rnd: () => number) {
    this.land = land; this.rnd = rnd;
    this.walls = land.walls.slice();
    const g = land.graves[0];
    this.hero = { ...this.fighter('hero', g.x, g.z + 1.2, g.face), stamina: 100, guard: -1, flasks: FLASKS, soil: 0, combo: 0, queued: '', queuedFor: 0, rest: 9 };
    this.raise();
  }

  private fighter(kind: Kind, x: number, z: number, face: number): Fighter {
    const s = SORTS[kind];
    return { id: this.ids++, kind, x, z, face, hp: s.hp, resolve: 0, stance: 'idle', t: 0, move: null, wait: 1, calm: 9, turn: 0, life: 0, alert: false, home: { x, z, face }, dx: 0, dz: 0, guarding: 0, open: false };
  }

  /** Everything that was struck down stands again: the cycle does not end. Only the small boss, once laid to rest, stays. */
  private raise(): void {
    const boss = this.foes.find((f) => f.kind === 'scale' && f.stance === 'dead');
    this.foes = this.land.foes.map((d) => (d.kind === 'scale' && boss ? boss : this.fighter(d.kind, d.x, d.z, d.face)));
  }

  /** Sit down at a grave: flasks filled, and the road fills again too. */
  rest(index: number): void {
    const h = this.hero;
    this.grave = index; h.hp = SORTS.hero.hp; h.flasks = FLASKS; h.resolve = 0; h.stamina = 100;
    this.raise(); this.shut = false;
    this.news.push({ what: 'rested', by: h, on: h });
  }

  private wake(): void {
    const h = this.hero, g = this.land.graves[this.grave];
    if (h.soil > 0) this.drop = { x: h.x, z: h.z, soil: h.soil };
    h.soil = 0; this.deaths++;
    h.x = g.x; h.z = g.z + 1.2; h.face = g.face; h.hp = SORTS.hero.hp; h.resolve = 0; h.stamina = 100;
    h.move = null; h.guard = -1; h.flasks = FLASKS; h.combo = 0; h.queued = '';
    this.begin(h, 'idle');
    this.raise(); this.shut = false;
    this.news.push({ what: 'woke', by: h, on: h });
  }

  step(dt: number, wish: Wish): void {
    this.now += dt;
    this.heroStep(dt, wish);
    for (const f of this.foes) this.foeStep(f, dt);
    this.apart();
    const h = this.hero;
    if (this.drop && h.stance !== 'dead' && dist(h, this.drop) < 1.3) { h.soil += this.drop.soil; this.drop = null; this.news.push({ what: 'picked', by: h, on: h }); }
    const boss = this.foes.find((f) => f.kind === 'scale');
    if (!boss) return;
    if (!this.shut && boss.stance !== 'dead' && h.stance !== 'dead' && h.z > this.land.mist + 2.5) { this.shut = true; this.news.push({ what: 'closed', by: h, on: boss }); }
    if (boss.stance === 'dead' && !this.won) { this.won = true; this.shut = false; this.news.push({ what: 'won', by: h, on: boss }); }
  }

  // ───────── The hero ─────────

  private heroStep(dt: number, w: Wish): void {
    const h = this.hero, moves = SORTS.hero.moves;
    h.t += dt; h.calm += dt; h.rest += dt;
    if (h.queuedFor > 0) { h.queuedFor -= dt; if (h.queuedFor <= 0) h.queued = ''; }
    if (w.cut) { h.queued = 'cut'; h.queuedFor = 0.3; }
    if (w.roll) { h.queued = 'roll'; h.queuedFor = 0.3; }
    if (w.parry) { h.queued = 'parry'; h.queuedFor = 0.2; }

    if (h.stance === 'dead') { if (h.t > 3.2) this.wake(); return; }

    const guarding = w.guard && (h.stance === 'idle' || (h.stance === 'hurt' && h.t > 0.2));
    h.guard = guarding ? (h.guard < 0 ? 0 : h.guard + dt) : -1;
    // Stamina comes back after a short breath, slower behind the guard. Resolve settles when nothing presses on it.
    if (h.rest > 0.55 && (h.stance === 'idle' || h.stance === 'hurt')) h.stamina = Math.min(100, h.stamina + (guarding ? 22 : 48) * dt);
    if (h.calm > 2.2) h.resolve = Math.max(0, h.resolve - (guarding ? 26 : 16) * dt);
    const going = Math.hypot(w.x, w.z) > 0.2;

    if (h.stance === 'idle') {
      if (h.queued === 'roll' && h.stamina > 0) {
        const a = going ? Math.atan2(w.x, w.z) : (h.face + 180) / DEG;
        h.dx = Math.sin(a); h.dz = Math.cos(a); if (going && !w.target) h.face = a * DEG;
        this.begin(h, 'roll'); this.spend(COST.roll); h.combo = 0; return;
      }
      if (h.queued === 'parry' && h.stamina > 0) { if (w.target) h.face = bearing(h, w.target); this.begin(h, 'parry'); this.spend(COST.parry); return; }
      if (h.queued === 'cut') {
        const prey = this.foes.find((f) => f.stance === 'broken' && dist(h, f) < 2.9 + SORTS[f.kind].radius);
        if (prey) { h.face = bearing(h, prey); this.swing(h, moves.rite); h.queued = ''; return; }
        if (h.stamina > 0) {
          h.face = w.target ? bearing(h, w.target) : going ? Math.atan2(w.x, w.z) * DEG : h.face;
          this.swing(h, moves[['cut1', 'cut2', 'cut3'][h.combo % 3]]); h.combo++; this.spend(COST.cut); return;
        }
      }
      if (w.heal && h.flasks > 0 && h.hp < SORTS.hero.hp) { this.begin(h, 'heal'); h.flasks--; return; }
      if (h.t > 0.9) h.combo = 0;
      const speed = SORTS.hero.speed * (guarding ? 0.45 : 1);
      this.walk(h, w.x * speed * dt, w.z * speed * dt);
      if (w.target) h.face = turn(h.face, bearing(h, w.target), 720 * dt);
      else if (going) h.face = turn(h.face, Math.atan2(w.x, w.z) * DEG, 720 * dt);
      return;
    }
    const m = h.move;
    if (h.stance === 'windup' && m) {
      this.walk(h, Math.sin(h.face / DEG) * m.lunge / m.windup * dt, Math.cos(h.face / DEG) * m.lunge / m.windup * dt);
      if (h.t >= m.windup) { this.begin(h, 'strike'); this.heroLands(m); }
    } else if (h.stance === 'strike') this.begin(h, 'recover');
    else if (h.stance === 'recover' && m) {
      // The next cut may begin a little before the last one has fully ended.
      const early = h.queued === 'cut' && m.name !== 'cut3' && m.name !== 'rite';
      if (h.t >= m.recover * (early ? 0.55 : 1)) this.begin(h, 'idle');
    } else if (h.stance === 'roll') {
      const pace = ROLL_SPEED * dt * (h.t < ROLL_SAFE ? 1 : 0.35);
      this.walk(h, h.dx * pace, h.dz * pace);
      if (h.t >= ROLL_LENGTH) this.begin(h, 'idle');
    } else if (h.stance === 'parry') { if (h.t >= PARRY_LENGTH) this.begin(h, 'idle'); }
    else if (h.stance === 'hurt') { if (h.t >= 0.4) this.begin(h, 'idle'); }
    else if (h.stance === 'broken') { if (h.t >= 1.3) { this.begin(h, 'idle'); h.resolve = 0; } }
    else if (h.stance === 'heal') {
      this.walk(h, w.x * 1.2 * dt, w.z * 1.2 * dt);
      if (h.t >= HEAL_LENGTH) { h.hp = Math.min(SORTS.hero.hp, h.hp + HEAL); this.news.push({ what: 'healed', by: h, on: h }); this.begin(h, 'idle'); }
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
      const s = SORTS[f.kind];
      f.alert = true;
      // Trying things out: whatever the cut touches lies down for good.
      if (this.immortal) { f.life = s.lives; f.hp = 0; f.move = null; f.open = false; this.begin(f, 'dead'); h.soil += s.soil; this.news.push({ what: 'laid', by: h, on: f }); continue; }
      if (m.name === 'rite') {
        if (f.stance !== 'broken') continue;
        if (f.open) {
          // The cut into an opening the shield made: heavy, but it ends nothing by itself.
          f.open = false; f.hp -= RIPOSTE; f.calm = 0;
          this.news.push({ what: 'hit', by: h, on: f, damage: RIPOSTE });
          if (f.hp <= 0) this.breakFoe(f); else { f.move = { ...s.moves[s.opens[0][0]], recover: 0.9, next: undefined }; this.begin(f, 'recover'); }
          return;
        }
        f.life++;
        this.news.push({ what: 'laid', by: h, on: f });
        if (f.life >= s.lives) { this.begin(f, 'dead'); h.soil += s.soil; }
        // It gets up once more, angrier.
        else { f.hp = s.hp; f.resolve = 0; f.turn = 0; f.move = { ...s.moves[s.opens[0][0]], recover: 1.6, next: undefined }; this.begin(f, 'recover'); }
        return;
      }
      if (f.stance === 'broken') { f.hp = Math.max(1, f.hp - m.damage); this.news.push({ what: 'hit', by: h, on: f, damage: m.damage }); continue; }
      if (f.guarding > 0 || (f.stance === 'idle' && this.rnd() < s.guard)) {
        f.guarding = 0.5; f.calm = 0;
        this.news.push({ what: 'guarded', by: f, on: h });
      } else {
        f.hp -= m.damage; f.calm = 0;
        this.news.push({ what: 'hit', by: h, on: f, damage: m.damage });
        // Light bodies flinch out of what they were doing; heavy ones go on.
        if (f.kind === 'husk') { f.move = null; this.begin(f, 'hurt'); }
      }
      if (f.hp <= 0) this.breakFoe(f);
    }
  }

  private breakFoe(f: Fighter): void {
    const s = SORTS[f.kind], h = this.hero;
    // Husks have nothing left to break: they simply lie down. The others kneel and wait for the last rite.
    if (f.kind === 'husk' && f.hp <= 0) { this.begin(f, 'dead'); h.soil += s.soil; this.news.push({ what: 'laid', by: h, on: f }); return; }
    f.hp = Math.max(1, f.hp); f.move = null; f.open = false; this.begin(f, 'broken');
    this.news.push({ what: 'broken', by: h, on: f });
  }

  // ───────── The others ─────────

  private foeStep(f: Fighter, dt: number): void {
    const h = this.hero, s = SORTS[f.kind];
    f.t += dt; f.calm += dt; f.guarding = Math.max(0, f.guarding - dt);
    if (f.stance === 'dead') return;
    if (f.calm > 2.5 && f.stance !== 'broken') f.resolve = Math.max(0, f.resolve - 12 * dt);
    const d = dist(f, h), alive = h.stance !== 'dead';
    if (!f.alert && alive && d < s.sight && (f.kind !== 'scale' || this.shut)) f.alert = true;
    if (f.alert && (!alive || (f.kind !== 'scale' && d > s.sight * 2.2))) f.alert = false;
    const ahead = (pace: number): void => this.walk(f, Math.sin(f.face / DEG) * pace, Math.cos(f.face / DEG) * pace);
    const m = f.move;

    if (f.stance === 'idle') {
      if (!f.alert) {
        if (dist(f, f.home) > 0.3) { f.face = turn(f.face, bearing(f, f.home), 300 * dt); ahead(s.speed * 0.6 * dt); }
        else f.face = turn(f.face, f.home.face, 200 * dt);
        return;
      }
      f.face = turn(f.face, bearing(f, h), 360 * dt);
      f.wait -= dt;
      const gap = d - s.radius - SORTS.hero.radius;
      if (gap > s.near * 0.75) ahead(s.speed * dt);
      if (gap < s.near && f.wait <= 0 && Math.abs(angle(bearing(f, h) - f.face)) < 30) {
        const list = s.opens[Math.min(f.life, s.opens.length - 1)];
        this.swing(f, s.moves[list[f.turn % list.length]]); f.turn += 1 + Math.floor(this.rnd() * 2);
      }
    } else if (f.stance === 'windup' && m) {
      // It follows the hero for most of the windup and commits at the end: that is what a roll can read.
      if (f.t < m.windup - 0.18) f.face = turn(f.face, bearing(f, h), 260 * dt);
      if (d - s.radius - SORTS.hero.radius > 0.6) ahead(m.lunge / m.windup * dt);
      if (f.t >= m.windup) { this.begin(f, 'strike'); this.foeLands(f, m); }
    } else if (f.stance === 'strike') this.begin(f, 'recover');
    else if (f.stance === 'recover' && m) {
      if (f.t < m.recover) return;
      if (m.next && alive) this.swing(f, s.moves[m.next]);
      else { this.begin(f, 'idle'); f.wait = s.pause[0] + this.rnd() * (s.pause[1] - s.pause[0]); }
    } else if (f.stance === 'hurt') { if (f.t >= 0.45) { this.begin(f, 'idle'); f.wait = 0.3; } }
    else if (f.stance === 'broken') {
      if (f.t >= (f.open ? OPEN : BROKEN)) { f.open = false; f.hp = Math.max(f.hp, Math.round(s.hp * 0.25)); this.begin(f, 'idle'); f.wait = 0.6; }
    } else this.begin(f, 'idle');
  }

  private foeLands(f: Fighter, m: Move): void {
    const h = this.hero;
    if (h.stance === 'dead' || !this.reaches(f, h, m)) return;
    if (h.stance === 'roll' && h.t < ROLL_SAFE) { this.news.push({ what: 'dodged', by: h, on: f }); return; }
    const facing = Math.abs(angle(bearing(h, f) - h.face)) < 75;
    if (m.grab) { this.news.push({ what: 'grabbed', by: f, on: h }); this.harm(f, m.damage, true); return; }
    // The shield: slow to raise, and it has to meet the blow. Then the attacker is open at once.
    if (h.stance === 'parry' && facing && h.t >= PARRY_FROM && h.t <= PARRY_TO) {
      f.move = null; f.open = true; this.begin(f, 'broken'); this.begin(h, 'idle');
      this.news.push({ what: 'parried', by: h, on: f });
      return;
    }
    if (h.guard >= 0 && facing) {
      h.calm = 0; f.calm = 0;
      if (h.guard <= GUARD_PERFECT) {
        // The blade turned aside in the last moment: nothing lost, and the other's resolve wears down.
        h.resolve = Math.max(0, h.resolve - 4);
        this.news.push({ what: 'deflected', by: h, on: f });
        if (this.rnd() < OFF_BALANCE) { f.move = null; f.open = true; this.begin(f, 'broken'); this.news.push({ what: 'staggered', by: h, on: f }); }
        return;
      }
      if (!this.immortal) { h.resolve += m.weight; h.stamina -= m.weight * 0.5; h.rest = 0; }
      this.news.push({ what: 'guarded', by: h, on: f });
      this.harm(f, Math.round(m.damage * 0.15), false);
      if (h.resolve >= SORTS.hero.resolve && h.hp > 0) { h.resolve = SORTS.hero.resolve; h.guard = -1; this.begin(h, 'broken'); this.news.push({ what: 'broken', by: f, on: h }); }
      return;
    }
    this.harm(f, m.damage, true);
  }

  private harm(by: Fighter, damage: number, flinch: boolean): void {
    const h = this.hero;
    if (this.immortal) return;
    h.hp -= damage; h.calm = 0;
    if (flinch) this.news.push({ what: 'hit', by, on: h, damage });
    if (h.hp <= 0) { h.hp = 0; h.move = null; h.guard = -1; this.begin(h, 'dead'); this.news.push({ what: 'died', by, on: h }); }
    else if (flinch) { h.move = null; this.begin(h, 'hurt'); }
  }

  // ───────── Shared ─────────

  private begin(f: Fighter, stance: Stance): void { f.stance = stance; f.t = 0; if (stance === 'idle') f.move = null; }
  private swing(f: Fighter, m: Move): void { f.move = m; this.begin(f, 'windup'); }

  private reaches(a: Fighter, b: Fighter, m: Move): boolean {
    const d = dist(a, b) - SORTS[b.kind].radius;
    return d <= m.reach && (d < 0.4 || Math.abs(angle(bearing(a, b) - a.face)) <= m.arc);
  }

  private walk(f: Fighter, dx: number, dz: number): void {
    const r = SORTS[f.kind].radius;
    f.x += dx; f.z += dz;
    for (const w of this.walls) push(f, r, w);
    if (this.shut) push(f, r, { x0: -4, z0: this.land.mist, x1: 4, z1: this.land.mist + 1 });
    // The small boss never leaves its yard.
    if (f.kind === 'scale') f.z = Math.max(f.z, this.land.mist + 4);
  }

  /** Bodies do not stand inside each other. */
  private apart(): void {
    const all: Fighter[] = this.foes.filter((f) => f.stance !== 'dead');
    if (this.hero.stance !== 'dead' && this.hero.stance !== 'roll') all.unshift(this.hero);
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
      const a = all[i], b = all[j], need = SORTS[a.kind].radius + SORTS[b.kind].radius, d = dist(a, b);
      if (d >= need || d < 0.0001) continue;
      const nx = (b.x - a.x) / d, nz = (b.z - a.z) / d, over = need - d;
      // The heavier one stands, the lighter one gives way.
      const share = SORTS[b.kind].radius > SORTS[a.kind].radius * 1.5 ? 1 : SORTS[a.kind].radius > SORTS[b.kind].radius * 1.5 ? 0 : 0.5;
      this.walk(a, -nx * over * share, -nz * over * share); this.walk(b, nx * over * (1 - share), nz * over * (1 - share));
    }
  }
}

function push(f: { x: number; z: number }, r: number, w: Wall): void {
  const cx = Math.max(w.x0, Math.min(f.x, w.x1)), cz = Math.max(w.z0, Math.min(f.z, w.z1));
  const dx = f.x - cx, dz = f.z - cz, d = Math.hypot(dx, dz);
  if (d >= r) return;
  if (d < 0.0001) {
    // Inside the box: out by the nearest side.
    const sides = [f.x - w.x0, w.x1 - f.x, f.z - w.z0, w.z1 - f.z], k = sides.indexOf(Math.min(...sides));
    if (k === 0) f.x = w.x0 - r; else if (k === 1) f.x = w.x1 + r; else if (k === 2) f.z = w.z0 - r; else f.z = w.z1 + r;
    return;
  }
  f.x = cx + dx / d * r; f.z = cz + dz / d * r;
}

export const DEG = 180 / Math.PI;
export const dist = (a: { x: number; z: number }, b: { x: number; z: number }): number => Math.hypot(a.x - b.x, a.z - b.z);
/** The facing that looks from a to b. */
export const bearing = (a: { x: number; z: number }, b: { x: number; z: number }): number => Math.atan2(b.x - a.x, b.z - a.z) * DEG;
/** An angle brought into -180..180. */
export const angle = (a: number): number => ((a % 360) + 540) % 360 - 180;
/** Turn from one facing towards another by at most `step` degrees. */
export function turn(from: number, to: number, step: number): number {
  const d = angle(to - from);
  return Math.abs(d) <= step ? to : from + Math.sign(d) * step;
}
