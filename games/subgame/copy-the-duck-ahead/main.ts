// Copy the Duck Ahead: ducklings copy whoever walks before them. All one can do is to put them in order.
//
// rules.ts   what is copied, twenty-four broods, the search for the fewest days, the question of the day; check.mjs tries it all
// art.ts     every picture (cut paper, painted here, or a file of the same name in assets/: see pictures.mjs); brush.ts the painter
// play.ts    one brood by the water; rooms.ts title, map, fish stall, pond, a brood of one's own
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { mapScene, ownScene, pondScene, shopScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'both' }, hold: { kind: 'button', label: 'Hold', keys: ['Space'] }, ok: { kind: 'button', label: 'Go', keys: ['Enter'] }, undo: { kind: 'button', label: 'Yesterday', keys: ['KeyZ'] }, redo: { kind: 'button', label: 'First day', keys: ['KeyR'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, pond: { enter: pondScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' }, play: { enter: playScene, controls: 'none' } },
});
