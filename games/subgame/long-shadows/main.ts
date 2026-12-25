// Where the Shadow Falls: on a field from sunrise to sunset only shadows hit, and the sun decides how far they reach.
//
// rules.ts   sun, shadows, walking, the bell, no drawing; check.mjs plays all sixteen fields with three kinds of players
// field.ts   a day on a field; town.ts title, city, shop, what people say, the last evening
// art.ts     every picture, flat shapes without a line (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { field } from './field';
import { HAVE } from './have';
import { MUSIC, SOUNDS } from './sounds';
import { end, people, shop, title, town } from './town';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Choose a place', keys: 'both' }, use: { kind: 'button', label: 'Pick up, put down', keys: ['Enter'] }, ring: { kind: 'button', label: 'Ring the bell', keys: ['Space'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, hour: { kind: 'button', label: 'Next hour', keys: ['KeyQ'] }, next: { kind: 'button', label: 'Next person', keys: ['Tab'] }, undo: { kind: 'button', label: 'Take back', keys: ['KeyZ'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, town: { enter: town, controls: 'none' }, field: { enter: field, controls: 'none' }, shop: { enter: shop, controls: 'none' }, people: { enter: people, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
