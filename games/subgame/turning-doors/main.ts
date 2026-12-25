// Night of the Turning Doors: two people on one floor of a hotel, one with a pudding, one behind; whoever pushes a door shuts another.
//
// rules.ts   the houses, what one may do, how the guests think, the butler who knows every position, houses made by chance; no drawing
// game.ts    a night on the screen: choosing a room, seeing how the doors will stand, both halves, the sheets between
// home.ts    front page, the hotel with its fourteen doors, the slippers, the last evening
// art.ts     every picture, painted here (brush.ts), or taken from assets/ (have.mjs); also how the floor lies on the screen
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share and what is kept
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md); check.mjs works out all houses

import { defineGame } from '../../../engine/api/core';
import { game } from './game';
import { HAVE } from './have';
import { end, hotel, shoes, title } from './home';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: { move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, move2: { kind: 'stick', label: 'Choose', keys: 'wasd' }, use: { kind: 'button', label: 'Go there', keys: ['Enter'] }, stay: { kind: 'button', label: 'Stay put', keys: ['Space'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, reach: { kind: 'button', label: 'Their reach', keys: ['KeyR'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, hotel: { enter: hotel, controls: 'none' }, shoes: { enter: shoes, controls: 'none' }, game: { enter: game, controls: 'none' }, end: { enter: end, controls: 'none' } },
});
