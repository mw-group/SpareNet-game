// The Red Pencil: what a case is made of. A case is plain data, so that more can follow without touching the scenes.

/** One text in English, Japanese and Chinese, each written by itself. */
export type T = [en: string, ja: string, zh: string];

export type Person = 'tomi' | 'genji' | 'nao' | 'ishimori' | 'minase' | 'dobashi' | 'taichi';
export type Room = 'hall' | 'hearth' | 'kitchen' | 'library' | 'upstairs' | 'yard' | 'store';

/** A thing in a room that is no clue, and what is said about it. */
export interface Idle { id: string; x: number; y: number; w: number; h: number; text: T }
/** What the title shows of a case, known before it is open. */
export interface Cover { id: string; title: T; teaser: T }

/**
 * One thing said: speaker, then the words. '' is the narrator, 'me' the player.
 * A star after a person ('genji*') shows the face of someone caught out or moved.
 */
export type Say = [who: string, en: string, ja: string, zh: string];

/** Something in the notebook. `find`: seen by oneself. `say`: a sentence somebody has said. */
export interface Card {
  id: string;
  kind: 'find' | 'say';
  who?: Person;
  name: T;
  /** The exact words that are laid side by side. */
  text: T;
  /** Findings that lie in a room: where, in pixels from the middle of the picture, and what is said on looking. */
  room?: Room;
  x?: number;
  y?: number;
  size?: number;
  /** Picture, if it is not called like the card. */
  icon?: string;
  /** Marks (ids of cards, topics, clashes) that must be there first. */
  need?: string[];
  look?: Say[];
}

/** A question one can put to somebody. */
export interface Topic {
  id: string;
  who: Person;
  need?: string[];
  ask: T;
  says: Say[];
  /** Cards that go into the notebook. */
  gives?: string[];
}

/** A false sentence and what proves it wrong. */
export interface Clash {
  id: string;
  /** The false sentence that is struck out. */
  strikes: string;
  /** Every card that cannot be true together with it. check-cases.mjs proves that this list is complete. */
  by: string[];
  talk: Say[];
  gives?: string[];
}

export interface Option {
  id: string;
  name: T;
  /** Why the page speaks against it. Missing on the right one. */
  no?: T;
}
export interface Slot { ask: T; options: Option[]; right: string }

export interface Case {
  id: string;
  title: T;
  teaser: T;
  /** Time at which the case begins, in minutes after midnight. */
  start: number;
  /** The question of the case, always to be read in the notebook. */
  question: T;
  intro: Say[];
  /** Where everybody is. */
  people: Partial<Record<Room, Person[]>>;
  /** Rooms and the marks that open them (none: open from the start). */
  rooms: Partial<Record<Room, string[]>>;
  /** Pictures that only stand there: room, name, place from the middle of the picture, width. */
  props?: [room: Room, name: string, x: number, y: number, size: number][];
  cards: Card[];
  topics: Topic[];
  clashes: Clash[];
  /** The last sentence, with {0} {1} {2} for the gaps. */
  sentence: T;
  slots: Slot[];
  /** Cards one must have seen before the last sentence can be written: nothing in it may be news to the player. */
  must: string[];
  end: Say[];
  /** From this line of the end on, a picture of its own: things in an empty room (name, place, width). */
  finale?: { from: number; room: Room; pics: [name: string, x: number, y: number, size: number][] };
}
