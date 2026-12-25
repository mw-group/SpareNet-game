// One Notch Round: eight towers on one ring, and the only move is to turn all of them.
//
// night.ts    the rules without pictures: roads, towers, thieves, three kinds of players. check.mjs plays every night many times
// place.ts    where the ring and the roads lie; play.ts one night; dawn.ts what is left in the morning
// day.ts      seats, towers, strength; rooms.ts title, town, cakes, somebody else's seats, the end
// kit.ts      buttons, words, movement; progress.ts what is saved; brush.ts the painter
// art.ts      every picture by name (a file of that name in assets/ replaces it, files.mjs); words.ts, sounds.ts

import { defineGame, type Ctx } from '../../../engine/api/core';
import { dayScene } from './day';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { nightScene } from './play';
import { endScene, othersScene, scoreScene, tableScene, titleScene, townScene } from './rooms';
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
  scenes: { title: plain(titleScene), day: plain(dayScene), night: plain(nightScene), town: plain(townScene), table: plain(tableScene), others: plain(othersScene), score: plain(scoreScene), end: plain(endScene) },
});
