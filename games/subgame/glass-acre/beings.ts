// Who and what can live in the box: plants, things one builds, animals and what each of them wants. The data is in
// content/beings.ts and comes from the platform.

export interface PlantKind { id: string; sheet: 'plants' | 'trees'; frame: number; /** Height in cells when grown. */ high: number; /** Seconds until grown. */ time: number; /** Moisture it needs; negative: grows only where it is drier than this. */ wet: number; group: 'flower' | 'reed' | 'shade' | 'dry' | 'cold' | 'water' | 'tree' }
/** Every kind of plant. The lists here are filled by take() with what the platform keeps (content/beings.ts). */
export const PLANTS: PlantKind[] = [];
export const PLANT: Record<string, number> = {};

export interface HomeKind { id: string; frame: number; /** Picture size and the solid body below the roof, in cells. */ size: number; body?: [number, number]; group: 'house' | 'thing' | 'bridge' }
export const HOMES: HomeKind[] = [];
export const HOME: Record<string, number> = {};

/** What the box offers at the moment, counted every two seconds. */
export interface Offer {
  /** The largest joined water: cells, width and depth. */
  pool: number; wide: number; deep: number;
  grass: number; damp: number; earth: number; dry: number; shore: number; snow: number;
  flowers: number; reeds: number; shade: number; lily: number; weed: number; hardy: number;
  trees: number; kinds: Record<string, number>; houses: number; things: Record<string, number>; night: boolean;
}
export type Way = 'walk' | 'hop' | 'wade' | 'crawl' | 'dig' | 'swim' | 'float' | 'bird' | 'insect' | 'glow';
export interface Beast {
  id: string; sheet: string; row: number; way: Way;
  /** Height of the picture in cells; steps in cells a second; how many live here at most. */
  high: number; pace: number; most: number;
  awake?: 'day' | 'night';
  /** What it wants: names out of the offer, plants or things by their id, and how much they must come to together. */
  needs: [string, number][];
}
export const BEASTS: Beast[] = [];

/** Whether the box offers what an animal wants. */
export function likes(b: Beast, o: Offer): boolean {
  const all = o as unknown as Record<string, number | boolean>, has = (name: string): number => Number(all[name] ?? o.kinds[name] ?? o.things[name] ?? 0);
  return b.needs.every(([names, least]) => names.split(' ').reduce((n, name) => n + has(name), 0) >= least);
}

/** What the platform keeps of all this. */
export interface Beings { plants: PlantKind[]; homes: HomeKind[]; beasts: Beast[] }
export function take(all: Beings): void {
  PLANTS.splice(0, PLANTS.length, ...all.plants); HOMES.splice(0, HOMES.length, ...all.homes); BEASTS.splice(0, BEASTS.length, ...all.beasts);
  PLANTS.forEach((k, i) => { PLANT[k.id] = i; }); HOMES.forEach((k, i) => { HOME[k.id] = i; });
}
