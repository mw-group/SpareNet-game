// Keep the House Talking: a night in a house that must be neither too quiet nor too loud. One to four people at one machine.
//
// rules.ts   things, houses, nights, weather, two listeners, people of habit, weekly houses; no picture. check.mjs plays everything with it
// house.ts   where everything stands; art.ts every picture (painted here, or a file of the same name in assets/, see pictures.mjs); brush.ts the painter
// stage.ts   how a night looks; play.ts a night; rooms.ts title, street, cupboard, a lost night, tales
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame, type ActionDef } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { lostScene, shopScene, streetScene, taleScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

const people: Record<string, ActionDef> = {};
for (const k of [0, 1, 2, 3]) {
  const player = (k + 1) as 1 | 2 | 3 | 4;
  people['walk' + k] = { kind: 'stick', label: 'Walk ' + player, keys: k === 0 ? 'wasd' : k === 1 ? 'arrows' : 'none', player: player };
  people['use' + k] = { kind: 'button', label: 'Hold to work ' + player, keys: k === 0 ? ['KeyE'] : k === 1 ? ['Enter'] : [], player: player };
  people['off' + k] = { kind: 'button', label: 'Switch off ' + player, keys: k === 0 ? ['KeyQ'] : k === 1 ? ['ShiftRight'] : [], player: player };
}

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape', fill: true },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { ...people, walk: { kind: 'stick', label: 'Choose', keys: 'both' }, hold: { kind: 'button', label: 'OK', keys: ['Space'] }, ok: { kind: 'button', label: 'Go', keys: ['Enter'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, street: { enter: streetScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, play: { enter: playScene, controls: 'none' }, lost: { enter: lostScene, controls: 'none' }, tale: { enter: taleScene, controls: 'none' } },
});
