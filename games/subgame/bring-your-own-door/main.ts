// Bring Your Own Door: every doorway of four houses has been walled up; a girl carries the last door on her back and sets it wherever she wants to go through.
//
// house.ts   rooms on a grid and the ways through them; levels.ts the 28 stretches and 12 puzzles (make-levels.mjs); rules.ts the run, no picture; pilot.mjs and check.mjs run them all
// view.ts    a house on the screen; play.ts one stretch with its hints and its end; rooms.ts title, houses, hinges, the painted door, long runs, puzzles, the end
// art.ts     every picture (painted here, or a file of the same name in assets/, see pictures.mjs); brush.ts the painter
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds (sound-make.py)

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { endScene, mapScene, moreScene, paintedScene, shopScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Walk', keys: 'both' }, jump: { kind: 'button', label: 'Jump', keys: ['Space'] }, door: { kind: 'button', label: 'Door', keys: ['KeyJ'] }, push: { kind: 'button', label: 'Push', keys: ['KeyK'] }, menu: { kind: 'button', label: 'Pause', keys: ['Escape'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, painted: { enter: paintedScene, controls: 'none' }, more: { enter: moreScene, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});
