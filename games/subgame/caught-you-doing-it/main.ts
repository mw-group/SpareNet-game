// Click, That's It: animals do all sorts of things by themselves; a clicker says yes to one of them. One finger, one key.
//
// rules.ts   eight animals, what a click does, markets, applause, people of habit; no picture. check.mjs teaches everything with it
// rig.ts     poses and all tricks as numbers; puppet.ts shows them; art.ts every picture (painted here, or a file of the same name in assets/)
// play.ts    a lesson, a market, a trick without a name; rooms.ts title, yard, shelf, album, last show
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { ownScene, playScene } from './play';
import { albumScene, makeScene, shopScene, showScene, titleScene, yardScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'both' }, hold: { kind: 'button', label: 'Click', keys: ['Space'] }, ok: { kind: 'button', label: 'Go', keys: ['Enter'] }, book: { kind: 'button', label: 'Slowly', keys: ['KeyB'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, yard: { enter: yardScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, make: { enter: makeScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' }, album: { enter: albumScene, controls: 'none' }, show: { enter: showScene, controls: 'none' } },
});
