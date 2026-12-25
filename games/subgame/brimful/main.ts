// Brimful: over the roofs of a town where it has rained for a hundred days, with one umbrella that is also a bucket.
//
// roads.ts   the twenty-five roads in short words; world.ts the rules, foes and bosses, no picture; pilot.mjs and check.mjs walk them all
// play.ts    one road on the screen; rooms.ts title, umbrella shop, map of the roofs, lost things and marks, the end
// art.ts     every picture (painted here, or a file of the same name in assets/, see pictures.mjs); brush.ts the painter
// kit.ts     colours, buttons and their focus; shop.ts prices; state.ts what is saved; words.ts all words; sounds.ts sounds (sound-make.py)

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { endScene, lostScene, mapScene, shopScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Walk', keys: 'both' }, jump: { kind: 'button', label: 'Jump', keys: ['Space'] }, hit: { kind: 'button', label: 'Hit', keys: ['KeyJ', 'Mouse0'] }, hold: { kind: 'button', label: 'Rain', keys: ['KeyK', 'Mouse2'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter'] }, menu: { kind: 'button', label: 'Pause', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, lost: { enter: lostScene, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});
