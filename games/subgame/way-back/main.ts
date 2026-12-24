// Leave Some for the Way Back: the road is longer than what one can carry, so food is laid down on the way first.
//
// rules.ts   one day, one meal: walking, putting down, crows, wind, being fetched, and the light on the ground; no drawing
// solve.ts   goes through everything that can happen and finds the fewest days; check.mjs proves the ten roads of roads.ts
// later.ts   roads without end, on which somebody has left food before
// road.ts    one road, day by day; menus.ts title, roads, the house
// art.ts     every picture, in large square pixels (pix.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { Scene } from './common';
import { HAVE } from './have';
import { box, house, later, roads, title } from './menus';
import { Road } from './road';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-zh': 'body-zh.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Walk, rest', keys: 'both' }, take: { kind: 'button', label: 'Take one', keys: ['Space', 'Enter'] }, put: { kind: 'button', label: 'Put one down', keys: ['KeyE'] }, undo: { kind: 'button', label: 'Back a day', keys: ['Backspace'] },
    again: { kind: 'button', label: 'Same trip', keys: ['KeyR'] }, jump: { kind: 'button', label: 'To the next cave', keys: ['ShiftLeft', 'ShiftRight'] }, load: { kind: 'button', label: 'Take it along', keys: ['KeyF'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: {
    title: { enter: title, controls: 'none' }, roads: { enter: roads, controls: 'none' }, house: { enter: house, controls: 'none' }, later: { enter: later, controls: 'none' }, box: { enter: box, controls: 'none' },
    road: { enter: (ctx) => { const s = new Scene(ctx, 'road'); if (s.kept.walk) void new Road(s); else ctx.goto('roads'); }, controls: 'none' },
  },
});
