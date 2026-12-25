// One of Us Has the Wrong Map: everybody tells the truth, and still it does not fit.
//
// map.ts      the rules without pictures: villages, maps, questions, how the friends think, points. check.mjs walks every road many times
// play.ts     asking, answering, deciding; walk.ts the walk through the fog and the lunch; table.ts one phone for 3 to 6 people
// rooms.ts    title, roads, bag, friends, big map, own village, the end
// kit.ts      buttons, words, movement; progress.ts what is saved; brush.ts the painter
// art.ts      every picture by name (a file of that name in assets/ replaces it, files.mjs); words.ts, sounds.ts

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { askScene } from './play';
import { atlasScene, bagScene, drawScene, endScene, friendsScene, routesScene, titleScene } from './rooms';
import { dealScene, tableScene } from './table';
import { lunchScene, walkScene } from './walk';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;
const plain = (enter: unknown): { enter: Enter; controls: 'none' } => ({ enter: enter as Enter, controls: 'none' });

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait', fill: true },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: plain(titleScene), routes: plain(routesScene), ask: plain(askScene), walk: plain(walkScene), lunch: plain(lunchScene), bag: plain(bagScene), friends: plain(friendsScene), atlas: plain(atlasScene), draw: plain(drawScene), table: plain(tableScene), deal: plain(dealScene), end: plain(endScene) },
});
