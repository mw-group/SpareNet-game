// Turn of the Bells: four to eight bells ring one round after another, and the order changes every round. One bell is yours.
//
// rules.ts   the five cards, eighteen evenings, calls, all orders of five and six bells; no picture. check.mjs proves all of it
// play.ts    the look at the cards, the ringing, the result; rooms.ts title, towers, shelf, all orders and letters, sound timing
// art.ts     every picture (painted here, or a file of the same name in assets/, see pictures.mjs); brush.ts the painter
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene, prepScene } from './play';
import { lagScene, mapScene, moreScene, shelfScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'both' }, hold: { kind: 'button', label: 'Pull', keys: ['Space'] }, change: { kind: 'button', label: 'Change', keys: ['KeyZ'] }, stop: { kind: 'button', label: 'Hold', keys: ['KeyX'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, prep: { enter: prepScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, shelf: { enter: shelfScene, controls: 'none' }, more: { enter: moreScene, controls: 'none' }, lag: { enter: lagScene, controls: 'none' } },
});
