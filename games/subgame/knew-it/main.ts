// Knew You'd Go There: four in a row, and before every stone the other one writes down where it will go.
//
// rules.ts   the board, the ranks of the places, habits and memory of the people, no drawing
// people.ts  the fifteen at the table and the forty-two who pass by; check.mjs plays them all
// play.ts    a sitting on the screen; menus.ts title, regulars, counter, wall of portraits, last page
// art.ts     every picture, a print in three inks (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { HAVE } from './have';
import { end, habits, hall, shelf, title, wall } from './menus';
import { game } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Place, button', keys: 'both' }, use: { kind: 'button', label: 'Choose, settle', keys: ['Enter', 'Space'] }, book: { kind: 'button', label: 'My notes', keys: ['Tab'] }, undo: { kind: 'button', label: 'Back', keys: ['Backspace'] }, tool: { kind: 'button', label: 'What I brought', keys: ['KeyR'] },
    pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, hall: { enter: hall, controls: 'none' }, shelf: { enter: shelf, controls: 'none' }, wall: { enter: wall, controls: 'none' }, habits: { enter: habits, controls: 'none' }, game: { enter: game, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
