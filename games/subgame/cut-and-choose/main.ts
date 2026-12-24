// You Cut, I Choose: one cuts the cake, the other chooses first. Fair, unless you know what the other one loves.
//
// rules.ts    cakes, cuts, what a piece is worth to whom; no pictures. guests.ts the fifteen guests, the notebook, what is enough
// check.mjs   plays thousands of visits and prints how often attentive players get through
// board.ts    the cake on the table and the knife in the hand; play.ts one visit; duo.ts two people with one phone
// rooms.ts    title, guests, tools, pairs, the end; pieces.ts the pages that explain; kit.ts buttons, words, movement
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs); cake.ts the cake itself
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { duoScene } from './duo';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { bookScene, endScene, pairsScene, shopScene, titleScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, book: { enter: bookScene as Enter, controls: 'none' }, shop: { enter: shopScene as Enter, controls: 'none' }, pairs: { enter: pairsScene, controls: 'none' }, play: { enter: playScene as Enter, controls: 'none' }, duo: { enter: duoScene, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});
