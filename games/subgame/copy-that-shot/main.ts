// Copy That Shot: whoever makes a shot makes the other copy it. Sixteen neighbours in one lane, or a friend at the same screen.
//
// rules.ts   what every shot forgives, the match, sixteen neighbours, how they call; no picture. check.mjs plays all of it
// court.ts   the lane, two people, the ball and its flight; hand.ts choosing and the swipe; play.ts a match
// rooms.ts   title, lane, lessons, the 48 shots, balls, the empty court, shots set for a friend
// art.ts     every picture (painted here, or a file of the same name in assets/, see pictures.mjs); brush.ts the painter
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { ballScene, bookScene, laneScene, learnScene, riddleScene, titleScene, yardScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Aim', keys: 'both' }, hold: { kind: 'button', label: 'Hold and let go', keys: ['Space'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, lane: { enter: laneScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, learn: { enter: learnScene, controls: 'none' }, book: { enter: bookScene, controls: 'none' }, balls: { enter: ballScene, controls: 'none' }, yard: { enter: yardScene, controls: 'none' }, riddle: { enter: riddleScene, controls: 'none' } },
});
