// The Rope Answers: down into a salt mine on one red rope. Tug, count how long the answer takes, and find out whose hand it was.
//
// rules.ts  dives, rooms, who pulls and how, costs     rope.ts  the rope around the posts     check-dives.mjs  proof by simulated divers
// dive.ts  one room: walking, pulling, being pulled, the way back     pages.ts  title, well, gear, shelf, coming up, the end     words.ts  all words
// mist.ts  sheets of mist and dark cut-outs     art.ts  every picture, drawn by program until a file replaces it     kit.ts  writing, menus, saved progress     sounds.ts  names of the sounds
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { enterDive } from './dive';
import { H, W } from './kit';
import { enterEnd, enterShelf, enterShop, enterTitle, enterUp, enterWell } from './pages';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B, Y, RB, LB, RT.
  actions: { move: { kind: 'stick', label: 'Walk', keys: 'both' }, ok: b('Choose', ['Enter']), take: b('Take, put down', ['KeyE']), nail: b('Rock spike', ['KeyF']), back: b('Back', ['Backspace']), extra1: b('Pull the rope', []), extra2: b('Pull the rope', []), tug: b('Pull the rope', ['Space']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, well: { enter: enterWell, controls: none }, shop: { enter: enterShop, controls: none }, shelf: { enter: enterShelf, controls: none }, dive: { enter: enterDive, controls: none }, up: { enter: enterUp, controls: none }, end: { enter: enterEnd, controls: none } },
});
