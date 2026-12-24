// The Open Shuffle: twelve cards face up, one shuffle a turn, and the three cards in front must be what the guest asked for.
//
// rules.ts   the shuffles, wishes, guests, streets and riddles, no drawing; check.mjs plays them all
// play.ts    the table: an evening in a street, or a riddle; menus.ts title, streets, teacher, riddles, last page
// art.ts     every picture, large pixels in twelve colours (pix.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { HAVE } from './have';
import { end, riddles, streets, teacher, title } from './menus';
import { riddle, street } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Move the cut, which pile first', keys: 'both' }, use: { kind: 'button', label: 'Shuffle, choose', keys: ['Enter', 'Space'] }, way: { kind: 'button', label: 'Next way to shuffle', keys: ['Tab'] }, undo: { kind: 'button', label: 'Back', keys: ['Backspace'] },
    w1: { kind: 'button', label: 'Riffle', keys: ['Digit1'] }, w2: { kind: 'button', label: 'Cut only', keys: ['Digit2'] }, w3: { kind: 'button', label: 'By twos', keys: ['Digit3'] }, w4: { kind: 'button', label: 'Tuck one', keys: ['Digit4'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, streets: { enter: streets, controls: 'none' }, teacher: { enter: teacher, controls: 'none' }, riddles: { enter: riddles, controls: 'none' }, street: { enter: street, controls: 'none' }, riddle: { enter: riddle, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
