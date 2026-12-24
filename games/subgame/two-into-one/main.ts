// Two Coats Into One: a rail of old coats, neighbours are sewn into one. The left gives the shape, the right the colour, every trim stays.
//
// rules.ts   the shop without a screen: sewing, customers, points, things to buy, rails made backwards
// rails.ts   the thirty rails of the ten days      words.ts  every word, three languages      sounds.ts  names of the sounds
// cloth.ts   cut cloth, weaves, stitches, buttons      art.ts  every picture, drawn by program until a file replaces it
// kit.ts     writing, menus, saved progress      play.ts   a rail      pages.ts  title, days, haberdashery, sample book, window, end of a day
// Proof after a change of rules or rails: node check-rails.mjs.
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterBook, enterDays, enterResult, enterShop, enterTitle, enterWindow } from './pages';
import { enterPlay } from './play';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', sign: { ja: 'fonts/sign-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-en.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B.
  actions: { move: { kind: 'stick', label: 'Choose', keys: 'arrows' }, a1: b('Take, sew, hand over', ['Space']), undo: b('Undo', ['KeyZ']), back: b('Back', ['Backspace']), ok: b('Take, sew, hand over', ['Enter']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, days: { enter: enterDays, controls: none }, shop: { enter: enterShop, controls: none }, book: { enter: enterBook, controls: none }, window: { enter: enterWindow, controls: none }, play: { enter: enterPlay, controls: none }, result: { enter: enterResult, controls: none } },
});
