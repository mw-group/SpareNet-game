// Keep Them Ticking: clocks with beats of their own hang on three ropes; which rope and which beat is the player's choice.
//
// rules.ts   beats, coins and springs without any picture; check.mjs plays all thirty nights with them
// art.ts     every picture (painted here, or a file of the same name in assets/: see pictures.mjs); brush.ts the painter
// night.ts   a night in the shop; rooms.ts everything around it
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words
// sounds.ts  sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { nightScene } from './night';
import { bookScene, finalScene, ownScene, resultScene, shopScene, streetScene, titleScene, tuneScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body.ttf' } } },
  actions: {
    walk: { kind: 'stick', label: 'Move', keys: 'arrows' },
    // In this order a gamepad gets A, X, B for the ropes (X A B from left to right), Y for the shelf, Start for a rest.
    rope2: { kind: 'button', label: '2', keys: ['KeyK'] }, rope1: { kind: 'button', label: '1', keys: ['KeyJ'] }, rope3: { kind: 'button', label: '3', keys: ['KeyL'] },
    stash: { kind: 'button', label: 'Shelf', keys: ['KeyS'] }, chalk: { kind: 'button', label: 'Chalk', keys: ['KeyC'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] }, use: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] },
  },
  start: 'title',
  // Everything can be touched, so no pads are drawn on phones.
  scenes: { title: { enter: titleScene, controls: 'none' }, street: { enter: streetScene, controls: 'none' }, night: { enter: nightScene, controls: 'none' }, result: { enter: resultScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, book: { enter: bookScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' }, tune: { enter: tuneScene, controls: 'none' }, final: { enter: finalScene, controls: 'none' } },
});
