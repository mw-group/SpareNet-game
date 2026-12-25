// One Long Thread: a wooden spool walks round torn creatures, its thread stays behind it, a closed loop is pulled tight and sews them.
//
// stages.ts  the twenty-four pieces of cloth, needle work, codes of one's own quilts; cloth.ts the rules, no picture; pilot.mjs and check.mjs sew them all
// play.ts    one stage on the screen; rooms.ts title, quilt, needle box, a quilt of one's own, the end
// art.ts     every picture (painted here, or a file of the same name in assets/, see pictures.mjs); brush.ts the painter
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds (sound-make.py)

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { bedScene, boxScene, endScene, ownScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Walk', keys: 'both' }, pull: { kind: 'button', label: 'Pull', keys: ['Space', 'KeyJ'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter'] }, roll: { kind: 'button', label: 'Roll', keys: ['KeyK'] }, menu: { kind: 'button', label: 'Pause', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, bed: { enter: bedScene, controls: 'none' }, box: { enter: boxScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' }, end: { enter: endScene, controls: 'none' } },
});
