// Line Up the Plaid: lay the pattern of a coat on plaid cloth so that no line breaks at a seam, and waste nothing.
//
// rules.ts   the table without a screen: seams, points, wages, a small layer that measures cloth      orders.ts  the twelve orders
// words.ts   every word, three languages      sounds.ts  names of the sounds
// ink.ts     pen and water colour      art.ts  every picture, plaids and figures too, drawn by program until a file replaces it
// kit.ts     writing, menus, saved progress      play.ts   the cutting table      sew.ts  seam by seam, then the mirror
// pages.ts   title, orders, six cloths to keep, cloth that people bring
// Proof after a change of rules or orders: node check-orders.mjs.
import { type ActionDef, defineGame } from '../../../engine/api/core';
import { FILES } from './art';
import { H, W } from './kit';
import { enterFree, enterMine, enterOrders, enterTitle } from './pages';
import { enterPlay } from './play';
import { enterSew } from './sew';
import { MUSIC, SOUNDS } from './sounds';

const none = 'none' as const, b = (label: string, keys: string[] = []): ActionDef => ({ kind: 'button', label, keys });
export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { num: 'fonts/num.ttf', sign: { ja: 'fonts/sign-ja.ttf', en: 'fonts/num.ttf', zh: 'fonts/sign-zh.ttf' }, body: { ja: 'fonts/body-ja.ttf', en: 'fonts/body-en.ttf', zh: 'fonts/body-zh.ttf' } },
  },
  // The order gives the pad: A, X, B, Y, RB.
  actions: { move: { kind: 'stick', label: 'Move', keys: 'arrows' }, a1: b('Take, lay', ['Space']), jump: b('Next fitting place', ['KeyX']), back: b('Back', ['Backspace']), cut: b('Hold to cut', ['KeyC']), undo: b('Undo', ['KeyZ']), ok: b('Take, lay', ['Enter']), pause: b('Pause', ['Escape']) },
  start: 'title',
  scenes: { title: { enter: enterTitle, controls: none }, orders: { enter: enterOrders, controls: none }, mine: { enter: enterMine, controls: none }, free: { enter: enterFree, controls: none }, play: { enter: enterPlay, controls: none }, sew: { enter: enterSew, controls: none } },
});
