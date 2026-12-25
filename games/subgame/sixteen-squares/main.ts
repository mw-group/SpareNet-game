// Sixteen Squares of Me: the body, the stairs and what is left at the end are the same sixteen squares.
//
// run.ts      the rules without pictures: walking, jumping, stepping on oneself, wind, holes; fixed steps, so the same everywhere
// levels.ts   the twenty walks, the doors, and the numbers check.mjs found by walking them
// view.ts     a course on the screen and the camera; play.ts one walk with hands, flags, people
// rooms.ts    title, the wall with the night town, doors, own walks, the end
// kit.ts      buttons, words, movement; progress.ts what is saved
// art.ts      every picture by name (a file of that name in assets/ replaces it, files.mjs); words.ts, sounds.ts

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { doorScene, endScene, makeScene, titleScene, wallScene } from './rooms';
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
  scenes: { title: plain(titleScene), play: plain(playScene), wall: plain(wallScene), door: plain(doorScene), make: plain(makeScene), end: plain(endScene) },
});
