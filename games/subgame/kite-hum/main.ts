// A Tune for a Kite: the height of the kite is the height of the voice. The wind hums a line, the player pulls it back.
//
// rules.ts   songs, the flight of a kite, the measure of a line, letters of songs of one's own; check.mjs flies all of them
// art.ts     every picture (painted here, or a file of the same name in assets/: see pictures.mjs); brush.ts the painter
// sky.ts     lines, string, kite and tail, the pictures in the sky; fly.ts a song in the air; rooms.ts everything around it
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words
// sounds.ts  sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { flyScene } from './fly';
import { doneScene, kitesScene, pageScene, songsScene, titleScene, writeScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title.ttf' }, body: 'body.ttf' } },
  actions: {
    walk: { kind: 'stick', label: 'Move', keys: 'both' },
    pull: { kind: 'button', label: 'Pull', keys: ['Space'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] }, use: { kind: 'button', label: 'OK', keys: ['Enter', 'KeyE'] },
  },
  start: 'title',
  // The whole sky is the string, so no pads are drawn on phones.
  scenes: { title: { enter: titleScene, controls: 'none' }, songs: { enter: songsScene, controls: 'none' }, page: { enter: pageScene, controls: 'none' }, fly: { enter: flyScene, controls: 'none' }, kites: { enter: kitesScene, controls: 'none' }, write: { enter: writeScene, controls: 'none' }, done: { enter: doneScene, controls: 'none' } },
});
