// Small Weather: which morning scene comes up. The scenes themselves are in content/events.ts, kept by the platform.
import { BIG, CHILD, type Effect, type Life } from './rules';
import type { Line } from './words';

export type Who = '' | 'quill' | 'tam' | 'rook' | 'low' | 'soot' | 'cloud';
export type Mood = 'plain' | 'glad' | 'joy' | 'sleep' | 'cross' | 'sad' | 'oh' | 'unsure';
export interface Choice { label: Line; then: Line; gives: Effect; mood: Mood; keep?: string }
export interface Scene { id: string; mood?: Mood; lines: [Who, Line][]; choices: Choice[]; /** Only on mornings after this day. */ after?: number }
/** `days` are the small mishaps, `stories` the neighbours: five stories of three scenes. */
export interface Events { first: Scene; growChild: Scene; growBig: Scene; last: Scene; days: Scene[]; stories: Record<string, Scene[]> }
/** Filled by store.ts before the first morning. */
export const EVENTS = {} as Events;

/** What happens this morning, if anything. `known` are the mishaps of earlier lives: new ones come first. */
export function morning(l: Life, known: string[], storyDays: number[][], rnd: () => number): Scene | null {
  if (l.day === 1) return EVENTS.first;
  if (l.day === CHILD) return EVENTS.growChild;
  if (l.day === BIG) return EVENTS.growBig;
  if (l.day === 30) return EVENTS.last;
  for (let i = 0; i < 2; i++) { const at = storyDays[i].indexOf(l.day); if (at >= 0) return EVENTS.stories[l.stories[i]][at]; }
  if (l.day % 5 === 3) return null;
  const open = EVENTS.days.filter((e) => l.seen.indexOf(e.id) < 0 && l.day > (e.after ?? 0)), fresh = open.filter((e) => known.indexOf(e.id) < 0);
  const from = fresh.length ? fresh : open;
  return from.length ? from[Math.floor(rnd() * from.length) % from.length] : null;
}
