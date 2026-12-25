// Mended in Gold: an apprentice walks up a mountain in the armour that is hit. What cracks it, it learns, once the crack is gold.
//
// rules.ts   the whole fight and the mending as a clockwork, no drawing; check.mjs walks the road two hundred times
// fight.ts   a fight and a commission; road.ts title, road, camp, bell, coming home, book
// art.ts     every picture, black lacquer, celadon glaze and gold line (brush.ts), or taken from assets/ (have.mjs)
// stage.ts   time, words, buttons for finger, mouse, keys and gamepad; common.ts what the scenes share and the ten cells
// words.ts   all texts; sounds.ts the sounds, borrowed for now (borrowed.md)

import { defineGame } from '../../../engine/api/core';
import { fight, task } from './fight';
import { HAVE } from './have';
import { bell, book, camp, home, road, tasks, title } from './road';
import { MUSIC, SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: HAVE, sounds: SOUNDS, music: MUSIC, fonts: { body: 'body.ttf', 'body-ja': 'body-ja.ttf', 'body-zh': 'body-zh.ttf', sign: 'sign.ttf', 'sign-ja': 'sign-ja.ttf', 'sign-zh': 'sign-zh.ttf' } },
  actions: {
    move: { kind: 'stick', label: 'Choose', keys: 'both' }, use: { kind: 'button', label: 'Take it here', keys: ['Enter'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, pattern: { kind: 'button', label: 'The pattern', keys: ['Space'] }, pause: { kind: 'button', label: 'Pause', keys: ['Escape'] },
  },
  start: 'title',
  scenes: { title: { enter: title, controls: 'none' }, road: { enter: road, controls: 'none' }, fight: { enter: fight, controls: 'none' }, camp: { enter: camp, controls: 'none' }, bell: { enter: bell, controls: 'none' }, home: { enter: (ctx) => { void home(ctx); }, controls: 'none' }, book: { enter: book, controls: 'none' }, tasks: { enter: tasks, controls: 'none' }, task: { enter: task, controls: 'none' } },
});
