// Pot in the Dark: everybody adds one thing while the light is out, and hopes that nobody else did.
//
// pot.ts      the rules without pictures: things, tastes, the rim, nine guests who think, points. check.mjs cooks every table many times
// play.ts     one pot, round by round; meal.ts who did it and what it was worth
// rooms.ts    title, tables, cupboard, things to eat, guests, pot at home, around one phone, the end
// kit.ts      buttons, words, movement; progress.ts what is saved; brush.ts the painter
// art.ts      every picture by name (a file of that name in assets/ replaces it, files.mjs); words.ts, sounds.ts

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { mealScene } from './meal';
import { playScene } from './play';
import { bookScene, endScene, guestsScene, homeScene, partyScene, shopScene, tablesScene, titleScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;
const plain = (enter: unknown): { enter: Enter; controls: 'none' } => ({ enter: enter as Enter, controls: 'none' });

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: plain(titleScene), tables: plain(tablesScene), play: plain(playScene), meal: plain(mealScene), shop: plain(shopScene), book: plain(bookScene), guests: plain(guestsScene), home: plain(homeScene), party: plain(partyScene), end: plain(endScene) },
});
