// Half a Step: two people, two bamboo swords, a floor whose fields are half steps. A sword reaches four.
//
// rules.ts   distances, times, breath, swords that meet, thirty people with their habits, the wall of a hundred;
//            check.mjs fights all of them
// art.ts     every picture (printed here from three or four colours, or a file of the same name in assets/: see pictures.mjs);
//            brush.ts the painter
// bout.ts    the floor, the two bodies, hands on keys, screen and gamepad; rooms.ts title, halls, footwork, results
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words
// sounds.ts  sounds, computed by sound-make.py; no music, on purpose

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { boutScene } from './bout';
import { duoScene, hallsScene, resultScene, rowScene, stepsScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body.ttf' } } },
  actions: {
    walk: { kind: 'stick', label: 'Half a step', keys: 'both' }, hit: { kind: 'button', label: 'Hit', keys: ['Space'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter'] }, menu: { kind: 'button', label: 'Pause', keys: ['Escape'] },
    // Two people at one keyboard, or with two gamepads.
    wa: { kind: 'stick', label: 'White', keys: 'wasd' }, ar: { kind: 'stick', label: 'Black', keys: 'arrows', player: 2 }, hit2: { kind: 'button', label: 'Hit', keys: ['ShiftRight'], player: 2 },
  },
  start: 'title',
  // On phones bout.ts draws its own blocks under the floor, so that no thumb covers a field.
  scenes: { title: { enter: titleScene, controls: 'none' }, halls: { enter: hallsScene, controls: 'none' }, steps: { enter: stepsScene, controls: 'none' }, duo: { enter: duoScene, controls: 'none' }, row: { enter: rowScene, controls: 'none' }, bout: { enter: boutScene, controls: 'none' }, result: { enter: resultScene, controls: 'none' } },
});
