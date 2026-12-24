// Four Weights to Market: in the morning choose which weights to carry, at the stall weigh for everybody with just those.
//
// rules.ts   twelve days, what a set can weigh, points, rent, twenty questions, the list of a morning
// words.ts   every word, three languages      sounds.ts  names of the sounds
// lino.ts    knife, gouge and colour plate of a lino print      art.ts  every picture, drawn by program until a file replaces it
// kit.ts     writing, weights, menus, saved progress
// shelf.ts   the smithy at dawn, also the smith's questions      market.ts  the scales      pages.ts  title, days, closing, notebook, own scales
// Proof after a change of rules: node check-days.mjs.
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterMarket } from './market';
import { enterAsks, enterBook, enterClose, enterDays, enterGear, enterTitle } from './pages';
import { enterShelf } from './shelf';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', sign: { ja: 'fonts/sign-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-en.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B, Y, RB, LB.
  actions: { move: { kind: 'stick', label: 'Move', keys: 'arrows' }, a1: b('Take, right pan', ['Space']), left: b('Left pan', ['KeyX']), back: b('Put back', ['Backspace']), ok: b('Go, weighed', ['Enter']), skip: b('Cannot weigh', ['KeyC']), note: b('Scrap paper', ['KeyE']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, days: { enter: enterDays, controls: none }, shelf: { enter: enterShelf, controls: none }, market: { enter: enterMarket, controls: none }, close: { enter: enterClose, controls: none }, book: { enter: enterBook, controls: none }, gear: { enter: enterGear, controls: none }, asks: { enter: enterAsks, controls: none } },
});
