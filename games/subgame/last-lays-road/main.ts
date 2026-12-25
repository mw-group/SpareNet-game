// Last One Lays the Road: four cars on a ring of twelve blocks, and after each lap the last one changes two of them.
//
// race.ts     the rules without pictures: cars, blocks, cards, the others, 14 stops, 24 puzzles. check.mjs races them by the thousand
// view.ts     the ring on the floor and the cars on it; play.ts a race with its pauses, and the result
// rooms.ts    title, tour, workshop, six blocks, puzzles, playing together, the end
// kit.ts      buttons, words, movement; progress.ts what is saved; brush.ts the painter
// art.ts      every picture by name (a file of that name in assets/ replaces it, files.mjs); words.ts, sounds.ts

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { raceScene, resultScene } from './play';
import { deckScene, endScene, partyScene, puzzleScene, shopScene, titleScene, toldScene, tourScene, wallScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;
const plain = (enter: unknown): { enter: Enter; controls: 'none' } => ({ enter: enter as Enter, controls: 'none' });

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'title-ja': 'title-ja.ttf', 'title-zh': 'title-zh.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: plain(titleScene), race: plain(raceScene), result: plain(resultScene), tour: plain(tourScene), shop: plain(shopScene), deck: plain(deckScene), wall: plain(wallScene), puzzle: plain(puzzleScene), told: plain(toldScene), party: plain(partyScene), end: plain(endScene) },
});
