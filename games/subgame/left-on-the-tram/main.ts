// Left on the Tram: a forgotten umbrella is picked up by one and put down by another, until it hangs on the right door.
//
// rules.ts   the town as a clockwork: weather, rounds, who takes and who puts down, no drawing; check.mjs walks through all of it
// play.ts    a day on the map; menus.ts title, diary, shop, arriving, the last door
// art.ts     every picture, pen and wash on brown paper (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { HAVE } from './have';
import { arrive, diary, end, leaf, lost, shop, title } from './menus';
import { day } from './play';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' }, use: { kind: 'button', label: 'Do it', keys: ['Enter', 'Space'] }, undo: { kind: 'button', label: 'Half an hour back', keys: ['Backspace'] }, wait: { kind: 'button', label: 'Until something happens', keys: ['KeyR'] },
    late: { kind: 'button', label: 'Look later', keys: ['KeyE'] }, early: { kind: 'button', label: 'Look earlier', keys: ['KeyQ'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, diary: { enter: diary, controls: 'none' }, leaf: { enter: leaf, controls: 'none' }, shop: { enter: shop, controls: 'none' }, day: { enter: day, controls: 'none' }, arrive: { enter: arrive, controls: 'none' }, lost: { enter: lost, controls: 'none' }, end: { enter: (ctx) => { void end(ctx); }, controls: 'none' } },
});
