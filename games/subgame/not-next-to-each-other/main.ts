// Not Next to Each Other: an usher seats three talkative families; two of a kind are quiet, three that touch begin to chat and must leave.
//
// rules.ts   twenty-four evenings, who may sit where, who begins to talk, a counting usher that tries evenings out; check.mjs walks them all
// art.ts     every picture (printed poster, painted here, or a file of the same name in assets/: see pictures.mjs); brush.ts the painter
// play.ts    one evening: door, bench, seats; stage.ts the ten seconds of theatre that follow
// rooms.ts   title, hallway with twenty-four posters, repairs, an evening of one's own
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { mapScene, ownScene, repairScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'both' }, hold: { kind: 'button', label: 'Seat', keys: ['Space'] }, ok: { kind: 'button', label: 'Go', keys: ['Enter'] }, wait: { kind: 'button', label: 'Wait', keys: ['KeyQ'] }, call: { kind: 'button', label: 'Call back', keys: ['KeyE'] }, sorry: { kind: 'button', label: 'Send home', keys: ['KeyX'] }, redo: { kind: 'button', label: 'Again', keys: ['KeyR'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, map: { enter: mapScene, controls: 'none' }, repairs: { enter: repairScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' }, play: { enter: playScene, controls: 'none' } },
});
