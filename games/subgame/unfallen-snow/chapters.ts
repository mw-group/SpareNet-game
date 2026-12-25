// The Unfallen Snow: how places and events are written down, and the chapters the player has come to so far.
// The chapters themselves are in content/chapters.ts, kept by the platform; store.ts fetches them one by one.
//
// An event is a list of steps, played one after another by the walking scene (walk.ts) and, without drawing,
// by check-story.mjs, which proves that the story can be walked to its end.

import type { Line } from './words';

/** Flags joined by '&'; '!' in front means the flag must not be set. '' is always true. */
export type When = string;

export type Step =
  /** Somebody says something: who (with a face if wanted, 'iori:sad'), then en, ja, zh. '' as who is the teller. */
  | [who: string, en: string, ja: string, zh: string]
  | { set: string }
  /** Something is put into the bag. */
  | { give: string; n?: number }
  | { coins: number }
  /** `calm` is set when the foe came to rest by its memory. */
  | { fight: string[]; music?: string; calm?: string; cordless?: boolean }
  | { go: string; at?: number }
  | { ask: Line[]; then: Step[][] }
  | { when: When; then: Step[]; else?: Step[] }
  | { join: string } | { part: string }
  /** Somebody walks to x; the player is 'iori'. */
  | { walk: string; to: number }
  | { face: string; left: boolean }
  | { wait: number }
  /** The picture goes dark, or comes back, within so many seconds. */
  | { dark: number } | { light: number }
  | { music: string | null }
  | { sound: string }
  /** The red thread at the wrist, large, with everything else dimmed. */
  | { thread: true }
  | { goal: Line | null }
  | { memory: string }
  | { shop: string[] }
  | { chapter: number }
  /** The last trial, which is held and not won (hold.ts). */
  | { hold: true }
  /** A word of one's own is put together (newword.ts). */
  | { newword: true }
  /** The first snow: 1 a single flake, 2 a few, 3 it snows. */
  | { snow: number }
  | { end: true };

export interface Thing {
  id: string;
  x: number;
  /** How deep it stands: 0 at the back of the walkway, 1 at the front. */
  z?: number;
  /** Picture; without one it is only a spot in the painted background. */
  pic?: string;
  tall?: number;
  /** Looks to the left. */
  left?: boolean;
  when?: When;
  verb?: 'talk' | 'look' | 'enter';
  do?: Step[];
  /** Happens by itself when the player comes this near. */
  near?: number;
  /** Foes; they walk up and down until they meet the player, and stay away once beaten. */
  foe?: string[];
  /** Cannot be passed while it is there. */
  wall?: boolean;
}
export interface Way { side: 'left' | 'right'; to: string; at: number; when?: When; no?: Step[]; /** Played instead of going there. */ do?: Step[] }
export interface Place {
  name: Line;
  /** Background picture; its width on screen is the width of the place. */
  pic: string;
  width: number;
  /** Upper and lower edge of the walkway, from the middle of the screen. */
  floor: [top: number, bottom: number];
  /** Size of the figures here. */
  scale?: number;
  music?: string;
  /** A colour laid over the background: evening, night. */
  tint?: string;
  /** What drifts through the air. */
  air?: 'dust' | 'leaves' | 'snow' | 'threads' | 'mist';
  /** It is snowing here since this holds; the event itself lets it begin with { snow }. */
  snowWhen?: When;
  /** A picture that hangs over the place while this holds, and rises out of sight afterwards. */
  over?: { pic: string; y: number; when: When };
  things: Thing[];
  ways?: Way[];
  /** Played on coming in, each once, the first whose condition holds. */
  first?: { id: string; when?: When; do: Step[] }[];
}
export interface Chapter { start: string; at: number; places: Record<string, Place>; memories: Record<string, [name: Line, note: Line]> }

/** What is known of a chapter before it is handed out: `name` is that of its first place. */
export interface Ahead { start: string; at: number; name: Line }

export const CHAPTERS: Chapter[] = [];
export const PLACES: Record<string, Place> = {};
export const MEMORIES: Record<string, [name: Line, note: Line]> = {};
export function addChapter(c: Chapter): void { CHAPTERS.push(c); Object.assign(PLACES, c.places); Object.assign(MEMORIES, c.memories); }

export function holds(when: When | undefined, has: (flag: string) => boolean): boolean {
  if (!when) return true;
  return when.split('&').every((w) => { const f = w.trim(); return f.charAt(0) === '!' ? !has(f.slice(1)) : has(f); });
}
