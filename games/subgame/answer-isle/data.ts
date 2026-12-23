// Answer Isle: what there is. Things one can carry, plants, fish, repairs, people. Numbers only; every word is in words.ts and story.ts.
import type { DecorId, PlaceId, WaterId } from './map';

export type Season = 0 | 1 | 2 | 3;
export type Weather = 'sun' | 'cloud' | 'rain' | 'wind' | 'fog' | 'snow';
export const SEASON_DAYS = 7;

export const STUFF = ['wood', 'stone', 'rope', 'glass'] as const;
export type Stuff = (typeof STUFF)[number];

/** Growing time in minutes of the clock on the wall; ripe plants wait as long as one likes. */
export interface Crop { seasons: Season[]; seed: number; price: number; minutes: number; yields: number }
export const CROPS = {
  radish: { seasons: [0, 1, 2, 3], seed: 2, price: 5, minutes: 3, yields: 2 },
  pea: { seasons: [0], seed: 6, price: 9, minutes: 60, yields: 3 },
  strawberry: { seasons: [0], seed: 14, price: 18, minutes: 480, yields: 3 },
  cucumber: { seasons: [1], seed: 6, price: 9, minutes: 60, yields: 3 },
  tomato: { seasons: [1], seed: 12, price: 15, minutes: 300, yields: 3 },
  melon: { seasons: [1], seed: 24, price: 48, minutes: 720, yields: 1 },
  mushroom: { seasons: [2], seed: 6, price: 10, minutes: 60, yields: 3 },
  sweetpotato: { seasons: [2], seed: 12, price: 16, minutes: 300, yields: 3 },
  pumpkin: { seasons: [2], seed: 24, price: 50, minutes: 720, yields: 1 },
  leek: { seasons: [3], seed: 6, price: 10, minutes: 60, yields: 3 },
  spinach: { seasons: [3], seed: 10, price: 14, minutes: 300, yields: 3 },
  snowcabbage: { seasons: [3], seed: 24, price: 50, minutes: 720, yields: 1 },
} satisfies Record<string, Crop>;
export type CropId = keyof typeof CROPS;
export const CROP_IDS = Object.keys(CROPS) as CropId[];

/** `tide`: 1 bites at high water, -1 at low water, 0 always. `weight`: how often, `pull`: how strongly it fights, 0 to 1. */
export interface Fish { at: WaterId[]; seasons: Season[]; tide: -1 | 0 | 1; weather?: Weather[]; weight: number; price: number; pull: number }
export const FISH = {
  sandgoby: { at: ['pier', 'rocks', 'islet'], seasons: [0, 1, 2, 3], tide: 0, weight: 10, price: 6, pull: 0.1 },
  horsemackerel: { at: ['pier'], seasons: [0, 1, 2, 3], tide: 1, weight: 8, price: 9, pull: 0.25 },
  rockfish: { at: ['rocks', 'islet'], seasons: [0, 2, 3], tide: 0, weight: 7, price: 12, pull: 0.35 },
  flounder: { at: ['pier', 'rocks'], seasons: [0, 3], tide: -1, weight: 5, price: 20, pull: 0.45 },
  bream: { at: ['pier', 'islet'], seasons: [0, 1], tide: 1, weight: 3, price: 34, pull: 0.65 },
  flyingfish: { at: ['pier', 'islet'], seasons: [1], tide: 0, weight: 5, price: 17, pull: 0.5 },
  octopus: { at: ['rocks'], seasons: [1, 2], tide: -1, weight: 4, price: 26, pull: 0.55 },
  squid: { at: ['pier'], seasons: [2, 3], tide: 1, weight: 5, price: 19, pull: 0.4 },
  mackerel: { at: ['pier', 'rocks'], seasons: [2], tide: 1, weight: 6, price: 14, pull: 0.45 },
  yellowtail: { at: ['pier', 'islet'], seasons: [3], tide: 1, weight: 3, price: 40, pull: 0.8 },
  seahorse: { at: ['islet'], seasons: [0, 1, 2], tide: -1, weight: 2, price: 30, pull: 0.15 },
  moonfish: { at: ['islet'], seasons: [0, 1, 2, 3], tide: 1, weather: ['fog', 'rain', 'snow'], weight: 1.6, price: 70, pull: 0.75 },
} satisfies Record<string, Fish>;
export type FishId = keyof typeof FISH;
export const FISH_IDS = Object.keys(FISH) as FishId[];

export const SHELL_IDS = ['clam', 'crab', 'kelp'] as const;
export type ShellId = (typeof SHELL_IDS)[number];
/** What the tide brings now and then; each only once, for the shelf in the hut. */
export const CURIOS = ['bottle', 'tincar', 'button', 'compass', 'teacup', 'whistle', 'photo', 'key', 'marble', 'boot'] as const;
export type CurioId = (typeof CURIOS)[number];

export type Item = Stuff | CropId | FishId | ShellId | CurioId | 'orange';
export const PRICE: Record<string, number> = { clam: 5, crab: 9, kelp: 4, orange: 12, wood: 3, stone: 3, rope: 5, glass: 6 };
for (const c of CROP_IDS) PRICE[c] = CROPS[c].price;
for (const f of FISH_IDS) PRICE[f] = FISH[f].price;
export const isFood = (i: string): boolean => i in PRICE && !(STUFF as readonly string[]).includes(i);

// ───────── Repairs ─────────

export type WorkId = 'pier' | 'beds' | 'well' | 'stall' | 'guest' | 'lamps' | 'orchard' | 'benches' | 'bridge' | 'bath' | 'glass' | 'pump' | 'frame' | 'raised';
/** `minutes` of the clock until it is finished; 0 is at once. `after`: what must be there first; `scene`: what must have been told first. */
export interface Work { place: PlaceId; cost: Partial<Record<Stuff, number>>; coins: number; minutes: number; day: number; after?: WorkId[]; scene?: string }
export const WORKS: Record<WorkId, Work> = {
  pier: { place: 'pier', cost: { wood: 5 }, coins: 0, minutes: 0, day: 1 },
  beds: { place: 'board', cost: { wood: 4, stone: 3 }, coins: 40, minutes: 0, day: 1, after: ['pier'] },
  well: { place: 'well', cost: { stone: 6, rope: 2 }, coins: 90, minutes: 10, day: 2, after: ['beds'] },
  stall: { place: 'stall', cost: { wood: 8, rope: 2 }, coins: 140, minutes: 60, day: 2, after: ['pier'] },
  guest: { place: 'guest', cost: { wood: 12, stone: 6 }, coins: 380, minutes: 240, day: 3, after: ['stall'] },
  benches: { place: 'board', cost: { wood: 6 }, coins: 240, minutes: 10, day: 4, after: ['stall'] },
  lamps: { place: 'board', cost: { glass: 6, rope: 3 }, coins: 480, minutes: 30, day: 5, after: ['guest'] },
  orchard: { place: 'orchard', cost: { stone: 6, rope: 3 }, coins: 600, minutes: 60, day: 6, after: ['guest'] },
  bath: { place: 'bath', cost: { stone: 14, wood: 4 }, coins: 850, minutes: 240, day: 9, after: ['lamps'] },
  bridge: { place: 'bridge', cost: { wood: 16, rope: 6 }, coins: 950, minutes: 240, day: 11, after: ['guest'] },
  glass: { place: 'glass', cost: { glass: 12, wood: 6 }, coins: 1200, minutes: 240, day: 13, after: ['beds', 'lamps'] },
  pump: { place: 'pump', cost: { wood: 8, stone: 6, rope: 4 }, coins: 1500, minutes: 240, day: 16, after: ['glass'] },
  raised: { place: 'mud', cost: { rope: 8, wood: 6 }, coins: 0, minutes: 0, day: 17, after: ['bridge'], scene: 'pell4' },
  frame: { place: 'bell', cost: { wood: 14, stone: 10 }, coins: 1200, minutes: 240, day: 19, after: ['raised'], scene: 'ines4' },
};
export const WORK_IDS = Object.keys(WORKS) as WorkId[];

/** Prices of what only makes the island nicer; one may put it away and set it up again for nothing. */
export const DECOR_COST: Record<DecorId, number> = { flowers: 60, signpost: 90, birdbath: 120, pinwheels: 150, castle: 180, scarecrow: 220, swing: 320, parasol: 400, pond: 520, hammock: 650, garland: 800, telescope: 1000 };
export const DECOR_IDS = Object.keys(DECOR_COST) as DecorId[];

// ───────── People ─────────

export const PEOPLE = ['oto', 'maro', 'bibi', 'teo', 'ines', 'rui', 'pell', 'lune'] as const;
export type Who = (typeof PEOPLE)[number];
/** What each likes to be brought, and where they are in the morning, at noon and in the evening. */
export const LIKES: Record<Who, Item[]> = {
  oto: ['radish', 'kelp', 'leek', 'sweetpotato', 'sandgoby', 'orange'], maro: ['horsemackerel', 'mackerel', 'pea', 'crab', 'squid'], bibi: ['strawberry', 'glass', 'melon', 'octopus', 'pumpkin'],
  teo: ['crab', 'strawberry', 'cucumber', 'sweetpotato', 'seahorse', 'radish'], ines: ['wood', 'rope', 'clam', 'tomato', 'mushroom', 'spinach'], rui: ['clam', 'tomato', 'mushroom', 'rockfish', 'flounder', 'snowcabbage', 'bream'],
  pell: ['kelp', 'clam', 'rockfish', 'flyingfish', 'pea', 'spinach'], lune: ['orange', 'glass', 'cucumber', 'flounder', 'leek', 'clam'],
};
