// The words of a game. All of them are kept by the platform (content/words.ts); whoever opens a game fetches them and deals out
// the few it offers. These travel with the rules of the game, so the other players never ask for more.

import type { Ctx } from '../../../engine/api/core';
import type { Tongue } from './words';

/** One part of content/words.ts: lines of English | Japanese | Chinese, further accepted ways to say it after a slash. */
export interface Shelf { level: 1 | 2 | 3; words: string[] }
export interface Entry { id: number; en: string[]; ja: string[]; zh: string[] }
export const read = (line: string, id: number): Entry => { const [en, ja, zh] = line.split('|').map((q) => q.split('/')); return { id, en, ja, zh }; };
export const listed = (s: Shelf): Entry[] => s.words.map((line, i) => read(line, (s.level - 1) * 1000 + i));

const byId = new Map<number, Entry>();
/** From now on these words can be asked for by their number. */
export const learn = (list: Entry[]): void => list.forEach((e) => byId.set(e.id, e));
export const entry = (id: number): Entry => byId.get(id)!;
export const said = (id: number, l: Tongue): string => entry(id)[l][0];
/** For whoever draws: in Japanese with the kanji beside it, since some words sound alike (kumo is a spider and a cloud). */
export const told = (id: number, l: Tongue): string => { const k = l === 'ja' ? entry(id).ja.find((w) => /\p{Script=Han}/u.test(w)) : undefined; return said(id, l) + (k ? `（${k}）` : ''); };
/** How hard the words are: easy ones only, a mixture, or everything. */
export type Mix = 0 | 1 | 2;
/** Everybody draws from the mixture; the others are for check-match.mjs. */
export const MIX: Mix = 1;

/** Numbers that are the same on every machine for the same seed. */
export function dice(seed: number): () => number { let q = (Math.imul(seed, 2654435761) ^ 0x5bd1e995) >>> 0; return () => { q = (q + 0x6d2b79f5) >>> 0; let t = Math.imul(q ^ (q >>> 15), 1 | q); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function mixed<T>(list: T[], next: () => number): T[] { const a = [...list]; for (let i = a.length - 1; i > 0; i--) { const k = Math.floor(next() * (i + 1)); [a[i], a[k]] = [a[k], a[i]]; } return a; }
const SHELVES: Record<Mix, number[]> = { 0: [0, 0, 0], 1: [0, 1, 1], 2: [1, 2, 2] };
/** The parts of the word list a mixture is drawn from. */
export async function fetched(ctx: Ctx, mix: Mix): Promise<Entry[][]> {
  const list: Entry[][] = [];
  for (const i of new Set(SHELVES[mix])) list[i] = listed(await ctx.content.get<Shelf>('words', i));
  return list;
}
export interface Deal { /** Every word this game may need. */ deck: Entry[]; offers: number[][] }
/** Three words to choose from for every turn, none of them twice in an evening's game. */
export function deal(shelves: Entry[][], seed: number, turns: number, mix: Mix): Deal {
  const next = dice(seed), decks = shelves.map((l) => mixed(l, next)), from = SHELVES[mix], taken: number[] = [], deck = new Map<number, Entry>();
  const take = (i: number): number => { const n = taken[i] ?? 0, e = decks[i][n % decks[i].length]; taken[i] = n + 1; deck.set(e.id, e); return e.id; };
  const offers = Array.from({ length: turns }, () => from.map(take));
  return { deck: [...deck.values()], offers };
}
