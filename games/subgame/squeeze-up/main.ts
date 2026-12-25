// Squeeze Up: small groups of birds are pushed together into one long row, because only the two at the ends feel the wind.
//
// rules.ts   nights, weather, owl, losses, food, buds, shelf, three winters; no picture. check.mjs plays them with three kinds of people
// art.ts     every picture (painted here, or a file of the same name in assets/, see pictures.mjs); brush.ts the painter
// play.ts    an evening, its night and its morning; rooms.ts title, indoors, thaw, spring, one's own winter
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { homeScene, ownScene, springScene, thawScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
// A gamepad gets the buttons in this order: A, X, B, Y, then the shoulders.
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'both' }, hold: { kind: 'button', label: 'Pick up, put down', keys: ['Space'] }, turn: { kind: 'button', label: 'Turn round', keys: ['KeyF'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] }, lampY: { kind: 'button', label: 'Hold for the lamp' }, lamp: { kind: 'button', label: 'Lamp', keys: ['Enter'] }, ok: { kind: 'button', label: 'Go', keys: ['Enter'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, home: { enter: homeScene, controls: 'none' }, thaw: { enter: thawScene, controls: 'none' }, spring: { enter: springScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' } },
});
