// One for Me First: a jar of sweets, a few bites. Eating one lets the column above it down; three that touch go into the bag.
//
// rules.ts   thirty jars, what a bite does, stars and gifts, the search for a jar of one's own; check.mjs walks them all
// art.ts     every picture (cast glass, painted here, or a file of the same name in assets/: see pictures.mjs); brush.ts the painter
// play.ts    one jar; rooms.ts the title, the shelf, the gifts, a jar of one's own
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { giftScene, ownScene, shelfScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'both' }, hold: { kind: 'button', label: 'Eat', keys: ['Space'] }, ok: { kind: 'button', label: 'Go', keys: ['Enter'] }, redo: { kind: 'button', label: 'Fill again', keys: ['KeyR'] }, undo: { kind: 'button', label: 'Take back', keys: ['KeyZ'] }, pencil: { kind: 'button', label: 'Pencil', keys: ['KeyX'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, shelf: { enter: shelfScene, controls: 'none' }, gifts: { enter: giftScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' }, play: { enter: playScene, controls: 'none' } },
});
