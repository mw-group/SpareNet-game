// Pass the Face On: every memory bends a face, and always in the same way. Together a laugh, alone a riddle.
//
// rules.ts    faces, habits, the fourteen umbrellas; no pictures. check.mjs plays thousands of them with players who know nothing, half, all
// face.ts     a face laid together from parts, and the table where one is built; play.ts one umbrella and its owner; party.ts two to eight people
// rooms.ts    station, shop, notebook, market, the end; pieces.ts a villager's sheet, the pages that explain; kit.ts buttons, words, movement
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { partyScene } from './party';
import { meScene, playScene, resultScene } from './play';
import { bookScene, endScene, shopScene, titleScene, villageScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;
const plain = (enter: unknown): { enter: Enter; controls: 'none' } => ({ enter: enter as Enter, controls: 'none' });

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait', fill: true },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: plain(titleScene), me: plain(meScene), play: plain(playScene), result: plain(resultScene), party: plain(partyScene), shop: plain(shopScene), book: plain(bookScene), village: plain(villageScene), end: plain(endScene) },
});
