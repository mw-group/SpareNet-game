// All Asleep at Once: a sleeping dart for everybody, and they must all lie there at the same moment.
//
// rules.ts   one clearing beat by beat, no drawing, no chance; solve.ts lays clearings out and proves a way; check.mjs lets four kinds of players walk whole nights
// nights.ts  the eight nights and the eight cold ones
// play.ts    a night on the screen; menus.ts title, nights, pillows, the end
// art.ts     every picture, cut paper before the moon (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { HAVE } from './have';
import { end, nights, pillows, title } from './menus';
import { night } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Walk, straight', keys: 'both' }, use: { kind: 'button', label: 'Blow', keys: ['Space', 'Enter'] }, song: { kind: 'button', label: 'Lullaby', keys: ['KeyR'] }, undo: { kind: 'button', label: 'Back', keys: ['Backspace'] }, next: { kind: 'button', label: 'Next animal', keys: ['Tab'] },
    right: { kind: 'button', label: 'Slant right', keys: ['KeyE'] }, left: { kind: 'button', label: 'Slant left', keys: ['KeyQ'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, nights: { enter: nights, controls: 'none' }, night: { enter: night, controls: 'none' }, pillows: { enter: pillows, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
