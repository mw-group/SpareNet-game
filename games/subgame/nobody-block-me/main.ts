// Can Everyone Be Seen?: ten seconds to find a place in a group photograph, and everybody else is moving, too.
//
// rules.ts  who covers whom, the neighbours and their habits, twelve pages, points     check-pages.mjs  proof by simulated players
// shoot.ts  one photograph: finding a place, the click, the points     print.ts  paper people, the same on the stage and on the photographs
// pages.ts  title, the twelve pages, shop, album, playing together, results, the end     words.ts  all words
// snip.ts  scissors, white edges and halftone dots     art.ts  every picture, drawn by program until a file replaces it     kit.ts  writing, menus, saved progress     sounds.ts  names of the sounds
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterAlbum, enterDone, enterEnd, enterExtra, enterShop, enterTitle, enterTown } from './pages';
import { enterPlay } from './shoot';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = [], player?: 1 | 2 | 3 | 4): ActionDef => ({ kind: 'button', label, keys, player });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape', fill: true },
  assets: { images: FILES, sounds: SOUNDS, music: MUSIC, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-ja.ttf', zh: 'fonts/body-zh.ttf' } } },
  // The order gives the pad: A, X, B, Y. With several players the first one has W A S D and Space, the second one the arrow keys and M.
  actions: {
    move: { kind: 'stick', label: 'Walk, climb', keys: 'both' }, ok: b('Choose', ['Enter']), low: b('Crouch', ['Space']), blow: b('Whistle', ['KeyQ']), back: b('Back', ['Backspace']), pause: b('Pause', ['Escape']),
    m1: { kind: 'stick', label: 'Player 1', keys: 'wasd' }, m2: { kind: 'stick', label: 'Player 2', keys: 'arrows', player: 2 }, m3: { kind: 'stick', label: 'Player 3', keys: 'none', player: 3 }, m4: { kind: 'stick', label: 'Player 4', keys: 'none', player: 4 }, low2: b('Crouch', ['KeyM'], 2), low3: b('Crouch', [], 3), low4: b('Crouch', [], 4),
  },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, town: { enter: enterTown, controls: none }, shop: { enter: enterShop, controls: none }, album: { enter: enterAlbum, controls: none }, extra: { enter: enterExtra, controls: none }, play: { enter: enterPlay, controls: none }, done: { enter: enterDone, controls: none }, end: { enter: enterEnd, controls: none } },
});
