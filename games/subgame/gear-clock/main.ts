// The Gear and Clock Shop: a wall of clocks that are wrong. Count teeth, set gears, wind them up.
//
// rules.ts    the sixteen clocks, teeth and holes, the empty board, the guest of the week; no pictures
// check.mjs   goes through every way to fill every clock: one is right, no other
// board.ts    the plate with its pins and the gears that turn; play.ts one repair
// rooms.ts    title, the wall, tools, the empty board, the end; pieces.ts the pages that explain; kit.ts buttons, words, movement
// brush.ts    the painter; art.ts every picture by name (a file of that name in assets/ replaces it, files.mjs)
// words.ts    every word in English, Japanese and Chinese; sounds.ts every sound; progress.ts what is saved, and the real time

import { defineGame, type Ctx } from '../../../engine/api/core';
import { FILES } from './files';
import { ACTIONS, H, W } from './kit';
import { playScene } from './play';
import { endScene, tasksScene, titleScene, toolsScene, wallScene } from './rooms';
import { MUSIC, SOUNDS } from './sounds';

const images: Record<string, string> = {};
for (const f of FILES) images[f] = f + '.png';
type Enter = (ctx: Ctx) => void;

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { images: images, sounds: SOUNDS, music: MUSIC, fonts: { sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf', body: 'body.ttf', 'body-zh': 'body-zh.ttf' } },
  actions: ACTIONS,
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, wall: { enter: wallScene as Enter, controls: 'none' }, tools: { enter: toolsScene as Enter, controls: 'none' }, tasks: { enter: tasksScene, controls: 'none' }, play: { enter: playScene as Enter, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});
