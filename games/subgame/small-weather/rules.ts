// Small Weather, the rules without any drawing: what forms a cloud, and what becomes of it.

export type FoodId = 'dew' | 'tea' | 'candle' | 'ice' | 'fizz' | 'camomile';
export type PlaceId = 'meadow' | 'harbour' | 'town' | 'hill';
export type MoteId = 'sun' | 'frost' | 'dew' | 'ember' | 'gust' | 'feather' | 'note';
export type TuneId = 'lull' | 'march' | 'waltz';
export type CareId = 'food' | 'walk' | 'music' | 'stroke' | 'alone';
export type KidId = 'wisp' | 'plain' | 'warm' | 'cold' | 'wet' | 'wild';
export type FormId = 'fair' | 'rain' | 'thunder' | 'snow' | 'fog' | 'wind' | 'glow' | 'hail' | 'frost' | 'storm' | 'rainbow' | 'stars';

/** What a thing does: three scales that go both ways, and three that only grow. */
export interface Effect { warm?: number; wet?: number; wild?: number; bond?: number; own?: number; joy?: number }
export interface Life {
  name: number; day: number; part: 'morning' | 'day' | 'eve' | 'night';
  warm: number; wet: number; wild: number; bond: number; own: number; joy: number;
  /** 0 hungry to 4 full. */
  full: number;
  fav: FoodId; kid: KidId;
  /** Whether the player has found out what it likes best. */
  liked: boolean;
  /** What it would like today. */
  wish: CareId;
  stories: string[]; seen: string[]; keeps: string[];
  diary: { day: number; key: string; n: number }[];
  /** How often each care was given. */
  cares: Record<CareId, number>;
}

export const DAYS = 30, CHILD = 9, BIG = 19;
export const FOODS: Record<FoodId, Effect> = {
  dew: { wet: 4 }, tea: { warm: 3, wet: 2 }, candle: { warm: 3, wet: -2 }, ice: { warm: -5 }, fizz: { wild: 4 }, camomile: { wild: -3, wet: -3 },
};
export const MOTES: Record<MoteId, Effect> = {
  sun: { warm: 0.8 }, frost: { warm: -1 }, dew: { wet: 0.8 }, ember: { wet: -0.8 }, gust: { wild: 0.8 }, feather: { wild: -0.8 }, note: { joy: 1.5 },
};
/** What drifts over a place, by share. */
export const DRIFT: Record<PlaceId, Partial<Record<MoteId, number>>> = {
  meadow: { sun: 4, dew: 4, feather: 4, note: 1 }, harbour: { gust: 5, dew: 4, ember: 2, note: 1 },
  town: { ember: 5, sun: 4, gust: 2, note: 1 }, hill: { frost: 5, feather: 3, ember: 3, note: 1 },
};
export const TUNES: Record<TuneId, Effect> = { lull: { wild: -4, bond: 1 }, march: { wild: 4, joy: 1 }, waltz: { joy: 6 } };
export const CARES: CareId[] = ['food', 'walk', 'music', 'stroke', 'alone'];
export const PLACE_IDS: PlaceId[] = ['meadow', 'harbour', 'town', 'hill'], FOOD_IDS: FoodId[] = ['dew', 'tea', 'candle', 'ice', 'fizz', 'camomile'], TUNE_IDS: TuneId[] = ['lull', 'march', 'waltz'];
export const FORM_IDS: FormId[] = ['fair', 'rain', 'thunder', 'snow', 'fog', 'wind', 'glow', 'hail', 'frost', 'storm', 'rainbow', 'stars'];
export const STORY_IDS = ['kite', 'wash', 'crow', 'sea', 'glass'];
/** On which mornings the first and the second story of a life go on. */
export const STORY_DAYS = [[4, 12, 21], [7, 16, 26]];

const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));

/** Trust, will and joy grow slowly, so that thirty days are enough to tell them apart. */
const HEART = 0.42;

/** Every cloud comes with a slight nature of its own. */
export function newLife(rnd: () => number): Life {
  const any = <T>(a: T[]): T => a[Math.floor(rnd() * a.length) % a.length], first = any(STORY_IDS);
  return {
    name: 0, day: 1, part: 'morning', warm: rnd() * 10 - 5, wet: rnd() * 10 - 5, wild: rnd() * 10 - 5, bond: 10, own: 0, joy: 0, full: 2, fav: any(FOOD_IDS), kid: 'wisp', liked: false, wish: 'food',
    stories: [first, any(STORY_IDS.filter((s) => s !== first))], seen: [], keeps: [], diary: [], cares: { food: 0, walk: 0, music: 0, stroke: 0, alone: 0 },
  };
}
export function give(l: Life, e: Effect, times = 1): void {
  l.warm = clamp(l.warm + (e.warm ?? 0) * times, -100, 100);
  l.wet = clamp(l.wet + (e.wet ?? 0) * times, -100, 100);
  l.wild = clamp(l.wild + (e.wild ?? 0) * times, -100, 100);
  l.bond = clamp(l.bond + (e.bond ?? 0) * times * HEART, 0, 100);
  l.own = clamp(l.own + (e.own ?? 0) * times * HEART, 0, 100);
  l.joy = clamp(l.joy + (e.joy ?? 0) * times * HEART, 0, 100);
}
/** A care was given; `granted` tells whether it was what the cloud had wished for. */
function care(l: Life, id: CareId): boolean {
  l.cares[id]++;
  if (l.wish !== id) return false;
  give(l, { joy: 3, bond: 2 });
  return true;
}
export function feed(l: Life, id: FoodId): { granted: boolean; loved: boolean } {
  give(l, FOODS[id]);
  l.full = Math.min(4, l.full + 2);
  const loved = l.fav === id;
  if (loved) give(l, { joy: 3, bond: 1 });
  return { granted: care(l, 'food'), loved: loved };
}
/** A walk: what was caught, by kind. No scale moves by more than seven in one walk. */
export function walk(l: Life, caught: Partial<Record<MoteId, number>>): boolean {
  const e: Required<Effect> = { warm: 0, wet: 0, wild: 0, bond: 1, own: 1, joy: 1 };
  for (const id of Object.keys(caught) as MoteId[]) for (const k of Object.keys(MOTES[id]) as (keyof Effect)[]) e[k] += (MOTES[id][k] ?? 0) * (caught[id] ?? 0);
  e.warm = clamp(e.warm, -7, 7); e.wet = clamp(e.wet, -7, 7); e.wild = clamp(e.wild, -7, 7);
  give(l, e);
  return care(l, 'walk');
}
/** `well` is the share of notes that were struck. */
export function play(l: Life, id: TuneId, well: number): boolean { give(l, TUNES[id], 0.4 + 0.6 * well); return care(l, 'music'); }
export function stroke(l: Life): boolean { give(l, { bond: 5, wild: -1 }); return care(l, 'stroke'); }
/** Left alone it becomes more of what it already is. */
export function leave(l: Life): boolean {
  const far = Math.hypot(l.warm, l.wet, l.wild) || 1;
  give(l, { own: 5, warm: (l.warm / far) * 2, wet: (l.wet / far) * 2, wild: (l.wild / far) * 2 });
  return care(l, 'alone');
}

/** Where it stands on the three scales, each from -1 to 1. */
export function stand(l: Life): [warm: number, wet: number, wild: number] {
  const far = 13 + l.day * 0.67;
  return [clamp(l.warm / far, -1, 1), clamp(l.wet / far, -1, 1), clamp(l.wild / far, -1, 1)];
}
export function kidOf(l: Life): KidId {
  const [a, b, c] = stand(l), all: [number, KidId][] = [[a, 'warm'], [-a, 'cold'], [b, 'wet'], [c, 'wild']];
  const best = all.sort((x, y) => y[0] - x[0])[0];
  return best[0] < 0.3 ? 'plain' : best[1];
}
const NEAR: [FormId, number, number, number][] = [
  ['fair', 0.05, 0.05, 0], ['rain', 0.15, 0.8, -0.3], ['thunder', 0.7, 0.45, 0.7], ['snow', -0.75, 0.55, -0.3], ['wind', 0, -0.35, 0.85],
  ['glow', 0.8, -0.5, -0.25], ['hail', -0.7, 0.3, 0.7], ['frost', -0.75, -0.6, -0.3],
];
export function formOf(l: Life): FormId {
  const [a, b, c] = stand(l);
  // The two rare ones ask for more than weather.
  if (a > 0.25 && b > 0.25 && c < 0.45 && l.bond >= 52 && l.joy >= 52) return 'rainbow';
  if (b < -0.25 && c < -0.3 && Math.abs(a) < 0.45 && l.own >= 34 && l.bond >= 42) return 'stars';
  if (b > 0.25 && c > 0.5 && l.own >= 26 && l.own > l.bond) return 'storm';
  if (c < 0 && l.own >= 38 && l.own > l.bond && l.own > l.joy) return 'fog';
  return NEAR.map(([id, x, y, z]) => ({ id: id, far: Math.hypot(a - x, b - y, c - z) - (id === 'fair' ? 0.2 : 0) })).sort((p, q) => p.far - q.far)[0].id;
}

/** The night: it gets hungry, and a new wish for tomorrow. Returns whether it has grown. */
export function sleep(l: Life, rnd: () => number): boolean {
  l.full = Math.max(0, l.full - 1);
  if (!l.full) give(l, { bond: -2, own: 1 });
  l.day++;
  l.part = 'morning';
  const wishes: CareId[] = l.full < 1 ? ['food'] : CARES.filter((c) => c !== l.wish);
  l.wish = wishes[Math.floor(rnd() * wishes.length) % wishes.length];
  if (l.day === CHILD) { l.kid = kidOf(l); return true; }
  if (l.day === BIG) { l.kid = kidOf(l); return true; }
  return false;
}
/** What the diary says tonight: the loudest thing about it, but not twice in a row. */
export function diaryKey(l: Life): string {
  const [a, b, c] = stand(l), last = l.diary.length ? l.diary[l.diary.length - 1].key : '';
  const all: [string, number][] = [['warm', a], ['cold', -a], ['wet', b], ['dry', -b], ['wild', c], ['calm', -c], ['bond', (l.bond - 25) / 60], ['own', (l.own - 12) / 45], ['joy', (l.joy - 15) / 60], ['even', 0.12]];
  if (!l.full) return 'hungry';
  return all.filter((x) => x[0] !== last).sort((x, y) => y[1] - x[1])[0][0];
}
