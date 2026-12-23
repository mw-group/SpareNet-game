// Paper Duel, the rules for two people: the same cards, but the enemy is a friend with a desk of their own.
// Nothing here draws anything; the scene (versus.ts) and check-duel.mjs both use it.
//
// Two desks lie opposite each other. An animal works against the place straight across: it hits the animal that
// stands there, and what that paper cannot stop goes on to the friend's heart. Planes and confetti fly over the
// animals. Before the match both choose from the same cards, so both have the same chances.
//
// Everything follows from the seed and the moves, so two machines that apply the same moves show the same match.

import { type Beast, type Card, cardOf, CARDS, costOf, FOLDS, HAND, MAX_HAND, PLACES, strengthOf, valueOf } from './rules';

export type Seat = 0 | 1;
export const other = (s: Seat): Seat => (s === 0 ? 1 : 0);

/** The numbers check-duel.mjs has weighed. */
export const DUEL = {
  heart: 40,
  /** Cards each player chooses before the match. */
  picks: 5,
  /** Whoever begins has this many folds in the first turn. */
  firstFolds: 2,
  /** Whoever comes second starts with this much guard and with one spare sheet in the hand. */
  secondGuard: 2,
  secondSpare: false,
  /** From this turn of a player on the paper wears out: 1 heart, then 2, then 3. */
  wear: 7,
};
const START = ['crane', 'crane', 'frog', 'frog', 'dog', 'plane', 'hat', 'crease'];

export type Move =
  | { n: number; kind: 'pick'; seat: Seat; at: number; card: number }
  | { n: number; kind: 'play'; card: number; place: number }
  /** `late`: time ran out before a card was played. */
  | { n: number; kind: 'end'; late?: boolean };

export interface SideView { heart: number; guard: number; folds: number; stuck: number; held: boolean; desk: (Beast | null)[]; might: number[]; hand: Card[]; deck: number; used: number }
export type View = [SideView, SideView];

export interface Event {
  what: 'turn' | 'draw' | 'play' | 'fold' | 'act' | 'hitBeast' | 'hitHeart' | 'guard' | 'mend' | 'crease' | 'gone' | 'folds' | 'heal' | 'stick' | 'weigh' | 'skip' | 'wear' | 'won';
  /** Whose thing it happens to. */
  seat: Seat;
  place?: number;
  n?: number;
  card?: Card;
  view: View;
}

interface Side { heart: number; guard: number; folds: number; stuck: number; held: boolean; desk: (Beast | null)[]; hand: Card[]; draw: Card[]; used: Card[]; copies: Card[]; extra: number; turns: number; rnd: () => number }

/** The same numbers for the same seed, on every machine. */
export function seeded(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), s | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const beastCopy = (b: Beast | null): Beast | null => (b ? { card: b.card, str: b.str, max: b.max, creases: b.creases } : null);

function shuffled<T>(list: T[], rnd: () => number): T[] {
  const out = [...list];
  for (let i = out.length - 1; i > 0; i--) { const k = Math.floor(rnd() * (i + 1)), t = out[i]; out[i] = out[k]; out[k] = t; }
  return out;
}

export class Duel {
  /** The cards on offer before the match: the same three for both, round after round. */
  offers: Card[][] = [];
  picked: [number[], number[]] = [[], []];
  phase: 'pick' | 'play' | 'over' = 'pick';
  now: Seat;
  winner: Seat | null = null;
  /** Moves made since the cards were chosen. A move with another number is late and does not count. */
  count = 0;
  side: [Side, Side];
  record = true;
  private log: Event[] = [];

  constructor(seed: number, first: Seat) {
    this.now = first;
    const rnd = seeded(seed);
    for (let i = 0; i < DUEL.picks; i++) {
      const three: Card[] = [];
      while (three.length < 3) {
        const pool = CARDS.filter((c) => c.rare === (i === DUEL.picks - 1 ? 2 : 1) && !three.some((o) => o.id === c.id));
        three.push({ id: pool[Math.floor(rnd() * pool.length)].id, up: false });
      }
      this.offers.push(three);
    }
    const make = (n: number): Side => ({ heart: DUEL.heart, guard: 0, folds: 0, stuck: 0, held: false, desk: [null, null, null], hand: [], draw: [], used: [], copies: [], extra: 0, turns: 0, rnd: seeded(seed + 7919 * n) });
    this.side = [make(1), make(2)];
  }

  /** A copy to try things on. */
  copy(): Duel {
    const d = Object.create(Duel.prototype) as Duel;
    Object.assign(d, this);
    d.record = false; d.log = [];
    d.side = this.side.map((s) => ({ ...s, desk: s.desk.map(beastCopy), hand: [...s.hand], draw: [...s.draw], used: [...s.used] })) as [Side, Side];
    return d;
  }

  view(): View {
    return this.side.map((s, i) => ({ heart: s.heart, guard: s.guard, folds: s.folds, stuck: s.stuck, held: s.held, desk: s.desk.map(beastCopy), might: s.desk.map((_, p) => this.might(i as Seat, p)), hand: [...s.hand], deck: s.draw.length, used: s.used.length })) as View;
  }
  private note(what: Event['what'], seat: Seat, more: { place?: number; n?: number; card?: Card } = {}): void { if (this.record) this.log.push({ what: what, seat: seat, ...more, view: this.view() }); }

  /** Does the move and tells what happened; null when it may not be done (any more). */
  apply(m: Move): Event[] | null {
    if (m.kind === 'pick') {
      const mine = this.picked[m.seat];
      if (this.phase !== 'pick' || m.at !== mine.length || !this.offers[m.at]?.[m.card]) return null;
      mine.push(m.card);
      if (this.picked.every((p) => p.length === DUEL.picks)) this.begin();
      return this.flush();
    }
    if (this.phase !== 'play' || m.n !== this.count) return null;
    if (m.kind === 'play' && !this.canPlay(m.card, m.place)) return null;
    this.count++;
    if (m.kind === 'play') this.play(m.card, m.place); else this.end();
    return this.flush();
  }
  private flush(): Event[] { const out = this.log; this.log = []; return out; }

  /** One player is gone: the other one has won. */
  give(seat: Seat): void { if (this.phase === 'over') return; this.phase = 'over'; this.winner = other(seat); }

  private begin(): void {
    this.phase = 'play';
    this.side.forEach((s, i) => {
      const own = this.picked[i].map((c, k) => this.offers[k][c]);
      s.draw = shuffled([...START.map((id) => ({ id: id, up: false })), ...own.map((c) => ({ ...c }))], s.rnd);
    });
    const second = this.side[other(this.now)];
    second.guard = DUEL.secondGuard;
    if (DUEL.secondSpare) second.hand.push({ id: 'spare', up: false });
    this.startTurn();
  }

  private startTurn(): void {
    const me = this.now, s = this.side[me];
    s.turns++;
    if (s.turns > 1) s.guard = 0;
    s.folds = s.turns === 1 && this.side[other(me)].turns === 0 ? DUEL.firstFolds : FOLDS;
    this.note('turn', me, { n: s.turns });
    const worn = s.turns - DUEL.wear + 1;
    if (worn > 0) {
      s.heart = Math.max(0, s.heart - worn);
      this.note('wear', me, { n: worn });
      if (!s.heart) { this.win(other(me)); return; }
    }
    const more = s.extra; s.extra = 0;
    // The spare sheet of the second player comes on top of the five cards.
    this.take(me, HAND - s.hand.length + more + (s.turns === 1 && s.hand.length ? 1 : 0));
  }

  private take(seat: Seat, count: number): void {
    const s = this.side[seat];
    for (let i = 0; i < count && s.hand.length < MAX_HAND; i++) {
      if (!s.draw.length) { if (!s.used.length) return; s.draw = shuffled(s.used, s.rnd); s.used = []; }
      const c = s.draw.pop()!;
      s.hand.push(c);
      this.note('draw', seat, { card: c });
    }
  }

  canPlay(index: number, place = -1): boolean {
    const s = this.side[this.now], c = s.hand[index];
    if (!c || this.phase !== 'play' || costOf(c) > s.folds) return false;
    const need = cardOf(c.id).need;
    if (need === 'none') return true;
    if (!(place >= 0 && place < PLACES)) return false;
    if (need === 'place') return true;
    return !!s.desk[place] && (c.id !== 'carbon' || s.desk.some((b) => !b));
  }

  private play(index: number, place: number): void {
    const me = this.now, s = this.side[me], c = s.hand.splice(index, 1)[0], def = cardOf(c.id);
    s.folds -= costOf(c);
    this.note('play', me, { card: c, place: def.need === 'none' ? -1 : place });
    if (!def.animal) { this.trick(c, place); if (!def.once) s.used.push(c); return; }
    const old = s.desk[place];
    if (old && s.copies.indexOf(old.card) < 0) s.used.push(old.card);
    s.desk[place] = { card: c, str: strengthOf(c), max: strengthOf(c), creases: old ? old.creases + 1 : 0 };
    this.note('fold', me, { place: place, n: old ? 1 : 0 });
    if (c.id === 'butterfly') this.take(me, 1);
  }

  private trick(c: Card, place: number): void {
    const me = this.now, foe = other(me), s = this.side[me], v = valueOf(c), b = place >= 0 ? s.desk[place] : null;
    switch (c.id) {
      case 'plane': this.hitHeart(foe, v); break;
      case 'confetti': for (let i = 0; i < 4; i++) this.hitHeart(foe, v); break;
      case 'hat': this.cover(me, v); break;
      case 'crease': if (b) { b.creases += v; this.note('crease', me, { place: place, n: v }); } break;
      case 'tape': if (b) { b.str += v; b.max = Math.max(b.max, b.str); this.note('mend', me, { place: place, n: v }); this.take(me, 1); } break;
      case 'glue': this.side[foe].stuck += v; this.note('stick', foe, { n: v }); this.cover(me, 3); break;
      case 'unfold': if (b) { const n = b.str * v; this.lose(me, place); this.strike(me, place, n); } break;
      case 'letter': this.take(me, v); break;
      case 'press': for (let i = 0; i < v; i++) this.act(me, place); break;
      case 'carbon': if (b) {
        const free = s.desk.findIndex((x) => !x), card = { id: b.card.id, up: b.card.up };
        s.desk[free] = { card: card, str: b.str, max: b.max, creases: b.creases + v };
        s.copies = [...s.copies, card];
        this.note('fold', me, { place: free, n: 0 });
      } break;
      case 'parade': for (let i = 0; i < PLACES; i++) this.act(me, i); break;
      case 'spare': s.folds += v; this.note('folds', me, { n: v }); break;
      case 'gold': { const got = Math.min(DUEL.heart, s.heart + v) - s.heart; s.heart += got; this.note('heal', me, { n: got }); break; }
      case 'weight': this.side[foe].held = true; this.note('weigh', foe); break;
      default: break;
    }
  }

  private cover(seat: Seat, n: number): void { this.side[seat].guard += n; this.note('guard', seat, { n: n }); }

  private hitHeart(seat: Seat, n: number, place = -1): void {
    if (this.phase === 'over' || n <= 0) return;
    const s = this.side[seat], through = Math.max(0, n - s.guard);
    s.guard = Math.max(0, s.guard - n);
    s.heart = Math.max(0, s.heart - through);
    this.note('hitHeart', seat, { place: place, n: through });
    if (!s.heart) this.win(other(seat));
  }
  private win(seat: Seat): void { this.phase = 'over'; this.winner = seat; this.note('won', seat); }

  /** The number an animal works with now. */
  might(seat: Seat, place: number): number {
    const desk = this.side[seat].desk, b = desk[place];
    if (!b) return 0;
    let n = valueOf(b.card) + b.creases * (b.card.id === 'dragon' ? 2 : 1);
    if (b.card.id === 'fox' && desk.filter((x) => x).length === 1) n += 4;
    if (b.card.id !== 'peacock') for (const d of [-1, 1]) { const o = desk[place + d]; if (o && o.card.id === 'peacock') n += valueOf(o.card) + o.creases; }
    return n;
  }

  /** A blow straight across. */
  private strike(from: Seat, place: number, n: number): void {
    if (this.phase === 'over' || n <= 0) return;
    const foe = other(from), b = this.side[foe].desk[place];
    if (!b) { this.hitHeart(foe, n, place); return; }
    const hurt = Math.min(b.str, n);
    b.str -= hurt;
    this.note('hitBeast', foe, { place: place, n: n });
    const sting = b.card.id === 'hedgehog' ? this.might(foe, place) : 0;
    if (b.str <= 0) this.lose(foe, place);
    if (sting) this.hitHeart(from, sting, place);
    if (n > hurt) this.hitHeart(foe, n - hurt, place);
  }
  private lose(seat: Seat, place: number): void {
    const s = this.side[seat], b = s.desk[place];
    if (!b) return;
    if (s.copies.indexOf(b.card) < 0) s.used.push(b.card);
    s.desk[place] = null;
    this.note('gone', seat, { place: place });
  }

  private act(seat: Seat, place: number): void {
    const s = this.side[seat], b = s.desk[place];
    if (!b || this.phase === 'over' || b.card.id === 'hedgehog') return;
    const n = this.might(seat, place), hit = Math.max(0, n - s.stuck);
    this.note('act', seat, { place: place, n: n });
    switch (b.card.id) {
      case 'frog': case 'turtle': this.cover(seat, n); break;
      case 'penguin':
        s.desk.forEach((x, i) => { if (x && x.str < x.max) { x.str = Math.min(x.max, x.str + n); this.note('mend', seat, { place: i, n: n }); } });
        this.cover(seat, n);
        break;
      case 'rabbit': this.strike(seat, place, hit); this.strike(seat, place, hit); break;
      case 'owl': this.strike(seat, place, hit); s.extra++; break;
      case 'snail': this.strike(seat, place, hit); b.creases++; this.note('crease', seat, { place: place, n: 1 }); break;
      default: this.strike(seat, place, hit);
    }
  }

  /** The animals of the player work, then it is the friend's turn. */
  private end(): void {
    const me = this.now, s = this.side[me];
    if (s.held && s.desk.some((b) => b)) this.note('skip', me); else for (let i = 0; i < PLACES; i++) this.act(me, i);
    s.held = false; s.stuck = 0; s.folds = 0;
    if (this.phase === 'over') return;
    this.now = other(me);
    this.startTurn();
  }
}
