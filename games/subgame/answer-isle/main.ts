// Answer Isle. A small island to look after, ten minutes a day: garden, tide, fishing, repairs, and the people who come.
//
// rules.ts is the whole game without a picture, map.ts the ground and the ways, data.ts what there is, scenes.ts what a scene is,
// content/ the tables and the story, which the platform keeps, words.ts every other word. view.ts shows the island, play.ts lets the player into it, sheets.ts are the panels.
// check-days.mjs plays the rules for weeks, with short days, long breaks and clocks set back.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { fillTables, type Tables } from './data';
import { H, LATER, MODELS, PAL, W } from './look';
import { Panel, dress } from './panel';
import { Play, hourOf, loadIsle } from './play';
import { Isle, fresh } from './rules';
import { fillStory, type Story } from './scenes';
import { FONTS, ICONS, IMAGES } from './skin';
import { hear, MUSIC, SOUNDS } from './sounds';
import { View } from './view';
import { UI, langOf } from './words';

/** Counts the scenes: one that was left while its ground was still loading must not begin any more. */
let visit = 0;
let numbers = false, story = false;
/** Fetches the tables, and the story too when the island is entered. */
async function fetchIsle(ctx: Ctx, whole: boolean): Promise<void> {
  if (!numbers) { fillTables(await ctx.content.get<Tables>('numbers')); numbers = true; }
  if (whole && !story) { fillStory(await ctx.content.get<Story>('story')); story = true; }
}
let menu: Panel | null = null, view: View | null = null, play: Play | null = null;
/** Needs the tables: call it after fetchIsle(). */
const seasonOf = (ctx: Ctx): number => { const s = loadIsle(ctx); return s ? new Isle(s).season : 0; };

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, sheets: ICONS, models: MODELS, fonts: FONTS, sounds: SOUNDS, music: MUSIC, later: LATER },
  actions: {
    move: { kind: 'stick', label: 'move', keys: 'both' },
    act: { kind: 'button', label: 'OK', keys: ['Space', 'Enter'] },
    // In this order on a gamepad: A does, X is the bag, B goes back, Y the notebook, RB the map.
    bag: { kind: 'button', label: 'bag', keys: ['KeyB', 'KeyI'] }, back: { kind: 'button', label: 'back', keys: ['Backspace'] }, book: { kind: 'button', label: 'book', keys: ['KeyQ', 'KeyJ'] }, far: { kind: 'button', label: 'far', keys: ['KeyM'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      async enter(ctx: Ctx) {
        const lang = langOf(ctx), fire = dress(ctx), s = loadIsle(ctx);
        const mine = ++visit;
        await fetchIsle(ctx, false);
        await ctx.load(['land' + seasonOf(ctx)]);
        if (mine !== visit) return;
        ctx.audio.music('title', { volume: 0.5 });
        view = new View(ctx, new Isle(s ?? fresh(Date.now(), 7)), fire, () => hourOf(ctx));
        view.shoot('title', { x: 0, y: 2.6, z: -2 }); view.jump();
        const m = new Panel(ctx);
        m.title(0, 330, UI.title[lang], lang === 'zh' ? 122 : lang === 'ja' ? 92 : 76, lang === 'zh' ? { spacing: 6 } : {});
        m.board(0, 232, 430, 52, 'plaque'); m.fit(0, 233, UI.subtitle[lang], 23, 380, PAL.light);
        m.button(0, -350, 350, 92, 'main', () => { hear(ctx, 'tap'); ctx.goto('play', { home: true }); }, (s ? UI.go : UI.start)[lang], 33);
        menu = m;
      },
      update(_ctx: Ctx, dt: number) { menu?.update(dt); view?.update(dt); },
      leave() { menu = null; view = null; },
    },
    play: {
      controls: 'none',
      async enter(ctx: Ctx, data?: unknown) {
        // A new day can bring a new season: the ground of the next one is fetched when that is near.
        const mine = ++visit;
        await fetchIsle(ctx, true);
        const s = loadIsle(ctx), now = seasonOf(ctx);
        await ctx.load(['land' + now, ...(s && s.day % 7 === 0 ? ['land' + ((now + 1) % 4)] : [])]);
        if (mine !== visit) return;
        play = new Play(ctx, !!(data as { home?: boolean } | undefined)?.home);
      },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play?.save(); play = null; },
    },
  },
});
