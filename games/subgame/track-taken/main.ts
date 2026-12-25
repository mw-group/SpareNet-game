// Track Ahead Taken: one line holds one train, so hang your plate before the others think of it.
//
// line.ts     the rules without pictures: nets, plates, trains, repairs, the three who drive against you. check.mjs plays thousands of races
// nets.ts     where lines and houses lie on the table
// play.ts     one race; rooms.ts title, result, timetable, new tracks, several people, the end
// kit.ts      buttons, words, movement; progress.ts what is saved; brush.ts the painter
// art.ts      every picture by name (a file of that name in assets/ replaces it, files.mjs); words.ts, sounds.ts

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { raceScene } from './play';
import { boardScene, endScene, layScene, partyScene, resultScene, titleScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;
const plain = (enter: unknown): { enter: Enter; controls: 'none' } => ({ enter: enter as Enter, controls: 'none' });

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', 'title-zh': 'title-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: plain(titleScene), race: plain(raceScene), result: plain(resultScene), board: plain(boardScene), lay: plain(layScene), party: plain(partyScene), end: plain(endScene) },
});
