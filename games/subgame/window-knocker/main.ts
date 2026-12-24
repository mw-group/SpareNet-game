// The Window Knocker: a street before dawn. A window has to be knocked at until its sleeper wakes, and who is awake wakes the
// people next door, so it matters whom you wake first.
//
// rules.ts   sleep, knocks, noise, the twenty streets, knockers by habit, streets by number; check.mjs walks everything with it
// art.ts     every picture (two-colour cartoon, painted here, or a file of the same name in assets/: see pictures.mjs); brush.ts the painter
// front.ts   a street front with its windows and people; play.ts one morning; rooms.ts title, streets, pole, early round, own street, the end
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { endScene, mapScene, mineScene, shopScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'both' }, hold: { kind: 'button', label: 'Knock', keys: ['Space'] }, again: { kind: 'button', label: 'Again', keys: ['KeyR'] }, ok: { kind: 'button', label: 'Go', keys: ['Enter'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, mine: { enter: mineScene, controls: 'none' }, end: { enter: endScene, controls: 'none' }, play: { enter: playScene, controls: 'none' } },
});
