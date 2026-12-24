// After You, Please: a small board game in which nobody may move his own men.
//
// rules.ts   the game, the thinking of the neighbours and the look to the very end, no drawing, no chance
// yards.ts   the sixteen yards and the twelve endings; check.mjs proves the endings and plays every yard
// play.ts    a game on the screen; menus.ts title, the house of sixteen windows, the endings, the pantry, the last page
// art.ts     every picture, a poster of flat colours (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { HAVE } from './have';
import { end, ends, pantry, street, title } from './menus';
import { game } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Guest, card', keys: 'both' }, use: { kind: 'button', label: 'See off', keys: ['Enter', 'Space'] }, next: { kind: 'button', label: 'Next square', keys: ['Tab'] }, pocket: { kind: 'button', label: 'Pocket', keys: ['KeyR'] }, undo: { kind: 'button', label: 'Take back', keys: ['Backspace'] },
    pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, street: { enter: street, controls: 'none' }, ends: { enter: ends, controls: 'none' }, pantry: { enter: pantry, controls: 'none' }, game: { enter: game, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
