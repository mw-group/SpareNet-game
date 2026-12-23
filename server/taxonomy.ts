// The genres and tags of games. One list for the server, the generation service and the site, so they cannot drift apart.
// Plain data only: this file is also bundled into the site.

/** Every game has exactly one of these. */
export const CATEGORIES = [
  'arcade', 'action', 'shooter', 'puzzle', 'runner', 'racing', 'sports', 'strategy', 'rpg', 'arpg', 'adventure',
  'simulation', 'board', 'rhythm', 'dressup', 'raising', 'horror', 'sandbox', 'party', 'educational', 'casual',
] as const;
export type Category = (typeof CATEGORIES)[number];

/** A game may carry several tags. They are grouped by what they tell about the game. */
export const TAG_GROUPS = {
  players: ['solo', 'duo', 'multi', 'online', 'coop'],
  play: ['match', 'merge', 'tower-defense', 'idle', 'clicker', 'survival', 'roguelike', 'physics'],
  look: ['pixel', 'cartoon', 'clay', 'hand-drawn', 'realistic', 'low-poly'],
  view: ['2d', '25d', '3d', 'side', 'top-down'],
  length: ['under-1', 'min-3', 'min-5', 'long'],
  input: ['touch', 'mouse', 'keyboard', 'gamepad'],
  mood: ['cute', 'healing', 'funny', 'thrilling', 'brainy', 'relaxing'],
} as const;
export type TagGroup = keyof typeof TAG_GROUPS;
export type Tag = (typeof TAG_GROUPS)[TagGroup][number];
export const TAGS: readonly Tag[] = Object.values(TAG_GROUPS).flat();

/** At most this many tags on one game: more would say nothing. */
export const MAX_TAGS = 10;

/** Genres of older databases and the ones that took their place. */
export const OLD_CATEGORIES: Record<string, Category> = { platformer: 'action', story: 'adventure' };

/** Tags are stored in one column as ",a,b," so that one tag can be found with a plain "like". */
export const packTags = (tags: readonly string[]): string => (tags.length ? `,${tags.join(',')},` : '');
export const unpackTags = (stored: unknown): Tag[] => String(stored ?? '').split(',').filter((t): t is Tag => (TAGS as readonly string[]).includes(t));
/** Known tags only, in the order of the list, each once, no more than the limit. */
export const cleanTags = (given: unknown): Tag[] => {
  const asked = Array.isArray(given) ? given.map(String) : String(given ?? '').split(',');
  return TAGS.filter((t) => asked.includes(t)).slice(0, MAX_TAGS);
};
