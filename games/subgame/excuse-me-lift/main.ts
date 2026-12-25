// Excuse Me, My Floor: a small lift, a door that opens for two seconds, and everybody else.
//
// lift.ts     the rules without pictures: people as round bodies that push, doors, errands, fifteen buildings. check.mjs rides whole days
// play.ts     a day in the lift and the paper afterwards; rooms.ts title, buildings, lost property, notes, together, the end
// kit.ts      buttons, words, movement; progress.ts what is saved; brush.ts the painter
// art.ts      every picture by name (a file of that name in assets/ replaces it, files.mjs); words.ts, sounds.ts

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { liftScene, resultScene } from './play';
import { endScene, housesScene, partyScene, shopScene, titleScene, wallScene } from './rooms';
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
  scenes: { title: plain(titleScene), lift: plain(liftScene), result: plain(resultScene), houses: plain(housesScene), shop: plain(shopScene), wall: plain(wallScene), party: plain(partyScene), end: plain(endScene) },
});
