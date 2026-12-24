// Far Is Big: a bullet as small as a grain of rice, which grows with every step it flies.
//
// rules.ts   the room, the bullet, what walks in: sixty steps a second, no drawing; check.mjs lets five kinds of players play it
// rooms.ts   the twenty rooms, tools and tails
// play.ts    one room on the screen; menus.ts title, doors, Aunt Ma's shop, the end
// art.ts     every picture, in large square pixels (pix.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { HAVE } from './have';
import { door, doors, end, shop, title } from './menus';
import { room } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Walk', keys: 'wasd' }, aim: { kind: 'stick', label: 'Aim', keys: 'arrows' }, use: { kind: 'button', label: 'Shoot, call back', keys: ['Space', 'Enter'] }, again: { kind: 'button', label: 'Start over', keys: ['KeyR'] },
    undo: { kind: 'button', label: 'Back', keys: ['Backspace'] }, fine: { kind: 'button', label: 'Aim slowly', keys: ['ShiftLeft', 'ShiftRight'] }, fire: { kind: 'button', label: 'Shoot', keys: ['KeyF'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, doors: { enter: doors, controls: 'none' }, door: { enter: door, controls: 'none' }, room: { enter: room, controls: 'none' }, shop: { enter: shop, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
