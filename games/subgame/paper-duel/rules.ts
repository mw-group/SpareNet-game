// Paper Duel, the rules: cards, enemies, one battle and one run. Nothing here draws anything;
// the scenes and check-runs.mjs both use it.
//
// Every action of a battle returns the list of things that happened, each with a picture of the
// table right after it, so the scene can show them one by one.

export type Need = 'place' | 'animal' | 'none';

export interface CardDef {
  id: string;
  animal: boolean;
  cost: number;
  /** Strength of an animal, plain and improved. */
  str?: [number, number];
  /** The card's main number, plain and improved. */
  v: [number, number];
  /** What the player must point at. */
  need: Need;
  /** Leaves the deck for the rest of the battle once played. */
  once?: boolean;
  /** 0 starter, 1 common, 2 rare, 3 never offered. */
  rare: 0 | 1 | 2 | 3;
}

const animal = (id: string, cost: number, str: [number, number], v: [number, number], rare: 0 | 1 | 2): CardDef => ({ id: id, animal: true, cost: cost, str: str, v: v, need: 'place', rare: rare });
const trick = (id: string, cost: number, v: [number, number], need: Need, rare: 0 | 1 | 2 | 3, once = false): CardDef => ({ id: id, animal: false, cost: cost, v: v, need: need, rare: rare, once: once });

export const CARDS: CardDef[] = [
  animal('crane', 1, [4, 6], [3, 4], 0),
  animal('frog', 1, [5, 7], [3, 4], 0),
  animal('dog', 1, [9, 12], [1, 2], 1),
  animal('fish', 0, [2, 3], [2, 3], 1),
  animal('butterfly', 1, [2, 4], [2, 3], 1),
  animal('fox', 1, [3, 5], [2, 3], 1),
  animal('rabbit', 1, [3, 5], [1, 2], 1),
  animal('snail', 1, [5, 7], [1, 2], 1),
  animal('wasp', 1, [1, 2], [6, 8], 1),
  animal('hedgehog', 1, [6, 8], [4, 6], 1),
  animal('swan', 2, [7, 9], [5, 7], 1),
  animal('turtle', 2, [12, 15], [5, 7], 1),
  animal('penguin', 2, [6, 8], [2, 3], 2),
  animal('owl', 2, [4, 6], [2, 4], 2),
  animal('peacock', 2, [5, 7], [2, 3], 2),
  animal('whale', 3, [14, 18], [8, 11], 2),
  animal('dragon', 3, [10, 13], [5, 7], 2),
  trick('plane', 1, [5, 8], 'none', 0),
  trick('hat', 1, [6, 9], 'none', 0),
  trick('crease', 0, [1, 2], 'animal', 0),
  trick('tape', 1, [5, 8], 'animal', 1),
  trick('glue', 1, [3, 5], 'none', 1),
  trick('confetti', 1, [2, 3], 'none', 1),
  trick('unfold', 0, [1, 2], 'animal', 1),
  trick('letter', 1, [2, 3], 'none', 1),
  trick('press', 1, [1, 2], 'animal', 1),
  trick('carbon', 2, [0, 1], 'animal', 2),
  trick('parade', 2, [1, 1], 'none', 2),
  trick('spare', 0, [2, 3], 'none', 1, true),
  trick('gold', 1, [6, 9], 'none', 1, true),
  trick('weight', 2, [1, 1], 'none', 2, true),
  trick('soggy', 1, [0, 0], 'none', 3, true),
];

const BY_ID: Record<string, CardDef> = {};
for (const c of CARDS) BY_ID[c.id] = c;
export const cardOf = (id: string): CardDef => BY_ID[id];

/** A card in a deck. */
export interface Card { id: string; up: boolean }
export const costOf = (c: Card): number => {
  // Two cards get cheaper instead of stronger.
  if (c.up && (c.id === 'parade' || c.id === 'weight')) return cardOf(c.id).cost - 1;
  return cardOf(c.id).cost;
};
export const valueOf = (c: Card): number => cardOf(c.id).v[c.up ? 1 : 0];
export const strengthOf = (c: Card): number => cardOf(c.id).str?.[c.up ? 1 : 0] ?? 0;

export const PLACES = 3;
export const FOLDS = 3;
export const HAND = 5;
export const MAX_HAND = 8;
export const HEART = 40;

// ───────── Enemies ─────────

/** What an enemy means to do. Its aim is chosen when the plan is made, so the player sees it. */
export interface Move {
  kind: 'hit' | 'cut' | 'blow' | 'grow' | 'soak' | 'shield' | 'rest';
  /** Places aimed at. */
  at: number[];
  n: number;
  /** Heals itself by the damage it did to paper. */
  eats?: boolean;
  /** Also puts this many soggy sheets into the pile. */
  soak?: number;
}

interface Plan { kind: Move['kind']; aim?: number; n: number; eats?: boolean; soak?: number }
export interface EnemyDef { id: string; tier: 1 | 2 | 3 | 4; hp: number; plans: Plan[] }

export const ENEMIES: EnemyDef[] = [
  { id: 'drizzle', tier: 1, hp: 32, plans: [{ kind: 'hit', aim: 3, n: 4 }, { kind: 'hit', aim: 1, n: 9 }, { kind: 'soak', n: 1 }] },
  { id: 'candle', tier: 1, hp: 30, plans: [{ kind: 'hit', aim: 1, n: 9 }, { kind: 'grow', n: 2 }, { kind: 'hit', aim: 2, n: 6 }] },
  { id: 'ink', tier: 1, hp: 34, plans: [{ kind: 'hit', aim: 2, n: 5 }, { kind: 'shield', n: 7 }, { kind: 'hit', aim: 2, n: 7 }] },
  { id: 'scissors', tier: 2, hp: 60, plans: [{ kind: 'cut', aim: 1, n: 5 }, { kind: 'hit', aim: 2, n: 8 }, { kind: 'hit', aim: 1, n: 14 }] },
  { id: 'wind', tier: 2, hp: 56, plans: [{ kind: 'hit', aim: 3, n: 6 }, { kind: 'blow', aim: 1, n: 0 }, { kind: 'hit', aim: 2, n: 9 }] },
  { id: 'bookworm', tier: 2, hp: 60, plans: [{ kind: 'hit', aim: 1, n: 12, eats: true }, { kind: 'grow', n: 2 }, { kind: 'hit', aim: 2, n: 8, eats: true }] },
  { id: 'cat', tier: 3, hp: 80, plans: [{ kind: 'hit', aim: 2, n: 8 }, { kind: 'hit', aim: 1, n: 17 }, { kind: 'shield', n: 10 }] },
  { id: 'kettle', tier: 3, hp: 76, plans: [{ kind: 'hit', aim: 3, n: 6, soak: 1 }, { kind: 'grow', n: 2 }, { kind: 'hit', aim: 1, n: 14 }] },
  { id: 'shredder', tier: 4, hp: 125, plans: [{ kind: 'hit', aim: 2, n: 9 }, { kind: 'cut', aim: 2, n: 4 }, { kind: 'hit', aim: 3, n: 7 }, { kind: 'shield', n: 14 }, { kind: 'grow', n: 3 }, { kind: 'rest', n: 0 }] },
];
export const enemyOf = (id: string): EnemyDef => ENEMIES.filter((e) => e.id === id)[0];

// ───────── One battle ─────────

export interface Beast { card: Card; str: number; max: number; creases: number }

export interface Table {
  heart: number; guard: number; folds: number;
  foe: number; foeMax: number; armour: number; power: number; stuck: number;
  desk: (Beast | null)[];
  /** What each animal would act with now. */
  might: number[];
  hand: Card[]; deck: number; used: number;
  plan: Move | null;
}

export interface Happening {
  what: 'play' | 'fold' | 'act' | 'hitFoe' | 'block' | 'guard' | 'mend' | 'crease' | 'gone' | 'draw' | 'folds' | 'heal' | 'stick'
    | 'foeTurn' | 'hitBeast' | 'hitHeart' | 'cut' | 'blow' | 'grow' | 'soak' | 'shield' | 'foeHeal' | 'skip' | 'turn' | 'won' | 'lost';
  place?: number;
  n?: number;
  card?: Card;
  table: Table;
}

const beastCopy = (b: Beast | null): Beast | null => (b ? { card: b.card, str: b.str, max: b.max, creases: b.creases } : null);

export class Battle {
  heart: number;
  guard = 0;
  folds = FOLDS;
  foe: number;
  foeMax: number;
  armour = 0;
  power = 0;
  /** Damage taken off every blow of the enemy's next action. */
  stuck = 0;
  held = false;
  desk: (Beast | null)[] = [null, null, null];
  hand: Card[] = [];
  draw: Card[] = [];
  used: Card[] = [];
  plan: Move | null = null;
  turn = 0;
  over: '' | 'won' | 'lost' = '';
  enemy: EnemyDef;
  rnd: () => number;
  /** Set to false to play without a record, which is faster. */
  record = true;
  private log: Happening[] = [];
  private step = 0;

  constructor(deck: Card[], enemy: EnemyDef, heart: number, level: number, rnd: () => number) {
    this.enemy = enemy;
    this.rnd = rnd;
    this.heart = heart;
    this.foe = this.foeMax = Math.round(enemy.hp * (1 + 0.05 * (level - 1)));
    // From level 3 the later enemies hit harder, from level 4 all of them.
    this.power = level >= 4 || (level === 3 && enemy.tier >= 3) ? 1 : 0;
    this.draw = this.shuffled(deck);
  }

  private shuffled<T>(list: T[]): T[] {
    const out = [...list];
    for (let i = out.length - 1; i > 0; i--) {
      const k = Math.floor(this.rnd() * (i + 1));
      const t = out[i]; out[i] = out[k]; out[k] = t;
    }
    return out;
  }

  /** A copy to try things on. */
  copy(rnd: () => number): Battle {
    const b = Object.create(Battle.prototype) as Battle;
    Object.assign(b, this);
    b.rnd = rnd;
    b.record = false;
    b.desk = this.desk.map(beastCopy);
    b.hand = [...this.hand];
    b.draw = [...this.draw];
    b.used = [...this.used];
    b.log = [];
    return b;
  }

  table(): Table {
    return {
      heart: this.heart, guard: this.guard, folds: this.folds, foe: this.foe, foeMax: this.foeMax, armour: this.armour, power: this.power, stuck: this.stuck,
      desk: this.desk.map(beastCopy), might: this.desk.map((_, i) => this.might(i)), hand: [...this.hand], deck: this.draw.length, used: this.used.length, plan: this.plan,
    };
  }

  private note(what: Happening['what'], more: { place?: number; n?: number; card?: Card } = {}): void {
    if (this.record) this.log.push({ what: what, ...more, table: this.table() });
  }

  private flush(): Happening[] {
    const out = this.log;
    this.log = [];
    return out;
  }

  /** Start the battle. */
  begin(): Happening[] {
    this.startTurn();
    return this.flush();
  }

  private startTurn(): void {
    this.turn++;
    this.guard = 0;
    this.folds = FOLDS;
    this.makePlan();
    this.note('turn', { n: this.turn });
    this.take(HAND - this.hand.length);
  }

  private makePlan(): void {
    const p = this.enemy.plans[this.step % this.enemy.plans.length];
    this.step++;
    const all = this.shuffled([0, 1, 2]);
    this.plan = { kind: p.kind, at: all.slice(0, p.aim ?? 0).sort(), n: p.n, eats: p.eats, soak: p.soak };
  }

  private take(count: number): void {
    for (let i = 0; i < count && this.hand.length < MAX_HAND; i++) {
      if (!this.draw.length) {
        if (!this.used.length) return;
        this.draw = this.shuffled(this.used);
        this.used = [];
      }
      const c = this.draw.pop()!;
      this.hand.push(c);
      this.note('draw', { card: c });
    }
  }

  canPlay(index: number, place = -1): boolean {
    const c = this.hand[index];
    if (!c || this.over || costOf(c) > this.folds) return false;
    const need = cardOf(c.id).need;
    if (need === 'none') return true;
    if (place < 0) return need === 'place' || this.desk.some((b) => b);
    if (need === 'place') return place < PLACES;
    if (!this.desk[place]) return false;
    return c.id !== 'carbon' || this.desk.some((b) => !b);
  }

  play(index: number, place = -1): Happening[] {
    if (!this.canPlay(index, place)) return [];
    const c = this.hand.splice(index, 1)[0];
    const def = cardOf(c.id);
    this.folds -= costOf(c);
    this.note('play', { card: c, place: place });
    if (def.animal) this.settleOn(c, place);
    else {
      this.trick(c, place);
      if (!def.once) this.used.push(c);
    }
    return this.flush();
  }

  /** Put an animal on a place. Folding over another animal keeps its creases and adds one. */
  private settleOn(c: Card, place: number): void {
    const old = this.desk[place];
    if (old) this.used.push(old.card);
    const str = strengthOf(c);
    this.desk[place] = { card: c, str: str, max: str, creases: old ? old.creases + 1 : 0 };
    this.note('fold', { place: place, n: old ? 1 : 0 });
    if (c.id === 'butterfly') this.take(1);
  }

  private trick(c: Card, place: number): void {
    const v = valueOf(c);
    const b = place >= 0 ? this.desk[place] : null;
    switch (c.id) {
      case 'plane': this.hitFoe(v); break;
      case 'hat': this.addGuard(v); break;
      case 'crease': if (b) { b.creases += v; this.note('crease', { place: place, n: v }); } break;
      case 'tape': if (b) { b.str += v; b.max = Math.max(b.max, b.str); this.note('mend', { place: place, n: v }); this.take(1); } break;
      case 'glue': this.stuck += v; this.note('stick', { n: v }); this.addGuard(3); break;
      case 'confetti': for (let i = 0; i < 4; i++) this.hitFoe(v); break;
      case 'unfold': if (b) {
        const n = b.str * v;
        this.used.push(b.card);
        this.desk[place] = null;
        this.note('gone', { place: place });
        this.hitFoe(n);
      } break;
      case 'letter': this.take(v); break;
      case 'press': for (let i = 0; i < v; i++) this.act(place); break;
      case 'carbon': if (b) {
        const free = this.desk.findIndex((x) => !x);
        // The copy is only a copy: its sheet does not return to the deck.
        this.desk[free] = { card: { id: b.card.id, up: b.card.up }, str: b.str, max: b.max, creases: b.creases + v };
        this.copies.push(this.desk[free]!.card);
        this.note('fold', { place: free, n: 0 });
      } break;
      case 'parade': for (let i = 0; i < PLACES; i++) this.act(i); break;
      case 'spare': this.folds += v; this.note('folds', { n: v }); break;
      case 'gold': this.heal(v); break;
      case 'weight': this.held = true; this.note('stick', { n: 0 }); break;
      default: break;
    }
  }

  private copies: Card[] = [];

  private heal(n: number): void {
    const got = Math.min(HEART, this.heart + n) - this.heart;
    this.heart += got;
    this.note('heal', { n: got });
  }

  private addGuard(n: number): void {
    this.guard += n;
    this.note('guard', { n: n });
  }

  private hitFoe(n: number): void {
    if (this.over || n <= 0) return;
    const stopped = Math.min(this.armour, n);
    this.armour -= stopped;
    this.foe = Math.max(0, this.foe - (n - stopped));
    this.note(stopped === n ? 'block' : 'hitFoe', { n: n - stopped || n });
    if (this.foe === 0) { this.over = 'won'; this.note('won'); }
  }

  /** The number an animal acts with now. */
  might(place: number): number {
    const b = this.desk[place];
    if (!b) return 0;
    let n = valueOf(b.card) + b.creases * (b.card.id === 'dragon' ? 2 : 1);
    if (b.card.id === 'fox' && this.desk.filter((x) => x).length === 1) n += 4;
    if (b.card.id !== 'peacock') for (const d of [-1, 1]) { const o = this.desk[place + d]; if (o && o.card.id === 'peacock') n += valueOf(o.card) + o.creases; }
    return n;
  }

  /** One animal does its work. */
  private act(place: number): void {
    const b = this.desk[place];
    if (!b || this.over) return;
    const n = this.might(place);
    this.note('act', { place: place, n: n });
    switch (b.card.id) {
      case 'frog': case 'turtle': this.addGuard(n); break;
      case 'rabbit': this.hitFoe(n); this.hitFoe(n); break;
      case 'hedgehog': break;
      case 'peacock': this.hitFoe(n); break;
      case 'penguin':
        this.desk.forEach((x, i) => { if (x && x.str < x.max) { x.str = Math.min(x.max, x.str + n); this.note('mend', { place: i, n: n }); } });
        this.addGuard(n);
        break;
      case 'owl': this.hitFoe(n); this.extra++; break;
      case 'snail': this.hitFoe(n); b.creases++; this.note('crease', { place: place, n: 1 }); break;
      default: this.hitFoe(n);
    }
  }

  /** Cards the owls bring next turn. */
  private extra = 0;

  /** End the player's turn: the animals act, the enemy acts, a new turn begins. */
  end(): Happening[] {
    if (this.over) return [];
    for (let i = 0; i < PLACES; i++) this.act(i);
    if (!this.over) this.foeActs();
    if (!this.over) {
      const more = this.extra;
      this.extra = 0;
      this.startTurn();
      this.take(more);
    }
    return this.flush();
  }

  /** A second chance after losing: some heart back and a new turn. */
  revive(heart: number): Happening[] {
    this.over = '';
    this.heart = heart;
    this.note('heal', { n: heart });
    this.startTurn();
    return this.flush();
  }

  private lose(place: number): void {
    const b = this.desk[place];
    if (!b) return;
    if (this.copies.indexOf(b.card) < 0) this.used.push(b.card);
    this.desk[place] = null;
    this.note('gone', { place: place });
  }

  /** Returns true when the player has lost. */
  private hitHeart(n: number, place: number): boolean {
    const through = Math.max(0, n - this.guard);
    this.guard = Math.max(0, this.guard - n);
    this.heart = Math.max(0, this.heart - through);
    this.note('hitHeart', { place: place, n: through });
    if (this.heart === 0) { this.over = 'lost'; this.note('lost'); }
    return this.heart === 0;
  }

  private foeActs(): void {
    const p = this.plan!;
    this.armour = 0;
    if (this.held) {
      this.held = false;
      this.note('skip');
      this.stuck = 0;
      return;
    }
    this.note('foeTurn');
    if (p.kind === 'hit' || p.kind === 'cut') {
      const n = Math.max(0, p.n + this.power - this.stuck);
      let eaten = 0;
      for (const place of p.at) {
        const b = this.desk[place];
        if (!b) {
          if (this.hitHeart(n, place)) return;
          continue;
        }
        if (p.kind === 'cut') {
          b.creases = 0;
          b.str = Math.floor(b.str / 2);
          this.note('cut', { place: place });
        }
        const hurt = Math.min(b.str, n);
        eaten += hurt;
        b.str -= hurt;
        this.note('hitBeast', { place: place, n: n });
        if (b.card.id === 'hedgehog') { this.hitFoe(this.might(place)); if (this.over) return; }
        if (b.str <= 0) this.lose(place);
        // What the paper cannot stop goes through to the player.
        if (n > hurt && this.hitHeart(n - hurt, place)) return;
      }
      if (p.eats && eaten) { this.foe = Math.min(this.foeMax, this.foe + eaten); this.note('foeHeal', { n: eaten }); }
    }
    if (p.kind === 'blow') for (const place of p.at) {
      const b = this.desk[place];
      if (!b) continue;
      this.desk[place] = null;
      if (this.copies.indexOf(b.card) < 0) { if (this.hand.length < MAX_HAND) this.hand.push(b.card); else this.used.push(b.card); }
      this.note('blow', { place: place, card: b.card });
    }
    if (p.kind === 'grow') { this.power += p.n; this.note('grow', { n: p.n }); }
    if (p.kind === 'shield') { this.armour += p.n + this.power * 2; this.note('shield', { n: p.n + this.power * 2 }); }
    const wet = p.kind === 'soak' ? p.n : p.soak ?? 0;
    for (let i = 0; i < wet; i++) { this.used.push({ id: 'soggy', up: false }); this.note('soak', { n: 1 }); }
    this.stuck = 0;
  }
}

// ───────── One run ─────────

/** Stops of a run. A desk stop lets the player rest, improve or throw away a card. */
export type Stop = 'fight' | 'desk';
export const ROAD: { stop: Stop; tier: 1 | 2 | 3 | 4 }[] = [
  { stop: 'fight', tier: 1 }, { stop: 'fight', tier: 1 }, { stop: 'desk', tier: 1 },
  { stop: 'fight', tier: 2 }, { stop: 'fight', tier: 2 }, { stop: 'desk', tier: 2 },
  { stop: 'fight', tier: 3 }, { stop: 'fight', tier: 3 }, { stop: 'desk', tier: 3 },
  { stop: 'fight', tier: 4 },
];
export const LEVELS = 5;
export const REST = 16;
/** Heart regained after every won battle. */
export const BREATH = 5;

export interface Run {
  level: number;
  at: number;
  heart: number;
  deck: Card[];
  enemies: string[];
  /** Cards on offer after the last battle, kept so that closing the page does not deal new ones. */
  offer: Card[] | null;
  score: number;
}

const START = ['crane', 'crane', 'crane', 'frog', 'frog', 'plane', 'plane', 'hat', 'hat', 'crease'];

export function newRun(level: number, rnd: () => number): Run {
  const seen: string[] = [];
  const enemies = ROAD.map((r) => {
    if (r.stop !== 'fight') return '';
    const pool = ENEMIES.filter((e) => e.tier === r.tier && seen.indexOf(e.id) < 0);
    const e = pool[Math.floor(rnd() * pool.length)].id;
    seen.push(e);
    return e;
  });
  return { level: level, at: 0, heart: HEART, deck: START.map((id) => ({ id: id, up: false })), enemies: enemies, offer: null, score: 0 };
}

/** Three different cards to choose from; later fights show rarer and sometimes improved ones. */
export function offer(run: Run, rnd: () => number): Card[] {
  const out: Card[] = [];
  while (out.length < 3) {
    const rare = rnd() < 0.18 + run.at * 0.03 ? 2 : 1;
    const pool = CARDS.filter((c) => c.rare === rare && !out.some((o) => o.id === c.id));
    out.push({ id: pool[Math.floor(rnd() * pool.length)].id, up: rnd() < run.at * 0.04 });
  }
  return out;
}

/** Score of a won battle: quicker and healthier is better. */
export function fightScore(b: Battle, level: number): number {
  return Math.round((b.foeMax * 2 + b.heart * 3 + Math.max(0, 12 - b.turn) * 10) * (1 + 0.25 * (level - 1)));
}
