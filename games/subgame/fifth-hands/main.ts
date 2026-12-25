// The Fifth Pair of Hands: a family of five generations at a mountain gap, one year each, and the stones that walk down.
//
// rules.ts   months, what grows, crafts that are handed on, the stones; no drawing
// game.ts    the valley on the screen: months, the stones' turns, handing over, twenty-five years
// home.ts    front page, the last evening, the family scroll, another family
// art.ts     every picture, painted here (brush.ts), or taken from assets/ (have.mjs); also where things stand
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share and what is kept
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md); check.mjs plays whole families by itself

import { defineGame } from '../../../engine/api/core';
import { valley } from './game';
import { HAVE } from './have';
import { end, scroll, title } from './home';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: { move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, move2: { kind: 'stick', label: 'Choose', keys: 'wasd' }, use: { kind: 'button', label: 'Do it', keys: ['Enter'] }, use2: { kind: 'button', label: 'Do it', keys: ['Space'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, look: { kind: 'button', label: 'In 25 years', keys: ['KeyL'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, valley: { enter: valley, controls: 'none' }, end: { enter: end, controls: 'none' }, scroll: { enter: scroll, controls: 'none' } },
});
