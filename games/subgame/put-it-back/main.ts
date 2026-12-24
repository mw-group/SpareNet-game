// The Burglar Who Gave Back: climb in with a heavy bag, put everything where its pale mark is, run out light.
//
// rules.ts   weight, noise, sleepers, thirty houses, twenty rows of five; check.mjs walks through all of them
// art.ts     every picture (painted here, or a file of the same name in assets/: see pictures.mjs); things.ts the things
//            that were stolen; brush.ts the painter
// play.ts    a house and the boy in it; rooms.ts title, streets, handiwork, nights, the morning after
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words
// sounds.ts  sounds and the band that follows the weight, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { morningScene, nightsScene, skillsScene, streetsScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body.ttf' } } },
  actions: {
    walk: { kind: 'stick', label: 'Walk', keys: 'both' },
    jump: { kind: 'button', label: 'Jump', keys: ['Space'] }, put: { kind: 'button', label: 'Put', keys: ['KeyE', 'Enter', 'KeyJ'] }, swap: { kind: 'button', label: 'Next', keys: ['KeyQ', 'KeyK'] }, tip: { kind: 'button', label: 'Tiptoe', keys: ['ShiftLeft', 'ShiftRight'] }, menu: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  // On phones play.ts draws its own stick and plates beside the house, so that no thumb covers a room.
  scenes: { title: { enter: titleScene, controls: 'none' }, streets: { enter: streetsScene, controls: 'none' }, skills: { enter: skillsScene, controls: 'none' }, nights: { enter: nightsScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, morning: { enter: morningScene, controls: 'none' } },
});
