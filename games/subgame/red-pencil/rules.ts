// The Red Pencil: one night of work on a case, without any drawing. check-cases.mjs plays it too.
import type { Card, Case, Clash, Option, Person, Room, T, Topic } from './types';

/** What each thing costs, in minutes of the night. Looking and asking are free. */
export const COST = { wrong: 10, hint: 5, wrongEnd: 20 };
/** Up to this many minutes lost for three and for two pencils; one pencil is always earned. */
export const PENCILS = [10, 35];

export interface Saved { marks: string[]; lost: number; room: Room; hint: number }

export type Hint =
  | { kind: 'clash'; say: Card; proof: Card }
  | { kind: 'find'; room: Room; card: Card }
  | { kind: 'ask'; topic: Topic }
  | { kind: 'write' };

export class Night {
  readonly case: Case;
  marks = new Set<string>();
  lost = 0;
  room: Room;
  /** What the last hint was about, and how far it went (1 or 2). */
  private hinted = '';
  private depth = 0;
  private cards = new Map<string, Card>();

  constructor(c: Case, saved?: Saved | null) {
    this.case = c;
    for (const card of c.cards) this.cards.set(card.id, card);
    this.room = (Object.keys(c.rooms) as Room[])[0];
    if (saved) {
      this.marks = new Set(saved.marks);
      this.lost = saved.lost;
      this.room = saved.room;
    }
  }

  save(): Saved { return { marks: [...this.marks], lost: this.lost, room: this.room, hint: 0 }; }

  has(id: string): boolean { return this.marks.has(id); }
  private ready(need?: string[]): boolean { return (need ?? []).every((n) => this.marks.has(n)); }
  card(id: string): Card { return this.cards.get(id)!; }

  /** Rooms one can enter now. */
  rooms(): Room[] { return (Object.keys(this.case.rooms) as Room[]).filter((r) => this.ready(this.case.rooms[r])); }
  people(room: Room): Person[] { return this.case.people[room] ?? []; }
  /** Things that lie in a room now, noted or not. */
  things(room: Room): Card[] { return this.case.cards.filter((c) => c.room === room && this.ready(c.need)); }
  topics(who: Person): Topic[] { return this.case.topics.filter((t) => t.who === who && this.ready(t.need)); }
  /** Whether a room or a person still has something new. */
  fresh(room: Room): boolean { return this.things(room).some((c) => !this.has(c.id)) || this.people(room).some((p) => this.news(p)); }
  news(who: Person): boolean { return this.topics(who).some((t) => !this.has(t.id)); }

  /** Everything in the notebook of one kind; struck sentences go last. */
  notes(kind: 'find' | 'say'): Card[] {
    const all = [...this.marks].map((m) => this.cards.get(m)).filter((c): c is Card => !!c && c.kind === kind);
    return [...all.filter((c) => !this.struck(c.id)), ...all.filter((c) => this.struck(c.id))];
  }
  struck(card: string): boolean { return this.case.clashes.some((x) => x.strikes === card && this.has(x.id)); }

  /** Both return the cards that are new in the notebook. */
  look(card: Card): Card[] { return this.note([card.id]); }
  ask(topic: Topic): Card[] {
    this.marks.add(topic.id);
    return this.note(topic.gives ?? []);
  }
  private note(ids: string[]): Card[] {
    const fresh = ids.filter((id) => !this.marks.has(id));
    for (const id of fresh) this.marks.add(id);
    return fresh.map((id) => this.card(id));
  }

  /** The clash between two cards, whichever way round they lie. */
  clash(a: string, b: string): Clash | null {
    return this.case.clashes.find((x) => (x.strikes === a && x.by.includes(b)) || (x.strikes === b && x.by.includes(a))) ?? null;
  }
  /** Lays two cards side by side. 'same': nothing to compare, free of charge. */
  strike(a: string, b: string): Clash | 'wrong' | 'same' | 'done' {
    if (a === b || (this.card(a).kind === 'find' && this.card(b).kind === 'find')) return 'same';
    if (this.struck(a) || this.struck(b)) return 'done';
    const x = this.clash(a, b);
    if (!x) { this.lost += COST.wrong; return 'wrong'; }
    this.marks.add(x.id);
    this.note(x.gives ?? []);
    return x;
  }

  get open(): Clash[] { return this.case.clashes.filter((x) => !this.has(x.id)); }
  /** What the last sentence speaks of and the player has not seen yet. */
  get unseen(): string[] { return this.case.must.filter((id) => !this.has(id)); }
  /** Every false sentence is struck out and everything needed is known: the last sentence can be written. */
  get clean(): boolean { return this.open.length === 0 && this.unseen.length === 0; }

  /** Tries the last sentence. Returns the first choice the page speaks against, or null when it is right. */
  write(picks: string[]): Option | null {
    const bad = this.case.slots.findIndex((s, i) => s.right !== picks[i]);
    if (bad < 0) return null;
    this.lost += COST.wrongEnd;
    return this.case.slots[bad].options.find((o) => o.id === picks[bad]) ?? null;
  }

  get pencils(): number { return this.lost <= PENCILS[0] ? 3 : this.lost <= PENCILS[1] ? 2 : 1; }
  /** The clock on the wall, stopping at a quarter to seven in the morning. */
  get clock(): string {
    const m = this.case.start + this.lost, t = m % 1440;
    return `${Math.floor(t / 60)}:${String(t % 60).padStart(2, '0')}`;
  }

  /** The next useful thing. */
  next(): Hint {
    for (const x of this.open) {
      const proof = x.by.find((id) => this.has(id));
      if (this.has(x.strikes) && proof) return { kind: 'clash', say: this.card(x.strikes), proof: this.card(proof) };
    }
    if (this.clean) return { kind: 'write' };
    // The room one stands in comes first.
    const rooms = [this.room, ...this.rooms().filter((r) => r !== this.room)];
    if (!this.open.length) {
      // Only the last sentence is left: what it needs comes before everything else.
      const need = this.unseen;
      for (const r of rooms) {
        const thing = this.things(r).find((c) => need.includes(c.id));
        if (thing) return { kind: 'find', room: r, card: thing };
        for (const p of this.people(r)) {
          const t = this.topics(p).find((q) => (q.gives ?? []).some((id) => need.includes(id)));
          if (t) return { kind: 'ask', topic: t };
        }
      }
    }
    for (const topicsWithCards of [true, false]) {
      for (const r of rooms) {
        const thing = this.things(r).find((c) => !this.has(c.id));
        if (thing) return { kind: 'find', room: r, card: thing };
        for (const p of this.people(r)) {
          const t = this.topics(p).find((q) => !this.has(q.id) && (!topicsWithCards || !!q.gives));
          if (t) return { kind: 'ask', topic: t };
        }
      }
    }
    return { kind: 'write' };
  }
  /** Asks for a hint: vague at first, exact when asked again. The same hint twice costs nothing. */
  hint(): { hint: Hint; exact: boolean } {
    const hint = this.next();
    const key = hint.kind === 'clash' ? hint.say.id : hint.kind === 'find' ? hint.card.id : hint.kind === 'ask' ? hint.topic.id : 'write';
    if (key !== this.hinted) { this.hinted = key; this.depth = 0; }
    if (this.depth < 2 && hint.kind !== 'write') { this.depth++; this.lost += COST.hint; }
    return { hint: hint, exact: this.depth >= 2 };
  }
}

/** The last sentence with the chosen words in its gaps. */
export function filled(sentence: string, words: string[]): string {
  return words.reduce((s, w, i) => s.replace(`{${i}}`, w), sentence);
}

export const choice = (c: Case, slot: number, id: string): T => c.slots[slot].options.find((o) => o.id === id)!.name;
