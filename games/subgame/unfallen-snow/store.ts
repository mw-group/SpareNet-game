// The Unfallen Snow: what the platform keeps for the game (content/) is fetched here: foes, goods and the last trial once,
// the chapters one after the other as the story goes on.
import type { Ctx } from '../../../engine/api/core';
import { addChapter, CHAPTERS, PLACES, type Ahead, type Chapter } from './chapters';
import { FOES, type FoeDef } from './foes';
import { GOODS, type Good } from './goods';
import { TRIAL, type Trials } from './holdrules';
import type { Game } from './state';
import type { Line } from './words';

export function fill(foes: Record<string, FoeDef>, goods: Record<string, Good>, trials: Trials): void { Object.assign(FOES, foes); Object.assign(GOODS, goods); Object.assign(TRIAL, trials); }

let tables: Promise<void> | null = null, queue: Promise<void> = Promise.resolve();
/** The first `n` chapters, in their order, and the tables they need. */
export function fetchTo(ctx: Ctx, n: number): Promise<void> {
  const c = ctx.content;
  tables ??= Promise.all([c.get<Record<string, FoeDef>>('foes'), c.get<Record<string, Good>>('goods'), c.get<Trials>('hold')]).then(([f, g, t]) => fill(f, g, t));
  const base = tables;
  return (queue = queue.then(async () => {
    await base;
    while (CHAPTERS.length < n) addChapter(await c.get<Chapter>('chapters', CHAPTERS.length));
  }));
}
/** Whether a saved game can go on: the platform has let the player come this far. */
export const mayGoOn = (ctx: Ctx, g: Game): boolean => g.chapter - 1 <= ctx.content.reached('chapters');
/** The way leads into a chapter that is not here yet: the last one is over, and the next one is handed out. */
export async function nextChapter(ctx: Ctx, place: string): Promise<void> {
  while (!PLACES[place]) {
    const last = CHAPTERS.length - 1;
    await chapterDone(ctx, last);
    await fetchTo(ctx, last + 2);
  }
}
export async function chapterDone(ctx: Ctx, i: number): Promise<void> { if (ctx.content.done('chapters') <= i) await ctx.content.result('chapters', i, { won: true, score: 0 }); }
/** The name of a place, also of one that the next chapter begins with. */
export function placeName(ctx: Ctx, id: string): Line {
  if (PLACES[id]) return PLACES[id].name;
  for (let i = 0; i < ctx.content.count('chapters'); i++) { const a = ctx.content.info<Ahead>('chapters', i); if (a && a.start === id) return a.name; }
  return ['', '', ''];
}
