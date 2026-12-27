// Glass Acre. A world in a glass box: pour earth, sand and water, strew seeds, build a little, and see who moves in. No goal, no loss.
//
// ground.ts are the grains and the water, box.ts plants, houses, weather and animals, beings.ts the lists of them: all without a picture.
// paint.ts and light.ts paint, view.ts shows a box, play.ts holds the tools, book.ts and shelf.ts are the panels, starts.ts what a new box
// begins with, words.ts every word. check-ground.mjs and check-box.mjs run the rules alone.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { BEASTS, take, type Beings } from './beings';
import { BookPanel } from './book';
import { Box, type Kept } from './box';
import { BEAST_SHEETS, FONTS, IMAGES, SH, SHEETS, SW } from './look';
import { Panel, dress } from './panel';
import { Play } from './play';
import { shelf, SLOTS } from './shelf';
import { hear, MUSIC, SOUNDS } from './sounds';
import { begin, showpiece, takeShapes, type Shapes, type Start } from './starts';
import { View } from './view';
import { BEASTS_T, UI, langOf } from './words';

let menu: Panel | null = null, view: View | null = null, demo: Box | null = null, play: Play | null = null, visit = 0;

/** Everything that lives in a box, its words and the first shapes come from the platform, once, before the title. */
async function fetchAll(ctx: Ctx): Promise<void> {
  if (BEASTS.length) return;
  const c = ctx.content, [beings, words, shapes] = await Promise.all([c.get<Beings>('beings'), c.get<typeof BEASTS_T>('words'), c.get<Shapes>('starts')]);
  Object.assign(BEASTS_T, words); takeShapes(shapes); take(beings);
}

export default defineGame({
  screen: { width: SW, height: SH, orientation: 'landscape' },
  assets: { images: IMAGES, sheets: SHEETS, fonts: FONTS, sounds: SOUNDS, music: MUSIC, later: BEAST_SHEETS },
  actions: {
    move: { kind: 'stick', label: 'move', keys: 'both' },
    // On a gamepad in this order: A uses the tool, X the next one, B back, Y takes back, RB the one before.
    act: { kind: 'button', label: 'OK', keys: ['Space', 'Enter'] }, next: { kind: 'button', label: '>', keys: ['KeyE', 'Tab'] }, back: { kind: 'button', label: 'B', keys: ['Backspace'] }, undo: { kind: 'button', label: '<-', keys: ['KeyZ'] }, prev: { kind: 'button', label: '<', keys: ['KeyQ'] },
    book: { kind: 'button', label: 'book', keys: ['KeyB'] }, hour: { kind: 'button', label: 'sun', keys: ['KeyT'] }, rain: { kind: 'button', label: 'rain', keys: ['KeyR'] }, snow: { kind: 'button', label: 'snow', keys: ['KeyF'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  musicFade: true,
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      async enter(ctx: Ctx) {
        const lang = langOf(ctx), mine = ++visit; dress(ctx); ctx.audio.music('day', { volume: 0.45 });
        await fetchAll(ctx); if (mine !== visit) return;
        demo = new Box(); showpiece(demo); view = new View(ctx, demo);
        const m = (menu = new Panel(ctx));
        m.title(0, 244, UI.title[lang], lang === 'en' ? 104 : lang === 'ja' ? 84 : 112); m.board(0, 162, 440, 48, 'plaque', -2); m.fit(0, 163, UI.subtitle[lang], 24, 400);
        m.button(0, -292, 380, 92, 'main', () => { hear(ctx, 'tap'); ctx.goto('shelf'); }, UI.play[lang], 36);
        const known = new Set(ctx.save.get<string[]>('known', []));
        m.button(400, -292, 280, 76, 'side', () => { void ctx.load(BEAST_SHEETS).then(() => { hear(ctx, 'page'); menu = new BookPanel(ctx, lang, known, () => { hear(ctx, 'tap'); menu?.close(); menu = m; }); }); }, UI.book[lang], 25);
        void ctx.load(BEAST_SHEETS);
      },
      update(_ctx: Ctx, dt: number) { if (demo) { demo.ground.step(); demo.update(Math.min(dt, 0.05)); demo.take(); } view?.update(dt); menu?.update(dt); },
      leave() { menu = null; view = null; demo = null; visit++; },
    },
    shelf: {
      controls: 'none',
      enter(ctx: Ctx) { dress(ctx); shelf(ctx, langOf(ctx), (m) => { menu?.close(); menu = m; }); },
      update(_ctx: Ctx, dt: number) { menu?.update(dt); },
      leave() { menu = null; },
    },
    play: {
      controls: 'none',
      async enter(ctx: Ctx, data?: unknown) {
        const { slot, start } = (data as { slot?: number; start?: Start } | undefined) ?? {}, mine = ++visit; dress(ctx);
        await ctx.load(BEAST_SHEETS); if (mine !== visit) return;
        const n = Math.max(0, Math.min(SLOTS - 1, slot ?? 0)), kept = start ? null : ctx.save.get<Kept | null>('box' + n, null);
        ctx.platform.event('level_start', { start: start ?? 'kept' });
        play = new Play(ctx, langOf(ctx), n, kept, (b) => begin(b, start ?? 'bed'), !kept && (start ?? 'bed') === 'bed' && !ctx.save.get('guided', false), () => ctx.goto('shelf'));
      },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play?.save(); play = null; visit++; },
    },
  },
});
