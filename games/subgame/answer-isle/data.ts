// Answer Isle: what there is. Things one can carry, plants, fish, repairs, people. Every word is in words.ts.
// The numbers are kept by the platform: content/numbers.ts. fillTables() puts them here before the first scene.
import type { DecorId, PlaceId, WaterId } from './map';

export type Season = 0 | 1 | 2 | 3;
export type Weather = 'sun' | 'cloud' | 'rain' | 'wind' | 'fog' | 'snow';
export const SEASON_DAYS = 7;

export const STUFF = ['wood', 'stone', 'rope', 'glass'] as const;
export type Stuff = (typeof STUFF)[number];

/** Growing time in minutes of the clock on the wall; ripe plants wait as long as one likes. */
export interface Crop { seasons: Season[]; seed: number; price: number; minutes: number; yields: number }
export const CROP_IDS = ['radish', 'pea', 'strawberry', 'cucumber', 'tomato', 'melon', 'mushroom', 'sweetpotato', 'pumpkin', 'leek', 'spinach', 'snowcabbage'] as const;
export type CropId = (typeof CROP_IDS)[number];

/** `tide`: 1 bites at high water, -1 at low water, 0 always. `weight`: how often, `pull`: how strongly it fights, 0 to 1. */
export interface Fish { at: WaterId[]; seasons: Season[]; tide: -1 | 0 | 1; weather?: Weather[]; weight: number; price: number; pull: number }
export const FISH_IDS = ['sandgoby', 'horsemackerel', 'rockfish', 'flounder', 'bream', 'flyingfish', 'octopus', 'squid', 'mackerel', 'yellowtail', 'seahorse', 'moonfish'] as const;
export type FishId = (typeof FISH_IDS)[number];

export const SHELL_IDS = ['clam', 'crab', 'kelp'] as const;
export type ShellId = (typeof SHELL_IDS)[number];
/** What the tide brings now and then; each only once, for the shelf in the hut. */
export const CURIOS = ['bottle', 'tincar', 'button', 'compass', 'teacup', 'whistle', 'photo', 'key', 'marble', 'boot'] as const;
export type CurioId = (typeof CURIOS)[number];

export type Item = Stuff | CropId | FishId | ShellId | CurioId | 'orange';
export const isFood = (i: string): boolean => i in PRICE && !(STUFF as readonly string[]).includes(i);

// ───────── Repairs ─────────

export const WORK_IDS = ['pier', 'beds', 'well', 'stall', 'guest', 'benches', 'lamps', 'orchard', 'bath', 'bridge', 'glass', 'pump', 'raised', 'frame'] as const;
export type WorkId = (typeof WORK_IDS)[number];
/** `minutes` of the clock until it is finished; 0 is at once. `after`: what must be there first; `scene`: what must have been told first. */
export interface Work { place: PlaceId; cost: Partial<Record<Stuff, number>>; coins: number; minutes: number; day: number; after?: WorkId[]; scene?: string }

/** What only makes the island nicer; one may put it away and set it up again for nothing. */
export const DECOR_IDS: readonly DecorId[] = ['flowers', 'signpost', 'birdbath', 'pinwheels', 'castle', 'scarecrow', 'swing', 'parasol', 'pond', 'hammock', 'garland', 'telescope'];

// ───────── People ─────────

export const PEOPLE = ['oto', 'maro', 'bibi', 'teo', 'ines', 'rui', 'pell', 'lune'] as const;
export type Who = (typeof PEOPLE)[number];

// ───────── The tables ─────────

export interface Tables {
  crops: Record<CropId, Crop>; fish: Record<FishId, Fish>; works: Record<WorkId, Work>; decor: Record<DecorId, number>;
  prices: Record<string, number>; likes: Record<Who, Item[]>;
}
export let CROPS: Tables['crops'], FISH: Tables['fish'], WORKS: Tables['works'], DECOR_COST: Tables['decor'], LIKES: Tables['likes'];
export let PRICE: Record<string, number> = {};
export function fillTables(t: Tables): void {
  CROPS = t.crops; FISH = t.fish; WORKS = t.works; DECOR_COST = t.decor; LIKES = t.likes;
  PRICE = { ...t.prices };
  for (const c of CROP_IDS) PRICE[c] = CROPS[c].price;
  for (const f of FISH_IDS) PRICE[f] = FISH[f].price;
}
