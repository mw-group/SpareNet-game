// Knock It Through: an inn of small rooms by the sea. A wall between two rooms costs two coins to knock out and eight to put back,
// and every month brings other guests.
//
// rules.ts   rooms and walls, who comes in which month, prices, goals, an innkeeper by habit; check.mjs runs whole years with it
// art.ts     every picture (folded paper facets, painted here, or a file of the same name in assets/: see pictures.mjs); brush.ts the painter
// play.ts    the days: door, rooms, hammer, lamps out, the end of a month
// rooms.ts   title, calendar, improvements with the shelf, a year of one's own
// kit.ts     colours, buttons and their focus; state.ts what is saved; words.ts all words; sounds.ts sounds, computed by sound-make.py

import { defineGame } from '../../../engine/api/core';
import { IMAGES } from './art';
import { playScene } from './play';
import { bookScene, ownScene, shopScene, titleScene } from './rooms';
import { SOUNDS } from './sounds';

export default defineGame({
  screen: { width: 1280, height: 720, orientation: 'landscape' },
  assets: { images: IMAGES, sounds: SOUNDS, fonts: { title: { ja: 'title.ttf', zh: 'title-zh.ttf', en: 'title-en.ttf' }, body: { ja: 'body.ttf', zh: 'body-zh.ttf', en: 'body-en.ttf' } } },
  actions: { walk: { kind: 'stick', label: 'Choose', keys: 'both' }, hold: { kind: 'button', label: 'Move in', keys: ['Space'] }, knock: { kind: 'button', label: 'Hammer', keys: ['KeyK'] }, ok: { kind: 'button', label: 'Go', keys: ['Enter'] }, put: { kind: 'button', label: 'Put back', keys: ['KeyB'] }, guest: { kind: 'button', label: 'Next guest', keys: ['KeyQ'] }, out: { kind: 'button', label: 'Lamps out', keys: ['KeyN'] }, menu: { kind: 'button', label: 'Back', keys: ['Escape'] } },
  start: 'title',
  scenes: { title: { enter: titleScene, controls: 'none' }, book: { enter: bookScene, controls: 'none' }, shop: { enter: shopScene, controls: 'none' }, own: { enter: ownScene, controls: 'none' }, play: { enter: playScene, controls: 'none' } },
});
